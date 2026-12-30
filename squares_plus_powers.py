#!/usr/bin/env python3
"""Exceptions to n = x^2 + y^2 + a^c + b^d (x, y, c, d >= 0).

Every claim below is recomputed from scratch and printed as PASS or FAIL against its stated value.
Python 3.8+, standard library only.

Sets of integers up to N are stored as Python integers used as bitsets (bit m set iff m is in the set),
so that "n - t lies in S for some t in T" becomes an OR of shifted copies of the bitset of S.

    python3 squares_plus_powers.py          # all checks (about 2 minutes, about 1 GB of memory)
    python3 squares_plus_powers.py --quick  # everything up to 10^7 only (about 15 seconds)
"""
import sys
import time
from array import array

T0 = time.time()
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append(bool(ok))
    print(('PASS' if ok else 'FAIL') + '  ' + name + (('   [' + detail + ']') if detail else ''), flush=True)


def section(title):
    print('\n== ' + title + '  (%.1f s)' % (time.time() - T0), flush=True)


def popcount(x):
    try:
        return x.bit_count()
    except AttributeError:  # Python < 3.10
        return bin(x).count('1')


# ---------------------------------------------------------------- sums of two squares

def two_squares_bytes(N):
    """bytearray S with S[m] = 1 iff 0 <= m <= N is x^2 + y^2."""
    S = bytearray(N + 1)
    sq = []
    y = 0
    while y * y <= N:
        sq.append(y * y)
        y += 1
    for i, x2 in enumerate(sq):
        lim = N - x2
        if lim < x2:
            break
        for v in sq[i:]:
            if v > lim:
                break
            S[x2 + v] = 1
    return S


_TO_ASCII = bytes.maketrans(b'\x00\x01', b'01')


def to_bitset(B):
    """A 0/1 bytearray as an integer bitset (bit m = B[m]); int(..., 2) is linear time."""
    return int(bytes(B[::-1]).translate(_TO_ASCII), 2)


def factor(n):
    f, p = [], 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            f.append((p, e))
        p += 1 if p == 2 else 2
    if n > 1:
        f.append((n, 1))
    return f


def fermat(m):
    """Fermat's criterion: m >= 0 is a sum of two squares iff every prime = 3 (mod 4) divides it to an even power."""
    return m == 0 or all(not (p % 4 == 3 and e % 2) for p, e in factor(m))


# ---------------------------------------------------------------- the exceptions

def shifts(a, b, N):
    """All values a^c + b^d <= N, one per pair (c, d) (with repetition)."""
    A, t = [], 1
    while t <= N:
        A.append(t)
        t *= a
    B, t = [], 1
    while t <= N:
        B.append(t)
        t *= b
    return sorted(x + y for x in A for y in B if x + y <= N)


def failures(a, b, N, Sbits):
    """Bitset of the n in [1, N] that are not x^2 + y^2 + a^c + b^d."""
    full = (1 << (N + 1)) - 2  # bits 1..N
    cov = 0
    for t in sorted(set(shifts(a, b, N))):
        cov |= Sbits << t
    return full & ~cov


def low_bits(e, k):
    """The k smallest set bits of e."""
    out = []
    while e and len(out) < k:
        low = e & -e
        out.append(low.bit_length() - 1)
        e ^= low
    return out


def exception_count(a, b, N, Sbits):
    """Number of exceptions 2 <= n <= N, their list if short, and the largest one (n = 1 is never representable)."""
    e = failures(a, b, N, Sbits) & ~2  # drop n = 1
    return popcount(e), e


def least_reps(a, b, lo, hi, B):
    """Minimum over lo < n <= hi of the number of pairs (c, d) with n - a^c - b^d a sum of two squares
    (B: 0/1 bytearray of S up to hi). Counts are added in 16-bit lanes, so they never carry."""
    L = bytearray(2 * len(B))
    L[0::2] = B  # little-endian 16-bit lanes
    base = int.from_bytes(L, 'little')
    del L
    tot = 0
    for t in shifts(a, b, hi):
        tot += base << (16 * t)
    raw = (tot & ((1 << (16 * (hi + 1))) - 1)).to_bytes(2 * (hi + 1), 'little')
    counts = array('H')
    counts.frombytes(raw)
    if sys.byteorder != 'little':
        counts.byteswap()
    seg = counts[lo + 1:hi + 1]
    m = min(seg)
    return m, lo + 1 + seg.index(m)


