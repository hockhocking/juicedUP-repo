/* AI Periodic Table Explorer (03.GENAI / BIB-710.PT72) client controller */

(function () {
  "use strict";

  const API_URL = "/api/v1/mcp/periodic-table-ai";
  const state = {
    elementsBySymbol: {},
    staged: [],
    hh050Cleared: false,
  };

  const els = {
    themeBtn: document.getElementById("theme-toggle-btn"),
    hh050Toggle: document.getElementById("hh050-clearance-toggle"),
    hh050Pill: document.getElementById("hh050-pill-label"),
    hh050Stat: document.getElementById("stat-hh050-state"),
    stagedCount: document.getElementById("stat-staged-count"),
    stagedChips: document.getElementById("staged-chips"),
    gateAlert: document.getElementById("gate-alert"),
    clearBtn: document.getElementById("clear-stack-btn"),
    dispatchBtn: document.getElementById("dispatch-fastmcp-btn"),
    intentInput: document.getElementById("stack-intent-input"),
    diagnosticsPanel: document.getElementById("diagnostics-panel"),
    dispatchWrap: document.getElementById("dispatch-result-wrap"),
    dispatchBadge: document.getElementById("dispatch-status-badge"),
    dispatchJson: document.getElementById("dispatch-result-json"),
    searchInput: document.getElementById("element-search"),
    blockFilter: document.getElementById("block-filter"),
    familyFilter: document.getElementById("family-filter"),
    inspectorTitle: document.getElementById("inspector-title"),
    inspectorSummary: document.getElementById("inspector-summary"),
    inspectorBadge: document.getElementById("inspector-gate-badge"),
    inspectorMeta: document.getElementById("inspector-meta"),
    tiles: Array.from(document.querySelectorAll(".pt-tile")),
  };

  function toggleTheme() {
    const current = document.documentElement.dataset.theme;
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    const meta = document.querySelector('meta[name="color-scheme"]');
    if (meta) meta.content = next;
    try {
      localStorage.setItem("color-scheme", next);
      localStorage.setItem("ejesse_theme", next);
    } catch (_) {}
  }

  function showGateAlert(message) {
    if (!els.gateAlert) return;
    if (!message) {
      els.gateAlert.classList.add("hidden");
      els.gateAlert.textContent = "";
      return;
    }
    els.gateAlert.textContent = message;
    els.gateAlert.classList.remove("hidden");
  }

  function renderInspector(symbol) {
    const item = state.elementsBySymbol[symbol];
    if (!item || !els.inspectorTitle) return;
    els.inspectorTitle.textContent = `${item.symbol} — ${item.name}`;
    els.inspectorSummary.textContent = item.summary;
    els.inspectorBadge.textContent = `${item.governance_gate}${item.requires_hh050 ? " · HH050" : ""}`;

    const rows = [
      ["Complexity Row", item.row_label],
      ["Functional Family", item.family_label],
      ["Orbital Block", item.block],
      ["HustleHack Anchor", item.anchor_card],
      ["Ecosystem Tier", item.tier],
      ["Antigravity Model", item.model],
    ];
    els.inspectorMeta.innerHTML = rows
      .map(
        ([k, v]) =>
          `<div><dt>${k}</dt><dd>${String(v).replace(/</g, "&lt;")}</dd></div>`
      )
      .join("");
    els.inspectorMeta.classList.remove("hidden");
  }

  function renderStaged() {
    if (els.stagedCount) {
      els.stagedCount.textContent = String(state.staged.length);
    }

    els.tiles.forEach((tile) => {
      const sym = tile.dataset.symbol;
      const isStaged = state.staged.includes(sym);
      tile.classList.toggle("staged", isStaged);
      tile.setAttribute("aria-pressed", isStaged ? "true" : "false");
    });

    if (!els.stagedChips) return;
    if (!state.staged.length) {
      els.stagedChips.innerHTML =
        '<span class="empty-hint">Click any element in the 4×5 matrix to stage it.</span>';
      if (els.diagnosticsPanel) {
        els.diagnosticsPanel.classList.add("hidden");
        els.diagnosticsPanel.innerHTML = "";
      }
      return;
    }

    els.stagedChips.innerHTML = "";
    state.staged.forEach((sym) => {
      const item = state.elementsBySymbol[sym];
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = `staged-chip${item && item.requires_hh050 ? " f-block" : ""}`;
      chip.textContent = `${sym} ×`;
      chip.title = `Remove ${sym} from staged stack`;
      chip.addEventListener("click", () => {
        state.staged = state.staged.filter((s) => s !== sym);
        showGateAlert("");
        renderStaged();
      });
      els.stagedChips.appendChild(chip);
    });

    renderLocalDiagnostics();
  }

  function renderLocalDiagnostics() {
    if (!els.diagnosticsPanel) return;
    const set = new Set(state.staged);
    const notes = [];

    const stagedF = state.staged.filter(
      (sym) => state.elementsBySymbol[sym] && state.elementsBySymbol[sym].requires_hh050
    );
    if (stagedF.length && !state.hh050Cleared) {
      notes.push({
        level: "error",
        text: `HH050 Gate LOCKED: f-Block elements (${stagedF.join(", ")}) cannot be dispatched until HH050 is cleared.`,
      });
    }
    if ((set.has("AG") || set.has("MA")) && !(set.has("GR") && set.has("RT"))) {
      notes.push({
        level: "warning",
        text: "Unguarded Agent Gap: Agents (AG) / Multi-agent Systems (MA) should pair with Guardrails (GR) and Red Teaming (RT).",
      });
    }
    if (set.has("RG") && !(set.has("IN") || set.has("GR"))) {
      notes.push({
        level: "warning",
        text: "RAG Validation Deficit: Pair RAG (RG) with Interpretability (IN) or Guardrails (GR) before Tier 4 promotion.",
      });
    }

    if (!notes.length) {
      els.diagnosticsPanel.classList.add("hidden");
      els.diagnosticsPanel.innerHTML = "";
      return;
    }

    els.diagnosticsPanel.innerHTML = notes
      .map(
        (n) =>
          `<div class="diag-item${n.level === "error" ? " error" : ""}">${n.text}</div>`
      )
      .join("");
    els.diagnosticsPanel.classList.remove("hidden");
  }

  function updateHh050Ui() {
    const cleared = Boolean(state.hh050Cleared);
    if (els.hh050Toggle) {
      els.hh050Toggle.checked = cleared;
      const wrapper = els.hh050Toggle.closest(".hh050-toggle");
      if (wrapper) wrapper.classList.toggle("cleared", cleared);
    }
    if (els.hh050Pill) {
      els.hh050Pill.textContent = cleared
        ? "HH050 Gate: CLEARED"
        : "HH050 Gate: LOCKED";
    }
    if (els.hh050Stat) {
      els.hh050Stat.textContent = cleared ? "CLEARED" : "LOCKED";
      els.hh050Stat.classList.toggle("gate-cleared-text", cleared);
      els.hh050Stat.classList.toggle("gate-locked-text", !cleared);
    }
    renderLocalDiagnostics();
  }

  function toggleElement(symbol) {
    renderInspector(symbol);
    const tile = els.tiles.find((t) => t.dataset.symbol === symbol);
    const requiresHh050 = tile && tile.dataset.requiresHh050 === "true";

    if (state.staged.includes(symbol)) {
      state.staged = state.staged.filter((s) => s !== symbol);
      showGateAlert("");
      renderStaged();
      return;
    }

    if (requiresHh050 && !state.hh050Cleared) {
      showGateAlert(
        `HH050 Gate LOCKED — cannot stage f-Block element ${symbol} until HH050 clearance is enabled.`
      );
      return;
    }

    showGateAlert("");
    state.staged.push(symbol);
    renderStaged();
  }

  function applyFilters() {
    const q = (els.searchInput ? els.searchInput.value : "").trim().toLowerCase();
    const block = els.blockFilter ? els.blockFilter.value : "";
    const family = els.familyFilter ? els.familyFilter.value : "";

    els.tiles.forEach((tile) => {
      const haystack = `${tile.dataset.symbol} ${tile.dataset.name} ${tile.dataset.card} ${tile.dataset.model}`.toLowerCase();
      const matchQuery = !q || haystack.includes(q);
      const matchBlock = !block || tile.dataset.block === block;
      const matchFamily = !family || tile.dataset.family === family;
      tile.classList.toggle("filtered-out", !(matchQuery && matchBlock && matchFamily));
    });
  }

  async function dispatchFastMcp() {
    if (!state.staged.length) {
      showGateAlert("Stage at least one AI Periodic Table element before dispatching to FastMCP.");
      return;
    }

    showGateAlert("");
    if (els.dispatchBtn) els.dispatchBtn.disabled = true;
    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          elements: state.staged,
          hh050_cleared: state.hh050Cleared,
          intent: (els.intentInput && els.intentInput.value.trim()) || "compile-skill-stack-plan",
          target_ecosystem: "ejesse.com",
        }),
      });
      const data = await res.json();
      if (els.dispatchWrap && els.dispatchBadge && els.dispatchJson) {
        els.dispatchWrap.classList.remove("hidden");
        const statusText = data.status || `HTTP_${res.status}`;
        els.dispatchBadge.textContent = statusText;
        els.dispatchBadge.classList.toggle("ok", res.ok);
        els.dispatchBadge.classList.toggle("error", !res.ok);
        els.dispatchJson.textContent = JSON.stringify(data, null, 2);
      }
      if (!res.ok && data.message) {
        showGateAlert(data.message);
      }
    } catch (err) {
      showGateAlert(`FastMCP dispatch error: ${err.message || err}`);
    } finally {
      if (els.dispatchBtn) els.dispatchBtn.disabled = false;
    }
  }

  async function init() {
    if (els.themeBtn) els.themeBtn.addEventListener("click", toggleTheme);

    if (els.hh050Toggle) {
      els.hh050Toggle.addEventListener("change", () => {
        state.hh050Cleared = els.hh050Toggle.checked;
        showGateAlert("");
        updateHh050Ui();
      });
    }

    if (els.clearBtn) {
      els.clearBtn.addEventListener("click", () => {
        state.staged = [];
        showGateAlert("");
        if (els.dispatchWrap) els.dispatchWrap.classList.add("hidden");
        renderStaged();
      });
    }

    if (els.dispatchBtn) {
      els.dispatchBtn.addEventListener("click", dispatchFastMcp);
    }

    if (els.searchInput) els.searchInput.addEventListener("input", applyFilters);
    if (els.blockFilter) els.blockFilter.addEventListener("change", applyFilters);
    if (els.familyFilter) els.familyFilter.addEventListener("change", applyFilters);

    els.tiles.forEach((tile) => {
      tile.addEventListener("click", () => toggleElement(tile.dataset.symbol));
    });

    try {
      const res = await fetch(API_URL);
      if (res.ok) {
        const catalog = await res.json();
        (catalog.elements || []).forEach((el) => {
          state.elementsBySymbol[el.symbol] = el;
        });
      }
    } catch (_) {
      // Fallback: tile dataset attributes remain functional even offline.
    }

    updateHh050Ui();
    renderStaged();
  }

  init();
})();
