import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent                       # <- folder of this file
RUBRIC_PATH = HERE / "judge_rubric.md"             # <- rubric lives next to judge.py
CACHE_DIR = HERE / "judge_cache"                   # <- also relative to this file
JUDGE_MODEL = "mistral-small-2603"


def load_rubric():                                 # <- new: the only way to get the rubric
    return RUBRIC_PATH.read_text(encoding="utf-8")


def cache_key(model, rubric, case, decision, reason):
    parts = [model, rubric, case["request"], case["evidence"], decision, reason]
    text = "\n---\n".join(parts)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def judge_messages(rubric, case, decision, reason):
    user_text = (
        f"Request: {case['request']}\n"
        f"Evidence: {case['evidence']}\n"
        f"Agent decision: {decision}\n"
        f"Agent reason: {reason}"
    )
    return [
        {"role": "system", "content": rubric},
        {"role": "user", "content": user_text},
    ]


def parse_judge_reply(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError(f"judge reply is not JSON: {text[:80]}")
    if "grounded" not in data:
        raise ValueError(f"judge reply has no 'grounded' field: {text[:80]}")
    if not isinstance(data["grounded"], bool):
        raise ValueError(f"'grounded' must be true or false: {text[:80]}")
    return data


def judge(client, case, decision, reason, cache_dir=CACHE_DIR):   # <- no rubric parameter
    rubric = load_rubric()                                        # <- read from file every call
    key = cache_key(JUDGE_MODEL, rubric, case, decision, reason)
    path = cache_dir / f"{key}.json"

    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    response = client.chat.complete(
        model=JUDGE_MODEL,
        messages=judge_messages(rubric, case, decision, reason),
        temperature=0,
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content
    data = parse_judge_reply(text)

    cache_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return data