# ---------------------------------------------------------------- congruence obstructions

MODULI = [2, 3, 4, 5, 7, 8, 9, 16, 27, 32]


def obstruction_modulus(e, N, apmask):
    """Least modulus m in MODULI with a residue class r all of whose members n >= r + 10m (n <= N) fail, or None."""
    for m in MODULI:
        for r in range(m):
            M = apmask[(m, r)]
            if e & M == M:
                return m
    return None


def ap_masks(N):
    out = {}
    for m in MODULI:
        for r in range(m):
            M = 0
            for n in range(r + 10 * m, N + 1, m):
                M |= 1 << n
            out[(m, r)] = M
    return out


# ---------------------------------------------------------------- Wieferich primes

def primes_upto(N):
    s = bytearray([1]) * (N + 1)
    s[0:2] = b'\x00\x00'
    p = 2
    while p * p <= N:
        if s[p]:
            s[p * p::p] = bytes(len(range(p * p, N + 1, p)))
        p += 1
    return s


def wieferich(N):
    s = primes_upto(N)
    out = {2: [], 3: [], 5: []}
    p = s.find(1, 3)  # odd primes only (2 is a base-5 Wieferich prime, 5 = 1 mod 4, and plays no role)
    while p != -1:
        p2 = p * p
        for a in (2, 3, 5):
            if p != a and pow(a, p - 1, p2) == 1:
                out[a].append(p)
        p = s.find(1, p + 1)
    return out


# ---------------------------------------------------------------- the checks

