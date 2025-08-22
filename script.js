// -------- Helpers --------
function extractCompanyAndTicker(str) {
  const m = (str||"").match(/(.*?)\s*\(([\w\.\-]+)\)/);
  if (m) return { name: m[1].trim(), ticker: m[2].trim() };
  return { name: (str||"").trim(), ticker: "" };
}

// -------- Predict --------
const form = document.getElementById("predict-form");
if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const loader = document.getElementById("predict-loader");
    const err = document.getElementById("predict-error");
    const section = document.getElementById("prediction-section");
    const empty = document.getElementById("empty-state");
    loader.classList.remove("hidden"); err.classList.add("hidden"); section.classList.add("hidden");

    const raw = document.getElementById("company").value;
    const {name, ticker} = extractCompanyAndTicker(raw);
    const open = parseFloat(document.getElementById("open").value);
    const high = parseFloat(document.getElementById("high").value);
    const low = parseFloat(document.getElementById("low").value);
    const volume = parseFloat(document.getElementById("volume").value);

    try {
      const resp = await fetch("/predict", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({company:name, ticker, open, high, low, volume})
      });
      if (!resp.ok) throw new Error("Server error");
      const data = await resp.json();
      loader.classList.add("hidden");
      empty && empty.classList.add("hidden");
      section.classList.remove("hidden");

      document.getElementById("pred-company").textContent = data.company || name;
      document.getElementById("pred-ticker").textContent = data.ticker ? `(${data.ticker})` : "";
      document.getElementById("pred-value").textContent = `$${Number(data.prediction).toFixed(2)}`;

      plotGraph(data.chart_labels, data.chart_prices, data.prediction, open);
    } catch (e) {
      loader.classList.add("hidden");
      err.classList.remove("hidden");
      err.textContent = "Could not get prediction. Please try again.";
      console.error(e);
    }
  });
}

// -------- Chart.js --------
let chart;
function plotGraph(labels, prices, prediction, open) {
  const ctx = document.getElementById("result-graph").getContext("2d");
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Price",
        data: prices,
        fill: true,
        borderColor: "#d4af37",
        backgroundColor: "rgba(212,175,55,0.10)",
        pointBackgroundColor: prices.map(p => p >= open ? "#3bd3a3" : "#ff6b6b"),
        pointRadius: 5,
        borderWidth: 2.4,
        tension: .32
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { ticks: { color: "#eae7ff" }, grid: { color: "rgba(255,255,255,0.05)" } },
        x: { ticks: { color: "#eae7ff" }, grid: { color: "rgba(255,255,255,0.03)" } }
      }
    }
  });
}
