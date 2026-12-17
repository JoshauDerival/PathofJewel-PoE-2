const API_BASE = window.PATH_OF_JEWEL_API || "";

const EXAMPLE = `Item Class: Jewels
Rarity: Rare
Grim Bane
Ruby
--------
Item Level: 82
--------
+7% increased Maximum Life
14% increased Fire Damage
10% increased Critical Hit Chance
--------
Place into an allocated Jewel Socket on the Passive Skill Tree. Right click to remove from the Socket.`;

const $ = (id) => document.getElementById(id);

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function formatPrice(value, currency = "ex") {
  if (value === null || value === undefined) return "–";
  return `${value} ${currency}`;
}

function shortCurrency(currency) {
  return { exalted: "ex", divine: "div", chaos: "c" }[currency] || currency;
}

function similarityClass(value) {
  if (value >= 0.75) return "sim-high";
  if (value >= 0.5) return "sim-mid";
  return "sim-low";
}

async function loadStatus() {
  try {
    const response = await fetch(`${API_BASE}/`);
    const info = await response.json();
    const source = info.provider === "poe" ? `live trade, league “${info.league}”` : "sample listings (mock mode)";
    $("status").textContent = `Pricing against ${source}.`;
  } catch {
    $("status").textContent = "Cannot reach the API. Is the server running?";
  }
}

async function estimate() {
  const itemText = $("item-text").value;
  const button = $("estimate-btn");
  $("error").hidden = true;

  if (!itemText.trim()) {
    showError("Paste an item first.");
    return;
  }

  button.disabled = true;
  button.textContent = "Pricing…";
  try {
    const response = await fetch(`${API_BASE}/estimate-from-text`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ item_text: itemText }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      throw new Error(detail || `Request failed (${response.status})`);
    }
    render(data);
  } catch (error) {
    showError(error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Estimate price";
  }
}

function showError(message) {
  $("error").textContent = message;
  $("error").hidden = false;
}

function render(data) {
  const { estimate, matches, analysis, note } = data;

  $("price").textContent = formatPrice(estimate.price);
  $("recommended").textContent = formatPrice(estimate.recommended_price);
  $("range").textContent =
    estimate.listing_count > 0
      ? `${estimate.min}–${estimate.max} ex across ${estimate.listing_count} listing(s)`
      : "no comparable listings";

  $("confidence-label").textContent = estimate.confidence_label;
  const bar = $("confidence-bar");
  bar.style.width = `${Math.round(estimate.confidence * 100)}%`;
  bar.style.background =
    estimate.confidence >= 0.75 ? "var(--good)" : estimate.confidence >= 0.5 ? "var(--warn)" : "var(--bad)";

  const reasons = $("reasons");
  reasons.replaceChildren(...analysis.reasons.map((reason) => el("li", reason)));

  const query = data.debug.trade_query.query || {};
  $("jewel-head").textContent = query.type ? `Base: ${query.type}` : "Base type not recognised";

  const stats = $("stats");
  const allStats = [...analysis.matched_stats, ...analysis.unmatched_stats];
  stats.replaceChildren(
    ...allStats.map((stat) => {
      const row = el("tr", null, stat.trade_stat_id ? "" : "unmatched");
      row.append(
        el("td", stat.name),
        el("td", stat.value, "num"),
        el("td", stat.weight, "num"),
        el("td", stat.trade_stat_id || "not matched"),
      );
      return row;
    }),
  );
  if (!allStats.length) {
    const row = el("tr");
    const cell = el("td", "No modifiers found.");
    cell.colSpan = 4;
    row.append(cell);
    stats.append(row);
  }

  const rows = $("matches");
  rows.replaceChildren(
    ...matches.map((match) => {
      const row = el("tr", null, match.outlier ? "outlier" : "");
      row.title = (match.outlier ? "Outlier, ignored.\n" : "") + (match.mods || []).join("\n");
      const sim = el("span", `${Math.round(match.similarity * 100)}%`, `sim ${similarityClass(match.similarity)}`);
      const simCell = el("td");
      simCell.append(sim);
      row.append(
        el("td", formatPrice(match.price, shortCurrency(match.currency)), "num"),
        el("td", match.price_exalted ?? "?", "num"),
        simCell,
        el("td", match.item_level ?? "–", "num"),
        el("td", match.seller || "–"),
      );
      return row;
    }),
  );
  if (!matches.length) {
    const row = el("tr");
    const cell = el("td", "No listings found.");
    cell.colSpan = 5;
    row.append(cell);
    rows.append(row);
  }

  $("note").textContent = note;
  $("result").hidden = false;
}

$("estimate-btn").addEventListener("click", estimate);
$("example-btn").addEventListener("click", () => {
  $("item-text").value = EXAMPLE;
  estimate();
});
$("item-text").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) estimate();
});

loadStatus();
