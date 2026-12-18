"""The `calc` ledger: author-side arithmetic lines such as "0.06 * 0.2 * 0.2 = 0.0024".

Both sides are evaluated by a restricted evaluator built on `ast`. A right side that is one number must agree
with the left side to its printed precision; a right side that is an expression ("2/6 = 1/3", "10^40") must give
the same value (relative tolerance 1e-9). Nothing is executed: only the node types and names listed here are
accepted.

Grammar (after normalising − to -, × and · to *, and ^ to **):
    line   := expr "=" (number | expr)
    expr   := number | name | expr op expr | "-" expr | "+" expr | "(" expr ")" | func "(" expr {"," expr} ")"
    op     := "+" | "-" | "*" | "/" | "**"
    number := digits ["." digits] [("e"|"E") ["+"|"-"] digits]
    func   := sqrt | log | ln | log2 | log10 | exp | abs | min | max | round | floor | ceil | sin | cos | tan
            | tanh | erf | normcdf | comb | factorial
    name   := pi | e
`log` and `ln` are the natural logarithm; `round(x)` or `round(x, n)`; `normcdf(x)` is the standard normal
cumulative distribution function; `comb(n, k)` and `factorial(n)` take whole numbers up to 1000.
"""
from __future__ import annotations

import ast
import math
import operator
import re

MAX_INT_ARG = 1000  # comb and factorial: keeps factorial(10**6) from hanging the validator


def _whole(x) -> int:
    if float(x) != int(x) or not 0 <= x <= MAX_INT_ARG:
        raise CalcError(f"needs a whole number from 0 to {MAX_INT_ARG}, got {x}")
    return int(x)


FUNCS = {"sqrt": math.sqrt, "log": math.log, "ln": math.log, "log2": math.log2, "log10": math.log10, "exp": math.exp,
         "abs": abs, "min": min, "max": max, "round": round, "floor": math.floor, "ceil": math.ceil,
         "sin": math.sin, "cos": math.cos, "tan": math.tan, "tanh": math.tanh, "erf": math.erf,
         "normcdf": lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2))),
         "comb": lambda n, k: math.comb(_whole(n), _whole(k)), "factorial": lambda n: math.factorial(_whole(n))}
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
    try:
        value = evaluate(left)
    except CalcError as exc:
        return False, right, str(exc)
    if not RHS.match(right):
        try:
            want = evaluate(right)
        except CalcError as exc:
            return False, right, f"the right side: {exc}"
        if abs(value - want) > 1e-9 * max(1.0, abs(want)):
            return False, right, f"the left side gives {value:.6g}, the right side {want:.6g}"
        return True, right, ""
    want = float(right)
    if abs(value - want) > tolerance(right) * (1 + 1e-9) + 1e-12:
        return False, right, f"the left side gives {value:.6g}, not {right}"
    return True, right, ""
