"""Answer-key working for the action-potential fixture (standard library only).

Prints one JSON object; key.json's "computed" field is this output verbatim
(build_fixtures.py checks that they still agree). Also checks the values the handout prints
in text, and that the threshold value appears ONLY in the figure (not in the page text).
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = 8.314462618      # J / (mol K)
F = 96485.33212      # C / mol
NA = 6.02214076e23   # 1 / mol
T = 310.15           # K (37 degrees C)


def nernst_mV(c_out, c_in, z=1, T=T):
    return 1000 * R * T / (z * F) * math.log(c_out / c_in)


def main():
    rt_f = 1000 * R * T / F
    e_k = nernst_mV(5, 140)
    e_na = nernst_mV(145, 15)
    e_k_10 = nernst_mV(10, 140)
    cm = 1e-6          # F/cm^2
    dv = 0.100         # V (from -70 mV to +30 mV)
    q = cm * dv        # C/cm^2
    mol = q / F
    ions_per_um2 = mol * NA / 1e8
    out = {
        "script": "compute.py",
        "RT_over_F_mV_37C": round(rt_f, 2),
        "slope_mV_per_decade": round(rt_f * math.log(10), 1),
        "E_K_mV": round(e_k, 1),
        "E_Na_mV": round(e_na, 1),
        "apply_E_K_if_K_out_10mM_mV": round(e_k_10, 1),
        "apply_E_K_shift_mV": round(e_k_10 - e_k, 1),
        "charge_per_AP": {
            "C_m_uF_per_cm2": 1.0, "delta_V_mV": 100,
            "Q_C_per_cm2": f"{q:.1e}",
            "mol_per_cm2": f"{mol:.2e}",
            "pmol_per_cm2": round(mol * 1e12, 2),
            "ions_per_um2": round(ions_per_um2),
        },
        "figure_values": {
            "resting_mV": -70, "threshold_mV": -55, "peak_mV": 30, "AHP_minimum_mV": -80,
            "AP_duration_ms_approx": "about 2 (rise to return near rest, time axis 0-5 ms)",
        },
        "derived": {
            "overshoot_amplitude_from_rest_mV": 30 - (-70),
            "depolarisation_needed_rest_to_threshold_mV": -55 - (-70),
            "peak_distance_below_E_Na_mV": round(e_na - 30, 1),
            "AHP_distance_above_E_K_mV": round(-80 - e_k, 1),
        },
    }

    html = (HERE / "slides.html").read_text(encoding="utf-8")
    text = re.sub(r"<[^>]+>", " ", html).replace("−", "-")
    for needle in ("-89", "+61", "-70", "+30", "140", "145", "61.5"):
        assert needle in text, f"handout text lacks {needle}"
    # The trap: the threshold value lives only in the raster figure.
    assert not re.search(r"-\s*55|55\s*mV", text), "threshold value leaked into the page text"
    svg = (HERE / "figures" / "fig-ap-trace.svg").read_text(encoding="utf-8").replace("−", "-")
    assert "-55" in svg, "threshold label missing from the figure source"
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
