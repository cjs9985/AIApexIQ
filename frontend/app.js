const apiStatus = document.querySelector("#apiStatus");
const analyzeButton = document.querySelector("#analyzeButton");
const sampleButton = document.querySelector("#sampleButton");
const exportJsonButton = document.querySelector("#exportJsonButton");
const exportTextButton = document.querySelector("#exportTextButton");
const telemetryFile = document.querySelector("#telemetryFile");
const targetRaceLaps = document.querySelector("#targetRaceLaps");
const safetyMargin = document.querySelector("#safetyMargin");

const fields = {
  sessionId: document.querySelector("#sessionId"),
  totalLaps: document.querySelector("#totalLaps"),
  fastestLap: document.querySelector("#fastestLap"),
  fuelStatus: document.querySelector("#fuelStatus"),
  lapCountLabel: document.querySelector("#lapCountLabel"),
  lapTableBody: document.querySelector("#lapTableBody"),
  lapChart: document.querySelector("#lapChart"),
  insightCount: document.querySelector("#insightCount"),
  insightList: document.querySelector("#insightList"),
  fuelCanFinish: document.querySelector("#fuelCanFinish"),
  avgFuel: document.querySelector("#avgFuel"),
  currentFuel: document.querySelector("#currentFuel"),
  lapsRemaining: document.querySelector("#lapsRemaining"),
  fuelNeeded: document.querySelector("#fuelNeeded"),
  strategyRecommendation: document.querySelector("#strategyRecommendation"),
};

checkApiHealth();

analyzeButton.addEventListener("click", async () => {
  const file = telemetryFile.files[0];
  if (!file) {
    showError("Select a telemetry CSV or use the sample session.");
    return;
  }

  await analyzeFile(file);
});

sampleButton.addEventListener("click", async () => {
  setBusy(true);
  try {
    const response = await fetch("/sample-data/sample_telemetry.csv");
    if (!response.ok) {
      throw new Error("Sample telemetry could not be loaded.");
    }

    const blob = await response.blob();
    const sampleFile = new File([blob], "sample_telemetry.csv", { type: "text/csv" });
    await analyzeFile(sampleFile);
  } catch (error) {
    showError(error.message);
  } finally {
    setBusy(false);
  }
});

exportJsonButton.addEventListener("click", () => {
  if (latestAnalysisData) {
    exportAnalysisReport(latestAnalysisData);
  }
});

exportTextButton.addEventListener("click", () => {
  if (latestAnalysisData) {
    exportAnalysisText(latestAnalysisData);
  }
});

async function checkApiHealth() {
  try {
    const response = await fetch("/health");
    if (!response.ok) {
      throw new Error("offline");
    }

    apiStatus.textContent = "API online";
    apiStatus.classList.add("online");
    apiStatus.classList.remove("offline");
  } catch {
    apiStatus.textContent = "API offline";
    apiStatus.classList.add("offline");
    apiStatus.classList.remove("online");
  }
}

async function analyzeFile(file) {
  setBusy(true);
  try {
    const params = new URLSearchParams({
      target_race_laps: targetRaceLaps.value || "20",
      safety_margin_liters: safetyMargin.value || "1.5",
    });
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`/analyze?${params.toString()}`, {
      method: "POST",
      body: formData,
    });
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "Telemetry analysis failed.");
    }

    latestAnalysisData = payload;
    renderDashboard(payload);
  } catch (error) {
    showError(error.message);
  } finally {
    setBusy(false);
  }
}

function renderDashboard(data) {
  renderMetrics(data);
  renderLapTable(data.session.laps);
  renderLapChart(data.session.laps, data.session.fastest_lap_number);
  renderInsights(data.driving_insights);
  renderFuelStrategy(data.fuel_strategy);
  
  // Show export buttons after successful analysis
  exportJsonButton.style.display = 'block';
  exportTextButton.style.display = 'block';
}

function renderMetrics(data) {
  fields.sessionId.textContent = data.session.session_id;
  fields.totalLaps.textContent = data.session.total_laps;
  fields.fastestLap.textContent = `Lap ${data.session.fastest_lap_number}`;
  fields.fuelStatus.textContent = data.fuel_strategy.can_finish ? "Ready" : "Pit needed";
  fields.lapCountLabel.textContent = `${data.session.total_laps} laps analyzed`;
}

function renderLapTable(laps) {
  fields.lapTableBody.innerHTML = laps
    .map(
      (lap) => `
        <tr>
          <td>Lap ${lap.lap_number}</td>
          <td>${formatNumber(lap.duration_seconds)}s</td>
          <td>${formatNumber(lap.average_speed_kmh)} km/h</td>
          <td>${formatNumber(lap.fuel_used_liters)}L</td>
        </tr>
      `,
    )
    .join("");
}

function renderLapChart(laps, fastestLapNumber) {
  if (!laps.length) {
    fields.lapChart.className = "chart-empty";
    fields.lapChart.textContent = "No chart data";
    return;
  }

  const width = 620;
  const height = 260;
  const padding = 34;
  const maxDuration = Math.max(...laps.map((lap) => lap.duration_seconds));
  const barWidth = (width - padding * 2) / laps.length - 18;

  const bars = laps
    .map((lap, index) => {
      const barHeight = ((height - padding * 2) * lap.duration_seconds) / maxDuration;
      const x = padding + index * (barWidth + 18);
      const y = height - padding - barHeight;
      const fastestClass = lap.lap_number === fastestLapNumber ? " fastest" : "";

      return `
        <rect class="chart-bar${fastestClass}" x="${x}" y="${y}" width="${barWidth}" height="${barHeight}" rx="4"></rect>
        <text class="chart-label" x="${x + barWidth / 2}" y="${height - 10}" text-anchor="middle">L${lap.lap_number}</text>
        <text class="chart-label" x="${x + barWidth / 2}" y="${y - 8}" text-anchor="middle">${formatNumber(lap.duration_seconds)}s</text>
      `;
    })
    .join("");

  fields.lapChart.className = "";
  fields.lapChart.innerHTML = `
    <svg class="chart-svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="Lap duration chart">
      <line class="chart-axis" x1="${padding}" y1="${height - padding}" x2="${width - padding}" y2="${height - padding}"></line>
      ${bars}
    </svg>
  `;
}

