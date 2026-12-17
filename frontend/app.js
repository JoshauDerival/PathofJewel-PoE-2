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

let current = null; // settings as the server last reported them
let leagues = [];
const OTHER_LEAGUE = "__other__";

async function api(path, options) {
  const response = await fetch(`${API_BASE}${path}`, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : data.detail && JSON.stringify(data.detail);
    throw new Error(detail || `Request failed (${response.status})`);
  }
  return data;
}

function setStatus(message, warn = false) {
  $("status").textContent = message;
  $("status").classList.toggle("warn", warn);
}

function describeSource() {
  return current.provider === "poe" ? `live trade, league “${current.league}”` : "sample listings (offline)";
}

async function saveSettings(changes, message) {
  try {
    current = await api("/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(changes),
    });
  } catch (error) {
    setStatus(`Could not save the setting: ${error.message}`, true);
    showSettings();
    return;
  }
  showSettings();
  setStatus(message || `Pricing against ${describeSource()}.`);
  const saved = $("saved");
  saved.hidden = false;
  clearTimeout(saveSettings.timer);
  saveSettings.timer = setTimeout(() => (saved.hidden = true), 1500);
}

function fillLeagues() {
  const select = $("set-league");
  const names = [...leagues];
  if (current.league && !names.includes(current.league)) names.push(current.league);
  select.replaceChildren(
    ...names.map((name) => {
      const option = el("option", leagues.includes(name) || !leagues.length ? name : `${name} (not listed)`);
      option.value = name;
      return option;
    }),
  );
  const other = el("option", "Other…");
  other.value = OTHER_LEAGUE;
  select.append(other);
  select.value = current.league;
}

function showSettings() {
  $("settings").classList.toggle("mock", current.provider !== "poe");
  $("set-provider").value = current.provider;
  $("set-status").value = current.listing_status;
  $("set-limit").value = current.fetch_limit;
  $("set-sessid").value = "";
  $("set-sessid").placeholder = current.poesessid_set ? "saved: type a new one, or save empty to clear" : "not set";
  $("settings-file").textContent = `Settings are saved in ${current.settings_file}`;
  fillLeagues();
}

// The softcore challenge league, which is where most listings are.
function currentChallengeLeague() {
  return leagues.find((name) => !/^(standard|hardcore)$/i.test(name) && !/^(hc|hardcore|ssf)\b/i.test(name)) || leagues[0];
}

async function loadLeagues() {
  if (current.provider !== "poe") return;
  try {
    leagues = (await api("/leagues")).leagues || [];
  } catch (error) {
    leagues = [];
    fillLeagues();
    setStatus(`Pricing against ${describeSource()}. Could not load the league list: ${error.message}`, true);
    return;
  }
  fillLeagues();
  if (!leagues.length || leagues.includes(current.league) && current.league_chosen) {
    setStatus(`Pricing against ${describeSource()}.`);
    return;
  }
  // First run, or the saved league has ended: move to the current league.
  const pick = currentChallengeLeague();
  const message = current.league_chosen
    ? `League “${current.league}” is no longer on the trade site, so switched to “${pick}”.`
    : `Using the current league, “${pick}”. Change it above at any time.`;
  await saveSettings({ league: pick }, message);
}

async function loadSettings() {
  try {
    current = await api("/settings");
  } catch {
    setStatus("Cannot reach the API. Is the server running?", true);
    return;
  }
  showSettings();
  setStatus(`Pricing against ${describeSource()}.`);
  await loadLeagues();
}

$("set-provider").addEventListener("change", async (event) => {
  await saveSettings({ provider: event.target.value });
  await loadLeagues();
});
$("set-league").addEventListener("change", (event) => {
  let league = event.target.value;
  if (league === OTHER_LEAGUE) {
    league = (prompt("League name, exactly as the trade site shows it:", current.league) || "").trim();
    if (!league) {
      event.target.value = current.league;
      return;
    }
  }
  saveSettings({ league });
});
$("set-status").addEventListener("change", (event) => saveSettings({ listing_status: event.target.value }));
$("set-limit").addEventListener("change", (event) => {
  const value = Math.max(1, Math.min(50, parseInt(event.target.value, 10) || current.fetch_limit));
  saveSettings({ fetch_limit: value });
});
$("save-sessid").addEventListener("click", () => saveSettings({ poesessid: $("set-sessid").value.trim() }));
$("refresh-leagues").addEventListener("click", loadLeagues);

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

loadSettings();
