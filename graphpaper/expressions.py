"""Safe y=f(x) expression evaluation."""

import ast
import math
import numpy as np


_FUNCS = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "exp": np.exp, "log": np.log, "log10": np.log10,
    "sqrt": np.sqrt, "abs": np.abs,
}
_CONSTS = {"pi": math.pi, "e": math.e}
_ALLOWED = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name,
    ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
    ast.UAdd, ast.USub, ast.Load,
)


def validate(expr):
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED):
            raise ValueError(f"不支持的表达式成分: {type(node).__name__}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS:
                raise ValueError("只允许使用白名单函数")
            if node.keywords:
                raise ValueError("函数不支持关键字参数")
        if isinstance(node, ast.Name):
            if node.id not in _FUNCS and node.id not in _CONSTS and node.id != "x":
                raise ValueError(f"未知名称: {node.id}")
    return tree


def evaluate(expr, x):
    tree = validate(expr)
    env = {"__builtins__": {}, "x": x, **_FUNCS, **_CONSTS}
    with np.errstate(all="ignore"):
        value = eval(compile(tree, "<expr>", "eval"), env)
    return np.asarray(value, dtype=float)
