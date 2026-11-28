# MathViz Studio
### AI-Assisted 3D Visualization of a Multivariable Function

MathViz Studio is an interactive web app for exploring two-variable functions as 3D surfaces and 2D contour plots.

## GitHub Pages version

This version is structured to run directly on **GitHub Pages**. The visualizer calculations run in the browser using JavaScript and Math.js, while Plotly renders the interactive graphs. **A Python server, Flask, NumPy installation, or separate hosting service is not required.**

## Features
- Enter a function `z = f(x, y)` and generate its graph.
- Switch between interactive 3D surface and 2D contour views.
- Rotate, zoom, and pan the 3D graph.
- Change the x and y viewing ranges.
- Try built-in examples: paraboloid, saddle, hyperbolic surface, wave, and cone.
- Mathematical expressions are evaluated in the browser using Math.js.

## Project structure
```text
MathViz-Studio/
├── index.html
├── README.md
├── css/
│   └── style.css
├── js/
│   └── app.js
└── backend/                 # Original optional Flask backend source
    ├── app.py
    └── math_engine.py
```

## Publish on GitHub Pages
1. Create or open your GitHub repository.
2. Upload the **contents** of this folder (not an extra nested `MathViz-Studio` folder) to the repository's `main` branch.
3. Confirm that `index.html` is in the repository root beside the `css` and `js` folders.
4. Open **Settings → Pages**.
5. Under **Build and deployment**, select **Deploy from a branch**.
6. Select branch **main** and folder **/(root)**, then click **Save**.
7. Wait for the deployment to finish. Open the URL shown in Settings → Pages, usually:
   `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/`

If you update the code, commit/push the changes to `main`; GitHub Pages will publish the update.

## Important notes
- Keep the folder structure intact: `index.html`, `css/`, and `js/` must stay together.
- The site loads Math.js, Plotly, Bootstrap, and fonts from public CDNs, so visitors need an internet connection.
- GitHub Pages does not execute Python. This GitHub Pages version replaces the browser's graph-calculation path with JavaScript while keeping the same interface and main simulator features.
- The original Flask files are retained in `backend/` as reference/local-backend source; GitHub Pages does not use them.

## Supported expression examples
```text
x**2 + y**2
x**2 - y**2
x*y
sin(x)*cos(y)
sqrt(x**2 + y**2)
```
Use `x` and `y`, parentheses, arithmetic operators, powers (`**` or `^`), and supported Math.js functions/constants such as `sin`, `cos`, `tan`, `sqrt`, `exp`, `log`, `pi`, and `e`.
