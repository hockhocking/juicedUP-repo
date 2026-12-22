/* Maypo AI Consulting Platform interactive logic (CSP strict-dynamic compliant) */
(function () {
  function esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  const themeBtn = document.getElementById("maypo-theme-btn");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      const root = document.documentElement;
      const cur = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", cur);
      try {
        localStorage.setItem("ejesse_theme", cur);
      } catch (_e) {}
    });
  }

  const verifyBtn = document.getElementById("stytch-verify-btn");
  if (verifyBtn) {
    verifyBtn.addEventListener("click", async function () {
      const input = document.getElementById("stytch-session-input");
      const out = document.getElementById("stytch-verify-output");
      const tok = input ? input.value.trim() : "";
      try {
        const res = await fetch("/api/v1/auth/verify", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_token: tok }),
        });
        const data = await res.json();
        if (data.authenticated) {
          out.textContent =
            "VERIFIED (" +
            (data.council_agent || "Operator") +
            ") · Authorized Gates: " +
            (data.authorized_gates || []).join(", ");
        } else {
          out.textContent = "Step-Up Required: " + (data.error || "Unauthenticated");
        }
      } catch (_err) {
        out.textContent = "Unable to reach /api/v1/auth/verify";
      }
    });
  }

  async function searchPrompts() {
    const qEl = document.getElementById("maypo-prompt-query");
    const grid = document.getElementById("maypo-prompt-results");
    if (!qEl || !grid) return;
    const q = encodeURIComponent(qEl.value.trim());
    const res = await fetch("/api/prompts/?limit=9" + (q ? "&q=" + q : ""));
    if (!res.ok) return;
    const body = await res.json();
    const items = body.prompts || [];
    grid.innerHTML = items
      .map(function (p) {
        return (
          '<article class="prompt-card">' +
          '<div style="display:flex;justify-content:space-between;gap:8px;font-size:0.78rem;opacity:0.8">' +
          "<code>" +
          esc(p.id) +
          "</code><span>" +
          esc(p.category) +
          " · " +
          esc(p.quality_score) +
          "/100</span></div>" +
          '<h3 style="margin:6px 0;font-size:1rem">' +
          esc(p.title) +
          "</h3>" +
          '<p style="margin:0;font-size:0.86rem;opacity:0.85">' +
          esc(p.description) +
          "</p></article>"
        );
      })
      .join("");
  }

  const searchBtn = document.getElementById("maypo-prompt-search-btn");
  if (searchBtn) searchBtn.addEventListener("click", searchPrompts);
  const queryInput = document.getElementById("maypo-prompt-query");
  if (queryInput) {
    queryInput.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") {
        ev.preventDefault();
        searchPrompts();
      }
    });
  }

  const form = document.getElementById("maypo-consult-form");
  if (form) {
    form.addEventListener("submit", async function (ev) {
      ev.preventDefault();
      const resultBox = document.getElementById("maypo-consult-result");
      const payload = {
        topic: document.getElementById("maypo-topic-input").value,
        query: document.getElementById("maypo-query-input").value,
        organization: document.getElementById("maypo-org-input").value || undefined,
        contact_email: document.getElementById("maypo-email-input").value || undefined,
      };
      const res = await fetch("/api/v1/consultations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const body = await res.json();
      resultBox.style.display = "block";
      resultBox.textContent = JSON.stringify(body, null, 2);
    });
  }
})();
