"""The `calc` ledger: author-side arithmetic lines such as "0.06 * 0.2 * 0.2 = 0.0024".

The left side is evaluated by a restricted evaluator built on `ast`; the right side must be one number, and
the two must agree to the right side's printed precision. Nothing is executed: only the node types and names
listed here are accepted.

Grammar (after normalising − to -, × and · to *, and ^ to **):
    line   := expr "=" number
    expr   := number | name | expr op expr | "-" expr | "+" expr | "(" expr ")" | func "(" expr {"," expr} ")"
    op     := "+" | "-" | "*" | "/" | "**"
    number := digits ["." digits] [("e"|"E") ["+"|"-"] digits]
    func   := sqrt | log | ln | log10 | exp | abs | min | max | round
    name   := pi | e
`log` and `ln` are the natural logarithm; `round(x)` or `round(x, n)`.
"""
from __future__ import annotations

import ast
import math
import operator
import re

FUNCS = {"sqrt": math.sqrt, "log": math.log, "ln": math.log, "log10": math.log10, "exp": math.exp,
         "abs": abs, "min": min, "max": max, "round": round}
NAMES = {"pi": math.pi, "e": math.e}
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.Pow: operator.pow}
UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}
RHS = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")
MAX_POW = 1000  # keeps `9 ** 9 ** 9` from hanging the validator


class CalcError(ValueError):
    pass


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in NAMES:
            return NAMES[node.id]
        raise CalcError(f"unknown name {node.id!r}")
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a, b = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(b) > MAX_POW:
            raise CalcError("exponent too large")
        return OPS[type(node.op)](a, b)
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
        return UNARY[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS and not node.keywords:
        return FUNCS[node.func.id](*[_eval(a) for a in node.args])
    raise CalcError(f"'{type(node).__name__}' is not allowed")


def normalise(text: str) -> str:
    return str(text).replace("−", "-").replace("×", "*").replace("·", "*").replace("^", "**").strip()


def evaluate(expr: str) -> float:
    try:
        tree = ast.parse(normalise(expr), mode="eval")
    except SyntaxError as exc:
        raise CalcError(f"not arithmetic ({exc.msg})") from None
    try:
        return float(_eval(tree))
    except (ZeroDivisionError, OverflowError, ValueError, TypeError) as exc:
        if isinstance(exc, CalcError):
            raise
        raise CalcError(str(exc) or type(exc).__name__) from None


def tolerance(rhs: str) -> float:
    """Half a unit in the last printed place: '0.0024' -> 0.00005, '310' -> 0.5, '1.2e-5' -> 5e-7."""
    mant, _, exp = rhs.lower().partition("e")
    places = len(mant.partition(".")[2])
    return 0.5 * 10 ** (-places) * 10 ** (int(exp) if exp else 0)


def check_line(line: str) -> tuple[bool, str, str]:
    """(ok, right side as written, reason). The right side counts as a computed value only when ok."""
    text = normalise(line)
    if "=" not in text:
        return False, "", 'write "<expression> = <value>"'
    left, _, right = text.rpartition("=")
    right = right.strip()
    if not RHS.match(right):
        return False, right, "the right side must be one number"
    try:
        value = evaluate(left)
    except CalcError as exc:
        return False, right, str(exc)
    want = float(right)
    if abs(value - want) > tolerance(right) * (1 + 1e-9) + 1e-12:
        return False, right, f"the left side gives {value:.6g}, not {right}"
    return True, right, ""
