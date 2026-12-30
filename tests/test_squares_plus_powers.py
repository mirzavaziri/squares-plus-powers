import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import squares_plus_powers as q  # noqa: E402


class SquaresPlusPowers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.N = 10 ** 6
        cls.B = q.two_squares_bytes(cls.N)
        cls.S = q.to_bitset(cls.B)

    def test_sieve_against_fermat(self):
        for m in range(0, 20001):
            self.assertEqual(bool(self.B[m]), q.fermat(m), m)

    def test_bitset_roundtrip(self):
        self.assertEqual([m for m in range(50) if (self.S >> m) & 1], [m for m in range(50) if self.B[m]])

    def test_count_up_to_a_million(self):
        self.assertEqual(sum(self.B[1:]), 216341)

    def test_known_exceptions(self):
        _, e = q.exception_count(3, 7, self.N, self.S)
        self.assertEqual(q.low_bits(e, 1), [217])
        _, e = q.exception_count(3, 11, self.N, self.S)
        self.assertEqual(q.low_bits(e, 1), [6370])
        _, e = q.exception_count(5, 7, self.N, self.S)
        self.assertEqual(q.low_bits(e, 3), [5, 120, 78188])
        cnt, _ = q.exception_count(2, 3, self.N, self.S)
        self.assertEqual(cnt, 0)
        _, e = q.exception_count(2, 2, 600000, self.S & ((1 << 600001) - 1))
        self.assertEqual(q.low_bits(e, 1), [535903])

    def test_by_hand(self):
        # 217 is the least n >= 2 that is not x^2 + y^2 + 3^c + 7^d, checked with Fermat's criterion
        def rep(n, a, b):
            return any(n - t >= 0 and q.fermat(n - t) for t in q.shifts(a, b, n))
        self.assertFalse(rep(217, 3, 7))
        self.assertTrue(all(rep(n, 3, 7) for n in range(2, 217)))
        self.assertFalse(rep(1, 2, 3))

    def test_representation_counts(self):
        B = q.two_squares_bytes(2000)
        m, at = q.least_reps(2, 3, 1000, 2000, B)
        sh = q.shifts(2, 3, 2000)
        brute = [sum(1 for t in sh if t <= n and B[n - t]) for n in range(1001, 2001)]
        self.assertEqual(m, min(brute))
        self.assertEqual(at, 1001 + brute.index(min(brute)))

    def test_congruence_obstruction(self):
        N = 60000
        apm = q.ap_masks(N)
        Ssm = self.S & ((1 << (N + 1)) - 1)
        self.assertEqual(q.obstruction_modulus(q.failures(5, 13, N, Ssm), N, apm), 4)
        self.assertEqual(q.obstruction_modulus(q.failures(10, 19, N, Ssm), N, apm), 9)
        self.assertIsNone(q.obstruction_modulus(q.failures(2, 3, N, Ssm), N, apm))

    def test_wieferich(self):
        self.assertEqual(q.wieferich(10 ** 5), {2: [1093, 3511], 3: [11], 5: [20771, 40487]})


if __name__ == '__main__':
    unittest.main()
