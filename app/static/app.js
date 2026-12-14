// Loads data from the API and renders it with textContent (never innerHTML).
async function getJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(url + " " + res.status);
  return res.json();
}

function addRow(tbody, values, rowClass) {
  const tr = document.createElement("tr");
  if (rowClass) tr.className = rowClass;
  for (const v of values) {
    const td = document.createElement("td");
    if (v instanceof Node) td.appendChild(v);
    else td.textContent = String(v);
    tr.appendChild(td);
  }
  tbody.appendChild(tr);
}

// Priority is shown as a text label as well as a colour.
function priorityBadge(prioridad) {
  const span = document.createElement("span");
  span.className = "etiqueta etiqueta-" + prioridad;
  span.textContent = prioridad;
  return span;
}

async function main() {
  const [resumen, plazas, incidencias, health] = await Promise.all([
    getJson("/api/resumen"),
    getJson("/api/plazas"),
    getJson("/api/incidencias"),
    getJson("/health"),
  ]);
  const names = {};
  for (const p of plazas) names[p.id] = p.nombre;

  document.getElementById("kpi-carriles").textContent =
    resumen.carriles_abiertos + " / " + resumen.carriles_totales;
  document.getElementById("kpi-criticas").textContent = String(resumen.incidencias_criticas);
  document.getElementById("kpi-tiempo").textContent = resumen.tiempo_medio_s + " s";

  const pBody = document.querySelector("#plazas tbody");
  for (const p of plazas) {
    addRow(pBody, [p.nombre, p.autopista, p.carriles_abiertos, p.carriles_totales, p.tiempo_medio_s]);
  }
  const iBody = document.querySelector("#incidencias tbody");
  for (const i of incidencias) {
    addRow(
      iBody,
      [i.id, names[i.plaza_id] || i.plaza_id, priorityBadge(i.prioridad), i.descripcion, i.estado, i.abierta_desde],
      i.prioridad === "critica" && i.estado !== "resuelta" ? "fila-critica" : ""
    );
  }
  document.getElementById("pie").textContent =
    "Versión: " + health.version + " | Commit: " + health.sha;
}

main().catch((err) => {
  document.getElementById("kpi-carriles").textContent = "Error: " + err.message;
});
