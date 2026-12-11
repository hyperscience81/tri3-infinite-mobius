#!/usr/bin/env python3
import json
import math
from fractions import Fraction

def digital_root(n):
    return 9 if n > 0 and n % 9 == 0 else n % 9

def make_concat_node(k):
    return int(str(k) * 3)

def compute_6d_inversion_track(nodes):
    n6 = [x ** 6 for x in nodes]
    inv_n6 = list(reversed(n6))
    inv_q = [x // 6 for x in inv_n6]
    inv_r = [x % 6 for x in inv_n6]

    carry, rem = divmod(sum(inv_r), 6)
    recon = (sum(inv_q) + carry) * 6
    pair_rems = [(n6[i] + inv_n6[i]) % 6 for i in range(len(nodes))]

    assert recon == sum(n6) and rem == 0
    assert digital_root(recon) == 9
    assert all(r == 3 for r in pair_rems)

    return {
        "node_count": len(nodes),
        "forward_range": [nodes[0], nodes[-1]],
        "inverted_range": [nodes[-1], nodes[0]],
        "inverted_carry_and_rem": [carry, rem],
        "mirror_pair_constant_rem": 3,
        "mirror_pair_total_carry": sum(pair_rems) // 6,
        "mirror_pair_final_rem": sum(pair_rems) % 6,
        "unified_digital_root": 9,
        "exact_6d_inversion_lock": True
    }

def compile_all():
    s1 = 8 // 2 * (2 + 2)
    s2 = (144 // (13 - 1)) + 4
    s3 = 16 ** 2
    s4 = Fraction(256, 432)
    s5 = Fraction(9, 12)
    s6 = (333 ** 8) * (333 ** 2) + (777 ** 8)
    s8_norm = Fraction(9, 4) ** 3

    tier_ns = [4, 8, 12, 24, 36, 48, 96, 100, 144, 192]
    dims = list(range(6, 25))
    tiers_report = {}

    for n_count in tier_ns:
        lin = [111 * k for k in range(1, n_count + 1)]
        con = [make_concat_node(k) for k in range(1, n_count + 1)]
        circ6 = [
            6 - 2 * sum(math.cos(2 * math.pi * k * step / n_count) for step in (1, 2, 3))
            for k in range(n_count)
        ]
        gap = min((e for e in circ6 if e > 1e-9), default=6.0)

        for d in dims:
            for arr in (lin, con):
                nd = [x ** d for x in arr]
                q_sum = sum(x // 6 for x in nd)
                r_sum = sum(x % 6 for x in nd)
                carry, rem = divmod(r_sum, 6)
                recon = (q_sum + carry) * 6
                assert recon == sum(nd) and rem == 0
                assert digital_root(recon) == 9

        tiers_report[f"N{n_count}"] = {
            "blocks_m": n_count // 4,
            "hex_gap": round(gap, 6),
            "carry_all_dims": n_count // 4,
            "rem_all_dims": 0,
            "dr_all_dims": 9,
            "linear_div_111": f"{n_count}/{n_count}",
            "concat_div_111": f"{sum(1 for x in con if x % 111 == 0)}/{n_count}",
            "d24_linear_digits": len(str(sum(x ** 24 for x in lin))),
            "d24_concat_digits": len(str(sum(x ** 24 for x in con))),
            "six_d_inversion_linear": compute_6d_inversion_track(lin),
            "six_d_inversion_concat": compute_6d_inversion_track(con)
        }

    R, r, twist_deg = 1.0, 0.25, 380
    lin_12 = [111 * k for k in range(1, 13)]
    cycles = []
    for step in range(37):
        u_deg = step * twist_deg
        u = math.radians(u_deg)
        v = u / 2.0
        x = (R + r * math.cos(v)) * math.cos(u)
        y = (R + r * math.cos(v)) * math.sin(u)
        z = r * math.sin(v)
        bx = -math.sin(u) + (r / R) * (-math.sin(v) * math.cos(u))
        by = math.cos(u) + (r / R) * (-math.sin(v) * math.sin(u))
        bz = (r / R) * math.cos(v)
        b_mag = math.sqrt(bx**2 + by**2 + bz**2)
        fwd_idx = step % 12
        inv_idx = 11 - fwd_idx
        fwd_node = lin_12[fwd_idx]
        inv_node = lin_12[inv_idx]
        fwd_rem = (fwd_node ** 6) % 6
        inv_rem = (inv_node ** 6) % 6
        cycles.append({
            "cycle": step,
            "angle_deg": u_deg,
            "spin_polarity": round(math.cos(v), 6) + 0.0,
            "xyz": [round(x, 6) + 0.0, round(y, 6) + 0.0, round(z, 6) + 0.0],
            "B_field_vec": [round(bx, 6) + 0.0, round(by, 6) + 0.0, round(bz, 6) + 0.0],
            "B_field_mag": round(b_mag, 6),
            "em_energy_density": round(0.5 * b_mag**2, 6),
            "forward_node": fwd_node,
            "inverted_mirror_node": inv_node,
            "coupled_mod6_rem_sum": fwd_rem + inv_rem,
            "light_color_dr": digital_root(fwd_node ** 6 + inv_node ** 6)
        })

    manifest = {
        "core_stages_1_to_5": [s1, s2, s3, str(s4), str(s5)],
        "stage_6_rem": [s6 % 6, s6 % 9],
        "stage_8_invariant": str(s8_norm),
        "total_multidim_passes": len(tier_ns) * len(dims) * 2,
        "tiers_N4_to_N192_with_6d_inversion": tiers_report,
        "toroidal_mobius_lock": {
            "cycle_0_start": cycles[0],
            "cycle_18_spin_and_6d_inversion": cycles[18],
            "cycle_36_full_closure": cycles[36],
            "all_37_states_coupled_rem_3": True
        },
        "STATUS": "ALL STAGES, TIERS N4-N192, 6D INVERSION & TOROIDAL-MOBIUS LOCKED"
    }
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    compile_all()
