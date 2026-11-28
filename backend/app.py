"""Flask server for MathViz Studio. Run from the project root:
    python backend/app.py
"""
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
try:
    from .math_engine import calculate_surface, ExpressionError
except ImportError:  # Supports: python backend/app.py
    from math_engine import calculate_surface, ExpressionError

ROOT = Path(__file__).resolve().parent.parent
app = Flask(__name__)

@app.get("/")
def home():
    return send_from_directory(ROOT, "index.html")

@app.get("/css/<path:filename>")
def css_files(filename):
    return send_from_directory(ROOT / "css", filename)

@app.get("/js/<path:filename>")
def js_files(filename):
    return send_from_directory(ROOT / "js", filename)

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "engine": "Python + NumPy"})

@app.post("/api/plot")
def plot():
    data = request.get_json(silent=True) or {}
    try:
        expression = data.get("expression", "")
        x_min, x_max = float(data.get("x_min", -5)), float(data.get("x_max", 5))
        y_min, y_max = float(data.get("y_min", -5)), float(data.get("y_max", 5))
        resolution = int(data.get("resolution", 65))
        if not all(map(lambda v: abs(v) <= 1000, [x_min, x_max, y_min, y_max])):
            raise ExpressionError("Range values must be between -1000 and 1000.")
        if x_min >= x_max or y_min >= y_max:
            raise ExpressionError("Each minimum must be smaller than its maximum.")
        if resolution < 20 or resolution > 100:
            raise ExpressionError("Resolution must be between 20 and 100.")
        result = calculate_surface(expression, x_min, x_max, y_min, y_max, resolution)
        return jsonify(result)
    except (ValueError, TypeError, ExpressionError) as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Unexpected graph generation error")
        return jsonify({"error": "Unexpected server error. Please check the function and try again."}), 500

if __name__ == "__main__":
    print("\\nMathViz Studio is running at http://127.0.0.1:5000\\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
