"""Answer-key working for the p-values-ar fixture (standard library only).

Prints one JSON object; key.json's "computed" field is this output verbatim
(build_fixtures.py checks that they still agree). Also checks that the numbers the handout
prints (data, table excerpt, critical values) are the ones computed here, and that the handout
does not print the answers (z, p, decision).
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def phi(z: float) -> float:
    """Standard normal CDF."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def z_quantile(p: float) -> float:
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ztest(xbar, mu0, sigma, n, alpha=0.05, sided="two"):
    se = sigma / math.sqrt(n)
    z = (xbar - mu0) / se
    if sided == "two":
        p = 2 * phi(-abs(z))
    elif sided == "less":
        p = phi(z)
    else:
        p = 1 - phi(z)
    return {
        "xbar": xbar, "mu0": mu0, "sigma": sigma, "n": n, "alpha": alpha, "H1": {"two": "mu != mu0", "less": "mu < mu0", "greater": "mu > mu0"}[sided],
        "standard_error": round(se, 6),
        "z": round(z, 6),
        "p_value": round(p, 6),
        "p_value_4dp": f"{p:.4f}",
        "decision": "reject H0" if p <= alpha else "fail to reject H0",
    }


def main():
    main_test = ztest(497.9, 500, 6, 36, 0.05, "two")
    out = {
        "script": "compute.py",
        "main_example": {
            **main_test,
            "working": [
                "SE = sigma/sqrt(n) = 6/sqrt(36) = 6/6 = 1 mL",
                "z = (xbar - mu0)/SE = (497.9 - 500)/1 = -2.10",
                "p = 2 * Phi(-|z|) = 2 * Phi(-2.10) = 2 * 0.0179 = 0.0357 (0.0358 if the rounded table value 0.0179 is doubled)",
                "p = 0.0357 <= alpha = 0.05  ->  reject H0: the mean fill differs from 500 mL at the 5% level",
                "|z| = 2.10 > 1.96 (critical value, alpha = 0.05 two-sided): same decision",
            ],
        },
        "same_data_alpha_0.01": ztest(497.9, 500, 6, 36, 0.01, "two"),
        "same_data_one_sided_less": ztest(497.9, 500, 6, 36, 0.05, "less"),
        "apply_xbar_498.1": ztest(498.1, 500, 6, 36, 0.05, "two"),
        "critical_values": {
            "two_sided_0.05": round(z_quantile(0.975), 4),
            "two_sided_0.01": round(z_quantile(0.995), 4),
            "one_sided_0.05": round(z_quantile(0.95), 4),
        },
        "table_excerpt_Phi_of_minus_z": {f"{z:.1f}": f"{phi(-z):.4f}" for z in (1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6)},
        "multiple_testing_20_tests_alpha_0.05": {
            "expected_false_rejections_if_all_H0_true": round(20 * 0.05, 6),
            "P_at_least_one_false_rejection_independent": round(1 - 0.95 ** 20, 4),
        },
    }

    # Cross-check the handout against these numbers.
    html = (HERE / "slides.html").read_text(encoding="utf-8")
    text = re.sub(r"<[^>]+>", " ", html).replace("−", "-")
    for z, val in out["table_excerpt_Phi_of_minus_z"].items():
        assert val in text, f"table value Phi(-{z}) = {val} missing from handout"
    for needle in ("497.9", "500", "36", "1.96", "2.576", "0.05"):
        assert needle in text, f"handout lacks {needle}"
    for leak in ("0.0357", "0.0358", "-2.10", "-2.1 ", "0.6415", "0.64"):
        assert leak not in text, f"handout gives away {leak!r}"
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
