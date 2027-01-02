(() => {
  const root = document.querySelector("[data-security-hub]");
  if (!root) return;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const BASE = window.SMX_BASE || "";
  const SITE = "https://skillmaxx.gilventures.ai";
  const AGENTS = [
    { id: "claude_code", name: "Claude Code" },
    { id: "codex", name: "Codex" },
    { id: "grok_build", name: "Grok Build" },
    { id: "cursor", name: "Cursor" },
    { id: "pi", name: "Pi" }
  ];

  const q = $("#sec-q");
  const list = $("#sec-list");
  const countEl = $("#sec-n");
  const statusBox = $("#sec-status");
  const customBtn = $("#sec-custom");
  const scoreEl = $("#sec-score");
  const bar = $("#sec-bar");
  const fill = $("#sec-bar-fill");
  const copyBtn = $("#sec-copy");
  const mdOut = $("#sec-md");
  const checks = $$(".sec-check input[type=checkbox]");
  const total = checks.length;

  let SKILLS = [];
  let selected = null;
  let customName = "";
  let RUN_DATE = root.getAttribute("data-run-date") || "";

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function apiStatus(st) {
    if (st === "passed" || st === "tested" || st === "pass") return "passed";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "fail" || st === "broken" || st === "pending" || st === "flaky") return "failed";
    return "not_applicable";
  }

  function statusMeta(st) {
    if (st === "passed") return { label: "Pass", cls: "tested" };
    if (st === "needs_key") return { label: "Requires API key / OAuth", cls: "needs_key" };
    if (st === "failed") return { label: "Failed", cls: "failed" };
    return { label: "N/A", cls: "unknown" };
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
    (navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(text) : Promise.reject()).then(done).catch(() => {
      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      } catch (e) {}
      done();
    });
  }

  function matches(skill, needle) {
    if (!needle) return true;
    const hay = ((skill.name || "") + " " + (skill.slug || "")).toLowerCase();
    return needle.split(/\s+/).every((w) => hay.indexOf(w) !== -1);
  }

  function renderList() {
    const needle = (q.value || "").toLowerCase().trim();
    const hits = SKILLS.filter((s) => matches(s, needle)).slice(0, 12);
    countEl.textContent = SKILLS.length
      ? (needle ? hits.length + " match" + (hits.length === 1 ? "" : "es") + " in " + SKILLS.length + " catalog add-ons" : SKILLS.length + " catalog add-ons loaded")
      : "Catalog not loaded yet";
    if (!hits.length) {
      list.innerHTML = '<li class="muted">No catalog match. Use the typed name as a custom MCP server.</li>';
      customBtn.hidden = !needle;
      return;
    }
    customBtn.hidden = !needle || hits.some((s) => (s.name || "").toLowerCase() === needle || s.slug === needle);
    list.innerHTML = hits.map((s) => {
      const on = selected && selected.slug === s.slug ? " on" : "";
      return '<li><button class="sec-pick' + on + '" type="button" data-slug="' + esc(s.slug) + '"><b>' + esc(s.name) + "</b><small>" + esc(s.slug) + "</small></button></li>";
    }).join("");
  }

  function agentRows(skill) {
    if (!skill) return "";
    return AGENTS.map((a) => {
      const st = apiStatus((skill.agents || {})[a.id]);
      const meta = statusMeta(st);
      return '<span class="st ' + meta.cls + '">' + esc(a.name) + ": " + esc(meta.label) + "</span>";
    }).join("");
  }

  function renderStatus() {
    if (selected) {
      const href = selected.url && selected.url.indexOf("http") === 0 ? selected.url.replace(SITE, "") : (selected.url || ("/skills/" + selected.slug + "/"));
      statusBox.hidden = false;
      statusBox.innerHTML =
        "<h3 class=\"h3\">" + esc(selected.name) + "</h3>" +
        "<p class=\"muted\">Live SkillMaxx nightly status" + (RUN_DATE ? " · " + esc(RUN_DATE) : "") + ". Auth-gated results stay amber Requires API key / OAuth, never Failed.</p>" +
        '<div class="sec-pills">' + agentRows(selected) + "</div>" +
        '<p><a href="' + esc(href) + '">Open the SkillMaxx listing →</a></p>';
      return;
    }
    if (customName) {
      statusBox.hidden = false;
      statusBox.innerHTML =
        "<h3 class=\"h3\">" + esc(customName) + "</h3>" +
        "<p class=\"muted\">This name is not in the SkillMaxx catalog, so there is no nightly install result. Treat the checklist as a pre-install review, then <a href=\"/submit/\">submit the add-on</a> if it should be tested.</p>" +
        '<div class="sec-pills"><span class="st unknown">Unlisted · no nightly result</span></div>';
      return;
    }
    statusBox.hidden = true;
    statusBox.innerHTML = "";
  }

  function checkedItems() {
    return checks.filter((el) => el.checked).map((el) => ({
      id: el.id,
      group: el.getAttribute("data-group") || "",
      label: el.getAttribute("data-label") || el.id
    }));
  }

  function openItems() {
    return checks.filter((el) => !el.checked).map((el) => ({
      id: el.id,
      group: el.getAttribute("data-group") || "",
      label: el.getAttribute("data-label") || el.id
    }));
  }

  function updateScore() {
    const n = checks.filter((el) => el.checked).length;
    const pct = total ? Math.round(n * 100 / total) : 0;
    scoreEl.textContent = n + " / " + total + " checks · " + pct + "% ready";
    if (bar) {
      bar.setAttribute("aria-valuenow", String(n));
      bar.setAttribute("aria-valuetext", n + " of " + total + " checks complete");
    }
    if (fill) fill.style.width = pct + "%";
    mdOut.textContent = buildMarkdown();
  }

  function addonTitle() {
    if (selected) return selected.name + " (`" + selected.slug + "`)";
    if (customName) return customName + " (custom / unlisted)";
    return "No add-on selected";
  }

  function statusLines() {
    if (!selected) {
      if (customName) return ["- SkillMaxx nightly: unlisted, no install result"];
      return ["- SkillMaxx nightly: no add-on selected"];
    }
    const lines = ["- SkillMaxx listing: " + SITE + "/skills/" + selected.slug + "/"];
    if (RUN_DATE) lines.push("- Nightly run: " + RUN_DATE);
    for (const a of AGENTS) {
      const st = apiStatus((selected.agents || {})[a.id]);
      lines.push("- " + a.name + ": " + statusMeta(st).label);
    }
    return lines;
  }

  function buildMarkdown() {
    const done = checkedItems();
    const open = openItems();
    const n = done.length;
    const pct = total ? Math.round(n * 100 / total) : 0;
    const lines = [
      "## MCP security and auth sign-off",
      "",
      "- Add-on: " + addonTitle(),
      "- Readiness: " + n + " / " + total + " checks (" + pct + "%)",
      "- Source: " + SITE + "/security/",
      ""
    ].concat(statusLines()).concat([
      "",
      "### Checked",
      ""
    ]);
    if (done.length) done.forEach((item) => lines.push("- [x] " + item.group + ": " + item.label));
    else lines.push("- None yet");
    lines.push("", "### Open items", "");
    if (open.length) open.forEach((item) => lines.push("- [ ] " + item.group + ": " + item.label));
    else lines.push("- None. All listed checks are complete.");
    lines.push("", "Requires API key / OAuth is not Failed. A SkillMaxx pass means install and load in a keyless sandbox, not a full security audit.");
    return lines.join("\n");
  }

  function pickSlug(slug) {
    selected = SKILLS.find((s) => s.slug === slug) || null;
    customName = "";
    if (selected) q.value = selected.name;
    renderList();
    renderStatus();
    updateScore();
  }

  function useCustom() {
    const name = (q.value || "").trim();
    if (!name) return;
    const exact = SKILLS.find((s) => s.slug === name.toLowerCase() || (s.name || "").toLowerCase() === name.toLowerCase());
    if (exact) {
      pickSlug(exact.slug);
      return;
    }
    selected = null;
    customName = name;
    renderList();
    renderStatus();
    updateScore();
  }

  async function loadCatalog() {
    try {
      const r = await fetch(BASE + "/api/skills.json");
      if (!r.ok) throw new Error("skills.json " + r.status);
      const data = await r.json();
      SKILLS = data.items || [];
      if (data.run_date) RUN_DATE = data.run_date;
    } catch (err) {
      const fallback = $("#sec-catalog");
      try {
        SKILLS = fallback ? JSON.parse(fallback.textContent || "[]") : [];
      } catch (e) {
        SKILLS = [];
      }
    }
    renderList();
    const params = new URLSearchParams(location.search);
    const slug = params.get("skill");
    if (slug) pickSlug(slug);
  }

  q.addEventListener("input", () => {
    selected = null;
    customName = "";
    renderList();
    renderStatus();
    updateScore();
  });
  q.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      const needle = (q.value || "").toLowerCase().trim();
      const hits = SKILLS.filter((s) => matches(s, needle));
      if (hits.length === 1) pickSlug(hits[0].slug);
      else useCustom();
    }
  });
  list.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-slug]");
    if (!btn) return;
    pickSlug(btn.getAttribute("data-slug"));
  });
  customBtn.addEventListener("click", useCustom);
  $$("[data-quick]").forEach((btn) => {
    btn.addEventListener("click", () => pickSlug(btn.getAttribute("data-quick")));
  });
  checks.forEach((el) => el.addEventListener("change", updateScore));
  copyBtn.addEventListener("click", () => toastCopy(buildMarkdown(), copyBtn));

  updateScore();
  loadCatalog();
})();
