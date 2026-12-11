#!/usr/bin/env python3
import hashlib
import json
import math
import unittest
from fractions import Fraction

EXPECTED_SHA256 = "75b209d224ce503f173ad1918610e73f356b9931d67f84aba54f04007cce3508"

def digital_root(n):
    return 9 if n > 0 and n % 9 == 0 else n % 9

def make_concat_node(k):
    return int(str(k) * 3)

class TestTri3FullSuite(unittest.TestCase):
    def test_core_stages_and_invariants(self):
        self.assertEqual(8 // 2 * (2 + 2), 16)
        self.assertEqual((144 // (13 - 1)) + 4, 16)
        self.assertEqual(16 ** 2, 256)
        self.assertEqual(Fraction(256, 432), Fraction(16, 27))
        self.assertEqual(Fraction(9, 12), Fraction(3, 4))
        s6 = (333 ** 8) * (333 ** 2) + (777 ** 8)
        self.assertEqual((s6 % 6, s6 % 9), (0, 0))
        self.assertEqual(Fraction(9, 4) ** 3, Fraction(729, 64))

    def test_380_multidim_passes_N4_to_N192(self):
        tier_ns = [4, 8, 12, 24, 36, 48, 96, 100, 144, 192]
        dims = list(range(6, 25))
        pass_count = 0
        for n_count in tier_ns:
            lin = [111 * k for k in range(1, n_count + 1)]
            con = [make_concat_node(k) for k in range(1, n_count + 1)]
            for d in dims:
                for arr in (lin, con):
                    nd = [x ** d for x in arr]
                    q_sum = sum(x // 6 for x in nd)
                    r_sum = sum(x % 6 for x in nd)
                    carry, rem = divmod(r_sum, 6)
                    recon = (q_sum + carry) * 6
                    self.assertEqual(carry, n_count // 4)
                    self.assertEqual(rem, 0)
                    self.assertEqual(recon, sum(nd))
                    self.assertEqual(digital_root(recon), 9)
                    pass_count += 1
        self.assertEqual(pass_count, 380)

    def test_dual_track_6d_inversion_locks(self):
        lin_12 = [111 * k for k in range(1, 13)]
        con_12 = [make_concat_node(k) for k in range(1, 13)]
        for track in (lin_12, con_12):
            n6 = [x ** 6 for x in track]
            inv_n6 = list(reversed(n6))
            carry, rem = divmod(sum(x % 6 for x in inv_n6), 6)
            recon = (sum(x // 6 for x in inv_n6) + carry) * 6
            self.assertEqual(carry, 3)
            self.assertEqual(rem, 0)
            self.assertEqual(recon, sum(n6))
            self.assertEqual(digital_root(recon), 9)
            pair_rems = [(n6[i] + inv_n6[i]) % 6 for i in range(12)]
            self.assertEqual(pair_rems, [3] * 12)

    def test_toroidal_mobius_36_cycle_closure_and_em_invariants(self):
        R, r, twist_deg = 1.0, 0.25, 380
        lin_12 = [111 * k for k in range(1, 13)]
        con_12 = [make_concat_node(k) for k in range(1, 13)]
        states = []
        for step in range(37):
            u = math.radians(step * twist_deg)
            v = u / 2.0
            x = round((R + r * math.cos(v)) * math.cos(u), 6) + 0.0
            y = round((R + r * math.cos(v)) * math.sin(u), 6) + 0.0
            z = round(r * math.sin(v), 6) + 0.0
            bx = -math.sin(u) + (r / R) * (-math.sin(v) * math.cos(u))
            by = math.cos(u) + (r / R) * (-math.sin(v) * math.sin(u))
            bz = (r / R) * math.cos(v)
            b_mag = round(math.sqrt(bx**2 + by**2 + bz**2), 6)
            em_den = round(0.5 * b_mag**2, 6)
            self.assertEqual(b_mag, 1.030776)
            self.assertEqual(em_den, 0.53125)
            fwd_idx = step % 12
            inv_idx = 11 - fwd_idx
            self.assertEqual((lin_12[fwd_idx]**6 % 6) + (lin_12[inv_idx]**6 % 6), 3)
            self.assertEqual((con_12[fwd_idx]**6 % 6) + (con_12[inv_idx]**6 % 6), 3)
            states.append((x, y, z, round(math.cos(v), 6) + 0.0))

        self.assertEqual(states[0], (1.25, 0.0, 0.0, 1.0))
        self.assertEqual(states[18], (0.75, 0.0, 0.0, -1.0))
        self.assertEqual(states[36], (1.25, 0.0, 0.0, 1.0))

if __name__ == "__main__":
    unittest.main()
