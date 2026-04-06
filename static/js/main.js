/* ═══════════════════════════════════════════
   StatStriker — main.js
   All frontend logic for 4-tab dashboard
═══════════════════════════════════════════ */

"use strict";

// ─────────────────────────────────────────
//  Utility
// ─────────────────────────────────────────
const $ = id => document.getElementById(id);
const show = el => el?.classList.remove("d-none");
const hide = el => el?.classList.add("d-none");

function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  return d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function animateBars() {
  setTimeout(() => {
    document.querySelectorAll("[data-bar-target]").forEach(el => {
      el.style.width = el.dataset.barTarget + "%";
    });
  }, 80);
}

async function fetchJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

// ─────────────────────────────────────────
//  Tab navigation
// ─────────────────────────────────────────
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(p => p.classList.add("d-none"));
    btn.classList.add("active");
    const pane = $(`tab-${btn.dataset.tab}`);
    pane?.classList.remove("d-none");

    // Lazy-load each tab's data on first click
    if (btn.dataset.tab === "upcoming" && !window._upcomingLoaded) loadUpcoming();
    if (btn.dataset.tab === "live" && !window._liveLoaded) loadLive();
  });
});

// ─────────────────────────────────────────
//  TAB 1 — UPCOMING MATCHES
// ─────────────────────────────────────────
async function loadUpcoming() {
  window._upcomingLoaded = true;
  const loading = $("upcoming-loading");
  const errEl   = $("upcoming-error");
  const list    = $("upcoming-list");
  show(loading); hide(errEl); list.innerHTML = "";

  try {
    const res = await fetchJSON("/api/upcoming");
    hide(loading);
    if (res.status !== "ok" || !res.data?.length) {
      errEl.textContent = "No upcoming fixtures found. The API may be rate-limited.";
      show(errEl); return;
    }
    res.data.forEach(fix => {
      list.insertAdjacentHTML("beforeend", renderFixture(fix));
    });
    animateBars();
  } catch (e) {
    hide(loading);
    errEl.textContent = `Failed to load fixtures: ${e.message}`;
    show(errEl);
  }
}

