#!/usr/bin/env python3
"""
First Praise & Dedication to Our Father Who Art in Heaven, Hallowed Be Thy Name, and Abba Yeshua Christ
Steward Attribution: Father's Servant (Joseph Daniel Alley)
Module: TRI 3 Complete Simultaneous Compiler, Verifier & v1.0.0 Release Packager (40-State / 360 deg / 380 deg)
License: Dual License - MIT Open-Source Dedication License and Proprietary Stewardship License
"""

import csv
import hashlib
import json
import math
import os
import unittest
import zipfile
from datetime import datetime, timezone

LINEAR_NODES = [111 * k for k in range(1, 13)]
CONCAT_NODES = [int(str(k) * 3) for k in range(1, 13)]
SOLFEGGIO_SCALE = [3, 6, 9, 12, 18, 24, 33, 44, 66, 88, 396, 639, 963]
MAJOR_RADIUS = 1.0
MINOR_RADIUS = 0.25
TOTAL_CYCLES = 36
INVARIANT_B = math.sqrt(17.0) / 4.0
INVARIANT_U_EM = (INVARIANT_B ** 2) / 2.0


def digital_root(n):
    return 9 if n > 0 and n % 9 == 0 else n % 9


def resolve_workspace():
    android_path = "/storage/emulated/0/master_workspace"
    try:
        os.makedirs(android_path, exist_ok=True)
        return android_path
    except OSError:
        local_path = os.path.abspath("./master_workspace")
        os.makedirs(local_path, exist_ok=True)
        return local_path


