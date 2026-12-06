"""Prime Sprint: count the primes up to N, fast.

The harness runs this once per case: the case's only input file lives in
/input and holds N; the answer goes to /output under the same case id.
Everything is computed at run time with the standard library only.

The count uses Lehmer's formula.  Its inner sum needs phi(x, a), the count
of integers up to x not divisible by the first a primes; that is answered
from a precomputed wheel for a = 7 and by recolouring the recursion above
it.  Small N is counted by a plain sieve instead, which is cheaper than
building the wheel.
"""

import os
from itertools import accumulate
from math import isqrt

# Sieve bound: every base case of the counting recursion fits under it.
TABLE = 200000
# phi(x, 7) comes from a wheel of the first 7 primes (2*3*5*7*11*13*17).
WHEEL = 6

_primes = None
_pi = None
_mod = 1
_phi_mod = 0
_coprime = None
_phi_cache = {}


def _sieve_flags(limit):
    """A bytearray with 1 at every prime up to limit and 0 elsewhere."""
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            start = p * p
            flags[start::p] = b"\x00" * ((limit - start) // p + 1)
    return flags


def _prepare():
    """Build the prime list, the pi table and the wheel for phi(x, 7)."""
    global _primes, _pi, _mod, _phi_mod, _coprime
    flags = _sieve_flags(TABLE)
    _primes = [i for i in range(2, TABLE + 1) if flags[i]]
    _pi = list(accumulate(flags))
    modulus = 1
    for i in range(WHEEL):
        modulus *= _primes[i]
    _mod = modulus
    wheel = bytearray(b"\x01") * modulus
    wheel[0] = 0
    for i in range(WHEEL):
        p = _primes[i]
        wheel[p::p] = b"\x00" * ((modulus - 1 - p) // p + 1)
    cumulative = list(accumulate(wheel))
    _phi_mod = cumulative[modulus - 1]
    _coprime = cumulative


def _icbrt(n):
    """Integer cube root, corrected so that x**3 <= n < (x+1)**3."""
    x = int(round(n ** (1.0 / 3.0)))
    while x * x * x > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x


def _phi(x, s):
    """How many integers in [1, x] are not divisible by the first s primes."""
    if s == 0:
        return x
    if s == WHEEL:
        return (x // _mod) * _phi_mod + _coprime[x % _mod]
    if s < WHEEL:
        return _phi(x, s - 1) - _phi(x // _primes[s - 1], s - 1)
    key = (x << 7) | s
    value = _phi_cache.get(key)
    if value is not None:
        return value
    p = _primes[s - 1]
    if x < p * p:
        # Everything left is 1 or a prime above p; p*p stays under TABLE.
        value = _pi[x] - s + 1
    else:
        value = _phi(x, s - 1) - _phi(x // p, s - 1)
    _phi_cache[key] = value
    return value


def _lehmer(n):
    """Lehmer's prime-counting formula for n above TABLE."""
    primes = _primes
    pi = _pi
    a = pi[isqrt(isqrt(n))]
    b = pi[isqrt(n)]
    c = pi[_icbrt(n)]
    total = _phi(n, a) + ((b + a - 2) * (b - a + 1)) // 2
    for i in range(a, b):
        w = n // primes[i]
        total -= pi[w] if w <= TABLE else _lehmer(w)
        if i < c:
            stop = pi[isqrt(w)]
            for j in range(i, stop):
                v = w // primes[j]
                total -= (pi[v] if v <= TABLE else _lehmer(v)) - j
    return total


def prime_pi(n):
    """The number of primes less than or equal to n."""
    if n < 2:
        return 0
    if n <= TABLE:
        return _sieve_flags(n).count(1)
    if _primes is None:
        _prepare()
    return _lehmer(n)


def _read_case():
    directory = "/input"
    name = os.listdir(directory)[0]
    with open(os.path.join(directory, name), "r", encoding="utf-8") as handle:
        n = int(handle.read().strip())
    stem = name[:-3] if name.endswith(".in") else name
    return n, stem + ".out"


def main():
    n, out_name = _read_case()
    answer = prime_pi(n)
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        pass
    with open(os.path.join("/output", out_name), "w", encoding="utf-8") as handle:
        handle.write(str(answer))
        handle.write("\n")


if __name__ == "__main__":
    main()