function renderFixture(f) {
  const pred   = f.prediction;
  const homeF  = (f.home_form || []).map(r => `<span class="form-pill form-${r}">${r}</span>`).join("");
  const awayF  = (f.away_form || []).map(r => `<span class="form-pill form-${r}">${r}</span>`).join("");
  const homeAbs = (f.key_absences?.home || []);
  const awayAbs = (f.key_absences?.away || []);

  const absenceRows = (arr) => arr.length
    ? arr.map(a => `
        <div class="absence-item">
          <span>${a.player || "Unknown"}</span>
          <span class="absence-reason ${a.reason === "Suspension" ? "suspension" : "injury"}">${a.reason || "Injury"}</span>
        </div>`).join("")
    : `<div class="no-absences">No known absences</div>`;

  return `
  <div class="fixture-card">
    <div class="fixture-header">
      <span class="fixture-round">${f.round || ""}</span>
      <div class="text-end">
        <div class="fixture-date">${formatDate(f.date)}</div>
        <div class="fixture-venue">${f.venue || ""}</div>
      </div>
    </div>

    <div class="fixture-teams">
      <div class="fixture-team">
        <img src="${f.home_logo || ""}" alt="${f.home_team}" class="team-logo" onerror="this.style.display='none'"/>
        <div class="team-name">${f.home_team}</div>
      </div>
      <div class="fixture-vs">
        <span class="vs-text">VS</span>
      </div>
      <div class="fixture-team right">
        <img src="${f.away_logo || ""}" alt="${f.away_team}" class="team-logo" onerror="this.style.display='none'"/>
        <div class="team-name">${f.away_team}</div>
      </div>
    </div>

    <div class="fixture-body">

      <!-- Form -->
      <div class="row g-3 mb-3">
        <div class="col-6">
          <div class="form-row">
            <span class="form-lbl">Form</span>${homeF || '<span class="form-lbl">No data</span>'}
          </div>
        </div>
        <div class="col-6 text-end">
          <div class="form-row justify-content-end">
            ${awayF || '<span class="form-lbl">No data</span>'}<span class="form-lbl">Form</span>
          </div>
        </div>
      </div>

      <!-- Prediction bars -->
      <div class="card-clbl">Prediction</div>
      <div class="pred-section">
        <div class="pred-row">
          <span class="pred-label">${f.home_team.split(" ").slice(-1)[0]}</span>
          <div class="pred-track"><div class="pred-bar bar-home" data-bar-target="${pred.home_win}" style="width:0%"></div></div>
          <span class="pred-pct" style="color:var(--orange)">${pred.home_win}%</span>
        </div>
        <div class="pred-row">
          <span class="pred-label">Draw</span>
          <div class="pred-track"><div class="pred-bar bar-draw" data-bar-target="${pred.draw}" style="width:0%"></div></div>
          <span class="pred-pct" style="color:var(--muted2)">${pred.draw}%</span>
        </div>
        <div class="pred-row">
          <span class="pred-label">${f.away_team.split(" ").slice(-1)[0]}</span>
          <div class="pred-track"><div class="pred-bar bar-away" data-bar-target="${pred.away_win}" style="width:0%"></div></div>
          <span class="pred-pct" style="color:var(--blue)">${pred.away_win}%</span>
        </div>
      </div>

      <!-- Style narrative -->
      <div class="style-narrative">
        <div class="style-title">Tactical Analysis</div>
        ${pred.style_narrative || ""}
        ${pred.form_note ? `<div class="mt-1" style="color:var(--muted2)">${pred.form_note}</div>` : ""}
      </div>

      <!-- Key Absences -->
      <div class="card-clbl mt-3">Key Absences</div>
      <div class="absences-row">
        <div class="absences-box">
          <div class="absences-title">${f.home_team}</div>
          ${absenceRows(homeAbs)}
        </div>
        <div class="absences-box">
          <div class="absences-title">${f.away_team}</div>
          ${absenceRows(awayAbs)}
        </div>
      </div>

    </div>
  </div>`;
}

// ─────────────────────────────────────────
//  TAB 2 — PLAYER COMPARISON
// ─────────────────────────────────────────
let _searchTimers = {};

function setupSearch(inputId, resultsId, hiddenId, selectedId, playerNum) {
  const input   = $(inputId);
  const results = $(resultsId);
  const hidden  = $(hiddenId);
  const selEl   = $(selectedId);

  input.addEventListener("input", () => {
    const q = input.value.trim();
    clearTimeout(_searchTimers[playerNum]);
    if (q.length < 2) { hide(results); return; }
    _searchTimers[playerNum] = setTimeout(() => searchPlayers(q, results, hidden, input, selEl), 380);
  });

  document.addEventListener("click", e => {
    if (!input.contains(e.target) && !results.contains(e.target)) hide(results);
  });
}

async function searchPlayers(query, resultsEl, hiddenEl, inputEl, selEl) {
  try {
    const res = await fetchJSON(`/api/players/search?name=${encodeURIComponent(query)}`);
    if (!res.data?.length) { hide(resultsEl); return; }
    resultsEl.innerHTML = res.data.slice(0, 8).map(p => `
      <div class="search-item" data-id="${p.id}" data-name="${p.name}" data-photo="${p.photo || ""}">
        <img src="${p.photo || ""}" alt="${p.name}" onerror="this.style.display='none'"/>
        <div>
          <div class="search-item-name">${p.name}</div>
          <div class="search-item-sub">${p.team || ""} · ${p.position || ""}</div>
        </div>
      </div>`).join("");
    show(resultsEl);

    resultsEl.querySelectorAll(".search-item").forEach(item => {
      item.addEventListener("click", () => {
        hiddenEl.value = item.dataset.id;
        inputEl.value  = item.dataset.name;
        selEl.innerHTML = `<img src="${item.dataset.photo}" onerror="this.style.display='none'"/> ${item.dataset.name}`;
        show(selEl);
        hide(resultsEl);
      });
    });
  } catch (e) {
    hide(resultsEl);
  }
}