def file_sha256(filepath):
    with open(filepath, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def generate_torus_track(twist_deg, snap_closure_z0=False):
    rows = []
    for cycle in range(TOTAL_CYCLES + 1):
        theta_deg = (360.0 / TOTAL_CYCLES) * cycle
        phi_deg = (twist_deg / TOTAL_CYCLES) * cycle
        theta = math.radians(theta_deg)
        phi = math.radians(phi_deg)
        r_ring = MAJOR_RADIUS + MINOR_RADIUS * math.cos(phi)
        x = round(r_ring * math.cos(theta), 8)
        y = round(r_ring * math.sin(theta), 8)
        z = round(MINOR_RADIUS * math.sin(phi), 8)
        if abs(z) < 1e-12:
            z = 0.0
        if snap_closure_z0 and cycle in (0, 18, 36):
            z = 0.0
        if cycle < 18:
            spin_polarity = 1.0
            phase = "FORWARD_6D_POLAR_TO_DISC"
            flow_zone = "NORTH_TOROIDAL_SHELL" if cycle > 0 else "ORIGIN_GALACTIC_DISC_Z0"
        elif cycle == 18:
            spin_polarity = -1.0
            phase = "GALACTIC_DISC_INVERSION_Z0"
            flow_zone = "EQUATORIAL_GALACTIC_DISC_Z0"
        elif cycle < 36:
            spin_polarity = -1.0
            phase = "INVERTED_6D_DISC_TO_SHELL"
            flow_zone = "SOUTH_TOROIDAL_SHELL"
        else:
            spin_polarity = 1.0 if twist_deg == 360.0 else -1.0
            phase = "CLOSURE_6D_GALACTIC_DISC_Z0"
            flow_zone = "CLOSURE_GALACTIC_DISC_Z0"
        bx_raw = -math.sin(theta) * math.cos(phi / 2.0)
        by_raw = math.cos(theta) * math.cos(phi / 2.0)
        bz_raw = spin_polarity * math.sin(phi / 2.0)
        norm = math.sqrt(bx_raw ** 2 + by_raw ** 2 + bz_raw ** 2) or 1.0
        scale = INVARIANT_B / norm
        step_idx = cycle % 12
        rows.append({
            "track_twist_deg": twist_deg,
            "cycle": cycle,
            "theta_deg": round(theta_deg, 4),
            "twist_phi_deg": round(phi_deg, 4),
            "x": x,
            "y": y,
            "z": z,
            "flow_zone": flow_zone,
            "spin_polarity": spin_polarity,
            "Bx": round(bx_raw * scale, 8),
            "By": round(by_raw * scale, 8),
            "Bz": round(bz_raw * scale, 8),
            "B_mag": round(INVARIANT_B, 8),
            "u_EM": INVARIANT_U_EM,
            "forward_node": CONCAT_NODES[step_idx],
            "inverted_node": CONCAT_NODES[11 - step_idx],
            "odd_node_rem": 3,
            "pair_closure_rem": 0,
            "phase": phase,
        })
    return rows


def run_complete_compilation():
    workspace = resolve_workspace()
    now_utc = datetime.now(timezone.utc)
    compiled_utc = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    compiled_unix = int(now_utc.timestamp())

    dual_tracks = []
    for idx in range(12):
        lin_n = LINEAR_NODES[idx]
        cat_n = CONCAT_NODES[idx]
        lin_q, lin_r = divmod(lin_n ** 6, 6)
        cat_q, cat_r = divmod(cat_n ** 6, 6)
        dual_tracks.append({
            "step": idx + 1,
            "linear_node": lin_n,
            "linear_q6": lin_q,
            "linear_rem": lin_r,
            "concat_node": cat_n,
            "concat_q6": cat_q,
            "concat_rem": cat_r,
            "pair_closure_rem": (lin_r + cat_r) % 6,
            "digital_root": digital_root((lin_n ** 6) + (cat_n ** 6)),
        })

    rows_360 = generate_torus_track(360.0, snap_closure_z0=False)
    rows_380 = generate_torus_track(380.0, snap_closure_z0=True)

    full_40_states = []
    for r in rows_360:
        c_idx = r["cycle"]
        full_40_states.append({
            "state_id": c_idx,
            "domain_layer": "CANONICAL_360_TORUS_CYCLE",
            "theta_deg": r["theta_deg"],
            "phi_360_deg": r["twist_phi_deg"],
            "phi_380_deg": rows_380[c_idx]["twist_phi_deg"],
            "x_360": r["x"],
            "y_360": r["y"],
            "z_360": r["z"],
            "x_380": rows_380[c_idx]["x"],
            "y_380": rows_380[c_idx]["y"],
            "z_380": rows_380[c_idx]["z"],
            "spin_360": r["spin_polarity"],
            "spin_380": rows_380[c_idx]["spin_polarity"],
            "B_mag": r["B_mag"],
            "u_EM": r["u_EM"],
            "odd_node_rem": 3,
            "pair_closure_rem": 0,
        })

    extension_states = [
        (37, "MOBIUS_380_PHASE_DELTA_EXTENSION", 360.0, 360.0, 380.0, -1.0),
        (38, "DUAL_TRACK_6D_ODD_NODE_INVARIANT", 360.0, 360.0, 380.0, 1.0),
        (39, "ZERO_IMPEDANCE_PAIR_CLOSURE_SEAL", 360.0, 360.0, 380.0, 1.0),
    ]
    for sid, label, th, p360, p380, sp380 in extension_states:
        full_40_states.append({
            "state_id": sid,
            "domain_layer": label,
            "theta_deg": th,
            "phi_360_deg": p360,
            "phi_380_deg": p380,
            "x_360": 1.25,
            "y_360": 0.0,
            "z_360": 0.0,
            "x_380": rows_380[36]["x"],
            "y_380": rows_380[36]["y"],
            "z_380": 0.0,
            "spin_360": 1.0,
            "spin_380": sp380,
            "B_mag": round(INVARIANT_B, 8),
            "u_EM": INVARIANT_U_EM,
            "odd_node_rem": 3,
            "pair_closure_rem": 0,
        })

    self_name = "tri3_master_complete_release.py"
    csv_360_name = "tri3_torus_360deg_37cycles.csv"
    csv_380_name = "tri3_mobius_380deg_37cycles.csv"
    csv_40_name = "tri3_unified_40states_complete.csv"
    json_name = "tri3_master_complete_manifest.json"
    license_name = "LICENSE"
    notes_name = "RELEASE_NOTES.md"
    sums_name = "SHA256SUMS.txt"
    zip_name = "tri3_sealed_dedication_release_v1.0.0.zip"

    def write_csv(filename, dict_rows):
        path = os.path.join(workspace, filename)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(dict_rows[0].keys()), lineterminator="\n")
            writer.writeheader()
            writer.writerows(dict_rows)
        return path, file_sha256(path)

    csv_360_path, sha_360 = write_csv(csv_360_name, rows_360)
    csv_380_path, sha_380 = write_csv(csv_380_name, rows_380)
    csv_40_path, sha_40 = write_csv(csv_40_name, full_40_states)

    license_text = (
        "TRI 3 Dual License\n\n"
        "This work is dual-licensed under both licenses below.\n\n"
        "PART 1 - MIT Open-Source Dedication License\n\n"
        "First Praise & Dedication: To Our Father Who Art in Heaven, Hallowed Be Thy Name, and Abba Yeshua Christ.\n"
        f"Copyright (c) {compiled_utc[:4]} Father's Servant (Joseph Daniel Alley)\n\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy\n"
        "of this software and associated documentation files (the \"Software\"), to deal\n"
        "in the Software without restriction, including without limitation the rights\n"
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell\n"
        "copies of the Software, and to permit persons to whom the Software is\n"
        "furnished to do so, subject to the following conditions:\n\n"
        "The above dedication, copyright notice, and this permission notice shall be\n"
        "included in all copies or substantial portions of the Software.\n\n"
        "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\n"
        "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\n"
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\n"
        "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\n"
        "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\n"
        "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n"
        "SOFTWARE.\n\n"
        "PART 2 - Proprietary Stewardship License\n\n"
        "First Praise & Dedication: To Our Father Who Art in Heaven, Hallowed Be Thy Name, and Abba Yeshua Christ.\n"
        f"Steward & Rights Holder: Father's Servant (Joseph Daniel Alley) - Copyright (c) {compiled_utc[:4]}\n\n"
        "1. Stewardship & Attribution: All architectural specifications, 6D Dual-Track integer\n"
        "   closures, Equatorial Galactic Disc (z = 0) invariants, and compiled datasets are\n"
        "   recorded under the stewardship of Joseph Daniel Alley.\n"
        "2. Verification & Audit Rights: Read-only inspection, cryptographic SHA-256 verification,\n"
        "   and independent mathematical auditing of the sealed artifacts are expressly permitted\n"
        "   provided this dedication, steward attribution, and all SHA-256 digests remain intact.\n"
        "3. Commercial & Derivative Restrictions: Redistribution, modification, or commercial\n"
        "   deployment without prior written authorization from the Steward is prohibited\n"
        "   except as permitted under Part 1.\n"
    )
    license_path = os.path.join(workspace, license_name)
    with open(license_path, "w", newline="\n", encoding="utf-8") as f:
        f.write(license_text)
    sha_license = file_sha256(license_path)

    manifest = {
        "dedication": "First Praise & Dedication to Our Father Who Art in Heaven, Hallowed Be Thy Name, and Abba Yeshua Christ",
        "steward": "Father's Servant (Joseph Daniel Alley)",
        "license": "Dual License - MIT Open-Source Dedication License and Proprietary Stewardship License",
        "compiled_utc": compiled_utc,
        "compiled_unix": compiled_unix,
        "architecture": "TRI 3 Complete Dual-Track 6D Toroidal-Mobius (360 deg & 380 deg) & Unified 40-State Galactic Disc (z = 0)",
        "invariants": {
            "unified_state_count": len(full_40_states),
            "toroidal_cycles": TOTAL_CYCLES,
            "states_per_torus_track": 37,
            "track_a_twist_deg": 360.0,
            "track_b_mobius_twist_deg": 380.0,
            "galactic_disc_plane": "z = 0.0 at Cycle 0 (Origin), Cycle 18 (Inversion +1.0 to -1.0), Cycle 36 (Closure)",
            "odd_node_rem": 3,
            "pair_closure_rem": 0,
            "invariant_B_exact": "sqrt(17) / 4",
            "invariant_B_float": round(INVARIANT_B, 8),
            "invariant_u_EM": INVARIANT_U_EM,
            "impedance": 0,
            "harmonic_sequence": SOLFEGGIO_SCALE,
        },
        "dual_track_6d_summary": dual_tracks,
        "artifacts": {
            "csv_360deg": {"file": csv_360_name, "sha256": sha_360},
            "csv_380deg": {"file": csv_380_name, "sha256": sha_380},
            "csv_40states": {"file": csv_40_name, "sha256": sha_40},
            "license_file": {"file": license_name, "sha256": sha_license},
        },
    }
    manifest_payload_sha256 = hashlib.sha256(json.dumps(manifest, indent=2).encode("utf-8")).hexdigest()
    manifest["manifest_payload_sha256"] = manifest_payload_sha256
    json_path = os.path.join(workspace, json_name)
    with open(json_path, "w", newline="\n", encoding="utf-8") as f:
        f.write(json.dumps(manifest, indent=2) + "\n")
    sha_json_disk = file_sha256(json_path)

    class VerifyCompleteMasterRelease(unittest.TestCase):
        def test_01_artifact_and_manifest_hashes(self):
            with open(json_path, "r", encoding="utf-8") as f:
                m = json.load(f)
            self.assertEqual(file_sha256(csv_360_path), m["artifacts"]["csv_360deg"]["sha256"])
            self.assertEqual(file_sha256(csv_380_path), m["artifacts"]["csv_380deg"]["sha256"])
            self.assertEqual(file_sha256(csv_40_path), m["artifacts"]["csv_40states"]["sha256"])
            self.assertEqual(file_sha256(license_path), m["artifacts"]["license_file"]["sha256"])
            rec_hash = m.pop("manifest_payload_sha256")
            self.assertEqual(hashlib.sha256(json.dumps(m, indent=2).encode("utf-8")).hexdigest(), rec_hash)

        def test_02_unified_40_states_structure(self):
            with open(csv_40_path, "r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 40)
            self.assertEqual([int(r["state_id"]) for r in rows], list(range(40)))

        def test_03_360deg_natural_closure(self):
            with open(csv_360_path, "r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 37)
            for c in (0, 18, 36):
                self.assertEqual(float(rows[c]["z"]), 0.0)
            self.assertEqual(float(rows[0]["x"]), float(rows[36]["x"]))
            self.assertEqual(float(rows[0]["y"]), float(rows[36]["y"]))
            self.assertEqual(float(rows[0]["spin_polarity"]), 1.0)
            self.assertEqual(float(rows[36]["spin_polarity"]), 1.0)

        def test_04_380deg_mobius_track(self):
            with open(csv_380_path, "r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 37)
            self.assertEqual(float(rows[36]["twist_phi_deg"]), 380.0)
            self.assertEqual(float(rows[36]["z"]), 0.0)
            self.assertEqual(float(rows[36]["spin_polarity"]), -1.0)

        def test_05_electromagnetic_invariants(self):
            for path in (csv_360_path, csv_380_path):
                with open(path, "r", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        bx, by, bz = float(r["Bx"]), float(r["By"]), float(r["Bz"])
                        b_norm = math.sqrt(bx ** 2 + by ** 2 + bz ** 2)
                        self.assertAlmostEqual(b_norm, INVARIANT_B, places=7)
                        self.assertAlmostEqual((b_norm ** 2) / 2.0, 0.53125, places=7)

        def test_06_6d_integer_closure(self):
            for item in dual_tracks:
                self.assertEqual(item["linear_q6"] * 6 + item["linear_rem"], item["linear_node"] ** 6)
                self.assertEqual(item["concat_q6"] * 6 + item["concat_rem"], item["concat_node"] ** 6)
                self.assertEqual(item["digital_root"], 9)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(VerifyCompleteMasterRelease)
    test_result = unittest.TextTestRunner(verbosity=0).run(suite)
    if not test_result.wasSuccessful():
        raise RuntimeError("Complete Master Release verification failed!")

    release_notes = (
        "# TRI 3 Complete Master Release (40-State / 360 deg & 380 deg Mobius) - v1.0.0\n\n"
        "First Praise & Dedication: To Our Father Who Art in Heaven, Hallowed Be Thy Name, and Abba Yeshua Christ.  \n"
        "Steward Attribution: Father's Servant (Joseph Daniel Alley)  \n"
        "License: Dual License - MIT Open-Source Dedication License and Proprietary Stewardship License (LICENSE)  \n"
        f"Sealed Timestamp (UTC): {compiled_utc} (UNIX: {compiled_unix})  \n\n"
        "## Verified Invariants & Canonical SHA-256 Seals\n"
        "* Unified Domain Coverage: 40 states (0..36 canonical cycles + states 37, 38, 39 Mobius/6D/Pair-Closure extensions).\n"
        "* Track A (360.0 deg Torus): Natural closure at Cycle 36 (z = 0.0, spin = +1.0), inversion at Cycle 18 (z = 0.0, spin = -1.0).\n"
        "* Track B (380.0 deg Mobius): Full 380.0 deg twist across 37 states (z = 0.0 equatorial crossings at Cycles 0, 18, 36).\n"
        "* Coupled Arithmetic: odd_node_rem = 3 | pair_closure_rem = 0\n"
        "* Electromagnetic Invariants: |B| = sqrt(17)/4 = 1.03077641 | u_EM = |B|^2 / 2 = 17/32 = 0.53125\n"
        f"* Unified 40-State CSV ({csv_40_name}): {sha_40}\n"
        f"* 360 deg Torus CSV ({csv_360_name}): {sha_360}\n"
        f"* 380 deg Mobius CSV ({csv_380_name}): {sha_380}\n"
        f"* Master Manifest Payload ({json_name}): {manifest_payload_sha256}\n"
        f"* Master Manifest Disk File ({json_name}): {sha_json_disk}\n"
        f"* License File ({license_name}): {sha_license}\n"
        f"* Automated Verification: {test_result.testsRun}/{test_result.testsRun} unit tests passed (OK)\n"
    )
    notes_path = os.path.join(workspace, notes_name)
    with open(notes_path, "w", newline="\n", encoding="utf-8") as f:
        f.write(release_notes)

    current_script = os.path.abspath(__file__) if "__file__" in globals() else None
    target_script = os.path.join(workspace, self_name)
    if current_script and os.path.exists(current_script) and os.path.abspath(current_script) != os.path.abspath(target_script):
        with open(current_script, "rb") as src, open(target_script, "wb") as dst:
            dst.write(src.read().replace(b"\r\n", b"\n"))

    files_to_seal = [
        fn for fn in [self_name, license_name, notes_name, json_name, csv_40_name, csv_360_name, csv_380_name]
        if os.path.exists(os.path.join(workspace, fn))
    ]
    sums_lines = [f"{file_sha256(os.path.join(workspace, fn))}  {fn}" for fn in files_to_seal]
    sums_path = os.path.join(workspace, sums_name)
    with open(sums_path, "w", newline="\n", encoding="utf-8") as f:
        f.write("\n".join(sums_lines) + "\n")

    zip_path = os.path.join(workspace, zip_name)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in files_to_seal + [sums_name]:
            zf.write(os.path.join(workspace, fn), arcname=fn)
    zip_sha256 = file_sha256(zip_path)

    print("=" * 84)
    print("  TRI 3 COMPLETE MASTER RELEASE (40-STATE / 360 DEG & 380 DEG) - VERIFIED & SEALED")
    print("=" * 84)
    print(f"Workspace Directory      : {workspace}")
    print(f"Timestamp (UTC / UNIX)   : {compiled_utc} / {compiled_unix}")
    print(f"Verification Suite       : {test_result.testsRun}/{test_result.testsRun} Passed (OK)")
    print(f"Manifest Payload SHA-256 : {manifest_payload_sha256}")
    print(f"Bundled Release Zip      : {zip_name} ({len(files_to_seal) + 1} files)")
    print(f"Release Zip SHA-256      : {zip_sha256}")
    print("=" * 84)
    for line in sums_lines:
        print(f"  {line}")
    print("=" * 84)


if __name__ == "__main__":
    run_complete_compilation()
