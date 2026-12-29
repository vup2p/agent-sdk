"""HTTP API for Claude Agent SDK runs and interactive user answers."""

import os
import logging
import socket
from pathlib import Path
from contextlib import asynccontextmanager

from claude_agent_sdk import ClaudeAgentOptions
from app.sessions import RunResponse, get_session, shutdown, start, submit, wait_response
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field


WORKSPACE = Path(os.getenv("AGENT_WORKSPACE", "/workspace")).resolve()
SKILLS_DIR = WORKSPACE / ".claude" / "skills"

@asynccontextmanager
async def lifespan(app):
    yield
    await shutdown()


app = FastAPI(title="Prompt Agent API", version="0.2.0", lifespan=lifespan)
logger = logging.getLogger("skill_agent.requests")
logger.setLevel(logging.INFO)
if not logger.handlers:
    log_handler = logging.StreamHandler()
    log_handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s",
                          datefmt="%d/%m/%Y %H:%M:%S")
    )
    logger.addHandler(log_handler)
    logger.propagate = False


class RunRequest(BaseModel):
    skill: str | None = None
    prompt: str | None = Field(default=None, min_length=1, max_length=10000)
    session_id: str | None = None
    question_id: str | None = None
    answers: dict[str, str] | None = None


def available_skills() -> list[dict[str, str]]:
    """List project skills. Directory names are the SDK invocation names."""
    result = []
    if not SKILLS_DIR.is_dir():
        return result
    for folder in sorted(SKILLS_DIR.iterdir()):
        skill_file = folder / "SKILL.md"
        if not folder.is_dir() or not skill_file.is_file():
            continue
        description = ""
        lines = skill_file.read_text(encoding="utf-8").splitlines()
        if lines and lines[0].strip() == "---":
            for line in lines[1:]:
                if line.strip() == "---":
                    break
                if line.startswith("description:"):
                    description = line.partition(":")[2].strip().strip('"\'')
        result.append({"name": folder.name, "description": description})
    return result


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/skills")
def list_skills() -> list[dict[str, str]]:
    return available_skills()


@app.post("/runs", response_model=RunResponse)
async def run(
    request: RunRequest,
    skill: str | None = Header(default=None, alias="X-Skill"),
) -> RunResponse:
    if request.session_id is not None:
        if request.skill or skill:
            raise HTTPException(422, "Do not change skill when answering a pending question")
        if request.answers is not None and request.prompt is not None:
            raise HTTPException(422, "Use answers or prompt, not both")
        return await submit(get_session(request.session_id), request)
    if not request.prompt or not request.prompt.strip():
        raise HTTPException(422, "prompt is required for a new run")
    if request.answers is not None or request.question_id is not None:
        raise HTTPException(422, "Answers require session_id")
    model = os.getenv("CLAUDE_MODEL") or "SDK default"
    selected_skill = request.skill or skill
    prompt = request.prompt
    if selected_skill:
        known_skills = {item["name"] for item in available_skills()}
        if selected_skill not in known_skills:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown skill '{selected_skill}'. Available skills: {', '.join(sorted(known_skills))}",
            )
        prompt = f"/{selected_skill} {prompt}"
    if selected_skill == "cao-data-nhan-vat":
        for port in (8091, 8010):
            try:
                with socket.create_connection(("192.168.15.201", port), timeout=2):
                    pass
            except OSError as exc:
                logger.warning("Skill dependency unavailable: 192.168.15.201:%s error=%s", port, exc)
                raise HTTPException(
                    status_code=503,
                    detail=f"Skill cao-data-nhan-vat needs 192.168.15.201:{port}, but it is unreachable from the API container.",
                ) from exc
    logger.info(
        "Request started: skill=%s model=%s prompt_chars=%d",
        selected_skill or "none",
        model,
        len(request.prompt),
    )

    tools = ["Skill", "Read", "Glob", "Grep", "Write", "Edit", "Bash", "WebSearch", "WebFetch"]
    options = ClaudeAgentOptions(
        cwd=str(WORKSPACE),
        setting_sources=["project"],
        skills=[selected_skill] if selected_skill else "all",
        tools=tools + ["AskUserQuestion"],
        system_prompt={"type": "preset", "preset": "claude_code", "append":
            "When user input or clarification is needed, use AskUserQuestion. "
            "The API supports waiting for user answers across HTTP requests. "
            "Do not assume an automatic run cannot wait for input."},
        allowed_tools=tools,
        permission_mode="acceptEdits",
        max_turns=30,
        max_budget_usd=3.0,
        model=os.getenv("CLAUDE_MODEL") or None,
    )
    return await wait_response(start(prompt, options))


@app.get("/runs/{session_id}", response_model=RunResponse)
async def run_status(session_id: str) -> RunResponse:
    return get_session(session_id).response
