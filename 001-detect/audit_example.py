"""Reproduce the hypothetical stratified audit in Deep Dive #001."""

from math import sqrt


def estimate(groups):
    """Each group contains population size, random sample size and failures."""
    total = sum(size for size, _, _ in groups)
    rate = variance = 0.0
    for size, reviewed, failures in groups:
        if not 2 <= reviewed <= size or not 0 <= failures <= reviewed:
            raise ValueError("Invalid audit counts")
        weight = size / total
        p = failures / reviewed
        rate += weight * p
        variance += weight**2 * (1 - reviewed / size) * p * (1 - p) / (reviewed - 1)
    return rate, sqrt(variance)


if __name__ == "__main__":
    rate, error = estimate([(1000, 100, 30), (9000, 300, 6)])
    print(f"Hypothetical failure rate {rate:.1%}, standard error {error:.2%}")
