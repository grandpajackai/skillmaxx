(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = $("[data-tool=error-decoder]");
  if (!root) return;

  const dataEl = $("#ed-data");
  let DATA = { patterns: [], agents: [] };
  try { DATA = JSON.parse(dataEl ? dataEl.textContent : "{}"); } catch { DATA = { patterns: [], agents: [] }; }
  const PATTERNS = DATA.patterns || [];
  const byId = Object.fromEntries(PATTERNS.map((p) => [p.id, p]));

  const AUTH = /(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|\b403\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token|missing api key)/i;

  function classify(text) {
    const t = String(text || "");
    if (!t.trim()) return null;
    if (AUTH.test(t)) return "auth";
    if (/\bEACCES\b|permission denied/i.test(t)) return "eacces";
    if (/MODULE_NOT_FOUND|Cannot find package|Cannot find module/i.test(t)) return "module";
    if (/\bENOENT\b|command not found|executable not found|not found on PATH|FileNotFoundError|spawn \S+ ENOENT|npx: not found|uvx: not found|node: not found/i.test(t)) return "enoent";
    if (/invalid json|unexpected token|json\.parse|toml parse error|invalid toml|syntax error/i.test(t)) return "syntax";
    if (/\b404\b|\b429\b|rate limit|ENOTFOUND|ECONNREFUSED|getaddrinfo|npm err! 404|registry\.npmjs|not found in marketplace/i.test(t)) return "network";
    if (/TIMEOUT after 300s|timed out|connection timed out|no response within|MCP request timed out/i.test(t)) return "timeout";
    if (/connection closed|CONNECTION_CLOSED|handshake failed|PROBE FAIL|tools\/list failed|Transport closed|Failed to list tools|stdio/i.test(t)) return "stdio";
    return null;
  }

  function toastCopy(text, btn) {
    const done = () => {
      if (!btn) return;
      const prev = btn.textContent;
      btn.textContent = "Copied ✓";
      const toast = $(".toast");
      if (toast) {
        toast.hidden = false;
        clearTimeout(toastCopy.t);
        toastCopy.t = setTimeout(() => { toast.hidden = true; }, 1400);
      }
      setTimeout(() => { btn.textContent = prev; }, 1400);
    };
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(done).catch(done);
  }

  const input = $("#ed-input");
  const result = $("#ed-result");
  const status = $("#ed-status");
  let current = null;
  let agent = (DATA.agents && DATA.agents[0] && DATA.agents[0].id) || "claude_code";

  function setUrl(id) {
    const u = new URL(location.href);
    if (id) u.searchParams.set("pattern", id);
    else u.searchParams.delete("pattern");
    history.replaceState(null, "", u.pathname + u.search + (id ? "#" + id : ""));
  }

  function renderFixes(p) {
    const box = $("#ed-fixes");
    const steps = (p.fixes && p.fixes[agent]) || [];
    box.innerHTML = steps.map((step, i) => {
      const cmd = String(step.cmd || "");
      return `<div class="ed-fix"><p>${escapeHtml(step.text)}</p><div class="code codeblock"><code id="ed-cmd-${i}">${escapeHtml(cmd)}</code><button class="copy" type="button">Copy</button></div></div>`;
    }).join("") || `<p class="muted">No harness steps for this agent.</p>`;
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function renderExamples(p) {
    const ul = $("#ed-examples");
    const rows = p.examples || [];
    if (!rows.length) {
      ul.innerHTML = `<li class="muted">No nightly add-on matched this class in the latest run. The diagnosis still applies to pasted logs.</li>`;
      return;
    }
    ul.innerHTML = rows.map((ex) => {
      const st = ex.status === "needs_key" ? "needs_key" : "failed";
      const label = st === "needs_key" ? "Requires API key / OAuth" : "Failed";
      return `<li><a href="${escapeHtml(ex.href)}">${escapeHtml(ex.name)}</a> <span class="st ${st}">${label}</span> <span class="muted">${escapeHtml(ex.agentName)}</span><p class="muted ed-log">${escapeHtml(ex.log || "")}</p></li>`;
    }).join("");
  }

  function show(p, { updateUrl = true, fillSample = false } = {}) {
    current = p;
    if (fillSample && p.sample) input.value = p.sample;
    result.hidden = false;
    $("#ed-class").textContent = p.title;
    $("#ed-cause").textContent = p.cause;
    $$(".ed-chip").forEach((b) => b.classList.toggle("on", b.dataset.pattern === p.id));
    $$(".ed-tab").forEach((t) => t.setAttribute("aria-selected", t.dataset.agent === agent ? "true" : "false"));
    renderFixes(p);
    renderExamples(p);
    status.textContent = `Matched ${p.title}. Share this diagnosis with ?pattern=${p.id}.`;
    if (updateUrl) setUrl(p.id);
  }

  function decode({ fillSample = false, fromChip = false } = {}) {
    const text = input.value;
    let id = classify(text);
    if (!id && fromChip && current) id = current.id;
    const p = id && byId[id];
    if (!p) {
      result.hidden = true;
      status.textContent = text.trim()
        ? "No known pattern matched. Try a chip, or paste a longer log that includes the error line."
        : "Choose a chip or paste a log. Share with ?pattern=timeout and the other pattern ids.";
      $$(".ed-chip").forEach((b) => b.classList.remove("on"));
      return;
    }
    show(p, { fillSample });
  }

  $("#ed-decode").addEventListener("click", () => decode());
  $("#ed-clear").addEventListener("click", () => {
    input.value = "";
    current = null;
    result.hidden = true;
    $$(".ed-chip").forEach((b) => b.classList.remove("on"));
    status.textContent = "Choose a chip or paste a log. Share with ?pattern=timeout and the other pattern ids.";
    setUrl("");
  });
  $("#ed-share").addEventListener("click", (e) => {
    const id = (current && current.id) || classify(input.value) || "timeout";
    const url = `${location.origin}${location.pathname}?pattern=${id}`;
    toastCopy(url, e.currentTarget);
  });
  $$(".ed-chip").forEach((btn) => btn.addEventListener("click", () => {
    const p = byId[btn.dataset.pattern];
    if (!p) return;
    current = p;
    input.value = p.sample;
    show(p, { fillSample: true });
  }));
  $$(".ed-tab").forEach((tab) => tab.addEventListener("click", () => {
    agent = tab.dataset.agent;
    $$(".ed-tab").forEach((t) => t.setAttribute("aria-selected", t === tab ? "true" : "false"));
    if (current) renderFixes(current);
  }));
  input.addEventListener("input", () => {
    if (input.value.trim().length > 12) decode();
  });

  const params = new URLSearchParams(location.search);
  const hash = (location.hash || "").replace(/^#/, "");
  const start = params.get("pattern") || (byId[hash] ? hash : "");
  if (start && byId[start]) {
    current = byId[start];
    input.value = byId[start].sample;
    show(byId[start], { fillSample: true, updateUrl: true });
  }
})();