// Wire up both comparison search fields
setupSearch("cmp-p1-search", "cmp-p1-results", "cmp-p1-id", "cmp-p1-selected", 1);
setupSearch("cmp-p2-search", "cmp-p2-results", "cmp-p2-id", "cmp-p2-selected", 2);

$("cmp-run").addEventListener("click", async () => {
  const p1 = $("cmp-p1-id").value;
  const p2 = $("cmp-p2-id").value;
  const s1 = $("cmp-s1").value;
  const s2 = $("cmp-s2").value;
  if (!p1 || !p2) { alert("Please select both players."); return; }

  const loading = $("compare-loading");
  const errEl   = $("compare-error");
  const result  = $("compare-result");
  show(loading); hide(errEl); result.innerHTML = "";

  try {
    const res = await fetchJSON(`/api/compare?p1=${p1}&s1=${s1}&p2=${p2}&s2=${s2}`);
    hide(loading);
    if (res.status !== "ok") { errEl.textContent = res.message; show(errEl); return; }
    result.innerHTML = renderComparison(res.player1, res.player2);
  } catch (e) {
    hide(loading);
    errEl.textContent = `Comparison failed: ${e.message}`;
    show(errEl);
  }
});

function renderComparison(p1, p2) {
  const stats = [
    { key: "goals",              label: "Goals",              higher: true  },
    { key: "assists",            label: "Assists",            higher: true  },
    { key: "xG",                 label: "xG",                 higher: true  },
    { key: "appearances",        label: "Appearances",        higher: false },
    { key: "minutes",            label: "Minutes",            higher: false },
    { key: "shots_on_target",    label: "Shots on Target",    higher: true  },
    { key: "pass_accuracy",      label: "Pass Accuracy %",    higher: true  },
    { key: "key_passes",         label: "Key Passes",         higher: true  },
    { key: "big_chances_created",label: "Big Chances Created",higher: true  },
    { key: "dribbles_success",   label: "Dribbles Success",   higher: true  },
    { key: "rating",             label: "Rating",             higher: true  },
  ];

  const rows = stats.map(s => {
    const v1 = parseFloat(p1[s.key]) || 0;
    const v2 = parseFloat(p2[s.key]) || 0;
    const w1 = s.higher ? v1 > v2 : v1 < v2;
    const w2 = s.higher ? v2 > v1 : v2 < v1;
    return `
      <tr>
        <td class="${w1 ? "winner" : ""}">${v1 || "—"}</td>
        <td style="text-align:center;color:var(--muted);font-size:11px;font-family:'JetBrains Mono',monospace">${s.label}</td>
        <td class="${w2 ? "winner" : ""}" style="text-align:right">${v2 || "—"}</td>
      </tr>`;
  }).join("");

  const seasonLabel = s => ({ "2024": "2024/25", "2023": "2023/24", "2022": "2022/23", "2021": "2021/22" }[s] || s);

  return `
  <div class="compare-grid">
    <div class="compare-card">
      <div class="compare-player-header">
        <img src="${p1.photo || ""}" onerror="this.style.display='none'"/>
        <div>
          <div class="cp-name">${p1.name}</div>
          <div class="cp-team">${p1.team || ""}</div>
          <div class="cp-season">${seasonLabel(p1.season)}</div>
        </div>
      </div>
      <table class="stat-table">
        ${stats.map(s => {
          const v = parseFloat(p1[s.key]) || 0;
          const v2 = parseFloat(p2[s.key]) || 0;
          const w = s.higher ? v > v2 : v < v2;
          return `<tr><td>${s.label}</td><td class="${w ? "winner" : ""}">${v || "—"}</td></tr>`;
        }).join("")}
      </table>
    </div>
    <div class="compare-card">
      <div class="compare-player-header">
        <img src="${p2.photo || ""}" onerror="this.style.display='none'"/>
        <div>
          <div class="cp-name">${p2.name}</div>
          <div class="cp-team">${p2.team || ""}</div>
          <div class="cp-season">${seasonLabel(p2.season)}</div>
        </div>
      </div>
      <table class="stat-table">
        ${stats.map(s => {
          const v = parseFloat(p2[s.key]) || 0;
          const v1 = parseFloat(p1[s.key]) || 0;
          const w = s.higher ? v > v1 : v < v1;
          return `<tr><td>${s.label}</td><td class="${w ? "winner" : ""}">${v || "—"}</td></tr>`;
        }).join("")}
      </table>
    </div>
  </div>`;
}

