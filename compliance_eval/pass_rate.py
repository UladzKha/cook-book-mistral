from compliance_eval import judge


def case_passes(client, case, output, cache_dir=judge.CACHE_DIR):
    decision = output.get("decision")
    if decision != case["expected_decision"]:
        return False

    reason = output.get("reason")
    if not isinstance(reason, str):
        return False

    result = judge.judge(client, case, decision, reason, cache_dir=cache_dir)
    return result["grounded"]


def count_passes(client, cases, outputs, cache_dir=judge.CACHE_DIR):
    n = {"total": 0, "easy": 0, "hard": 0}
    passed = {"total": 0, "easy": 0, "hard": 0}

    for case in cases:
        output = outputs.get(case["id"], {})
        ok = case_passes(client, case, output, cache_dir=cache_dir)
        for group in ["total", case["difficulty"]]:
            n[group] += 1
            if ok:
                passed[group] += 1

    return n, passed


def pass_rate(client, cases, outputs, cache_dir=judge.CACHE_DIR):
    n, passed = count_passes(client, cases, outputs, cache_dir=cache_dir)

    result = {}
    for group in ["total", "easy", "hard"]:
        if n[group] == 0:
            rate = None
        else:
            rate = round(passed[group] / n[group], 2)
        result[group] = {"passed": passed[group], "n": n[group], "rate": rate}
    return result
