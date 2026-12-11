#!/usr/bin/env python3
import os
import json
import math
import hashlib
import csv
from fractions import Fraction

def digital_root(n):
    return 9 if n > 0 and n % 9 == 0 else n % 9

def make_concat_node(k):
    return int(str(k) * 3)

def compute_6d_inversion(nodes):
    n6 = [x ** 6 for x in nodes]
    inv_n6 = list(reversed(n6))
    inv_q = [x // 6 for x in inv_n6]
    inv_r = [x % 6 for x in inv_n6]
    carry, rem = divmod(sum(inv_r), 6)
    recon = (sum(inv_q) + carry) * 6
    pair_sums = [n6[i] + inv_n6[i] for i in range(len(nodes))]
    pair_rems = [p % 6 for p in pair_sums]
    assert recon == sum(n6) and rem == 0
    assert digital_root(recon) == 9
    assert all(r == 3 for r in pair_rems)
    return {
        "nodes_forward": nodes,
        "nodes_inverted": list(reversed(nodes)),
        "carry": carry,
        "final_rem": rem,
        "reconstructed_match": True,
        "unified_dr": 9,
        "pair_mod6_remainders": pair_rems,
        "pair_sum_carry": sum(pair_rems) // 6,
        "pair_sum_rem": sum(pair_rems) % 6
    }

def main():
    s1 = 8 // 2 * (2 + 2)
    s2 = (144 // (13 - 1)) + 4
    s3 = 16 ** 2
    s4 = Fraction(256, 432)
    s5 = Fraction(9, 12)
    s6 = (333 ** 8) * (333 ** 2) + (777 ** 8)
    s8_norm = Fraction(9, 4) ** 3

    lin_12 = [111 * k for k in range(1, 13)]
    con_12 = [make_concat_node(k) for k in range(1, 13)]

    inv_lin = compute_6d_inversion(lin_12)
    inv_con = compute_6d_inversion(con_12)

    R, r, twist_deg = 1.0, 0.25, 380
    torus_cycles = []
    for step in range(37):
        u_deg = step * twist_deg
        u = math.radians(u_deg)
        v = u / 2.0
        spin_pol = round(math.cos(v), 6) + 0.0

        fwd_idx = step % 12
        inv_idx = 11 - fwd_idx

        lin_fwd, lin_inv = lin_12[fwd_idx], lin_12[inv_idx]
        con_fwd, con_inv = con_12[fwd_idx], con_12[inv_idx]

        _, lin_fwd_r6 = divmod(lin_fwd ** 6, 6)
        _, lin_inv_r6 = divmod(lin_inv ** 6, 6)
        _, con_fwd_r6 = divmod(con_fwd ** 6, 6)
        _, con_inv_r6 = divmod(con_inv ** 6, 6)

        x = (R + r * math.cos(v)) * math.cos(u)
        y = (R + r * math.cos(v)) * math.sin(u)
        z = r * math.sin(v)

        bx = -math.sin(u) + (r / R) * (-math.sin(v) * math.cos(u))
        by = math.cos(u) + (r / R) * (-math.sin(v) * math.sin(u))
        bz = (r / R) * math.cos(v)
        b_mag = math.sqrt(bx**2 + by**2 + bz**2)

        torus_cycles.append({
            "cycle": step,
            "angle_deg": u_deg,
            "spin_polarity": spin_pol,
            "xyz": [round(x, 6) + 0.0, round(y, 6) + 0.0, round(z, 6) + 0.0],
            "B_vec": [round(bx, 6) + 0.0, round(by, 6) + 0.0, round(bz, 6) + 0.0],
            "B_mag": round(b_mag, 6),
            "em_density": round(0.5 * b_mag**2, 6),
            "linear_fwd": lin_fwd,
            "linear_inv": lin_inv,
            "linear_coupled_rem": lin_fwd_r6 + lin_inv_r6,
            "concat_fwd": con_fwd,
            "concat_inv": con_inv,
            "concat_coupled_rem": con_fwd_r6 + con_inv_r6,
            "dominant_phase": "INVERTED_6D" if spin_pol < 0 else "FORWARD_6D"
        })

    assert all(c["linear_coupled_rem"] == 3 and c["concat_coupled_rem"] == 3 for c in torus_cycles)

    manifest = {
        "core_stages_1_to_5": [s1, s2, s3, str(s4), str(s5)],
        "stage_6_rem": [s6 % 6, s6 % 9],
        "stage_8_invariant": str(s8_norm),
        "inv_lin": inv_lin,
        "inv_con": inv_con,
        "torus_summary": {
            "c0_start": torus_cycles[0],
            "c18_inversion": torus_cycles[18],
            "c36_closure": torus_cycles[36],
            "all_37_cycles_dual_track_rem_3": True
        },
        "torus_cycles_all_37": torus_cycles
    }

    canonical_json = json.dumps(manifest, sort_keys=True, indent=2)
    sha256_seal = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    manifest["sha256_ledger_seal"] = sha256_seal

    out_dir = "/storage/emulated/0/master_workspace" if os.path.exists("/storage/emulated/0") else "./master_workspace"
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, "tri3_dual_track_6d_torus_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    with open(os.path.join(out_dir, "tri3_torus_37cycles_ledger.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "cycle", "angle_deg", "spin_polarity", "x", "y", "z",
            "Bx", "By", "Bz", "B_mag", "em_density",
            "linear_fwd", "linear_inv", "linear_coupled_rem",
            "concat_fwd", "concat_inv", "concat_coupled_rem", "dominant_phase"
        ])
        for c in torus_cycles:
            writer.writerow([
                c["cycle"], c["angle_deg"], c["spin_polarity"],
                c["xyz"][0], c["xyz"][1], c["xyz"][2],
                c["B_vec"][0], c["B_vec"][1], c["B_vec"][2],
                c["B_mag"], c["em_density"],
                c["linear_fwd"], c["linear_inv"], c["linear_coupled_rem"],
                c["concat_fwd"], c["concat_inv"], c["concat_coupled_rem"], c["dominant_phase"]
            ])

    print(json.dumps({
        "sha256_ledger_seal": sha256_seal,
        "workspace_dir": out_dir,
        "c0_start": torus_cycles[0],
        "c18_inversion": torus_cycles[18],
        "c36_closure": torus_cycles[36],
        "all_37_cycles_dual_track_rem_3": True
    }, indent=2))

if __name__ == "__main__":
    main()
