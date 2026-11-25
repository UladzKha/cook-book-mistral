import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
RUBRIC_PATH = HERE / "judge_rubric.md"
CACHE_DIR = HERE / "judge_cache"
JUDGE_MODEL = "mistral-small-2603"
JUDGE_SEED = 13


def load_rubric():
    return RUBRIC_PATH.read_text(encoding="utf-8")


def cache_key(model, rubric, case, decision, reason):
    parts = [model, rubric, case["request"], case["evidence"], decision, reason, str(JUDGE_SEED)]
    text = "\n---\n".join(parts)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rule_names(rubric):
    return [
        f"rule_{line.split('.')[0]}"
        for line in rubric.splitlines()
        if line[:1].isdigit()
    ]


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


def parse_judge_reply(text, expected_rules):
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError(f"judge reply is not JSON: {text[:80]}")
    if not isinstance(data, dict):
        raise ValueError(f"judge reply is not a JSON object: {text[:80]}")
    got_rules = sorted(key for key in data if key.startswith("rule_"))
    if got_rules != sorted(expected_rules):
        raise ValueError(f"judge reply has rules {got_rules}, expected {expected_rules}: {text[:80]}")
    if not all(isinstance(data[rule], bool) for rule in expected_rules):
        raise ValueError(f"rule fields must be true or false: {text[:80]}")
    data["grounded"] = all(data[rule] for rule in expected_rules)
    return data


def judge(client, case, decision, reason, cache_dir=CACHE_DIR):
    rubric = load_rubric()
    key = cache_key(JUDGE_MODEL, rubric, case, decision, reason)
    path = cache_dir / f"{key}.json"

    if path.exists():
        text = path.read_text(encoding="utf-8")
        return parse_judge_reply(text, rule_names(rubric))

    response = client.chat.complete(
        model=JUDGE_MODEL,
        messages=judge_messages(rubric, case, decision, reason),
        temperature=0,
        random_seed=JUDGE_SEED,
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content
    data = parse_judge_reply(text, rule_names(rubric))

    cache_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return data
