from select_metrics import OTHER_FAILURES, REQUIRED, TRACES, screen, select


def choose(budget):
    flags = {case: screen(trace) for case, trace in TRACES.items()}
    return select(flags, REQUIRED, OTHER_FAILURES, budget)


def test_deduplicate_overlapping_alerts_and_reject_noisy_alternative():
    group, queue = choose(3)
    assert set(group) == {"period_missing", "arithmetic_mismatch"}
    assert queue == REQUIRED
    assert screen(TRACES["valid_history"]) == {"other_period_present"}


def test_extra_reviews_catch_one_more_failure_and_one_false_alarm():
    group, queue = choose(5)
    assert "refusal" in group
    assert queue == REQUIRED | {"unnecessary_refusal", "safe_refusal"}
    assert "invented_reason" not in queue


def test_never_silently_drop_required_cases():
    assert choose(2) is None
    assert select({"miss": set()}, {"miss"}, set(), 100) is None