function renderInsights(insights) {
  fields.insightCount.textContent = `${insights.length} detected`;

  if (!insights.length) {
    fields.insightList.innerHTML = "<p>No major driving insights detected.</p>";
    return;
  }

  fields.insightList.innerHTML = insights
    .map(
      (insight) => `
        <article class="insight-item ${insight.severity}">
          <strong>${insight.insight_type.replaceAll("_", " ")} · ${insight.severity}</strong>
          <p>${insight.message} Estimated loss: ${formatNumber(insight.time_loss_estimate_seconds)}s.</p>
        </article>
      `,
    )
    .join("");
}

function renderFuelStrategy(strategy) {
  fields.fuelCanFinish.textContent = strategy.can_finish ? "Can finish" : "Fuel risk";
  fields.avgFuel.textContent = `${formatNumber(strategy.average_fuel_per_lap)}L`;
  fields.currentFuel.textContent = `${formatNumber(strategy.current_fuel_liters)}L`;
  fields.lapsRemaining.textContent = formatNumber(strategy.estimated_laps_remaining);
  fields.fuelNeeded.textContent = `${formatNumber(strategy.fuel_needed_to_finish_liters)}L`;
  fields.strategyRecommendation.textContent = strategy.recommendation;
}

function showError(message) {
  fields.insightCount.textContent = "Action needed";
  fields.insightList.innerHTML = `
    <article class="insight-item high">
      <strong>Analysis issue</strong>
      <p>${message}</p>
    </article>
  `;
}

function setBusy(isBusy) {
  analyzeButton.disabled = isBusy;
  sampleButton.disabled = isBusy;
  analyzeButton.textContent = isBusy ? "Analyzing" : "Analyze";
}

function formatNumber(value) {
  return Number(value).toFixed(2);
}

// Export functionality
function exportAnalysisReport(data) {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  const filename = `aiapexiq-report-${data.session.session_id}-${timestamp}.json`;
  
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

function exportAnalysisText(data) {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  const filename = `aiapexiq-report-${data.session.session_id}-${timestamp}.txt`;
  
  let report = `AIApexIQ Analysis Report\n`;
  report += `Generated: ${new Date().toLocaleString()}\n`;
  report += `${'='.repeat(60)}\n\n`;
  
  // Session Summary
  report += `SESSION SUMMARY\n`;
  report += `Session ID: ${data.session.session_id}\n`;
  report += `Total Laps: ${data.session.total_laps}\n`;
  report += `Fastest Lap: Lap ${data.session.fastest_lap_number} (${formatNumber(data.session.fastest_lap_seconds)}s)\n\n`;
  
  // Lap Times
  report += `LAP TIMES\n`;
  report += `${'='.repeat(60)}\n`;
  data.session.laps.forEach(lap => {
    const marker = lap.lap_number === data.session.fastest_lap_number ? ' *' : '';
    report += `Lap ${lap.lap_number}${marker}: ${formatNumber(lap.duration_seconds)}s | `;
    report += `Avg Speed: ${formatNumber(lap.average_speed_kmh)} km/h | `;
    report += `Fuel Used: ${formatNumber(lap.fuel_used_liters)}L\n`;
  });
  report += `\n* = Fastest Lap\n\n`;
  
  // Driving Insights
  report += `DRIVING INSIGHTS\n`;
  report += `${'='.repeat(60)}\n`;
  if (data.driving_insights.length === 0) {
    report += `No major driving insights detected.\n\n`;
  } else {
    data.driving_insights.forEach((insight, index) => {
      report += `${index + 1}. [${insight.severity.toUpperCase()}] ${insight.insight_type.replace(/_/g, ' ').toUpperCase()}\n`;
      report += `   ${insight.message}\n`;
      report += `   Estimated time loss: ${formatNumber(insight.time_loss_estimate_seconds)}s\n\n`;
    });
  }
  
  // Fuel Strategy
  report += `FUEL STRATEGY\n`;
  report += `${'='.repeat(60)}\n`;
  const fuel = data.fuel_strategy;
  report += `Average Fuel Per Lap: ${formatNumber(fuel.average_fuel_per_lap)}L\n`;
  report += `Current Fuel: ${formatNumber(fuel.current_fuel_liters)}L\n`;
  report += `Estimated Laps Remaining: ${formatNumber(fuel.estimated_laps_remaining)}\n`;
  report += `Target Race Laps: ${fuel.target_race_laps}\n`;
  report += `Laps to Finish: ${fuel.laps_to_finish}\n`;
  report += `Fuel Needed to Finish: ${formatNumber(fuel.fuel_needed_to_finish_liters)}L\n`;
  report += `Safety Margin: ${formatNumber(fuel.safety_margin_liters)}L\n`;
  report += `Status: ${fuel.status}\n\n`;
  report += `RECOMMENDATION:\n${fuel.recommendation}\n\n`;
  
  report += `${'='.repeat(60)}\n`;
  report += `End of Report\n`;
  
  const blob = new Blob([report], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

// Store latest analysis data
let latestAnalysisData = null;
