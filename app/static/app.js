// Loads data from the API and renders it with textContent (never innerHTML).
async function getJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(url + " " + res.status);
  return res.json();
}

function addRow(tbody, values) {
  const tr = document.createElement("tr");
  for (const v of values) {
    const td = document.createElement("td");
    td.textContent = String(v);
    tr.appendChild(td);
  }
  tbody.appendChild(tr);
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

  document.getElementById("resumen").textContent =
    "Carriles abiertos: " + resumen.carriles_abiertos + " de " + resumen.carriles_totales +
    " | Incidencias criticas: " + resumen.incidencias_criticas +
    " | Tiempo medio: " + resumen.tiempo_medio_s + " s";

  const pBody = document.querySelector("#plazas tbody");
  for (const p of plazas) {
    addRow(pBody, [p.nombre, p.autopista, p.carriles_abiertos, p.carriles_totales, p.tiempo_medio_s]);
  }
  const iBody = document.querySelector("#incidencias tbody");
  for (const i of incidencias) {
    addRow(iBody, [i.id, names[i.plaza_id] || i.plaza_id, i.prioridad, i.descripcion, i.estado, i.abierta_desde]);
  }
  document.getElementById("pie").textContent =
    "Version: " + health.version + " | Commit: " + health.sha;
}

main().catch((err) => {
  document.getElementById("resumen").textContent = "Error: " + err.message;
});
