(() => {
  const root = document.querySelector("[data-maintainers]");
  if (!root) return;

  const $ = (s, r = document) => r.querySelector(s);
  const AGENTS = [
    { id: "claude_code", name: "Claude Code", color: "#D97757" },
    { id: "codex", name: "Codex", color: "#9CA3AF" },
    { id: "grok_build", name: "Grok Build", color: "#EDEDEF" },
    { id: "cursor", name: "Cursor", color: "#60A5FA" },
    { id: "pi", name: "Pi", color: "#A78BFA" },
  ];
  const LABEL = {
    passed: "Tested ✓",
    tested: "Tested ✓",
    needs_key: "Requires API key / OAuth",
    failed: "✕ Failed",
    not_applicable: "Not yet tested",
    unknown: "Not yet tested",
    documented: "Verified from docs",
  };
  const SITE = "https://skillmaxx.gilventures.ai";
  const base = window.SMX_BASE || "";

  const q = $("#mt-q");
  const list = $("#mt-list");
  const n = $("#mt-n");
  const out = $("#mt-out");
  const empty = $("#mt-empty");
  let CAT = [];
  let selected = null;
  let runDate = "";

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function uiStatus(st) {
    if (st === "passed" || st === "tested" || st === "pass") return "tested";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "fail" || st === "broken" || st === "pending" || st === "flaky") return "failed";
    if (st === "documented") return "documented";
    return "unknown";
  }

  function fromApi(data) {
    runDate = data.run_date || runDate;
    return (data.items || []).map((s) => ({
      slug: s.slug,
      name: s.name,
      category: s.category || "",
      kind: s.kind === "mcp" ? "MCP server" : "Skill",
      agents: s.agents || {},
      pass_count: s.pass_count,
      tested_count: s.tested_count,
    }));
  }

  function fromCatalog(data) {
    runDate = data.date || runDate;
    return (data.skills || []).map((s) => {
      const agents = {};
      for (const a of AGENTS) {
        const raw = (s.e || {})[a.id];
        agents[a.id] = raw === "tested" ? "passed" : raw === "needs_key" ? "needs_key" : raw === "failed" ? "failed" : raw === "documented" ? "documented" : "not_applicable";
      }
      return {
        slug: s.s,
        name: s.n,
        category: s.cl || s.c || "",
        kind: s.tl || "",
        agents,
        pass_count: s.p,
        tested_count: AGENTS.filter((a) => agents[a.id] !== "not_applicable").length,
      };
    });
  }

  async function loadJson(path) {
    const r = await fetch(base + path);
    if (!r.ok) throw new Error(path);
    return r.json();
  }

  async function loadCatalog() {
    let apiItems = [];
    try {
      apiItems = fromApi(await loadJson("/api/skills.json"));
    } catch {}
    let catalogItems = [];
    try {
      catalogItems = fromCatalog(await loadJson("/tools/catalog.json"));
    } catch {}
    const bySlug = new Map();
    for (const s of catalogItems) bySlug.set(s.slug, s);
    for (const s of apiItems) bySlug.set(s.slug, { ...(bySlug.get(s.slug) || {}), ...s });
    CAT = [...bySlug.values()].sort((a, b) => a.name.localeCompare(b.name, "en", { sensitivity: "base" }));
    if (!CAT.length) throw new Error("empty catalog");
  }

  function skillBySlug(slug) {
    return CAT.find((s) => s.slug === slug);
  }

  function renderList() {
    const t = (q.value || "").toLowerCase().trim();
    let hits = CAT.filter((s) => !t || s.name.toLowerCase().includes(t) || s.slug.includes(t) || (s.category || "").toLowerCase().includes(t));
    if (selected) {
      const sel = hits.find((s) => s.slug === selected);
      if (sel) hits = [sel, ...hits.filter((s) => s.slug !== selected)];
    }
    hits = hits.slice(0, 40);
    n.textContent = t ? `${hits.length} shown` : `${CAT.length} listings`;
    list.innerHTML = hits.map((s) => `<li><button type="button" class="pick${selected === s.slug ? " on" : ""}" data-slug="${esc(s.slug)}" aria-selected="${selected === s.slug ? "true" : "false"}"><b>${esc(s.name)}</b><small>${esc(s.kind)} · ${esc(s.category)} · ${esc(s.slug)}</small></button></li>`).join("") || "<li class=muted>No matches</li>";
    const on = list.querySelector(".pick.on");
    if (on) on.scrollIntoView({ block: "nearest" });
  }

  function agentStatuses(skill) {
    return AGENTS.map((a) => ({ ...a, raw: (skill.agents || {})[a.id], ui: uiStatus((skill.agents || {})[a.id]) }));
  }

  function nextSteps(skill) {
    const rows = agentStatuses(skill);
    const failed = rows.filter((r) => r.ui === "failed");
    const keyed = rows.filter((r) => r.ui === "needs_key");
    const cards = [];
    if (failed.length) {
      cards.push(`<article class="card static"><h3 class="h3">Diagnose the install</h3><p>${esc(failed.map((r) => r.name).join(", "))} did not pass last night. Paste the error into the decoder, then send a fix or rerun request if the listing is wrong.</p><a class="btn" href="/tools/error-decoder/">Open the error decoder</a></article>`);
    }
    if (keyed.length) {
      cards.push(`<article class="card static"><h3 class="h3">Auth-gated, not Failed</h3><p>${esc(keyed.map((r) => r.name).join(", "))} stopped at an API key or OAuth. SkillMaxx labels that Requires API key / OAuth. The guide explains how we handle auth-gated tools.</p><a class="btn ghost" href="/guides/mcp-auth-api-keys/">Read the API key / OAuth guide</a></article>`);
    }
    cards.push(`<article class="card static maint-cta"><h3 class="h3">Sponsor / Stand Out</h3><p>Want a Sponsor Spotlight &amp; newsletter feature in front of AI agent developers?</p><p><a class="btn" href="/advertise/#sponsor-estimator">Preview sponsor placements</a> <a class="btn ghost" href="/media-kit/">Media kit</a></p></article>`);
    return cards.join("");
  }

  function show(slug, push) {
    const s = skillBySlug(slug);
    if (!s) return;
    selected = s.slug;
    empty.hidden = true;
    out.hidden = false;
    $("#mt-name").textContent = s.name;
    const bits = [s.kind, s.category].filter(Boolean);
    if (s.pass_count != null && s.tested_count != null) bits.push(`${s.pass_count}/${s.tested_count} passing`);
    if (runDate) bits.push(runDate);
    $("#mt-meta").textContent = bits.join(" · ");
    $("#mt-page").href = `/skills/${s.slug}/`;
    $("#mt-pills").innerHTML = agentStatuses(s).map((r) => `<span class="maint-pill"><i class="ad" style="--c:${r.color}"></i>${esc(r.name)}<span class="st ${r.ui}">${esc(LABEL[r.raw] || LABEL[r.ui] || LABEL.unknown)}</span></span>`).join("");
    const img = $("#mt-img");
    img.src = `/badges/${s.slug}.svg`;
    img.alt = `SkillMaxx badge for ${s.name}`;
    const page = `${SITE}/skills/${s.slug}/`;
    const badge = `${SITE}/badges/${s.slug}.svg`;
    $("#mt-md").textContent = `[![SkillMaxx](${badge})](${page})`;
    $("#mt-html").textContent = `<a href="${page}"><img src="${badge}" alt="SkillMaxx"></a>`;
    $("#mt-next").innerHTML = nextSteps(s);
    renderList();
    if (push) {
      const u = new URL(location.href);
      u.searchParams.set("skill", s.slug);
      history.replaceState(null, "", u.pathname + "?" + u.searchParams.toString());
    }
  }

  q.addEventListener("input", renderList);
  list.addEventListener("click", (e) => {
    const b = e.target.closest("[data-slug]");
    if (b) show(b.dataset.slug, true);
  });
  root.addEventListener("click", (e) => {
    const chip = e.target.closest("[data-quick]");
    if (!chip) return;
    q.value = chip.dataset.quick;
    show(chip.dataset.quick, true);
  });

  loadCatalog().then(() => {
    renderList();
    const start = new URLSearchParams(location.search).get("skill");
    if (start) show(start, false);
  }).catch(() => {
    n.textContent = "Could not load the catalog JSON.";
  });
})();
