/* Periodic Table of AI interactive validator (CSP strict-dynamic compliant) */
(function () {
  const btn = document.getElementById("aipt-validate-btn");
  if (!btn) return;
  btn.addEventListener("click", async function () {
    const raw = document.getElementById("aipt-stack-input").value || "";
    const tok = document.getElementById("aipt-stytch-token").value || "";
    const out = document.getElementById("aipt-validate-output");
    const symbols = raw
      .split(",")
      .map(function (s) {
        return s.trim().toUpperCase();
      })
      .filter(Boolean);
    const res = await fetch("/api/ai-elements/validate-stack", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symbols: symbols, session_token: tok || undefined }),
    });
    const body = await res.json();
    out.style.display = "block";
    out.textContent = JSON.stringify(body, null, 2);
  });
})();
