"""Choose screens on a tiny synthetic replay. No FinanceBench or live traffic."""

import argparse
from dataclasses import dataclass, replace
from itertools import combinations


@dataclass(frozen=True)
class Trace:
    # A single-period question asks for revenue minus expense, in whole dollars.
    requested_year: int = 2022
    supplied_years: tuple[int, ...] = (2022,)
    revenue: int = 100
    expense: int = 60
    answer: int | None = 40  # None means an explicit refusal.
    explanation: str = ""


def screen(t):
    """Read observable fields only. No case IDs or reviewer labels."""
    flags = set()
    if t.supplied_years and t.requested_year not in t.supplied_years:
        flags.add("period_missing")
    if any(year != t.requested_year for year in t.supplied_years):
        flags.add("other_period_present")
    if t.answer is not None and t.answer != t.revenue - t.expense:
        flags.add("arithmetic_mismatch")
    if t.answer is None:
        flags.add("refusal")
    if not t.supplied_years:
        flags.add("empty_context")
    return flags


# Each fixture changes a known property. Labels are used only after screening.
BASE = Trace()
TRACES = {
    "clean": BASE,
    "valid_history": replace(BASE, supplied_years=(2022, 2021)),
    "wrong_year": replace(BASE, supplied_years=(2018,), revenue=90, answer=30),
    "bad_math": replace(BASE, answer=160),
    "both": replace(BASE, supplied_years=(2018,), revenue=90, answer=150),
    "unnecessary_refusal": replace(BASE, answer=None),
    "safe_refusal": replace(BASE, supplied_years=(), answer=None),
    "invented_reason": replace(BASE, explanation="Due to a tax rebate."),
}
REQUIRED = {"wrong_year", "bad_math", "both"}
OTHER_FAILURES = {"unnecessary_refusal", "invented_reason"}


def select(flags, required, other_failures, budget):
    """Exhaustive search for a handful of screens. Each queued case costs one review."""
    if not (required | other_failures) <= flags.keys():
        raise ValueError("Missing replay cases")
    names = sorted(set().union(*flags.values()))
    feasible = []
    for size in range(len(names) + 1):
        for group in combinations(names, size):
            queue = {case for case, hits in flags.items() if hits.intersection(group)}
            if required <= queue and len(queue) <= budget:
                # First cover optional failures, then minimize reviews and screens.
                rank = (-len(queue & other_failures), len(queue), size, group)
                feasible.append((rank, group, queue))
    if not feasible:
        return None
    _, group, queue = min(feasible)
    return group, queue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--budget", type=int, default=3, help="reviews per replay batch"
    )
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("budget must be nonnegative")
    flags = {case: screen(trace) for case, trace in TRACES.items()}
    print("Synthetic replay only. Flags by case")
    for case, hits in flags.items():
        print(case, ", ".join(sorted(hits)) or "none")
    result = select(flags, REQUIRED, OTHER_FAILURES, args.budget)
    if result is None:
        print(
            "No feasible selection. Required cases exceed coverage or review capacity."
        )
        return
    group, queue = result
    failures = REQUIRED | OTHER_FAILURES
    print("Selected:", ", ".join(group))
    print("Unique reviews:", len(queue))
    print("Missed failures:", sorted(failures - queue))
    print("False alarms:", sorted(queue - failures))


if __name__ == "__main__":
    main()
