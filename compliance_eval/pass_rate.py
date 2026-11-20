from compliance_eval import judge                                    # <- use judge.py


def case_passes(client, case, output, cache_dir=judge.CACHE_DIR):    # <- no rubric
    decision = output.get("decision")
    reason = output.get("reason", "")

    if decision != case["expected_decision"]:
        return False

    result = judge.judge(client, case, decision, reason, cache_dir=cache_dir)   # <- judge.judge, no rubric
    return result["grounded"]


def count_passes(client, cases, outputs, cache_dir=judge.CACHE_DIR):          # <- no rubric
    n = {"total": 0, "easy": 0, "hard": 0}
    passed = {"total": 0, "easy": 0, "hard": 0}

    for case in cases:
        output = outputs.get(case["id"], {})
        ok = case_passes(client, case, output, cache_dir=cache_dir)          # <- no rubric
        for group in ["total", case["difficulty"]]:
            n[group] += 1
            if ok:
                passed[group] += 1

    return n, passed


def pass_rate(client, cases, outputs, cache_dir=judge.CACHE_DIR):            # <- no rubric
    n, passed = count_passes(client, cases, outputs, cache_dir=cache_dir)    # <- no rubric

    result = {}
    for group in ["total", "easy", "hard"]:
        if n[group] == 0:
            rate = None
        else:
            rate = round(passed[group] / n[group], 2)
        result[group] = {"passed": passed[group], "n": n[group], "rate": rate}
    return result
