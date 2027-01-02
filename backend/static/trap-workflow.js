/* JUICED UP Ω — Event-Driven TRAP Workflow UI Controller */
(function () {
  "use strict";

  let currentRun = null;
  let activeTab = "jsonld";

  const form = document.getElementById("trap-execute-form");
  const cardInput = document.getElementById("card-ids-input");
  const channelSelect = document.getElementById("scan-channel-select");
  const gcpInput = document.getElementById("gcp-project-input");
  const triggerInput = document.getElementById("custom-trigger-input");
  const approveBtn = document.getElementById("approve-hitl-btn");
  const downloadBtn = document.getElementById("download-bundle-btn");
  const feedbackEl = document.getElementById("trap-feedback");
  const pipelineBadge = document.getElementById("pipeline-status-badge");
  const hitlBadge = document.getElementById("hitl-gate-badge");
  const inspectorMeta = document.getElementById("inspector-meta");
  const inspectorOut = document.getElementById("inspector-output");
  const themeBtn = document.getElementById("theme-toggle-btn");

  function setFeedback(msg) {
    if (!feedbackEl) return;
    feedbackEl.textContent = msg;
    feedbackEl.classList.remove("hidden");
  }

  function updateStageVisuals(run) {
    const cards = document.querySelectorAll(".stage-card");
    cards.forEach(function (card) {
      const stageNum = Number(card.getAttribute("data-stage"));
      const chip = card.querySelector("[data-stage-status]");
      if (!run) {
        card.classList.remove("active-glow");
        if (chip) {
          chip.textContent = stageNum === 6 ? "LOCKED" : "IDLE";
          chip.classList.remove("done");
        }
        return;
      }
      if (stageNum < 6) {
        card.classList.add("active-glow");
        if (chip) {
          chip.textContent = "COMPLETED";
          chip.classList.add("done");
        }
      } else {
        if (run.hitl_approved) {
          card.classList.add("active-glow");
          if (chip) {
            chip.textContent = "APPROVED";
            chip.classList.add("done");
          }
        } else {
          card.classList.remove("active-glow");
          if (chip) {
            chip.textContent = "AWAITING HITL";
            chip.classList.remove("done");
          }
        }
      }
    });
  }

  function renderReceipt(run) {
    const stage1 = run.stages.stage1_ingestion;
    const stage6 = run.stages.stage6_live_asset_gtm;
    document.getElementById("rcpt-run-id").textContent = run.run_id;
    document.getElementById("rcpt-event-id").textContent = stage1.event_id;
    document.getElementById("rcpt-preview-url").textContent = run.preview_url;
    document.getElementById("rcpt-bundle-sha").textContent = run.bundle_sha256;
    document.getElementById("rcpt-approval-sha").textContent = stage6.receipt_sha256;

    pipelineBadge.textContent = run.status;
    hitlBadge.textContent = run.hitl_approved ? "APPROVED · LIVE DRY-RUN" : "AWAITING HITL APPROVAL";
    hitlBadge.classList.toggle("status-approved", Boolean(run.hitl_approved));
    hitlBadge.classList.toggle("status-locked", !run.hitl_approved);

    approveBtn.disabled = Boolean(run.hitl_approved);
    downloadBtn.disabled = false;
  }

  function formatTabContent(run, tab) {
    if (!run) {
      return 'Ready. Click "Execute 6-Stage TRAP Pipeline" or pick a HustleHack NFC preset above.';
    }
    const s = run.stages;
    switch (tab) {
      case "jsonld":
        return JSON.stringify(s.stage2_data_plane.jsonld_semantic_matrix, null, 2);
      case "state":
        return JSON.stringify(
          {
            execution_path: s.stage3_control_plane.execution_path,
            checkpoints: s.stage3_control_plane.checkpoints,
            merged_state: s.stage3_control_plane.merged_state,
          },
          null,
          2
        );
      case "alpha":
        return JSON.stringify(s.stage4_chained_gems.gem_alpha, null, 2);
      case "beta":
        return (
          s.stage4_chained_gems.gem_beta.ddl_sql +
          "\n-- ORM & API ROUTING MATRIX --\n" +
          JSON.stringify(
            {
              orm_entities: s.stage4_chained_gems.gem_beta.orm_entities,
              api_routing_matrix: s.stage4_chained_gems.gem_beta.api_routing_matrix,
            },
            null,
            2
          )
        );
      case "omega": {
        const artifacts = s.stage4_chained_gems.gem_omega.artifacts;
        return (
          "### main.py\n" +
          artifacts["main.py"] +
          "\n### models.py\n" +
          artifacts["models.py"] +
          "\n### Dockerfile\n" +
          artifacts["Dockerfile"]
        );
      }
      case "compiler":
        return JSON.stringify(s.stage5_omega_compiler, null, 2);
      case "gtm":
        return JSON.stringify(s.stage6_live_asset_gtm, null, 2);
      default:
        return JSON.stringify(run, null, 2);
    }
  }

  function renderInspector() {
    inspectorOut.textContent = formatTabContent(currentRun, activeTab);
    if (currentRun) {
      inspectorMeta.textContent = currentRun.run_id + " · " + currentRun.asset_slug + " · " + activeTab.toUpperCase();
    }
  }

  document.querySelectorAll(".preset-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      cardInput.value = btn.getAttribute("data-preset-cards") || "HH001, HH006";
      channelSelect.value = btn.getAttribute("data-preset-channel") || "NFC_TAP";
      triggerInput.value = btn.getAttribute("data-preset-trigger") || "";
      setFeedback("Preset loaded: " + cardInput.value);
    });
  });

  document.querySelectorAll(".tab-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeTab = btn.getAttribute("data-tab") || "jsonld";
      document.querySelectorAll(".tab-btn").forEach(function (b) {
        const isCurrent = b === btn;
        b.classList.toggle("active", isCurrent);
        b.setAttribute("aria-selected", isCurrent ? "true" : "false");
      });
      renderInspector();
    });
  });

  if (form) {
    form.addEventListener("submit", async function (evt) {
      evt.preventDefault();
      const cardIds = cardInput.value
        .split(",")
        .map(function (s) { return s.trim().toUpperCase(); })
        .filter(Boolean);
      setFeedback("Executing 6-stage TRAP workflow...");
      try {
        const res = await fetch("/api/v1/trap/execute", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            card_ids: cardIds,
            scan_channel: channelSelect.value,
            custom_trigger: triggerInput.value.trim(),
            gcp_project_id: gcpInput.value.trim() || null,
            hitl_approved: false,
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          setFeedback("Error (" + res.status + "): " + (data.detail || "Execution failed"));
          return;
        }
        currentRun = data;
        updateStageVisuals(currentRun);
        renderReceipt(currentRun);
        renderInspector();
        setFeedback("Run " + currentRun.run_id + " synthesized. Awaiting HITL approval.");
      } catch (err) {
        setFeedback("Network error: " + String(err));
      }
    });
  }

  if (approveBtn) {
    approveBtn.addEventListener("click", async function () {
      if (!currentRun || currentRun.hitl_approved) return;
      setFeedback("Submitting HITL approval for " + currentRun.run_id + "...");
      try {
        const res = await fetch("/api/v1/trap/approve", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            run_id: currentRun.run_id,
            approver: "ejesse-operator",
            notes: "Approved via JUICED UP Omega Control Plane",
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          setFeedback("Approval error (" + res.status + "): " + (data.detail || "Failed"));
          return;
        }
        currentRun = data;
        updateStageVisuals(currentRun);
        renderReceipt(currentRun);
        renderInspector();
        setFeedback("HITL Gate approved -> " + currentRun.status + " (" + currentRun.preview_url + ")");
      } catch (err) {
        setFeedback("Approval network error: " + String(err));
      }
    });
  }

  if (downloadBtn) {
    downloadBtn.addEventListener("click", function () {
      if (!currentRun) return;
      const blob = new Blob([JSON.stringify(currentRun, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = currentRun.run_id.toLowerCase() + "-trap-bundle.json";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    });
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      const current = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = current;
      const meta = document.querySelector('meta[name="color-scheme"]');
      if (meta) meta.content = current;
      try {
        localStorage.setItem("color-scheme", current);
      } catch (e) {}
    });
  }
})();