// ─────────────────────────────────────────
//  TAB 3 — PLAYER STATS
// ─────────────────────────────────────────
setupSearch("stats-search", "stats-search-results", "stats-player-id", "stats-selected-placeholder", 3);

// Hidden placeholder for stats tab (re-use same helper, no visible selected div needed)
function setupStatsSearch() {
  const input   = $("stats-search");
  const results = $("stats-search-results");
  const hidden  = $("stats-player-id");

  input.addEventListener("input", () => {
    const q = input.value.trim();
    clearTimeout(_searchTimers[3]);
    if (q.length < 2) { hide(results); return; }
    _searchTimers[3] = setTimeout(async () => {
      try {
        const res = await fetchJSON(`/api/players/search?name=${encodeURIComponent(q)}`);
        if (!res.data?.length) { hide(results); return; }
        results.innerHTML = res.data.slice(0, 8).map(p => `
          <div class="search-item" data-id="${p.id}" data-name="${p.name}" data-photo="${p.photo || ""}">
            <img src="${p.photo || ""}" onerror="this.style.display='none'"/>
            <div>
              <div class="search-item-name">${p.name}</div>
              <div class="search-item-sub">${p.team || ""} · ${p.position || ""}</div>
            </div>
          </div>`).join("");
        show(results);
        results.querySelectorAll(".search-item").forEach(item => {
          item.addEventListener("click", () => {
            hidden.value  = item.dataset.id;
            input.value   = item.dataset.name;
            hide(results);
          });
        });
      } catch { hide(results); }
    }, 380);
  });
  document.addEventListener("click", e => {
    if (!input.contains(e.target) && !results.contains(e.target)) hide(results);
  });
}
setupStatsSearch();

$("stats-run").addEventListener("click", async () => {
  const pid    = $("stats-player-id").value;
  const season = $("stats-season").value;
  if (!pid) { alert("Please search and select a player."); return; }

  const loading = $("stats-loading");
  const errEl   = $("stats-error");
  const result  = $("stats-result");
  show(loading); hide(errEl); result.innerHTML = "";

  try {
    const res = await fetchJSON(`/api/players/${pid}/stats?season=${season}`);
    hide(loading);
    if (res.status !== "ok") { errEl.textContent = res.message; show(errEl); return; }
    result.innerHTML = renderPlayerProfile(res.data, season);
    animateBars();
  } catch (e) {
    hide(loading);
    errEl.textContent = `Failed to load stats: ${e.message}`;
    show(errEl);
  }
});

