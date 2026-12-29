"""Keep each SDK connection in one owning task while HTTP requests come and go."""
import asyncio
import logging
import os
import time
from dataclasses import dataclass, field
from typing import Any, Literal
from uuid import uuid4

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage, SystemMessage
from claude_agent_sdk.types import HookMatcher, PermissionResultAllow, PermissionResultDeny
from fastapi import HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger("skill_agent.requests")
WAIT_SECONDS = int(os.getenv("AGENT_ANSWER_TIMEOUT", "1800"))
RUN_SECONDS = int(os.getenv("AGENT_RUN_TIMEOUT", "3600"))
RETAIN_SECONDS = 3600
MAX_SESSIONS = int(os.getenv("AGENT_MAX_SESSIONS", "32"))


class RunResponse(BaseModel):
    answer: str = ""
    session_id: str
    status: Literal["running", "waiting_for_answer", "completed", "failed"]
    questions: list[dict[str, Any]] = Field(default_factory=list)
    question_id: str | None = None
    error: str | None = None


@dataclass
class Session:
    session_id: str = field(default_factory=lambda: str(uuid4()))
    response: RunResponse = field(init=False)
    changed: asyncio.Event = field(default_factory=asyncio.Event)
    pending: asyncio.Future | None = None
    task: asyncio.Task | None = None
    finished_at: float | None = None
    question_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def __post_init__(self):
        self.response = RunResponse(session_id=self.session_id, status="running")

    def publish(self, **kwargs):
        self.response = RunResponse(session_id=self.session_id, **kwargs)
        self.changed.set()

    async def permission(self, name, data, context):
        if name != "AskUserQuestion":
            return PermissionResultDeny(message="Tool not pre-approved by API")
        # Serialize even parallel AskUserQuestion calls; never overwrite a pending answer.
        async with self.question_lock:
            questions = data.get("questions")
            if not questions or any(not q.get("question") for q in questions):
                return PermissionResultDeny(message="AskUserQuestion requires nonempty questions")
            self.pending = asyncio.get_running_loop().create_future()
            self.publish(status="waiting_for_answer", questions=questions,
                         question_id=context.tool_use_id or str(uuid4()))
            logger.info("Waiting for answer: session_id=%s", self.session_id)
            try:
                answers = await asyncio.wait_for(self.pending, WAIT_SECONDS)
            except TimeoutError:
                self.publish(status="failed", error="Answer timeout; session expired")
                # The SDK catches callback exceptions. Cancel the owner as well so
                # an expired permission callback cannot leave its subprocess alive.
                if self.task:
                    self.task.cancel()
                raise
            finally:
                self.pending = None
            return PermissionResultAllow(updated_input={**data, "answers": answers})

    async def execute(self, prompt, options):
        try:
            async with asyncio.timeout(RUN_SECONDS):
                async with ClaudeSDKClient(options=options) as client:
                    await client.query(prompt)
                    async for message in client.receive_response():
                        if isinstance(message, SystemMessage) and message.subtype == "init":
                            if message.data.get("session_id") != self.session_id:
                                raise RuntimeError("SDK session ID does not match requested session")
                        if isinstance(message, ResultMessage):
                            if message.session_id != self.session_id:
                                raise RuntimeError("SDK result session ID mismatch")
                            if self.response.status == "failed":
                                return
                            failed = message.is_error or message.subtype != "success"
                            self.publish(status="failed" if failed else "completed",
                                         answer=message.result or "",
                                         error=(message.result or message.subtype) if failed else None)
                            logger.info("Run ended: session_id=%s status=%s turns=%s cost_usd=%s usage=%s",
                                        self.session_id, self.response.status, message.num_turns,
                                        message.total_cost_usd, message.usage)
                            return
                    raise RuntimeError("Agent returned no result")
        except asyncio.CancelledError:
            if self.response.status != "failed":
                self.publish(status="failed", error="Server shutting down")
            raise
        except Exception:
            logger.exception("SDK run failed: session_id=%s", self.session_id)
            if self.response.status != "failed":
                self.publish(status="failed", error="Agent SDK failed or timed out; see server logs")
        finally:
            self.finished_at = time.monotonic()
            if self.pending and not self.pending.done():
                self.pending.cancel()


sessions: dict[str, Session] = {}


def prune():
    now = time.monotonic()
    for key, session in list(sessions.items()):
        if session.finished_at is not None and now - session.finished_at > RETAIN_SECONDS:
            del sessions[key]


def get_session(session_id):
    prune()
    if session_id not in sessions:
        raise HTTPException(404, "Unknown or expired session; sessions do not survive API restart")
    return sessions[session_id]


async def wait_response(session):
    # A disconnected HTTP caller must not cancel the owning SDK task.
    try:
        await asyncio.wait_for(session.changed.wait(), 25)
    except TimeoutError:
        pass
    return session.response


async def keep_stream_open(data, tool_use_id, context):
    return {"continue_": True}


def start(prompt, options):
    prune()
    if sum(s.finished_at is None for s in sessions.values()) >= MAX_SESSIONS:
        raise HTTPException(503, "Too many active sessions")
    session = Session()
    options.session_id = session.session_id
    options.can_use_tool = session.permission
    options.hooks = {"PreToolUse": [HookMatcher(hooks=[keep_stream_open])]}
    sessions[session.session_id] = session
    session.task = asyncio.create_task(session.execute(prompt, options))
    return session


async def submit(session, request):
    # No await before validation and reservation: concurrent submissions cannot both win.
    if session.response.status != "waiting_for_answer" or not session.pending or session.pending.done():
        raise HTTPException(409, "Session is not waiting for an answer")
    if request.question_id != session.response.question_id:
        raise HTTPException(409, "question_id does not match pending question")
    expected = [q["question"] for q in session.response.questions]
    answers = request.answers
    if answers is None and request.prompt and len(expected) == 1:
        answers = {expected[0]: request.prompt}
    if not answers or set(answers) != set(expected):
        raise HTTPException(422, "Provide answers for exactly all pending question texts")
    if any(not v.strip() for v in answers.values()):
        raise HTTPException(422, "Answers cannot be blank")
    session.changed = asyncio.Event()
    session.response = RunResponse(session_id=session.session_id, status="running")
    session.pending.set_result(answers)
    return await wait_response(session)


async def shutdown():
    tasks = [s.task for s in sessions.values() if s.task and not s.task.done()]
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    sessions.clear()
