"""Live provider smoke test; run inside API container, explicit invocation only."""
import json
import time
import urllib.request

BASE = "http://127.0.0.1:8020"


def call(path, data=None):
    request = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data is not None else None,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=40) as response:
        return json.load(response)


def settle(result):
    deadline = time.monotonic() + 180
    while result["status"] == "running":
        if time.monotonic() > deadline:
            raise TimeoutError(result)
        time.sleep(2)
        result = call("/runs/" + result["session_id"])
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


result = settle(call("/runs", {"prompt":
    "This is an API interaction test. Do not read or write files or use other tools. "
    "First call AskUserQuestion to ask me to choose Alpha or Beta. Wait for my answer. "
    "Then in a SEPARATE subsequent AskUserQuestion call ask me to choose Red or Blue. "
    "After both answers, finish with a short sentence containing both chosen labels. "
    "You must actually call AskUserQuestion twice, never answer on my behalf."}))
sid = result["session_id"]
for index in range(2):
    assert result["status"] == "waiting_for_answer", result
    answers = {q["question"]: q["options"][0]["label"] for q in result["questions"]}
    result = settle(call("/runs", {"session_id": sid, "question_id": result["question_id"], "answers": answers}))
    assert result["session_id"] == sid
assert result["status"] == "completed", result
assert "Alpha" in result["answer"] and "Red" in result["answer"], result
print("PASS: two real AskUserQuestion rounds, same SDK session, final result", flush=True)
