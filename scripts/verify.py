#!/usr/bin/env python3
"""Verify the two axial counterexamples with integers and rational arithmetic."""
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb, factorial, isqrt
from pathlib import Path

CUTOFF = 1024
TABLE = Path(__file__).resolve().parents[1] / "paper" / "barriers4.txt"


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def axial_walks(k, m):
    """Count k-step walks to (m,0,0), partitioned by transverse step pairs."""
    if k < m or (k - m) % 2:
        return 0
    plus, minus = (k + m) // 2, (k - m) // 2
    term = comb(k, minus)  # zero transverse steps
    total = term
    for j in range(minus):
        factor = (2*j + 2) * (2*j + 1) * (plus - j) * (minus - j)
        term, remainder = divmod(term * factor, (j + 1)**4)
        check(remainder == 0, f"nonintegral walk count at k={k}, m={m}, j={j}")
        total += term
    return total


def partial_green(m):
    numerator = 0
    for k in range(CUTOFF + 1):
        numerator = 6 * numerator + axial_walks(k, m)
    return Fraction(numerator, 6**CUTOFF)


def fourier_tail():
    """Outward endpoints for either parity; see the Fourier estimate in the note."""
    k = CUTOFF
    pi_lo, pi_hi = Fraction(314, 100), Fraction(22, 7)
    amp_lo, amp_hi = Fraction(659, 1000), Fraction(661, 1000)
    check(amp_lo**2 < 4 * (3 / (2*pi_hi))**3, "lower Gaussian amplitude")
    check(4 * (3 / (2*pi_lo))**3 < amp_hi**2, "upper Gaussian amplitude")
    # All k-dependent conditions below persist as k increases from 1024.
    check(11*(k-1) >= 9*k, "decay in the unit ball")
    check(Fraction(15, 8)**2 * Fraction(4, 3)**7 < (12 - 6)**2, "Gaussian moments")
    check(pi_hi**2 < 10 and amp_lo / 2 > Fraction(1, 5), "outer torus constants")
    check(isqrt(k)**2 == k, "square cutoff for the exponential estimate")
    check(Fraction(k, 15)**8 / factorial(8) >= 5*k**2*isqrt(k), "outer torus decay")
    check(Fraction(k, 12)**2 / 2 >= 3*k, "outer Gaussian decay")

    root_hi, root_lo = Fraction(3204, 100), Fraction(3198, 100)
    check(root_hi**2 > k + 2 and root_lo**2 < k - 1, "parity sum endpoints")
    relative_error = Fraction(14, k)
    return (amp_lo * (1 - relative_error) / root_hi,
            amp_hi * (1 + relative_error) / root_lo)


def decimal_bound(value, digits, upper=False):
    """Format a rational endpoint by directed integer rounding."""
    scale = 10**digits
    scaled, remainder = divmod(value.numerator * scale, value.denominator)
    if upper and remainder:
        scaled += 1
    sign = "-" if scaled < 0 else ""
    whole, fraction = divmod(abs(scaled), scale)
    return f"{sign}{whole}.{fraction:0{digits}d}"


def interval(lower, upper, digits=12):
    return f"[{decimal_bound(lower, digits)}, {decimal_bound(upper, digits, upper=True)}]"


def verify_three():
    print(f"Z^3: exact walk counts through time {CUTOFF}, inclusive")
    lower_tail, upper_tail = fourier_tail()
    green = {}
    for m in (1, 2):
        partial = partial_green(m)
        lower, upper = green[m] = partial + lower_tail, partial + upper_tail
        print(f"m={m}  partial sum in {interval(partial, partial)}  G in {interval(lower, upper)}")
    print(f"Tail on either parity in {interval(lower_tail, upper_tail)}")
    lower_margin = green[1][0] - 2*green[2][1]
    check(lower_margin > Fraction(62247, 10**8), "Z^3 triangle witness")
    print(f"G(e1) - 2 G(2e1) >= {decimal_bound(lower_margin, 12)} > 0.00062247")


def radius_squared(site):
    return sum(v*v for v in site)


def neighbors(site):
    # Keep all eight signed moves, including repeated representatives.
    for index, value in enumerate(site):
        for step in (-1, 1):
            moved = site[:index] + (abs(value + step),) + site[index+1:]
            yield tuple(sorted(moved))


def verify_four():
    table = {}
    for row in TABLE.read_text(encoding="ascii").splitlines():
        key, lower, upper = row.split()
        site = tuple(map(int, key))
        check(site not in table, f"duplicate row {key}")
        table[site] = (Fraction(int(lower), 10**9), Fraction(int(upper), 10**9))

    box = list(combinations_with_replacement(range(8), 4))
    check(set(table) == {x for x in box if radius_squared(x) <= 42}, "interior coverage")

    def bounds(site):
        if site in table:
            return table[site]
        return Fraction(0), Fraction(1, 4*(radius_squared(site) + 2))

    for site in box:
        lower, upper = bounds(site)
        nearby = [bounds(x) for x in neighbors(site)]
        source = int(site == (0, 0, 0, 0))
        check(0 <= lower <= 2 and lower <= upper, f"invalid bounds at {site}")
        check(source + sum(hi for _, hi in nearby)/8 <= upper, f"upper mean at {site}")
        if lower:
            check(lower + Fraction(1, 10**7) <= source + sum(lo for lo, _ in nearby)/8,
                  f"lower mean at {site}")

    two, four = table[(0, 0, 0, 2)], table[(0, 0, 0, 4)]
    check(two[0] == Fraction(61425267, 10**9), "two-step lower endpoint")
    check(four[0] > 0 and four[1] == Fraction(14556382, 10**9), "four-step endpoints")
    margin = two[0] - 4*four[1]
    check(margin > 0, "Z^4 triangle witness")
    print(f"Z^4: {len(table)} interior orbits; all {len(box)} sorted box representatives passed")
    print(f"G(2e1) in {interval(*two, digits=9)}")
    print(f"G(4e1) in {interval(*four, digits=9)}")
    print(f"G(2e1) - 4 G(4e1) >= {decimal_bound(margin, 9)} > 0")


if __name__ == "__main__":
    verify_three()
    print()
    verify_four()