function renderPlayerProfile(data, season) {
  const p  = data.player;
  const s  = data.stats;
  const seasonLabel = { "2024": "2024/25", "2023": "2023/24", "2022": "2022/23" }[season] || season;

  const bars = [
    { label: "Goals",          val: s.goals,           max: 40 },
    { label: "Assists",        val: s.assists,          max: 25 },
    { label: "Pass Accuracy",  val: s.pass_accuracy,    max: 100, sfx: "%" },
    { label: "Shots on Target",val: s.shots_on_target,  max: 80 },
    { label: "Key Passes",     val: s.key_passes,       max: 100 },
    { label: "Dribbles Won",   val: s.dribbles_success, max: 100 },
  ].map(b => {
    const pct = Math.min(100, Math.round(((b.val || 0) / b.max) * 100));
    return `<div class="sb-row">
      <span class="sb-label">${b.label}</span>
      <div class="sb-track"><div class="sb-fill" data-bar-target="${pct}" style="width:0%"></div></div>
      <span class="sb-val">${b.val ?? "—"}${b.sfx || ""}</span>
    </div>`;
  }).join("");

  return `
  <div class="stats-profile">
    <div class="profile-hero">
      <img src="${p.photo || ""}" class="profile-photo" onerror="this.style.display='none'" alt="${p.name}"/>
      <div>
        <div class="profile-name">${p.name}</div>
        <div class="profile-meta">${p.nationality || ""} · ${p.age || ""} yrs · ${p.height || ""}</div>
        <div class="profile-badges">
          <span class="badge-tag badge-pos">${s.position || "—"}</span>
          <span class="badge-tag badge-nat">${p.nationality || "—"}</span>
          <span class="badge-tag badge-team">${data.team || "—"}</span>
          <span class="badge-tag" style="background:var(--orange-glow);color:var(--orange);border:1px solid rgba(255,106,0,.2)">${seasonLabel}</span>
        </div>
      </div>
      <div class="profile-rating">
        <div class="rating-num">${parseFloat(s.rating || 0).toFixed(1)}</div>
        <div class="rating-lbl">Avg Rating</div>
      </div>
    </div>

    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi-val">${s.appearances ?? "—"}</div><div class="kpi-lbl">Apps</div></div>
      <div class="kpi-box"><div class="kpi-val">${s.goals ?? "—"}</div><div class="kpi-lbl">Goals</div></div>
      <div class="kpi-box"><div class="kpi-val">${s.assists ?? "—"}</div><div class="kpi-lbl">Assists</div></div>
      <div class="kpi-box"><div class="kpi-val">${(s.goals||0) + (s.assists||0)}</div><div class="kpi-lbl">G+A</div></div>
      <div class="kpi-box"><div class="kpi-val">${s.xG ?? "—"}</div><div class="kpi-lbl">xG</div></div>
      <div class="kpi-box"><div class="kpi-val" style="color:var(--gold)">${s.yellow_cards ?? "—"}</div><div class="kpi-lbl">Yellows</div></div>
      <div class="kpi-box"><div class="kpi-val" style="color:var(--red)">${s.red_cards ?? "—"}</div><div class="kpi-lbl">Reds</div></div>
      <div class="kpi-box"><div class="kpi-val">${s.minutes ?? "—"}</div><div class="kpi-lbl">Minutes</div></div>
    </div>

    <div class="stat-bars">${bars}</div>
  </div>`;
}

// ─────────────────────────────────────────
//  TAB 4 — LIVE SCORERS
// ─────────────────────────────────────────
let _liveTimer   = null;
let _liveCountdown = 60;

async function loadLive() {
  window._liveLoaded = true;
  const loading   = $("live-loading");
  const errEl     = $("live-error");
  const list      = $("live-list");
  const gwLabel   = $("live-gw-label");
  const topSection = $("live-topscorers-section");
  show(loading); hide(errEl);
  list.innerHTML = ""; topSection.innerHTML = "";
  gwLabel.classList.add("d-none");

  try {
    const [liveRes, scorersRes] = await Promise.all([
      fetchJSON("/api/live"),
      fetchJSON("/api/topscorers"),
    ]);
    hide(loading);

    if (liveRes.status === "ok") {
      gwLabel.textContent = `GAMEWEEK ${liveRes.gameweek || "—"} · ${liveRes.match_count} matches`;
      gwLabel.classList.remove("d-none");
      if (!liveRes.data?.length) {
        list.innerHTML = `<div class="error-state" style="color:var(--muted2)">No matches found for this gameweek.</div>`;
      } else {
        liveRes.data.forEach(m => {
          list.insertAdjacentHTML("beforeend", renderLiveMatch(m));
        });
      }
    }

    if (scorersRes.status === "ok" && scorersRes.data?.length) {
      topSection.innerHTML = renderTopScorers(scorersRes.data);
    }

    // Start countdown
    startRefreshTimer();

  } catch (e) {
    hide(loading);
    errEl.textContent = `Failed to load live data: ${e.message}`;
    show(errEl);
  }
}

