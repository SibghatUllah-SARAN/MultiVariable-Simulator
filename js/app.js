// Browser-only MathViz engine for GitHub Pages (no Flask/Python server required).
const $ = (id) => document.getElementById(id);
let currentView = "surface";
let lastData = null;
let toastTimer;

function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}
function prettyExpression(value) {
  return value.replaceAll("**", "^").replaceAll("*", " × ");
}
function getPayload() {
  return {
    expression: $("equation").value.trim(),
    x_min: Number($("xMin").value), x_max: Number($("xMax").value),
    y_min: Number($("yMin").value), y_max: Number($("yMax").value),
    resolution: 65
  };
}
function setBusy(busy) {
  const button = $("plotButton");
  button.disabled = busy;
  button.querySelector("span:first-child").textContent = busy ? "Calculating…" : "Generate visualization";
}
function calculateSurface(payload) {
  if (!window.math) throw new Error("Math engine could not load. Check your internet connection and refresh.");
  const expression = payload.expression.replaceAll("**", "^").replaceAll("^", "^");
  let compiled;
  try {
    compiled = math.compile(expression);
  } catch {
    throw new Error("Could not read that equation. Try x**2 + y**2.");
  }
  const n = payload.resolution;
  const x = Array.from({length:n}, (_,i) => payload.x_min + (payload.x_max-payload.x_min)*i/(n-1));
  const y = Array.from({length:n}, (_,i) => payload.y_min + (payload.y_max-payload.y_min)*i/(n-1));
  const z = [];
  const values = [];
  for (let j=0;j<n;j++) {
    const row=[];
    for (let i=0;i<n;i++) {
      let value;
      try {
        value = compiled.evaluate({x:x[i], y:y[j]});
        value = typeof value === "number" ? value : Number(value);
      } catch { value = NaN; }
      if (!Number.isFinite(value)) value = null;
      row.push(value);
      if (value !== null) values.push(value);
    }
    z.push(row);
  }
  if (!values.length) throw new Error("No finite graph values found. Check the equation and selected ranges.");
  const sortedAbs=values.map(v=>Math.abs(v)).sort((a,b)=>a-b);
  const cap=Math.max(sortedAbs[Math.floor((sortedAbs.length-1)*0.995)] || 1,1)*5;
  for(let j=0;j<n;j++) for(let i=0;i<n;i++) {
    if(z[j][i] !== null && Math.abs(z[j][i]) > cap) z[j][i]=null;
  }
  const visible=z.flat().filter(v=>v!==null);
  if(!visible.length) throw new Error("No readable graph values found. Try another range.");
  return {expression:payload.expression,x,y,z,z_min:Math.min(...visible),z_max:Math.max(...visible),resolution:n};
}
function renderGraph(data) {
  lastData = data;
  const plot = $("plot");
  const common = {
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: {color:"#aebbd2", family:"DM Sans, sans-serif", size:10},
    margin: {l:8,r:8,t:8,b:8},
    xaxis: {title:"X", gridcolor:"rgba(150,170,210,.13)", zerolinecolor:"rgba(150,170,210,.2)"},
    yaxis: {title:"Y", gridcolor:"rgba(150,170,210,.13)", zerolinecolor:"rgba(150,170,210,.2)"}
  };
  let traces, layout;
  if (currentView === "surface") {
    traces = [{
      type:"surface", x:data.x, y:data.y, z:data.z,
      colorscale:[[0,"#273e83"],[.25,"#4f70c8"],[.5,"#6c9ed5"],[.72,"#8f83dc"],[1,"#d2a7ed"]],
      showscale:true, colorbar:{title:"z",tickfont:{color:"#9eabc2"},titlefont:{color:"#9eabc2"}},
      contours:{z:{show:false}}, hovertemplate:"x: %{x:.3f}<br>y: %{y:.3f}<br>z: %{z:.3f}<extra></extra>"
    }];
    layout = {...common, scene:{
      xaxis:{title:"X",backgroundcolor:"rgba(0,0,0,0)",gridcolor:"rgba(150,170,210,.15)",color:"#9eabc2"},
      yaxis:{title:"Y",backgroundcolor:"rgba(0,0,0,0)",gridcolor:"rgba(150,170,210,.15)",color:"#9eabc2"},
      zaxis:{title:"Z",backgroundcolor:"rgba(0,0,0,0)",gridcolor:"rgba(150,170,210,.15)",color:"#9eabc2"},
      bgcolor:"rgba(0,0,0,0)", camera:{eye:{x:1.55,y:1.55,z:1.05}}, aspectmode:"auto"
    }};
  } else {
    traces = [{
      type:"contour", x:data.x, y:data.y, z:data.z,
      colorscale:[[0,"#273e83"],[.25,"#4f70c8"],[.5,"#6c9ed5"],[.72,"#8f83dc"],[1,"#d2a7ed"]],
      contours:{coloring:"heatmap",showlabels:true,labelfont:{size:9,color:"#fff"}},
      colorbar:{title:"z",tickfont:{color:"#9eabc2"},titlefont:{color:"#9eabc2"}},
      hovertemplate:"x: %{x:.3f}<br>y: %{y:.3f}<br>z: %{z:.3f}<extra></extra>"
    }];
    layout = {...common, xaxis:{...common.xaxis,scaleanchor:"y",scaleratio:1},yaxis:{...common.yaxis,automargin:true}};
  }
  Plotly.react(plot, traces, layout, {responsive:true,displaylogo:false,modeBarButtonsToRemove:["lasso2d","select2d"]});
  $("graphLabel").textContent = "z = " + prettyExpression(data.expression);
  $("graphMode").textContent = currentView === "surface" ? "3D SURFACE" : "2D CONTOUR";
}
async function generatePlot() {
  const payload = getPayload();
  if (!payload.expression) return showToast("Please enter a function first.");
  if (![payload.x_min,payload.x_max,payload.y_min,payload.y_max].every(Number.isFinite) ||
      payload.x_min >= payload.x_max || payload.y_min >= payload.y_max) {
    return showToast("Check the range values: minimum must be smaller than maximum.");
  }
  setBusy(true);
  try {
    // Yield once so the button can display its calculating state.
    await new Promise(resolve => setTimeout(resolve, 10));
    renderGraph(calculateSurface(payload));
  } catch (error) {
    showToast(error.message || "Could not calculate this function.");
  } finally { setBusy(false); }
}
$("plotButton").addEventListener("click", generatePlot);
$("equation").addEventListener("keydown", e => { if(e.key === "Enter") generatePlot(); });
document.querySelectorAll(".example-btn").forEach(button => button.addEventListener("click", () => {
  $("equation").value = button.dataset.expression;
  document.querySelectorAll(".example-btn").forEach(b => b.classList.remove("active"));
  button.classList.add("active");
  generatePlot();
}));
document.querySelectorAll(".view-btn").forEach(button => button.addEventListener("click", () => {
  currentView = button.dataset.view;
  document.querySelectorAll(".view-btn").forEach(b => b.classList.toggle("selected", b === button));
  if (lastData) renderGraph(lastData);
}));
["xMin","xMax","yMin","yMax"].forEach(id => $(id).addEventListener("change", () => {
  $("xRangeValue").textContent = `${$("xMin").value} to ${$("xMax").value}`;
  $("yRangeValue").textContent = `${$("yMin").value} to ${$("yMax").value}`;
}));
$("serverStatus").textContent = "JavaScript math engine ready";
$("serverStatus").previousElementSibling.classList.add("online");
generatePlot();
