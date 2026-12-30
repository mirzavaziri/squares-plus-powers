# Integers of the form x^2 + y^2 + a^c + b^d

Archived version: [doi:10.5281/zenodo.25810675](https://doi.org/10.5281/zenodo.25810675).

Verification code for the representations

    n = x^2 + y^2 + a^c + b^d      (x, y, c, d >= 0)

with a sum of two squares and one power of each of two bases `a` and `b`. Z.-W. Sun conjectured that every
`n > 1` is of this form for `(a, b) = (3, 5)` (OEIS A303656) and recorded the same observation for `(2, 3)`.
The script counts the exceptions for a selection of pairs, finds the pairs with a complete congruence obstruction,
recovers Platt and Trudgian's least exception for two powers of 2, and lists the Wieferich primes that matter for
the local (p-adic) analysis of the pairs `(2, 3)` and `(3, 5)`.

Sets of integers up to `N` are stored as Python integers used as bitsets, so the test "is `n - a^c - b^d` a sum of
two squares for some `(c, d)`" becomes an OR of a few hundred shifted copies of one bitset. Counts of
representations are added in 16-bit lanes of one big integer.

## What the script checks

`squares_plus_powers.py` prints `PASS` or `FAIL` for each claim. Exceptions are counted for `n >= 2`
(`n = 1` is never representable, since `a^c + b^d >= 2`).

| claim | range |
|---|---|
| Fermat's criterion (every prime `= 3 mod 4` to an even power) agrees with the sieve of sums of two squares | `m <= 200 000` |
| 216 341 sums of two squares in `[1, 10^6]` | |
| Table 1, column `<= 10^7`: exceptions for `(2,3)`, `(3,5)`, `(5,7)`, `(2,11)`, `(3,11)`, `(3,7)`, `(5,13)` are 0, 0, 4, 5, 22, 823, 2 500 002 | `n <= 10^7` |
| first exceptions 217 for `(3,7)` and 6370 for `(3,11)`; the exceptions of `(5,7)` begin 5, 120 | |
| `(5,13)`: every `n = 1 (mod 4)` fails (both bases are `1 mod 4`, so `n - 5^c - 13^d = 3 mod 4`) | `n <= 10^7` |
| least exception `535 903` for two powers of 2, `x^2 + y^2 + 2^c + 2^d` (Platt and Trudgian) | `n <= 600 000` |
| among the 171 pairs `2 <= a < b <= 20`, exactly 19 have a residue class all of whose members fail: modulus 4 for six pairs, 8 for ten, 16 for two, 9 for one | sieve to 60 000, classes tested from `r + 10m` on |
| odd Wieferich primes `p` (`a^(p-1) = 1 mod p^2`) for the bases 2, 3, 5, and no prime is Wieferich for two of these bases | `p < 10^8` (quick: `10^6`) |
| `(2,3)`: every `n` in `(10^7, 2*10^7]` has at least 11 representations `(c, d)` | full run only |
| `(3,5)`: some `n` just below `10^7` has only two representations `(c, d)` | full run only |
| Table 1, column `<= 10^8`: 0, 0, 9, 6, 47 exceptions for `(2,3)`, `(3,5)`, `(5,7)`, `(2,11)`, `(3,11)`; the five new exceptions of `(5,7)` lie in `[2.3*10^7, 3.7*10^7]`; the largest exception of `(2,11)` is 60 949 233 | full run only |

The script also prints, for information, the 19 obstructed pairs with their moduli, the three exceptions of
`(5,13)` outside the class `1 mod 4` (1512, 147 840, 231 956), and the minimum number of representations of `(3,5)`
on `(10^7, 2*10^7]` (it is 4; the value 2 occurs at `n = 9 481 394`).

Not rerun here: the scan of all 171 pairs up to `10^7`, the local score of the pairs, the Monte Carlo and Fourier
computations of the local mass `A_z(n)` and its second moment, and the correlation test of failures.

## Running

```bash
python3 squares_plus_powers.py           # all checks, about 2 minutes on an idle machine, about 1 GB of memory
python3 squares_plus_powers.py --quick   # everything up to 10^7, Wieferich primes below 10^6, a few seconds
python3 -m unittest discover -s tests    # unit tests
```

Python 3.8 or later, standard library only. The exit status is 0 exactly when every check passes. The output of a
full run is in `RESULTS.txt`.

## The game

The game at [squapow.arith.land](https://squapow.arith.land) builds its levels on these values: the
Fermat sorting round, the four-piece puzzles for `(2,3)` and `(3,5)`, the exception hunts for `(3,7)` (217) and
`(5,7)` (5 and 120), and the modulo 4 question for `(5,13)`.

## License

MIT. See `LICENSE`.
