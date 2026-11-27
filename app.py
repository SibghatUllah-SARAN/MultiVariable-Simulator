from flask import Flask, render_template, request, jsonify
from mathematics import build_surface

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/plot")
def plot():
    payload = request.get_json(silent=True) or {}
    equation = str(payload.get("equation", "")).strip()
    x_min = payload.get("x_min", -5)
    x_max = payload.get("x_max", 5)
    y_min = payload.get("y_min", -5)
    y_max = payload.get("y_max", 5)
    try:
        result = build_surface(equation, x_min, x_max, y_min, y_max)
        return jsonify({"ok": True, **result})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except Exception:
        app.logger.exception("Unexpected plotting error")
        return jsonify({"ok": False, "error": "Could not plot this function. Check the equation and try a simpler expression."}), 400

if __name__ == "__main__":
    print("\\nSaran MathViz Studio is running at http://127.0.0.1:5000\\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