def main(quick):
    N7 = 10 ** 7
    section('Sums of two squares')
    B7 = two_squares_bytes(N7)
    S7 = to_bitset(B7)
    bad = [m for m in range(200001) if fermat(m) != bool(B7[m])]
    check("Fermat's criterion agrees with the sieve for 0 <= m <= 200 000", not bad, 'first disagreement %s' % bad[:1] if bad else '')
    c6 = sum(B7[1:10 ** 6 + 1])
    check('216 341 sums of two squares in [1, 10^6]', c6 == 216341, 'computed %d' % c6)

    section('Table 1: exceptions n >= 2 up to 10^7')
    T1 = [(2, 3, 0), (3, 5, 0), (5, 7, 4), (2, 11, 5), (3, 11, 22), (3, 7, 823), (5, 13, 2500002)]
    E7 = {}
    for a, b, want in T1:
        cnt, e = exception_count(a, b, N7, S7)
        E7[(a, b)] = e
        check('(%d,%d): %d exceptions up to 10^7' % (a, b, want), cnt == want, 'computed %d, first %s' % (cnt, low_bits(e, 6)))
    check('(3,7): the first exception is 217', low_bits(E7[(3, 7)], 1) == [217])
    check('(3,11): the first exception is 6370', low_bits(E7[(3, 11)], 1) == [6370])
    check('(5,7): the exceptions up to 10^7 begin 5, 120', low_bits(E7[(5, 7)], 2) == [5, 120], str(low_bits(E7[(5, 7)], 4)))
    R = bytearray(N7 + 1)
    R[5::4] = b'\x01' * len(range(5, N7 + 1, 4))
    R = to_bitset(R)
    e = E7[(5, 13)]
    check('(5,13): every n = 1 (mod 4), 5 <= n <= 10^7, is an exception', e & R == R)
    print('INFO  (5,13): the exceptions not = 1 (mod 4): %s' % low_bits(e & ~R, 10))

    section('Two powers of the same base: (2,2)')
    cnt, e = exception_count(2, 2, 600000, S7 & ((1 << 600001) - 1))
    check('the least exception n >= 2 for x^2 + y^2 + 2^c + 2^d is 535 903', low_bits(e, 1) == [535903], str(low_bits(e, 3)))

    section('Complete congruence obstructions among the 171 pairs 2 <= a < b <= 20')
    N = 60000
    Ssm = S7 & ((1 << (N + 1)) - 1)
    apm = ap_masks(N)
    by, pairs, which = {}, 0, []
    for a in range(2, 21):
        for b in range(a + 1, 21):
            pairs += 1
            m = obstruction_modulus(failures(a, b, N, Ssm), N, apm)
            if m:
                by[m] = by.get(m, 0) + 1
                which.append((a, b, m))
    check('171 pairs, 19 with an obstruction: modulus 4 six times, 8 ten times, 16 twice, 9 once',
          pairs == 171 and by == {4: 6, 8: 10, 16: 2, 9: 1}, 'computed %s' % sorted(by.items()))
    print('INFO  obstructed pairs (a, b, modulus): %s' % which)

    section('Wieferich primes (bases 2, 3, 5)')
    WN = 10 ** 6 if quick else 10 ** 8
    W = wieferich(WN)
    want = {2: [1093, 3511], 3: [11, 1006003], 5: [20771, 40487, 53471161]}
    want = {a: [p for p in v if p <= WN] for a, v in want.items()}
    check('odd Wieferich primes below %s: base 2 %s, base 3 %s, base 5 %s' % ('10^6' if quick else '10^8', want[2], want[3], want[5]),
          W == want, 'computed %s' % W)
    both = sorted((set(W[2]) & set(W[3])) | (set(W[3]) & set(W[5])))
    check('no prime below that bound is Wieferich to two of the bases 2, 3, 5', not both and not (set(W[2]) & set(W[5])))
    three = sorted(p for v in W.values() for p in v if p % 4 == 3)
    print('INFO  of these, the primes = 3 (mod 4): %s' % three)

    if quick:
        return
    del B7, S7, E7
    section('Representation counts on (10^7, 2*10^7]')
    N2 = 2 * 10 ** 7
    B2 = two_squares_bytes(N2)
    m23, at23 = least_reps(2, 3, N7, N2, B2)
    check('(2,3): every n in (10^7, 2*10^7] has at least 11 representations (c, d)', m23 >= 11, 'minimum %d at n = %d' % (m23, at23))
    m35, at35 = least_reps(3, 5, 9 * 10 ** 6, N7, B2[:N7 + 1])
    check('(3,5): some n in (9*10^6, 10^7] has only two representations (c, d)', m35 == 2, 'minimum %d at n = %d' % (m35, at35))
    m35, at35 = least_reps(3, 5, N7, N2, B2)
    print('INFO  (3,5): the minimum on (10^7, 2*10^7] is %d, at n = %d' % (m35, at35))
    del B2

    section('Table 1: exceptions n >= 2 up to 10^8')
    N8 = 10 ** 8
    S8 = to_bitset(two_squares_bytes(N8))
    for a, b, want in [(2, 3, 0), (3, 5, 0), (5, 7, 9), (2, 11, 6), (3, 11, 47)]:
        cnt, e = exception_count(a, b, N8, S8)
        extra = ''
        if (a, b) == (5, 7):
            new = [n for n in low_bits(e, 20) if n > N7]
            check('(5,7): five new exceptions, all in [2.3*10^7, 3.7*10^7]',
                  len(new) == 5 and all(23 * 10 ** 6 <= n <= 37 * 10 ** 6 for n in new), str(new))
        if (a, b) == (2, 11):
            check('(2,11): the largest exception up to 10^8 is 60 949 233', e.bit_length() - 1 == 60949233, 'computed %d' % (e.bit_length() - 1))
        check('(%d,%d): %d exceptions up to 10^8' % (a, b, want), cnt == want, 'computed %d' % cnt)


if __name__ == '__main__':
    quick = '--quick' in sys.argv
    main(quick)
    print('\n%d checks, %d passed, %d failed, %.0f s' % (len(RESULTS), sum(RESULTS), len(RESULTS) - sum(RESULTS), time.time() - T0))
    sys.exit(0 if all(RESULTS) else 1)
