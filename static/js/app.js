const $ = (id) => document.getElementById(id);
const statusBox = $("status");

function setStatus(message, kind = "") {
  statusBox.textContent = message;
  statusBox.className = `status mt-3 ${kind}`;
}

document.querySelectorAll(".example-chip").forEach((button) => {
  button.addEventListener("click", () => {
    $("equation").value = button.dataset.equation;
    document.querySelectorAll(".example-chip").forEach((b) => b.classList.remove("active"));
    button.classList.add("active");
    generatePlot();
  });
});

$("plotBtn").addEventListener("click", generatePlot);
$("equation").addEventListener("keydown", (event) => {
  if (event.key === "Enter") generatePlot();
});

async function generatePlot() {
  const payload = {
    equation: $("equation").value,
    x_min: $("xmin").value, x_max: $("xmax").value,
    y_min: $("ymin").value, y_max: $("ymax").value
  };
  const button = $("plotBtn");
  button.disabled = true;
  setStatus("Calculating derivatives and building the surface…");
  try {
    const response = await fetch("/api/plot", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || "Unable to plot this function.");
    drawPlots(data);
    showInsights(data);
    $("equationLabel").textContent = data.equation;
    setStatus("Visualization generated successfully.", "success");
  } catch (error) {
    setStatus(error.message, "error");
  } finally {
    button.disabled = false;
  }
}

function drawPlots(data) {
  const surface = {
    type: "surface", x: data.surface.x, y: data.surface.y, z: data.surface.z,
    colorscale: [[0,"#172c56"],[0.25,"#326e91"],[0.55,"#58c7bd"],[0.8,"#b2e6b9"],[1,"#f6d58b"]],
    colorbar: {title: "z", tickfont: {color:"#a8bad3"}, titlefont:{color:"#a8bad3"}},
    contours: {z: {show: true, usecolormap: true, project: {z: true}}}
  };
  const common = {paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)",
    font:{color:"#a8bad3",family:"DM Sans"}, margin:{l:0,r:0,t:12,b:0}};
  Plotly.newPlot("surfacePlot", [surface], {
    ...common, height:390, scene:{
      xaxis:{title:"x",backgroundcolor:"#0b1627",gridcolor:"#263b57",zerolinecolor:"#526984"},
      yaxis:{title:"y",backgroundcolor:"#0b1627",gridcolor:"#263b57",zerolinecolor:"#526984"},
      zaxis:{title:"z",backgroundcolor:"#0b1627",gridcolor:"#263b57",zerolinecolor:"#526984"},
      bgcolor:"rgba(0,0,0,0)", aspectmode:"auto"
    }
  }, {responsive:true,displaylogo:false});
  const contour = {
    type:"contour", x:data.contour.x, y:data.contour.y, z:data.contour.z,
    colorscale:"Teal", contours:{coloring:"heatmap",showlabels:true},
    colorbar:{title:"z",tickfont:{color:"#a8bad3"},titlefont:{color:"#a8bad3"}}
  };
  Plotly.newPlot("contourPlot",[contour],{
    ...common,height:300,xaxis:{title:"x",gridcolor:"#263b57"},
    yaxis:{title:"y",gridcolor:"#263b57",scaleanchor:"x"}
  },{responsive:true,displaylogo:false});
}

function showInsights(data) {
  $("dx").textContent = data.derivatives["∂f/∂x"];
  $("dy").textContent = data.derivatives["∂f/∂y"];
  $("mathNote").textContent = data.note;
  const holder = $("criticalPoints");
  holder.innerHTML = "";
  if (!data.critical_points.length) {
    holder.innerHTML = '<p class="muted mb-0">No isolated stationary points were found automatically for this function.</p>';
    return;
  }
  data.critical_points.forEach((point) => {
    const row = document.createElement("div");
    row.className = "critical-item";
    const coords = document.createElement("span");
    coords.textContent = `(${point.x}, ${point.y}, ${point.z})`;
    const kind = document.createElement("strong");
    kind.textContent = point.kind;
    row.append(coords, kind);
    holder.appendChild(row);
  });
}

// Start with a useful example when the page loads.
generatePlot();