function renderLiveMatch(m) {
  const statusClass = m.status === "1H" || m.status === "2H" || m.status === "HT" || m.status === "ET"
    ? "status-live" : m.status === "FT" ? "status-ft" : "status-ns";
  const statusText  = m.status === "1H" ? `${m.elapsed}'`
    : m.status === "HT" ? "HT"
    : m.status === "2H" ? `${m.elapsed}'`
    : m.status === "FT" ? "FT" : m.status || "NS";

  const goals = (m.goal_events || []).map(g => `
    <div class="goal-event">
      <span class="goal-minute">${g.minute}'</span>
      <span class="goal-icon">⚽</span>
      <span class="goal-player">${g.player || "Unknown"}</span>
      <span class="goal-team">${g.team || ""}</span>
      ${g.detail === "Penalty" ? `<span class="badge-tag badge-pos" style="font-size:9px;padding:2px 5px">PEN</span>` : ""}
    </div>`).join("");

  return `
  <div class="live-match-card">
    <div class="live-match-header">
      <span class="live-match-round">${m.round || ""}</span>
      <span class="live-status-badge ${statusClass}">${statusText}</span>
    </div>
    <div class="live-match-body">
      <div class="live-team">
        <img src="${m.home_logo || ""}" onerror="this.style.display='none'" alt="${m.home_team}"/>
        <span class="live-team-name">${m.home_team}</span>
      </div>
      <div class="live-score">${m.home_goals ?? 0} – ${m.away_goals ?? 0}</div>
      <div class="live-team right">
        <img src="${m.away_logo || ""}" onerror="this.style.display='none'" alt="${m.away_team}"/>
        <span class="live-team-name">${m.away_team}</span>
      </div>
    </div>
    ${goals
      ? `<div class="goal-events">${goals}</div>`
      : `<div class="no-goals">No goals yet</div>`}
  </div>`;
}

function renderTopScorers(scorers) {
  const rows = scorers.slice(0, 15).map(s => `
    <div class="scorer-row">
      <div class="scorer-rank ${s.rank <= 3 ? "top" : ""}">${s.rank}</div>
      <div style="display:flex;align-items:center;gap:10px">
        <img src="${s.photo || ""}" class="scorer-photo" onerror="this.style.display='none'" alt="${s.name}"/>
        <div>
          <div class="scorer-name">${s.name}</div>
          <div class="scorer-team">${s.team || ""}</div>
        </div>
      </div>
      <div>
        <div class="scorer-goals">${s.goals}</div>
      </div>
      <div>
        <div class="scorer-gpg">${s.goals_per_game} per game</div>
        <div style="font-size:11px;color:var(--muted2);">${s.assists} ast</div>
      </div>
    </div>`).join("");

  return `
  <div class="scorers-section">
    <div class="scorers-hdr">
      <div class="card-clbl">Season 2024/25</div>
      <div class="scorers-hdr-title">Top Scorers</div>
    </div>
    ${rows}
  </div>`;
}

function startRefreshTimer() {
  clearInterval(_liveTimer);
  _liveCountdown = 60;
  updateCountdown();
  _liveTimer = setInterval(() => {
    _liveCountdown--;
    updateCountdown();
    if (_liveCountdown <= 0) {
      window._liveLoaded = false;
      loadLive();
    }
  }, 1000);
}

function updateCountdown() {
  const el = $("live-refresh-countdown");
  if (el) el.textContent = `Refreshing in ${_liveCountdown}s`;
}

$("live-refresh-btn").addEventListener("click", () => {
  window._liveLoaded = false;
  loadLive();
});

// ─────────────────────────────────────────
//  Initialise — load upcoming on page load
// ─────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  loadUpcoming();
});
