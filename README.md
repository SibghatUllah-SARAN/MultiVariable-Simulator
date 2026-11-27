# Saran MathViz Studio

**AI-assisted 3D visualization of multivariable functions** — an educational web simulator for exploring functions of the form `z = f(x, y)`.

## Features
- Interactive 3D surface plots and 2D contour plots (Plotly)
- Partial derivatives with respect to x and y (SymPy)
- Basic stationary-point classification using the second derivative test
- Example functions: bowl, saddle, twist and waves
- Adjustable x/y plotting windows
- Responsive Bootstrap interface

## Requirements
- Python 3.10 or newer
- Internet connection for Bootstrap, Plotly.js and Google Fonts CDNs

## Run locally (Windows)
1. Extract the ZIP.
2. Open the extracted project folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Start the web app:

   ```bash
   python app.py
   ```

7. Open **http://127.0.0.1:5000** in your browser.

## Run on Android / Termux
Install Python in Termux, move into the extracted folder, then run:

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your mobile browser.

## Supported expression examples
```text
x^2 + y^2
x^2 - y^2
x*y
sin(x)*cos(y)
sqrt(x^2 + y^2)
exp(-(x^2+y^2))
```

Supported names: `sin`, `cos`, `tan`, `sqrt`, `exp`, `log`/`ln`, `abs`, `pi`, `E`. Use `^` or `**` for powers. Basic implicit multiplication such as `2x` and `xy` is accepted.

## Important deployment note
This project has a Python/Flask backend. Opening `templates/index.html` directly will **not** start Python; the page must be served by Flask using `python app.py`. GitHub Pages hosts static files only and cannot run this Python backend. To make the live simulator public, deploy the whole Flask project to a Python-capable host (for example Render or PythonAnywhere), then put that live URL in your GitHub repository README. Keep GitHub Pages for a static portfolio or project landing page.

## Mathematical note
Stationary points are found symbolically where SymPy can solve both first partial derivatives equal to zero. Their classification uses the second derivative test. Some functions have infinitely many, non-isolated, complex, or difficult-to-solve critical points; the app may report none or an inconclusive result in those cases. This is a learning aid, not a computer algebra system.

## Project structure
```text
Saran-MathViz-Studio/
├── app.py
├── mathematics.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Suggested GitHub description
Interactive Python-powered 3D and contour plot simulator for multivariable calculus.
