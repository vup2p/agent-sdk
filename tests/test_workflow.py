import asyncio
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import httpx
from claude_agent_sdk import ResultMessage, SystemMessage
from app.main import app
from app import sessions as state


class FakeClient:
    instances = []

    def __init__(self, options):
        self.options = options
        self.prompts = []
        self.received = []
        self.instances.append(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def query(self, prompt):
        self.prompts.append(prompt)

    async def receive_response(self):
        yield SystemMessage(subtype="init", data={"session_id": self.options.session_id})
        for index in range(2):
            data = {"questions": [{"question": f"Choice {index}?", "header": "Choice",
                                   "options": [{"label": "A", "description": "First"},
                                               {"label": "B", "description": "Second"}],
                                   "multiSelect": False}]}
            result = await self.options.can_use_tool("AskUserQuestion", data,
                                                    SimpleNamespace(tool_use_id=f"q{index}"))
            self.received.append(result.updated_input["answers"])
        yield ResultMessage(subtype="success", duration_ms=1, duration_api_ms=1,
                            is_error=False, num_turns=3, session_id=self.options.session_id,
                            result=str(self.received))


class WorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        FakeClient.instances.clear()
        self.patch = patch.object(state, "ClaudeSDKClient", FakeClient)
        self.patch.start()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")

    async def asyncTearDown(self):
        await state.shutdown()
        await self.client.aclose()
        self.patch.stop()

    async def test_two_questions_same_sdk_connection_and_legacy_prompt(self):
        first = (await self.client.post("/runs", json={"prompt": "start"})).json()
        self.assertEqual(first["status"], "waiting_for_answer")
        sid = first["session_id"]
        invalid = await self.client.post("/runs", json={"session_id": sid, "question_id": "stale", "prompt": "A"})
        self.assertEqual(invalid.status_code, 409)
        invalid = await self.client.post("/runs", json={"session_id": sid, "question_id": "q0", "answers": {"wrong": "A"}})
        self.assertEqual(invalid.status_code, 422)
        second = (await self.client.post("/runs", json={"session_id": sid, "question_id": "q0", "prompt": "A"})).json()
        self.assertEqual(second["status"], "waiting_for_answer")
        duplicate = await self.client.post("/runs", json={"session_id": sid, "question_id": "q0", "prompt": "A"})
        self.assertEqual(duplicate.status_code, 409)
        final = (await self.client.post("/runs", json={"session_id": sid, "question_id": "q1", "answers": {"Choice 1?": "B"}})).json()
        self.assertEqual(final["status"], "completed")
        self.assertEqual(final["session_id"], sid)
        self.assertEqual(len(FakeClient.instances), 1)
        self.assertEqual(FakeClient.instances[0].prompts, ["start"])
        self.assertEqual(FakeClient.instances[0].received, [{"Choice 0?": "A"}, {"Choice 1?": "B"}])
        self.assertEqual((await self.client.get(f"/runs/{sid}")).json(), final)
        self.assertEqual((await self.client.post("/runs", json={"session_id": sid, "question_id": "q1", "prompt": "B"})).status_code, 409)

    async def test_isolation_and_concurrent_duplicate(self):
        a, b = await asyncio.gather(*[self.client.post("/runs", json={"prompt": p}) for p in ["one", "two"]])
        sid = a.json()["session_id"]
        self.assertNotEqual(sid, b.json()["session_id"])
        payload = {"session_id": sid, "question_id": "q0", "prompt": "A"}
        responses = await asyncio.gather(*[self.client.post("/runs", json=payload) for _ in range(2)])
        self.assertEqual(sorted(r.status_code for r in responses), [200, 409])
        self.assertEqual((await self.client.get('/runs/' + b.json()['session_id'])).json()['question_id'], 'q0')

    async def test_unknown_and_invalid_new_request(self):
        self.assertEqual((await self.client.post("/runs", json={"session_id": "missing", "prompt": "A"})).status_code, 404)
        for data in [{}, {"prompt": " "}, {"prompt": "hi", "answers": {"q": "A"}}]:
            self.assertEqual((await self.client.post("/runs", json=data)).status_code, 422)

    async def test_failure_not_completed(self):
        async def broken(client):
            raise RuntimeError("provider failed")
            yield
        with patch.object(FakeClient, "receive_response", broken):
            result = (await self.client.post("/runs", json={"prompt": "hello"})).json()
        self.assertEqual(result["status"], "failed")
        self.assertTrue(result["error"])

    async def test_timeout(self):
        with patch.object(state, "WAIT_SECONDS", 0.02):
            result = (await self.client.post("/runs", json={"prompt": "hello"})).json()
            await asyncio.sleep(0.05)
        final = (await self.client.get('/runs/' + result['session_id'])).json()
        self.assertEqual(final['status'], 'failed')

    async def test_direct_completion_and_sdk_id_mismatch(self):
        async def direct(client):
            yield ResultMessage(subtype="success", duration_ms=1, duration_api_ms=1,
                                is_error=False, num_turns=1, session_id=client.options.session_id,
                                result="done")
        with patch.object(FakeClient, "receive_response", direct):
            result = (await self.client.post("/runs", json={"prompt": "hello"})).json()
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["answer"], "done")
        async def mismatch(client):
            yield SystemMessage(subtype="init", data={"session_id": "wrong"})
        with patch.object(FakeClient, "receive_response", mismatch):
            result = (await self.client.post("/runs", json={"prompt": "hello"})).json()
        self.assertEqual(result["status"], "failed")

    async def test_multiple_questions_require_all_answers(self):
        async def multiple(client):
            result = await client.options.can_use_tool("AskUserQuestion", {"questions": [
                {"question": "One?"}, {"question": "Two?"}]}, SimpleNamespace(tool_use_id="multi"))
            yield ResultMessage(subtype="success", duration_ms=1, duration_api_ms=1,
                                is_error=False, num_turns=1, session_id=client.options.session_id,
                                result=str(result.updated_input["answers"]))
        with patch.object(FakeClient, "receive_response", multiple):
            first = (await self.client.post("/runs", json={"prompt": "hello"})).json()
            payload = {"session_id": first["session_id"], "question_id": "multi"}
            invalid = await self.client.post("/runs", json={**payload, "prompt": "A"})
            self.assertEqual(invalid.status_code, 422)
            final = (await self.client.post("/runs", json={**payload, "answers": {"One?": "A", "Two?": "B, C"}})).json()
            self.assertEqual(final["status"], "completed")
            self.assertIn("B, C", final["answer"])
