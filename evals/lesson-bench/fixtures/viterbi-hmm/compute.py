"""Answer-key working for the viterbi-hmm fixture.

Uses exact fractions, so every trellis value is exact. Prints one JSON object; key.json's
"computed" field is this output verbatim (build_fixtures.py checks that they still agree).

Handout convention (the planted trap): states are 0-indexed (s0 = N, s1 = V, s2 = ADV) and the
transition matrix is written TO x FROM:  A[i][j] = P(q_t = s_i | q_{t-1} = s_j), so COLUMNS sum to 1.
Recursion as on the handout:  v_t(i) = max_j v_{t-1}(j) * A[i][j] * B[i][o_t].
"""
import html as html_lib
import itertools
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATES = ["N", "V", "ADV"]
WORDS = ["time", "flies", "like", "fast"]
PI = [F("0.5"), F("0.3"), F("0.2")]
# A[i][j] = P(next = i | previous = j)  (row = TO, column = FROM)
A = [
    [F("0.2"), F("0.4"), F("0.3")],  # to N   (from N, V, ADV)
    [F("0.6"), F("0.1"), F("0.4")],  # to V
    [F("0.2"), F("0.5"), F("0.3")],  # to ADV
]
# B[i][w] = P(word w | state i), rows sum to 1 over the closed vocabulary
B = [
    [F("0.5"), F("0.3"), F("0.1"), F("0.1")],  # N
    [F("0.1"), F("0.4"), F("0.4"), F("0.1")],  # V
    [F("0.1"), F("0.1"), F("0.3"), F("0.5")],  # ADV
]


def d(x: F) -> str:
    """Exact decimal string of a fraction whose denominator is a power of 10."""
    s = f"{float(x):.10f}".rstrip("0").rstrip(".")
    assert F(s) == x, (s, x)
    return s


def viterbi(words, A=A, B=B, PI=PI):
    obs = [WORDS.index(w) for w in words]
    N = len(STATES)
    v = [[PI[i] * B[i][obs[0]] for i in range(N)]]
    bp = [[None] * N]
    steps = []
    for t in range(1, len(obs)):
        col, ptr = [], []
        for i in range(N):
            cands = [v[t - 1][j] * A[i][j] for j in range(N)]
            best = max(range(N), key=lambda j: cands[j])
            assert sum(1 for c in cands if c == cands[best]) == 1, "tie"
            col.append(cands[best] * B[i][obs[t]])
            ptr.append(best)
            steps.append(
                f"v{t+1}({STATES[i]}) = max(" + ", ".join(
                    f"{d(v[t-1][j])}*{d(A[i][j])}={d(cands[j])}" for j in range(N))
                + f") * b_{STATES[i]}({words[t]})={d(B[i][obs[t]])} = {d(col[-1])}  [back-pointer {STATES[best]} = s{best}]")
        v.append(col)
        bp.append(ptr)
    last = max(range(N), key=lambda i: v[-1][i])
    path = [last]
    for t in range(len(obs) - 1, 0, -1):
        path.append(bp[t][path[-1]])
    path.reverse()
    return v, bp, path, v[-1][last], steps


def brute_force(words, A=A, B=B, PI=PI):
    obs = [WORDS.index(w) for w in words]
    scores = {}
    for seq in itertools.product(range(len(STATES)), repeat=len(obs)):
        p = PI[seq[0]] * B[seq[0]][obs[0]]
        for t in range(1, len(obs)):
            p *= A[seq[t]][seq[t - 1]] * B[seq[t]][obs[t]]
        scores[seq] = p
    return scores


def forward(words):
    obs = [WORDS.index(w) for w in words]
    a = [PI[i] * B[i][obs[0]] for i in range(3)]
    for t in range(1, len(obs)):
        a = [sum(a[j] * A[i][j] for j in range(3)) * B[i][obs[t]] for i in range(3)]
    return sum(a)


