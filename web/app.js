const $ = (selector) => document.querySelector(selector);
const number = new Intl.NumberFormat("en-US");

async function loadDashboard() {
  const [summaryResponse, shipmentsResponse] = await Promise.all([
    fetch("/api/summary"),
    fetch("/api/shipments?limit=18"),
  ]);
  if (!summaryResponse.ok || !shipmentsResponse.ok) throw new Error("API unavailable");
  const summary = await summaryResponse.json();
  const shipments = await shipmentsResponse.json();

  $("#shipments").textContent = number.format(summary.shipments);
  $("#critical").textContent = number.format(summary.critical);
  $("#high").textContent = number.format(summary.high);
  $("#anomalies").textContent = number.format(summary.anomalies);
  $("#auc").textContent = summary.model.roc_auc.toFixed(3);
  renderShipments(shipments);
  renderImportance(summary.feature_importance);
}

function renderShipments(rows) {
  $("#shipmentRows").innerHTML = rows.map((row) => `
    <tr>
      <td class="mono">${row.shipment_id}${row.anomaly ? " · unusual" : ""}</td>
      <td>${row.part_group}</td>
      <td>${row.supplier}</td>
      <td class="mono">${Math.round(row.delay_probability * 100)}%</td>
      <td><span class="score ${row.risk_band}">${row.priority_score}</span></td>
      <td class="drivers" title="${row.drivers.join(", ")}">${row.drivers.join(" · ")}</td>
    </tr>
  `).join("");
}

function renderImportance(values) {
  const max = Math.max(...Object.values(values));
  $("#importance").innerHTML = Object.entries(values).map(([name, value]) => `
    <div class="bar-row">
      <span>${name.replaceAll("_", " ")}</span>
      <div class="bar"><i style="width:${(value / max) * 100}%"></i></div>
      <span class="mono">${value.toFixed(3)}</span>
    </div>
  `).join("");
}

function bindRange(name, output, format) {
  const input = document.querySelector(`[name="${name}"]`);
  const update = () => { $(output).textContent = format(Number(input.value)); };
  input.addEventListener("input", update);
  update();
}

bindRange("distance_km", "#distanceOut", (value) => `${number.format(value)} km`);
bindRange("supplier_reliability", "#reliabilityOut", (value) => `${value}%`);
bindRange("weather_severity", "#weatherOut", (value) => `${value}%`);

$("#refresh").addEventListener("click", () => loadDashboard().catch(showError));
$("#scenarioForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.currentTarget);
  const payload = {
    distance_km: Number(data.get("distance_km")),
    supplier_reliability: Number(data.get("supplier_reliability")) / 100,
    weather_severity: Number(data.get("weather_severity")) / 100,
    border_crossings: Number(data.get("border_crossings")),
    inventory_days: Number(data.get("inventory_days")),
    part_criticality: Number(data.get("part_criticality")),
    demand_rate: Number(data.get("demand_rate")),
    expedite: data.get("expedite") ? 1 : 0,
  };
  const response = await fetch("/api/score", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload),
  });
  const result = await response.json();
  if (!response.ok) return showError(new Error(result.error));
  $("#scenarioResult").className = "result";
  $("#scenarioResult").innerHTML = `
    <div class="result-top">
      <div><small>Priority score</small><br><strong>${result.priority_score}</strong></div>
      <span class="score ${result.risk_band}">${result.risk_band}</span>
    </div>
    <p>${Math.round(result.delay_probability * 100)}% estimated delay probability${result.anomaly ? " · unusual scenario" : ""}</p>
    <ul>${result.drivers.map((driver) => `<li>${driver}</li>`).join("")}</ul>
  `;
});

function showError(error) {
  $("#scenarioResult").className = "result critical";
  $("#scenarioResult").textContent = error.message;
}

loadDashboard().catch(showError);
