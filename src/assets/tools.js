(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const AGENT_SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
  const SLUG_AGENT = Object.fromEntries(Object.entries(AGENT_SLUG).map(([k, v]) => [v, k]));
  const STATUS = {
    tested: "Tested ✓",
    needs_key: "Requires API key / OAuth",
    failed: "✕ Failed",
    documented: "Verified from docs",
    unknown: "Not yet tested",
  };
  const catalogUrl = (window.SMX_BASE || "") + "/tools/catalog.json";
  let CAT = null;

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

  async function loadCatalog() {
    if (CAT) return CAT;
    const r = await fetch(catalogUrl);
    CAT = await r.json();
    return CAT;
  }

  function skillBySlug(slug) {
    return (CAT.skills || []).find((s) => s.s === slug);
  }

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function initBadge() {
    const root = $("[data-tool=badge]");
    if (!root) return;
    const q = $("#bg-q");
    const list = $("#bg-list");
    const n = $("#bg-n");
    const out = $("#bg-out");
    const empty = $("#bg-empty");
    let selected = null;

    function renderList() {
      const t = (q.value || "").toLowerCase().trim();
      let hits = CAT.skills.filter((s) => !t || s.n.toLowerCase().includes(t) || s.s.includes(t) || (s.cl || "").toLowerCase().includes(t));
      if (selected) {
        const sel = hits.find((s) => s.s === selected);
        if (sel) hits = [sel, ...hits.filter((s) => s.s !== selected)];
      }
      hits = hits.slice(0, 40);
      n.textContent = t ? `${hits.length} shown` : `${CAT.skills.length} listings`;
      list.innerHTML = hits.map((s) => `<li><button type="button" class="pick${selected === s.s ? " on" : ""}" data-slug="${esc(s.s)}" aria-selected="${selected === s.s ? "true" : "false"}"><b>${esc(s.n)}</b><small>${esc(s.tl)} · ${esc(s.cl)} · ${esc(s.b || "")}</small></button></li>`).join("") || "<li class=muted>No matches</li>";
      const on = list.querySelector(".pick.on");
      if (on) on.scrollIntoView({ block: "nearest" });
    }

    function show(slug, push) {
      const s = skillBySlug(slug);
      if (!s) return;
      selected = s.s;
      empty.hidden = true;
      out.hidden = false;
      $("#bg-name").textContent = s.n;
      $("#bg-meta").textContent = `${s.tl} · ${s.cl} · ${s.b || (s.p + "/" + (s.r || 0) + " passing")} last night` + (CAT.date ? ` (${CAT.date})` : "");
      const img = $("#bg-img");
      img.src = `/badges/${s.s}.svg`;
      img.alt = `SkillMaxx: ${s.b || s.n}`;
      $("#bg-page").href = `/skills/${s.s}/`;
      $("#bg-agents").innerHTML = CAT.agents.map((a) => {
        const st = s.e[a.id] || "unknown";
        return `<li><span><i class="ad" style="--c:${a.color}"></i>${esc(a.name)}</span><span class="st ${st === "tested" ? "tested" : st}">${esc(STATUS[st] || STATUS.unknown)}</span></li>`;
      }).join("");
      const page = `${CAT.url}/skills/${s.s}/`;
      const badge = `${CAT.url}/badges/${s.s}.svg`;
      $("#bg-md").textContent = `[![SkillMaxx Verified](${badge})](${page})`;
      $("#bg-html").textContent = `<a href="${page}"><img src="${badge}" alt="SkillMaxx Verified"></a>`;
      renderList();
      if (push) {
        const u = new URL(location.href);
        u.searchParams.set("skill", s.s);
        history.replaceState(null, "", u.pathname + "?" + u.searchParams.toString());
      }
    }

    q.addEventListener("input", renderList);
    list.addEventListener("click", (e) => {
      const b = e.target.closest("[data-slug]");
      if (b) show(b.dataset.slug, true);
    });
    const start = new URLSearchParams(location.search).get("skill");
    renderList();
    if (start) show(start, false);
  }

  function parseMcp(skill, agent) {
    const cmd = (skill.i || {})[agent];
    if (!cmd) return null;
    const jsonMatch = cmd.match(/\{[\s\S]*"mcpServers"[\s\S]*\}/);
    if (jsonMatch) {
      try {
        const obj = JSON.parse(jsonMatch[0]);
        const servers = obj.mcpServers || {};
        const name = Object.keys(servers)[0];
        if (name) return { name, spec: servers[name] };
      } catch {}
    }
    const urlHttp = cmd.match(/mcp add(?:\s+--transport\s+\S+)?\s+(\S+)\s+(https?:\/\/\S+)/i);
    if (urlHttp) return { name: urlHttp[1], spec: { url: urlHttp[2] } };
    const urlFlag = cmd.match(/mcp add\s+(\S+)\s+--url\s+(\S+)/i);
    if (urlFlag) return { name: urlFlag[1], spec: { url: urlFlag[2] } };
    const dashed = cmd.match(/mcp add\s+(\S+)\s+--\s+(.+)$/i);
    if (dashed) {
      const parts = dashed[2].trim().split(/\s+/);
      return { name: dashed[1], spec: { command: parts[0], args: parts.slice(1) } };
    }
    return null;
  }

  function initStack() {
    const root = $("[data-tool=stack]");
    if (!root) return;
    const q = $("#sb-q");
    const cat = $("#sb-cat");
    const keys = $("#sb-keys");
    const list = $("#sb-list");
    const stackEl = $("#sb-stack");
    const n = $("#sb-n");
    const note = $("#sb-filter-note");
    let stack = [];

    const cats = [...new Map(CAT.skills.map((s) => [s.c, s.cl])).entries()].sort((a, b) => a[1].localeCompare(b[1]));
    cat.innerHTML = `<option value="">All categories</option>` + cats.map(([k, l]) => `<option value="${esc(k)}">${esc(l)}</option>`).join("");

    function agent() {
      return ($("input[name=sb-agent]:checked") || {}).value || "claude_code";
    }
    function paintAgents() {
      $$(".agentpick .ag").forEach((lab) => {
        const inp = $("input", lab);
        lab.setAttribute("aria-checked", inp && inp.checked ? "true" : "false");
        lab.setAttribute("role", "radio");
      });
    }
    function agentMeta() {
      return CAT.agents.find((a) => a.id === agent()) || CAT.agents[0];
    }
    function visible(s) {
      const st = s.e[agent()];
      if (st === "tested") return true;
      if (keys.checked && st === "needs_key") return true;
      return false;
    }
    function writeUrl() {
      const u = new URL(location.href);
      u.searchParams.set("agent", AGENT_SLUG[agent()] || "claude-code");
      if (stack.length) u.searchParams.set("skills", stack.join(","));
      else u.searchParams.delete("skills");
      history.replaceState(null, "", u.pathname + "?" + u.searchParams.toString());
    }
    function renderList() {
      const t = (q.value || "").toLowerCase().trim();
      const c = cat.value;
      const hits = CAT.skills.filter((s) => visible(s) && (!c || s.c === c) && (!t || s.n.toLowerCase().includes(t) || s.s.includes(t)));
      n.textContent = `${hits.length} shown`;
      note.textContent = keys.checked
        ? "Showing add-ons that passed or stopped at an API key / OAuth in the selected agent."
        : "Showing add-ons that passed last night in the selected agent.";
      list.innerHTML = hits.map((s) => {
        const on = stack.includes(s.s);
        const st = s.e[agent()];
        return `<li><button type="button" class="pick${on ? " on" : ""}" data-add="${esc(s.s)}"><b>${esc(s.n)}</b><small>${esc(s.tl)} · ${esc(s.cl)} · ${esc(STATUS[st] || st)}</small></button></li>`;
      }).join("") || "<li class=muted>No add-ons match these filters.</li>";
    }
    function summary() {
      const a = agentMeta();
      const items = stack.map(skillBySlug).filter(Boolean);
      if (!items.length) return "Nothing selected yet.";
      const pass = items.filter((s) => s.e[agent()] === "tested").length;
      const keyn = items.filter((s) => s.e[agent()] === "needs_key").length;
      const failed = items.filter((s) => s.e[agent()] === "failed").length;
      const other = items.length - pass - keyn - failed;
      let t = `${pass} of ${items.length} selected add-on${items.length === 1 ? "" : "s"} passed last night's sandbox run in ${a.name}`;
      if (keyn) t += `; ${keyn} require${keyn === 1 ? "s" : ""} an API key`;
      if (failed) t += `; ${failed} failed in ${a.name}`;
      if (other) t += `; ${other} ${other === 1 ? "is" : "are"} not verified as passing in ${a.name}`;
      t += ".";
      if (CAT.date) t += ` Run date ${CAT.date}.`;
      return t;
    }
    function commands() {
      const a = agent();
      const items = stack.map(skillBySlug).filter(Boolean);
      if (!items.length) return "# Pick an add-on to generate commands.";
      const lines = [`# ${agentMeta().name} stack (${items.length} add-on${items.length === 1 ? "" : "s"})`];
      for (const s of items) {
        let cmd = (s.i || {})[a];
        if (a === "cursor") {
          const parsed = parseMcp(s, "cursor");
          if (parsed) cmd = `~/.cursor/mcp.json → {"mcpServers":{${JSON.stringify(parsed.name)}:${JSON.stringify(parsed.spec)}}}`;
        }
        lines.push(`# ${s.n} — ${STATUS[s.e[a]] || "status unknown"}`);
        lines.push(cmd || `# No official ${agentMeta().name} install command on the listing yet.`);
      }
      return lines.join("\n");
    }
    function mcpSnippet() {
      const a = agent();
      const servers = {};
      for (const s of stack.map(skillBySlug).filter(Boolean)) {
        if (s.t !== "mcp-server" && s.t !== "npm-mcp-package") continue;
        const parsed = parseMcp(s, a) || parseMcp(s, "cursor") || parseMcp(s, "claude_code");
        if (parsed) servers[parsed.name] = parsed.spec;
      }
      return JSON.stringify({ mcpServers: servers }, null, 2);
    }
    function renderStack() {
      const items = stack.map(skillBySlug).filter(Boolean);
      stackEl.innerHTML = items.map((s) => `<li><button type="button" class="pick on" data-remove="${esc(s.s)}"><b>${esc(s.n)}</b><small>Remove · ${esc(STATUS[s.e[agent()]] || "")}</small></button></li>`).join("") || "<li class=muted>Click an add-on on the left to add it.</li>";
      $("#sb-sum").textContent = summary();
      $("#sb-cmds").textContent = commands();
      $("#sb-mcp").textContent = mcpSnippet();
      writeUrl();
      renderList();
    }
    function add(slug) {
      if (!skillBySlug(slug)) return;
      if (stack.includes(slug)) stack = stack.filter((s) => s !== slug);
      else stack.push(slug);
      renderStack();
    }

    $$("input[name=sb-agent]").forEach((r) => r.addEventListener("change", () => { paintAgents(); renderStack(); }));
    [q, cat, keys].forEach((el) => el.addEventListener("input", renderList));
    keys.addEventListener("change", renderList);
    cat.addEventListener("change", renderList);
    list.addEventListener("click", (e) => {
      const b = e.target.closest("[data-add]");
      if (b) add(b.dataset.add);
    });
    stackEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-remove]");
      if (b) add(b.dataset.remove);
    });
    $("#sb-clear").addEventListener("click", () => { stack = []; renderStack(); });
    $("#sb-share").addEventListener("click", (e) => {
      writeUrl();
      toastCopy(location.href, e.currentTarget);
    });

    const p = new URLSearchParams(location.search);
    const hash = new URLSearchParams((location.hash || "").replace(/^#/, ""));
    const wantAgent = p.get("agent") || hash.get("agent");
    const agentId = SLUG_AGENT[wantAgent] || (CAT.agents.some((a) => a.id === wantAgent) ? wantAgent : "");
    if (agentId) {
      const radio = $(`input[name=sb-agent][value="${agentId}"]`);
      if (radio) radio.checked = true;
    }
    const raw = p.get("skills") || hash.get("skills") || "";
    stack = raw.split(",").map((s) => s.trim()).filter((s) => skillBySlug(s));
    if (stack.some((slug) => skillBySlug(slug).e[agent()] === "needs_key")) keys.checked = true;
    paintAgents();
    renderStack();
  }

  document.addEventListener("click", (e) => {
    const c = e.target.closest("[data-tool] .copy, [data-tool=badge] .copy");
    if (!c) return;
    const code = $("code", c.parentElement);
    if (code) toastCopy(code.textContent, c);
  });

  if ($("[data-tool=badge]") || $("[data-tool=stack]")) {
    loadCatalog().then(() => {
      initBadge();
      initStack();
    }).catch(() => {
      const n = $("#bg-n") || $("#sb-n");
      if (n) n.textContent = "Could not load the catalog JSON.";
    });
  }
})();
