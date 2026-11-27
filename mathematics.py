"""Safe, small mathematical engine for z = f(x, y)."""
import ast
import math
import numpy as np
import sympy as sp

x, y = sp.symbols("x y", real=True)
SAFE_FUNCTIONS = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "sqrt": sp.sqrt,
    "exp": sp.exp, "log": sp.log, "ln": sp.log, "abs": sp.Abs
}

def _ast_to_sympy(node):
    if isinstance(node, ast.Expression):
        return _ast_to_sympy(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return sp.Integer(node.value) if isinstance(node.value, int) else sp.Float(node.value)
    if isinstance(node, ast.Name):
        if node.id == "x": return x
        if node.id == "y": return y
        if node.id == "pi": return sp.pi
        if node.id == "E": return sp.E
        raise ValueError(f"Unknown name: {node.id}. Only x, y, pi and E are allowed.")
    if isinstance(node, ast.BinOp):
        left, right = _ast_to_sympy(node.left), _ast_to_sympy(node.right)
        if isinstance(node.op, ast.Add): return left + right
        if isinstance(node.op, ast.Sub): return left - right
        if isinstance(node.op, ast.Mult): return left * right
        if isinstance(node.op, ast.Div): return left / right
        if isinstance(node.op, ast.Pow): return left ** right
        raise ValueError("Unsupported mathematical operator.")
    if isinstance(node, ast.UnaryOp):
        value = _ast_to_sympy(node.operand)
        if isinstance(node.op, ast.USub): return -value
        if isinstance(node.op, ast.UAdd): return value
        raise ValueError("Unsupported unary operator.")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn = SAFE_FUNCTIONS.get(node.func.id)
        if fn is None or node.keywords or len(node.args) != 1:
            raise ValueError("Use a supported one-argument function such as sin(x), sqrt(x), or log(x).")
        return fn(_ast_to_sympy(node.args[0]))
    raise ValueError("Unsupported expression. Use numbers, x, y, arithmetic, powers, and supported functions.")

def parse_function(source):
    if not source or len(source) > 120:
        raise ValueError("Enter a function of x and y (up to 120 characters).")
    # Accept common calculator-style implicit multiplication: 2x, xy, 3(x+y).
    source = source.replace("^", "**")
    source = __import__("re").sub(r"(?<=[0-9)])\s*(?=[xy(])", "*", source)
    source = __import__("re").sub(r"(?<=[xy])\s*(?=[xy(])", "*", source)
    try:
        tree = ast.parse(source, mode="eval")
        expr = _ast_to_sympy(tree)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("I could not understand that equation. Try: x^2 + y^2") from exc
    if not expr.free_symbols.issubset({x, y}):
        raise ValueError("Only the variables x and y are allowed.")
    return expr

def classify_critical_points(expr):
    """Return exact/simple stationary points when SymPy can solve them."""
    try:
        fx = sp.diff(expr, x)
        fy = sp.diff(expr, y)
        solutions = sp.solve((fx, fy), (x, y), dict=True)
        fxx, fyy, fxy = sp.diff(expr, x, 2), sp.diff(expr, y, 2), sp.diff(expr, x, y)
        determinant = sp.simplify(fxx * fyy - fxy**2)
        found = []
        for sol in solutions[:8]:
            xv, yv = sol.get(x), sol.get(y)
            if xv is None or yv is None or xv.free_symbols or yv.free_symbols:
                continue
            try:
                xn, yn = float(sp.N(xv)), float(sp.N(yv))
                zn = float(sp.N(expr.subs({x: xv, y: yv})))
                dval = float(sp.N(determinant.subs({x: xv, y: yv})))
                xxval = float(sp.N(fxx.subs({x: xv, y: yv})))
                if dval > 1e-7 and xxval > 1e-7:
                    kind = "Local minimum"
                elif dval > 1e-7 and xxval < -1e-7:
                    kind = "Local maximum"
                elif dval < -1e-7:
                    kind = "Saddle point"
                else:
                    kind = "Inconclusive (second derivative test)"
                found.append({"x": round(xn, 4), "y": round(yn, 4),
                              "z": round(zn, 4), "kind": kind})
            except (TypeError, ValueError, ZeroDivisionError):
                continue
        return found
    except Exception:
        return []

def build_surface(source, x_min, x_max, y_min, y_max):
    expr = parse_function(source)
    try:
        bounds = [float(x_min), float(x_max), float(y_min), float(y_max)]
    except (TypeError, ValueError):
        raise ValueError("Plot limits must be numbers.")
    if not all(math.isfinite(v) for v in bounds):
        raise ValueError("Plot limits must be finite numbers.")
    a, b, c, d = bounds
    if a >= b or c >= d or max(abs(v) for v in bounds) > 100:
        raise ValueError("Choose valid limits: minimum must be below maximum and within ±100.")

    xx = np.linspace(a, b, 65)
    yy = np.linspace(c, d, 65)
    X, Y = np.meshgrid(xx, yy)
    fn = sp.lambdify((x, y), expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        Z = np.asarray(fn(X, Y), dtype=float)
        if Z.ndim == 0:
            Z = np.full_like(X, float(Z))
        Z = np.broadcast_to(Z, X.shape).astype(float)
    Z[~np.isfinite(Z)] = np.nan
    if np.all(np.isnan(Z)):
        raise ValueError("This function has no plottable values in the selected range.")
    # Keep extreme values from wrecking the browser chart.
    Z[np.abs(Z) > 1e6] = np.nan

    contour = {"x": xx.tolist(), "y": yy.tolist(),
               "z": np.nan_to_num(Z, nan=None).tolist() if False else
                    [[None if not np.isfinite(v) else round(float(v), 6) for v in row] for row in Z]}
    surface = {"x": xx.tolist(), "y": yy.tolist(),
               "z": [[None if not np.isfinite(v) else round(float(v), 6) for v in row] for row in Z]}
    return {
        "equation": f"z = {sp.sstr(expr)}",
        "surface": surface,
        "contour": contour,
        "critical_points": classify_critical_points(expr),
        "derivatives": {
            "∂f/∂x": sp.sstr(sp.diff(expr, x)),
            "∂f/∂y": sp.sstr(sp.diff(expr, y))
        },
        "note": "Critical-point results are shown only when the symbolic solver can find them. The second-derivative test may be inconclusive."
    }
