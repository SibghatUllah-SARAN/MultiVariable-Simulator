"""Safe numerical evaluator for two-variable mathematical expressions."""
import ast
import numpy as np

FUNCTIONS = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "arcsin": np.arcsin, "arccos": np.arccos, "arctan": np.arctan,
    "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
    "sqrt": np.sqrt, "exp": np.exp, "log": np.log, "ln": np.log,
    "log10": np.log10, "abs": np.abs,
}
CONSTANTS = {"pi": np.pi, "e": np.e}
BIN_OPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: np.power(a, b),
    ast.Mod: lambda a, b: a % b,
}
UNARY_OPS = {ast.UAdd: lambda a: a, ast.USub: lambda a: -a}

class ExpressionError(ValueError):
    pass

def _evaluate(node, x, y):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body, x, y)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name):
        if node.id == "x": return x
        if node.id == "y": return y
        if node.id in CONSTANTS: return CONSTANTS[node.id]
        raise ExpressionError(f"Unknown name: {node.id}")
    if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
        return BIN_OPS[type(node.op)](_evaluate(node.left, x, y), _evaluate(node.right, x, y))
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return UNARY_OPS[type(node.op)](_evaluate(node.operand, x, y))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS and len(node.args) == 1 and not node.keywords:
        return FUNCTIONS[node.func.id](_evaluate(node.args[0], x, y))
    raise ExpressionError("Unsupported expression. Use x, y, numbers, +, -, *, /, ** and supported math functions.")

def calculate_surface(expression, x_min=-5, x_max=5, y_min=-5, y_max=5, resolution=65):
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 180:
        raise ExpressionError("Enter a function of x and y (maximum 180 characters).")
    expression = expression.replace("^", "**").strip()
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ExpressionError("Could not read that equation. Try x**2 + y**2.") from exc

    # Reject overly complex input before evaluating.
    if sum(1 for _ in ast.walk(tree)) > 60:
        raise ExpressionError("This expression is too complex for the demo.")

    x_values = np.linspace(float(x_min), float(x_max), int(resolution))
    y_values = np.linspace(float(y_min), float(y_max), int(resolution))
    xx, yy = np.meshgrid(x_values, y_values)
    try:
        with np.errstate(all="ignore"):
            zz = np.asarray(_evaluate(tree, xx, yy), dtype=float)
            if zz.ndim == 0:
                zz = np.full_like(xx, float(zz))
            zz = np.broadcast_to(zz, xx.shape)
            zz = np.where(np.isfinite(zz), zz, np.nan)
    except ExpressionError:
        raise
    except Exception as exc:
        raise ExpressionError("This function is not defined across the selected range. Try another range or function.") from exc

    finite = np.isfinite(zz)
    if not finite.any():
        raise ExpressionError("No finite graph values found. Check the equation and selected ranges.")
    # Avoid sending extreme values that make the graph unreadable.
    finite_values = zz[finite]
    cap = max(float(np.percentile(np.abs(finite_values), 99.5)), 1.0) * 5
    zz = np.where(np.abs(zz) <= cap, zz, np.nan)

    def clean_rows(array):
        return [[None if not np.isfinite(v) else float(v) for v in row] for row in array]

    return {
        "expression": expression,
        "x": x_values.tolist(),
        "y": y_values.tolist(),
        "z": clean_rows(zz),
        "z_min": float(np.nanmin(zz)),
        "z_max": float(np.nanmax(zz)),
        "resolution": int(resolution),
    }