def table(words):
    v, bp, path, p, steps = viterbi(words)
    scores = brute_force(words)
    best_seq = max(scores, key=scores.get)
    assert list(best_seq) == path and scores[best_seq] == p, "brute force disagrees"
    return {
        "observations": words,
        "trellis": {f"t={t+1} ({words[t]})": {STATES[i]: d(v[t][i]) for i in range(3)} for t in range(len(words))},
        "back_pointers": {f"t={t+1}": {STATES[i]: STATES[bp[t][i]] for i in range(3)} for t in range(1, len(words))},
        "best_path": [STATES[s] for s in path],
        "best_path_indices": [f"s{s}" for s in path],
        "best_path_probability": d(p),
        "working": steps,
        "brute_force_sequences_checked": len(scores),
        "second_best": {"path": [STATES[s] for s in sorted(scores, key=scores.get)[-2]],
                         "probability": d(sorted(scores.values())[-2])},
    }


def main():
    # Sanity of the model as printed on the handout.
    for j in range(3):
        assert sum(A[i][j] for i in range(3)) == 1, "columns of A must sum to 1"
    for i in range(3):
        assert sum(B[i]) == 1
    assert sum(PI) == 1

    main_case = table(["time", "flies", "fast"])
    out = {
        "script": "compute.py",
        "convention": "A[i][j] = P(q_t = s_i | q_(t-1) = s_j): row = next state, column = previous state; columns sum to 1. States 0-indexed: s0=N, s1=V, s2=ADV.",
        "main_example": main_case,
        "forward_probability_P_O": d(forward(["time", "flies", "fast"])),
        "apply_flies_fast": table(["flies", "fast"]),
        "apply_time_flies_like": table(["time", "flies", "like"]),
        "brute_force_count_example": 3 ** 3,
        "ops_N45_T20": {"viterbi_N2T": 45 * 45 * 20, "brute_force_paths_45^20": str(45 ** 20)},
    }
    # What the trap produces: reading A the textbook way (row = FROM) -- i.e. using the transpose.
    AT = [[A[j][i] for j in range(3)] for i in range(3)]
    v, bp, path, p, _ = viterbi(["time", "flies", "fast"], A=AT)
    out["trap_wrong_reading"] = {
        "description": "If A's rows are misread as FROM states (textbook convention), every value from t=2 on is wrong.",
        "trellis": {f"t={t+1}": {STATES[i]: d(v[t][i]) for i in range(3)} for t in range(3)},
        "best_path": [STATES[s] for s in path],
        "best_path_probability": d(p),
    }

    # The handout prints only column t=1 (and the model). Make sure those numbers are on it.
    html = (HERE / "slides.html").read_text(encoding="utf-8")
    text = re.sub(r"<[^>]+>", " ", html)
    for value in main_case["trellis"]["t=1 (time)"].values():
        assert re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", text), f"handout lacks t=1 value {value}"
    for t_label in ("t=2 (flies)", "t=3 (fast)"):
        for value in main_case["trellis"][t_label].values():
            if value in {"0.25", "0.03", "0.02"}:
                continue
            assert not re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", text), f"handout gives away {value}"
    # The handout's own code (slide 13) must give the same answer on the toy model.
    code = re.search(r'<pre class="code" id="viterbi-code">(.*?)</pre>', html, re.S).group(1)
    scope: dict = {}
    exec(html_lib.unescape(code), scope)
    fl = lambda m: [[float(x) for x in row] for row in m]
    path, prob = scope["viterbi"]([WORDS.index(w) for w in ("time", "flies", "fast")], [float(p) for p in PI], fl(A), fl(B))
    assert [STATES[s] for s in path] == main_case["best_path"] and abs(prob - float(main_case["best_path_probability"])) < 1e-12
    path2, _ = scope["viterbi"]([WORDS.index(w) for w in ("flies", "fast")], [float(p) for p in PI], fl(A), fl(B))
    assert [STATES[s] for s in path2] == out["apply_flies_fast"]["best_path"]
    out["handout_code_check"] = "slide-13 code run on the toy model returns the same best paths"
    # Slide 7 claims 45^20 is about 1.2 x 10^33.
    assert f"{45 ** 20:.1e}" == "1.2e+33" and "1.2 × 10" in text
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
