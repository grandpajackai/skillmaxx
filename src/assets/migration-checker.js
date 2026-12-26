(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = $("[data-tool=migration]");
  if (!root) return;

  const AGENT_SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
  const SLUG_AGENT = Object.fromEntries(Object.entries(AGENT_SLUG).map(([k, v]) => [v, k]));
  const STATUS = {
    pass: "Tested ✓",
    tested: "Tested ✓",
    needs_key: "Requires API key / OAuth",
    fail: "✕ Failed",
    failed: "✕ Failed",
    unsupported: "Unsupported / not tested",
    documented: "Verified from docs",
    unknown: "Not yet tested",
  };
  const SKIP_PKG = new Set(["npx", "uvx", "node", "npm", "pnpm", "yarn", "bun", "python", "python3", "uv", "pip", "pipx", "deno", "docker", "cmd", "sh", "bash", "zsh"]);

  const catalogUrl = (window.SMX_BASE || "") + "/tools/catalog.json";
  const skillsUrl = (window.SMX_BASE || "") + "/api/skills.json";
  const lookupUrl = (window.SMX_BASE || "") + "/tools/mcp-lookup.json";

  let CAT = null;
  let API = null;
  let LOOKUP = null;
  let stack = [];
  let writingUrl = false;

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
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

  function agentId(raw) {
    if (!raw) return "";
    if (SLUG_AGENT[raw]) return SLUG_AGENT[raw];
    if (AGENT_SLUG[raw]) return raw;
    return "";
  }

  function fromAgent() {
    return ($("input[name=mc-from]:checked") || {}).value || "cursor";
  }
  function toAgent() {
    return ($("input[name=mc-to]:checked") || {}).value || "claude_code";
  }
  function agentMeta(id) {
    return (CAT.agents || []).find((a) => a.id === id) || { id, name: id, slug: AGENT_SLUG[id] };
  }
  function skillBySlug(slug) {
    return (CAT.skills || []).find((s) => s.s === slug);
  }
  function apiBySlug(slug) {
    return ((API && API.items) || []).find((s) => s.slug === slug);
  }

  function bucketFromApi(st) {
    if (st === "passed" || st === "pass") return "pass";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "broken" || st === "pending" || st === "flaky") return "fail";
    return "unsupported";
  }
  function bucketFromEff(st) {
    if (st === "tested" || st === "pass") return "pass";
    if (st === "needs_key") return "needs_key";
    if (st === "failed") return "fail";
    return "unsupported";
  }
  function statusOn(skill, agent) {
    const api = apiBySlug(skill.s);
    if (api && api.agents && api.agents[agent]) return bucketFromApi(api.agents[agent]);
    return bucketFromEff((skill.e || {})[agent]);
  }
  function labelOf(bucket) {
    return STATUS[bucket] || STATUS.unsupported;
  }
  function uiClass(bucket) {
    if (bucket === "pass") return "tested";
    if (bucket === "needs_key") return "needs_key";
    if (bucket === "fail") return "failed";
    return "unknown";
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

  function alternatives(skill, target) {
    return (CAT.skills || [])
      .filter((s) => s.s !== skill.s && s.c === skill.c && statusOn(s, target) === "pass")
      .sort((a, b) => (b.p || 0) - (a.p || 0) || a.n.localeCompare(b.n, "en", { sensitivity: "base" }))
      .slice(0, 3);
  }

  function writeUrl() {
    writingUrl = true;
    const u = new URL(location.href);
    const params = new URLSearchParams();
    params.set("from", AGENT_SLUG[fromAgent()] || "cursor");
    params.set("to", AGENT_SLUG[toAgent()] || "claude-code");
    let qs = params.toString();
    if (stack.length) qs += "&skills=" + stack.join(",");
    history.replaceState(null, "", u.pathname + "?" + qs);
    writingUrl = false;
  }

  function paintAgents() {
    $$(".agentpick .ag").forEach((lab) => {
      const inp = $("input", lab);
      lab.setAttribute("aria-checked", inp && inp.checked ? "true" : "false");
      lab.setAttribute("role", "radio");
    });
    $$("[data-pair]").forEach((btn) => {
      const [f, t] = (btn.dataset.pair || "").split(",");
      const on = AGENT_SLUG[fromAgent()] === f && AGENT_SLUG[toAgent()] === t;
      btn.classList.toggle("on", on);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    $$("[data-popular]").forEach((btn) => {
      const on = stack.includes(btn.dataset.popular);
      btn.classList.toggle("on", on);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    $("#mc-pair-note").textContent = `${agentMeta(fromAgent()).name} → ${agentMeta(toAgent()).name}`;
  }

  function renderList() {
    const t = ($("#mc-q").value || "").toLowerCase().trim();
    const c = $("#mc-cat").value;
    const hits = (CAT.skills || []).filter((s) => (!c || s.c === c) && (!t || s.n.toLowerCase().includes(t) || s.s.includes(t) || (s.cl || "").toLowerCase().includes(t)));
    $("#mc-n").textContent = `${hits.length} of ${CAT.skills.length} shown`;
    $("#mc-list").innerHTML = hits.map((s) => {
      const on = stack.includes(s.s);
      const fromSt = statusOn(s, fromAgent());
      const toSt = statusOn(s, toAgent());
      return `<li><button type="button" class="pick${on ? " on" : ""}" data-add="${esc(s.s)}"><b>${esc(s.n)}</b><small>${esc(s.tl)} · ${esc(s.cl)} · ${esc(agentMeta(fromAgent()).name)} ${esc(labelOf(fromSt))} → ${esc(agentMeta(toAgent()).name)} ${esc(labelOf(toSt))}</small></button></li>`;
    }).join("") || "<li class=muted>No add-ons match these filters.</li>";
  }

  function renderStack() {
    const items = stack.map(skillBySlug).filter(Boolean);
    $("#mc-stack").innerHTML = items.map((s) => `<li><button type="button" class="pick on" data-remove="${esc(s.s)}"><b>${esc(s.n)}</b><small>Remove · ${esc(s.cl)}</small></button></li>`).join("") || "<li class=muted>Nothing selected yet.</li>";
  }

  function reportRows(items) {
    const from = fromAgent();
    const to = toAgent();
    return items.map((s) => {
      const fromSt = statusOn(s, from);
      const toSt = statusOn(s, to);
      const alts = (toSt === "fail" || toSt === "unsupported") ? alternatives(s, to) : [];
      return { s, fromSt, toSt, alts };
    });
  }

  function markdown(rows) {
    const from = agentMeta(fromAgent());
    const to = agentMeta(toAgent());
    const date = (API && API.run_date) || CAT.date || "";
    const pass = rows.filter((r) => r.toSt === "pass");
    const keys = rows.filter((r) => r.toSt === "needs_key");
    const bad = rows.filter((r) => r.toSt === "fail" || r.toSt === "unsupported");
    const ready = rows.length ? Math.round((pass.length * 1000) / rows.length) / 10 : 0;
    const lines = [
      `# Migration checklist: ${from.name} → ${to.name}`,
      "",
      date ? `SkillMaxx nightly run: ${date}` : "SkillMaxx nightly run",
      `Selected add-ons: ${rows.length}`,
      `Ready on Target (Pass): ${pass.length}`,
      `Requires API key / OAuth: ${keys.length}`,
      `Failing / Unsupported on Target: ${bad.length}`,
      `Migration Readiness: ${ready}%`,
      "",
      `Share: ${location.origin}${location.pathname}?from=${from.slug}&to=${to.slug}&skills=${stack.join(",")}`,
      "",
      "## Ready on Target (Pass)",
    ];
    if (!pass.length) lines.push("- None");
    for (const r of pass) lines.push(`- [ ] ${r.s.n} — ${CAT.url}/skills/${r.s.s}/`);
    lines.push("", "## Requires API key / OAuth (not Failed)");
    if (!keys.length) lines.push("- None");
    for (const r of keys) lines.push(`- [ ] ${r.s.n} — add your API key or OAuth on ${to.name} — ${CAT.url}/skills/${r.s.s}/`);
    lines.push("", "## Failing / Unsupported on Target");
    if (!bad.length) lines.push("- None");
    for (const r of bad) {
      lines.push(`- [ ] ${r.s.n} — ${labelOf(r.toSt)} on ${to.name} — ${CAT.url}/skills/${r.s.s}/`);
      if (r.alts.length) lines.push(`  - Verified alternatives: ${r.alts.map((a) => `${a.n} (${CAT.url}/skills/${a.s}/)`).join("; ")}`);
    }
    return lines.join("\n") + "\n";
  }

  function commands(rows) {
    const to = toAgent();
    const meta = agentMeta(to);
    const pass = rows.filter((r) => r.toSt === "pass");
    if (!pass.length) return `# No selected add-ons passed last night in ${meta.name}.`;
    const lines = [`# ${meta.name} install commands for passing add-ons (${pass.length})`];
    for (const r of pass) {
      let cmd = (r.s.i || {})[to];
      if (to === "cursor") {
        const parsed = parseMcp(r.s, "cursor");
        if (parsed) cmd = `~/.cursor/mcp.json → {"mcpServers":{${JSON.stringify(parsed.name)}:${JSON.stringify(parsed.spec)}}}`;
      }
      lines.push(`# ${r.s.n} — ${labelOf(r.toSt)}`);
      lines.push(cmd || `# No official ${meta.name} install command on the listing yet.`);
    }
    return lines.join("\n");
  }

  function mcpSnippet(rows) {
    const to = toAgent();
    const servers = {};
    for (const r of rows.filter((x) => x.toSt === "pass")) {
      if (r.s.t !== "mcp-server" && r.s.t !== "npm-mcp-package") continue;
      const parsed = parseMcp(r.s, to) || parseMcp(r.s, "cursor") || parseMcp(r.s, "claude_code");
      if (parsed) servers[parsed.name] = parsed.spec;
    }
    return JSON.stringify({ mcpServers: servers }, null, 2);
  }

  function renderReport() {
    const items = stack.map(skillBySlug).filter(Boolean);
    const panel = $("#mc-report");
    if (!items.length) {
      panel.hidden = true;
      return;
    }
    panel.hidden = false;
    const rows = reportRows(items);
    const pass = rows.filter((r) => r.toSt === "pass").length;
    const keys = rows.filter((r) => r.toSt === "needs_key").length;
    const bad = rows.filter((r) => r.toSt === "fail" || r.toSt === "unsupported").length;
    const ready = Math.round((pass * 1000) / rows.length) / 10;
    const from = agentMeta(fromAgent());
    const to = agentMeta(toAgent());
    const date = (API && API.run_date) || CAT.date;
    $("#mc-sum").textContent = `${pass} of ${rows.length} selected add-on${rows.length === 1 ? "" : "s"} passed last night on ${to.name}` +
      (keys ? `; ${keys} require${keys === 1 ? "s" : ""} an API key / OAuth` : "") +
      (bad ? `; ${bad} failed or ${bad === 1 ? "is" : "are"} unsupported on ${to.name}` : "") +
      `. Migration readiness ${ready}%.` + (date ? ` Run date ${date}.` : "");
    $("#mc-score").hidden = false;
    $("#mc-k-pass").textContent = String(pass);
    $("#mc-k-key").textContent = String(keys);
    $("#mc-k-fail").textContent = String(bad);
    $("#mc-k-ready").textContent = `${ready}%`;
    const total = rows.length || 1;
    $("#mc-bar").innerHTML =
      `<span class="ok" style="width:${(pass / total) * 100}%"></span>` +
      `<span class="amber" style="width:${(keys / total) * 100}%"></span>` +
      `<span class="fail" style="width:${(bad / total) * 100}%"></span>`;
    $("#mc-bar").setAttribute("aria-label", `${pass} pass, ${keys} require API key or OAuth, ${bad} failing or unsupported, readiness ${ready}%`);
    $("#mc-rows").innerHTML = rows.map((r) => {
      const altHtml = r.alts.length
        ? `<div class="mc-alts"><p>Verified alternatives in ${esc(r.s.cl)} that pass on ${esc(to.name)}:</p><ul>${r.alts.map((a) => `<li><a href="/skills/${esc(a.s)}/">${esc(a.n)}</a> <span class="st tested">Tested ✓</span></li>`).join("")}</ul></div>`
        : ((r.toSt === "fail" || r.toSt === "unsupported")
          ? `<p class="muted">No other ${esc(r.s.cl)} add-on passed on ${esc(to.name)} in this catalog.</p>`
          : "");
      return `<article class="matchcard mc-row">
        <h3><a href="/skills/${esc(r.s.s)}/">${esc(r.s.n)}</a></h3>
        <p class="muted">${esc(r.s.tl)} · ${esc(r.s.cl)}</p>
        <p class="mc-flow"><span class="st ${uiClass(r.fromSt)}">${esc(from.name)}: ${esc(labelOf(r.fromSt))}</span> → <span class="st ${uiClass(r.toSt)}">${esc(to.name)}: ${esc(labelOf(r.toSt))}</span></p>
        ${altHtml}
      </article>`;
    }).join("");
    $("#mc-md").textContent = markdown(rows);
    $("#mc-cmds").textContent = commands(rows);
    $("#mc-json").textContent = mcpSnippet(rows);
  }

  function refresh() {
    paintAgents();
    renderList();
    renderStack();
    renderReport();
    writeUrl();
  }

  function toggle(slug) {
    if (!skillBySlug(slug)) return;
    if (stack.includes(slug)) stack = stack.filter((s) => s !== slug);
    else stack.push(slug);
    refresh();
  }

  function setPair(fromSlug, toSlug) {
    const from = agentId(fromSlug);
    const to = agentId(toSlug);
    if (from) {
      const radio = $(`input[name=mc-from][value="${from}"]`);
      if (radio) radio.checked = true;
    }
    if (to) {
      const radio = $(`input[name=mc-to][value="${to}"]`);
      if (radio) radio.checked = true;
    }
    refresh();
  }

  function detectFormat(text) {
    const t = text.trim();
    if (!t) return "json";
    if (/^\s*\[mcp_servers[\].]/m.test(t) || /^\s*mcp_servers\./m.test(t)) return "toml";
    if (t.startsWith("{") || t.startsWith("[")) return "json";
    if (/=\s*["'\[]/.test(t)) return "toml";
    return "json";
  }

  function extractServersFromJson(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj)) return {};
    if (obj.mcpServers && typeof obj.mcpServers === "object" && !Array.isArray(obj.mcpServers)) return obj.mcpServers;
    if (obj.servers && typeof obj.servers === "object" && !Array.isArray(obj.servers)) return obj.servers;
    if (obj.mcp_servers && typeof obj.mcp_servers === "object" && !Array.isArray(obj.mcp_servers)) return obj.mcp_servers;
    const keys = Object.keys(obj);
    const looksLikeServer = keys.length && keys.every((k) => obj[k] && typeof obj[k] === "object" && (obj[k].command || obj[k].url || obj[k].args));
    return looksLikeServer ? obj : {};
  }

  function parseTomlServers(text) {
    const servers = {};
    let current = null;
    for (const raw of text.split(/\r?\n/)) {
      let line = raw.replace(/#.*$/, "").trim();
      if (!line) continue;
      const table = line.match(/^\[mcp_servers\.(?:"([^"]+)"|'([^']+)'|([A-Za-z0-9_.-]+))(?:\.(env|headers|http_headers))?\]$/);
      if (table) {
        current = table[1] || table[2] || table[3];
        servers[current] = servers[current] || {};
        continue;
      }
      const kv = line.match(/^([A-Za-z0-9_.-]+)\s*=\s*(.+)$/);
      if (!kv || !current) continue;
      let val = kv[2].trim();
      if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) val = val.slice(1, -1);
      else if (val.startsWith("[") && val.endsWith("]")) {
        val = val.slice(1, -1).split(",").map((x) => x.trim().replace(/^["']|["']$/g, "")).filter(Boolean);
      }
      servers[current][kv[1]] = val;
    }
    return servers;
  }

  function tokensFromServer(name, spec) {
    const keys = new Set([String(name || "").toLowerCase()]);
    const packages = new Set();
    const hosts = new Set();
    const urls = new Set();
    const args = Array.isArray(spec && spec.args) ? spec.args.map(String) : [];
    const blob = [spec && spec.command, ...args, spec && spec.url].filter(Boolean).join(" ");
    for (const a of args) {
      const clean = a.replace(/@[\d^~*].*$/, "");
      if (clean && !clean.startsWith("-") && !SKIP_PKG.has(clean.toLowerCase()) && clean.toLowerCase() !== "serve") packages.add(clean.toLowerCase());
    }
    if (spec && spec.url) {
      urls.add(String(spec.url).toLowerCase());
      try { hosts.add(new URL(spec.url).hostname.replace(/^www\./, "").toLowerCase()); } catch {}
    }
    const npx = blob.match(/\b(?:npx|uvx)\s+(?:-y\s+|--yes\s+)?(@?[A-Za-z0-9._/-]+)/);
    if (npx) packages.add(npx[1].toLowerCase());
    return { keys, packages, hosts, urls };
  }

  function scoreMatch(serverName, spec, skill) {
    const t = tokensFromServer(serverName, spec || {});
    let score = 0;
    const keyHit = [...t.keys].find((k) => (skill.keys || []).includes(k) || k === skill.s);
    if (keyHit) score += 8;
    const pkgHit = [...t.packages].find((p) => (skill.pkg || []).includes(p) || (skill.pkg || []).some((sp) => sp.endsWith("/" + p) || p.endsWith("/" + sp)));
    if (pkgHit) score += 10;
    const urlHit = [...t.urls].find((u) => (skill.urls || []).some((su) => u.includes(su) || su.includes(u)));
    if (urlHit) score += 9;
    const hostHit = [...t.hosts].find((h) => (skill.hosts || []).includes(h) && h !== "github.com" && h !== "www.npmjs.com" && h !== "npmjs.com");
    if (hostHit) score += 6;
    return score;
  }

  function matchSkill(serverName, spec) {
    const pool = (LOOKUP && LOOKUP.skills) || [];
    let best = null;
    for (const skill of pool) {
      const score = scoreMatch(serverName, spec, skill);
      if (score <= 0) continue;
      if (!best || score > best.score) best = { skill, score };
    }
    if (best && best.score >= 6) return best.skill.s;
    const needle = String(serverName || "").toLowerCase();
    const hit = (CAT.skills || []).find((s) => s.s === needle || s.n.toLowerCase() === needle);
    return hit ? hit.s : null;
  }

  function detectFromPaste() {
    const text = ($("#mc-paste").value || "").trim();
    const note = $("#mc-detect-note");
    note.hidden = false;
    if (!text) {
      note.textContent = "Paste a config first.";
      return;
    }
    let servers = {};
    try {
      if (detectFormat(text) === "toml") servers = parseTomlServers(text);
      else servers = extractServersFromJson(JSON.parse(text));
    } catch (err) {
      note.textContent = "Could not parse that config as JSON or Codex TOML.";
      return;
    }
    const names = Object.keys(servers);
    if (!names.length) {
      const slugHits = (CAT.skills || []).filter((s) => text.toLowerCase().includes(s.s) || text.toLowerCase().includes(s.n.toLowerCase())).map((s) => s.s);
      if (!slugHits.length) {
        note.textContent = "No MCP servers or catalog names found in the pasted text.";
        return;
      }
      for (const slug of slugHits) if (!stack.includes(slug)) stack.push(slug);
      note.textContent = `Matched ${slugHits.length} catalog name${slugHits.length === 1 ? "" : "s"} from the pasted text.`;
      refresh();
      return;
    }
    const matched = [];
    const missed = [];
    for (const name of names) {
      const slug = matchSkill(name, servers[name] || {});
      if (slug) {
        matched.push(slug);
        if (!stack.includes(slug)) stack.push(slug);
      } else missed.push(name);
    }
    note.textContent = `Matched ${matched.length} of ${names.length} pasted server${names.length === 1 ? "" : "s"} to the SkillMaxx catalog` +
      (missed.length ? `. Unmatched: ${missed.join(", ")}.` : ".");
    refresh();
  }

  async function loadJson(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(url + " " + r.status);
    return r.json();
  }

  async function boot() {
    const [cat, api, lookup] = await Promise.all([
      loadJson(catalogUrl),
      loadJson(skillsUrl).catch(() => null),
      loadJson(lookupUrl).catch(() => null),
    ]);
    CAT = cat;
    API = api;
    LOOKUP = lookup;
    const cats = [...new Map(CAT.skills.map((s) => [s.c, s.cl])).entries()].sort((a, b) => a[1].localeCompare(b[1]));
    $("#mc-cat").innerHTML = `<option value="">All categories</option>` + cats.map(([k, l]) => `<option value="${esc(k)}">${esc(l)}</option>`).join("");

    const p = new URLSearchParams(location.search);
    const from = agentId(p.get("from"));
    const to = agentId(p.get("to"));
    if (from) {
      const radio = $(`input[name=mc-from][value="${from}"]`);
      if (radio) radio.checked = true;
    }
    if (to) {
      const radio = $(`input[name=mc-to][value="${to}"]`);
      if (radio) radio.checked = true;
    }
    stack = (p.get("skills") || "").split(",").map((s) => s.trim()).filter((s) => skillBySlug(s));

    $$("input[name=mc-from], input[name=mc-to]").forEach((r) => r.addEventListener("change", refresh));
    $("#mc-q").addEventListener("input", renderList);
    $("#mc-cat").addEventListener("change", renderList);
    $("#mc-list").addEventListener("click", (e) => {
      const b = e.target.closest("[data-add]");
      if (b) toggle(b.dataset.add);
    });
    $("#mc-stack").addEventListener("click", (e) => {
      const b = e.target.closest("[data-remove]");
      if (b) toggle(b.dataset.remove);
    });
    $("#mc-popular").addEventListener("click", (e) => {
      const b = e.target.closest("[data-popular]");
      if (b) toggle(b.dataset.popular);
    });
    $$("[data-pair]").forEach((btn) => btn.addEventListener("click", () => {
      const [f, t] = (btn.dataset.pair || "").split(",");
      setPair(f, t);
    }));
    $("#mc-clear").addEventListener("click", () => { stack = []; refresh(); });
    $("#mc-share").addEventListener("click", (e) => {
      writeUrl();
      toastCopy(location.href, e.currentTarget);
    });
    $("#mc-detect").addEventListener("click", detectFromPaste);
    $("#mc-copy-md").addEventListener("click", (e) => toastCopy($("#mc-md").textContent, e.currentTarget));
    $("#mc-copy-cmds").addEventListener("click", (e) => toastCopy($("#mc-cmds").textContent, e.currentTarget));
    $("#mc-copy-json").addEventListener("click", (e) => toastCopy($("#mc-json").textContent, e.currentTarget));
    root.addEventListener("click", (e) => {
      const c = e.target.closest(".copy");
      if (!c) return;
      const code = $("code", c.parentElement);
      if (code) toastCopy(code.textContent, c);
    });
    refresh();
  }

  boot().catch(() => {
    $("#mc-n").textContent = "Could not load the SkillMaxx catalog JSON.";
    $("#mc-list").innerHTML = "<li class=muted>Catalog JSON failed to load. Reload the page or open /api/skills.json.</li>";
  });
})();
