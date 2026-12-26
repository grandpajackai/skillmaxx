(() => {
  const root = document.querySelector("[data-tool=mcp-audit]");
  if (!root) return;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const BASE = window.SMX_BASE || "";
  const SITE = "https://skillmaxx.gilventures.ai";
  const AGENTS = [
    { id: "claude_code", name: "Claude Code", color: "#D97757" },
    { id: "codex", name: "Codex", color: "#9CA3AF" },
    { id: "grok_build", name: "Grok Build", color: "#EDEDEF" },
    { id: "cursor", name: "Cursor", color: "#60A5FA" },
    { id: "pi", name: "Pi", color: "#A78BFA" },
  ];
  const QUICK = ["browserless", "superpowers", "context7", "playwright"];
  const ENV_HINTS = {
    browserless: ["BROWSERLESS_TOKEN"],
    "postman-postman-mcp-server": ["POSTMAN_API_KEY"],
    "zereight-mcp-gitlab": ["GITLAB_PERSONAL_ACCESS_TOKEN"],
    "taazkareem-clickup-mcp-server": ["CLICKUP_API_KEY", "CLICKUP_TEAM_ID"],
    "currents-mcp": ["CURRENTS_API_KEY"],
    xainvault: ["XAINVAULT_ACCESS_KEY"],
    superagnt: ["SUPERAGNT_OAUTH"],
  };
  const SAMPLE = `{
  "mcpServers": {
    "browserless": {
      "url": "https://mcp.browserless.io/mcp"
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    },
    "context7": {
      "url": "https://mcp.context7.com/mcp"
    },
    "internal-notes-mcp": {
      "command": "npx",
      "args": ["-y", "internal-notes-mcp"]
    }
  }
}`;
  const SKIP_PKG = new Set([
    "npx", "uvx", "node", "npm", "pnpm", "yarn", "bun", "python", "python3",
    "uv", "pip", "pipx", "deno", "docker", "cmd", "sh", "bash", "zsh", "-y", "--yes",
  ]);

  let SKILLS = [];
  let BY_SLUG = {};
  let LOOKUP = [];
  let CHANGELOG = null;
  let TRENDS = null;
  let RUN_DATE = "";
  let mode = "single";
  let selected = "";
  let lastSingle = null;
  let lastBatch = null;
  let activeIndex = -1;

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

  async function loadJson(path) {
    const r = await fetch(BASE + path);
    if (!r.ok) throw new Error(path + " " + r.status);
    return r.json();
  }

  function apiStatus(st) {
    if (st === "passed" || st === "tested" || st === "pass") return "passed";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "fail") return "failed";
    return "not_applicable";
  }

  function statusMeta(st) {
    if (st === "passed") return { label: "Pass", cls: "tested" };
    if (st === "needs_key") return { label: "Requires API key / OAuth", cls: "needs_key" };
    if (st === "failed") return { label: "Failed", cls: "failed" };
    return { label: "N/A", cls: "unknown" };
  }

  function counts(skill) {
    const agents = skill.agents || {};
    let tested = 0, pass = 0, keys = 0, fail = 0;
    for (const a of AGENTS) {
      const st = apiStatus(agents[a.id]);
      if (st === "not_applicable") continue;
      tested += 1;
      if (st === "passed") pass += 1;
      else if (st === "needs_key") keys += 1;
      else fail += 1;
    }
    if (!tested && skill.tested_count) {
      tested = skill.tested_count;
      pass = skill.pass_count || 0;
      keys = skill.needs_key_count || 0;
      fail = Math.max(0, tested - pass - keys);
    }
    return { tested, pass, keys, fail };
  }

  function readiness(skill) {
    if (!skill) return { key: "unlisted", label: "Unlisted", cls: "unknown", flag: "Unlisted in SkillMaxx" };
    const c = counts(skill);
    if (!c.tested) return { key: "unlisted", label: "Unlisted", cls: "unknown", flag: "Unlisted in SkillMaxx" };
    if (c.fail === 0 && c.keys === 0 && c.pass === c.tested) {
      return { key: "ready", label: "Ready — All passing", cls: "tested", flag: "Passing" };
    }
    if (c.fail === 0 && c.keys > 0) {
      return { key: "needs_key", label: "Requires API key / OAuth", cls: "needs_key", flag: "Requires API key / OAuth" };
    }
    if (c.fail > 0 && c.pass === 0 && c.keys === 0) {
      return { key: "failing", label: "Failing", cls: "failed", flag: "Failing" };
    }
    return { key: "mixed", label: "Mixed / Partial", cls: "mixed", flag: "Mixed / Partial" };
  }

  function scoreText(skill) {
    const c = counts(skill);
    if (!c.tested) return "Not tested";
    return c.pass + "/" + c.tested + " passing";
  }

  function envNamesFromSpec(spec) {
    const names = [];
    const add = (obj) => {
      if (!obj || typeof obj !== "object") return;
      for (const k of Object.keys(obj)) {
        if (k && !names.includes(k)) names.push(k);
      }
    };
    if (spec) {
      add(spec.env);
      add(spec.headers);
    }
    return names;
  }

  function envList(skill, spec) {
    const names = [];
    for (const n of ENV_HINTS[skill && skill.slug] || []) if (!names.includes(n)) names.push(n);
    for (const n of envNamesFromSpec(spec)) if (!names.includes(n)) names.push(n);
    return names;
  }

  function changelogHits(slug) {
    const w = (CHANGELOG && CHANGELOG.last_7d) || {};
    const pick = (arr) => (arr || []).filter((x) => x.slug === slug);
    return {
      from: w.from_date || CHANGELOG && CHANGELOG.week_comparison_date || "",
      to: w.to_date || CHANGELOG && CHANGELOG.run_date || "",
      regressions: pick(w.regressions),
      recoveries: pick(w.recoveries),
      skillRegressions: pick(w.skill_regressions),
      skillRecoveries: pick(w.skill_recoveries),
      auth: pick(w.auth_gated_changes),
      added: pick(w.newly_added),
    };
  }

  function stabilityText(slug) {
    const h = changelogHits(slug);
    const bits = [];
    if (h.skillRegressions.length || h.regressions.length) {
      const rows = h.regressions.length ? h.regressions : h.skillRegressions;
      bits.push("Regression: " + rows.map((r) => (r.agent_name ? r.agent_name + " " : "") + (r.from_label || r.from) + " → " + (r.to_label || r.to)).join("; "));
    }
    if (h.skillRecoveries.length || h.recoveries.length) {
      const rows = h.recoveries.length ? h.recoveries : h.skillRecoveries;
      bits.push("Recovery: " + rows.map((r) => (r.agent_name ? r.agent_name + " " : "") + (r.from_label || r.from) + " → " + (r.to_label || r.to)).join("; "));
    }
    if (h.auth.length) {
      bits.push("Auth-gated change: " + h.auth.map((r) => (r.agent_name ? r.agent_name + " " : "") + (r.from_label || r.from) + " → " + (r.to_label || r.to)).join("; "));
    }
    if (h.added.length) bits.push("Newly added in the 7-day changelog window.");
    if (!bits.length) return "Stable — no regressions in recent changelog";
    return bits.join(" ");
  }

  function trendNote(slug) {
    const list = (TRENDS && TRENDS.reliable) || [];
    const hit = list.find((x) => x.slug === slug);
    if (!hit) return "";
    const streak = hit.current_streak || 0;
    if (!streak) return "";
    return "Current all-pass streak: " + streak + " nightly run" + (streak === 1 ? "" : "s") + ".";
  }

  function listingUrl(skill) {
    return skill.url || (SITE + "/skills/" + skill.slug + "/");
  }

  function badgeUrl(skill) {
    return "/badges/" + skill.slug + ".svg";
  }

  function shareUrl(slug) {
    const u = new URL(location.href);
    u.search = "";
    if (slug) u.searchParams.set("skill", slug);
    return u.origin + u.pathname + (slug ? "?skill=" + encodeURIComponent(slug) : "");
  }

  function markdownForSkill(skill, extra) {
    extra = extra || {};
    const ready = readiness(skill);
    const c = counts(skill);
    const env = envList(skill, extra.spec);
    const lines = [];
    lines.push("## SkillMaxx pre-install audit: " + skill.name);
    lines.push("");
    lines.push("| Field | Value |");
    lines.push("|---|---|");
    lines.push("| Add-on | " + skill.name + " (`" + skill.slug + "`) |");
    lines.push("| Verdict | " + ready.label + " |");
    lines.push("| Pass score | " + scoreText(skill) + (RUN_DATE ? " (" + RUN_DATE + ")" : "") + " |");
    for (const a of AGENTS) {
      const st = statusMeta(apiStatus((skill.agents || {})[a.id]));
      lines.push("| " + a.name + " | " + st.label + " |");
    }
    lines.push("| Auth | " + (c.keys ? "Requires API key / OAuth" + (env.length ? " — " + env.join(", ") : "") : "Zero-config in the SkillMaxx sandbox") + " |");
    lines.push("| 7-day stability | " + stabilityText(skill.slug) + " |");
    if (skill.repo_url) lines.push("| Source repo | " + skill.repo_url + " |");
    lines.push("| SkillMaxx listing | " + listingUrl(skill) + " |");
    lines.push("| Live badge | " + SITE + badgeUrl(skill) + " |");
    lines.push("| Audit link | " + shareUrl(skill.slug) + " |");
    lines.push("");
    lines.push("Verdict: **" + ready.label + "**. Pass means install and load in a clean sandbox with no credentials. Requires API key / OAuth is amber, not Failed.");
    lines.push("");
    lines.push("Report: " + listingUrl(skill));
    return lines.join("\n");
  }

  function markdownForBatch(rows) {
    const lines = [];
    lines.push("## SkillMaxx batch `.mcp.json` pre-install audit");
    lines.push("");
    lines.push("| Server | Match | Verdict | Pass score | Auth | 7-day stability |");
    lines.push("|---|---|---|---|---|---|");
    for (const row of rows) {
      if (!row.skill) {
        lines.push("| `" + row.name + "` | Unlisted | Unlisted in SkillMaxx | — | — | Submit at " + SITE + "/submit/ |");
        continue;
      }
      const ready = readiness(row.skill);
      const c = counts(row.skill);
      lines.push("| `" + row.name + "` | " + row.skill.name + " (`" + row.skill.slug + "`) | " + ready.flag + " | " + scoreText(row.skill) + " | " + (c.keys ? "Requires API key / OAuth" : "Zero-config") + " | " + stabilityText(row.skill.slug) + " |");
    }
    const listed = rows.filter((r) => r.skill);
    const failing = listed.filter((r) => readiness(r.skill).key === "failing").length;
    const mixed = listed.filter((r) => readiness(r.skill).key === "mixed").length;
    const keys = listed.filter((r) => readiness(r.skill).key === "needs_key").length;
    const unlisted = rows.filter((r) => !r.skill).length;
    let verdict = "Ready — All passing";
    if (failing) verdict = "Failing";
    else if (mixed) verdict = "Mixed / Partial";
    else if (keys) verdict = "Requires API key / OAuth";
    else if (unlisted) verdict = "Unlisted";
    lines.push("");
    lines.push("Verdict: **" + verdict + "**. " + rows.length + " server" + (rows.length === 1 ? "" : "s") + " audited" + (RUN_DATE ? " against the " + RUN_DATE + " SkillMaxx run" : "") + ". Requires API key / OAuth is amber, not Failed.");
    if (unlisted) lines.push("Unlisted servers can be submitted at " + SITE + "/submit/.");
    lines.push("");
    lines.push("Audit: " + SITE + "/tools/mcp-audit/");
    return lines.join("\n");
  }

  function matrixHtml(skill) {
    return `<ul class="agentbreak ma-matrix">${AGENTS.map((a) => {
      const st = statusMeta(apiStatus((skill.agents || {})[a.id]));
      return `<li><span><i class="ad" style="--c:${esc(a.color)}"></i>${esc(a.name)}</span><span class="st ${st.cls}">${esc(st.label)}</span></li>`;
    }).join("")}</ul>`;
  }

  function checklistHtml(skill, spec) {
    const c = counts(skill);
    const env = envList(skill, spec);
    const auth = c.keys
      ? `<li><span class="st needs_key">Requires API key / OAuth</span> The SkillMaxx sandbox has no credentials. This is not a Failed result.${env.length ? " Export " + env.map((n) => "<code>" + esc(n) + "</code>").join(", ") + " before install." : " Add the vendor API key or complete OAuth in your agent."}</li>`
      : `<li><span class="st tested">Zero-config</span> Last night's sandbox run did not stop at an API key or OAuth prompt.</li>`;
    const repo = skill.repo_url
      ? `<li>Source repo: <a href="${esc(skill.repo_url)}" rel="noopener">${esc(skill.repo_url)}</a></li>`
      : `<li>Source repo: not listed in <code>/api/skills.json</code>.</li>`;
    return `<ul class="ma-check">
      ${auth}
      ${repo}
      <li>SkillMaxx listing: <a href="/skills/${esc(skill.slug)}/">/skills/${esc(skill.slug)}/</a></li>
      <li>Live badge: <a href="${esc(badgeUrl(skill))}"><img class="ma-badge" src="${esc(badgeUrl(skill))}" alt="SkillMaxx badge for ${esc(skill.name)}" height="20"></a></li>
    </ul>`;
  }

  function stabilityHtml(slug) {
    const text = stabilityText(slug);
    const extra = trendNote(slug);
    const stable = text.indexOf("Stable") === 0;
    return `<p class="ma-stable${stable ? " ok" : ""}">${esc(text)}${extra ? " " + esc(extra) : ""}</p>`;
  }

  function cardHtml(skill, opts) {
    opts = opts || {};
    const ready = readiness(skill);
    const c = counts(skill);
    return `<article class="ma-card" data-slug="${esc(skill.slug)}">
      <div class="ma-cardhead">
        <div>
          <h3 class="h3"><a href="/skills/${esc(skill.slug)}/">${esc(skill.name)}</a></h3>
          <p class="muted">${esc(skill.kind || "skill")} · ${esc(skill.category || "")} · ${esc(scoreText(skill))}${RUN_DATE ? " · " + esc(RUN_DATE) : ""}</p>
        </div>
        <span class="st ma-ready ${ready.cls}">${esc(ready.label)}</span>
      </div>
      ${opts.match ? `<p class="muted">Matched <code>${esc(opts.server)}</code> on ${esc(opts.match)}.</p>` : ""}
      <h4 class="ma-h">5-agent compatibility</h4>
      ${matrixHtml(skill)}
      <p class="muted">Pass score uses only the ${c.tested} agent${c.tested === 1 ? "" : "s"} SkillMaxx actually tested. N/A stays out of the denominator. Requires API key / OAuth stays amber.</p>
      <h4 class="ma-h">Auth &amp; operational checklist</h4>
      ${checklistHtml(skill, opts.spec)}
      <h4 class="ma-h">Recent 7-day stability</h4>
      ${stabilityHtml(skill.slug)}
      <div class="stack-actions ma-actions">
        <button class="btn sm" type="button" data-copy-md="${esc(skill.slug)}">Copy Markdown Team Approval Summary</button>
        <button class="btn ghost sm" type="button" data-copy-link="${esc(skill.slug)}">Copy Shareable Audit Link</button>
      </div>
    </article>`;
  }

  function unlistedHtml(name) {
    return `<article class="ma-card unlisted" data-server="${esc(name)}">
      <div class="ma-cardhead">
        <div>
          <h3 class="h3">${esc(name)}</h3>
          <p class="muted">No SkillMaxx listing matched this server key, package, or URL.</p>
        </div>
        <span class="st unknown ma-ready">Unlisted</span>
      </div>
      <p>This add-on is unlisted in SkillMaxx. Submit it so the nightly harness can install-test it: <a href="/submit/">Submit a skill</a>.</p>
    </article>`;
  }

  function hitsFor(q) {
    const t = String(q || "").toLowerCase().trim();
    let hits = SKILLS.filter((s) => !t || s.name.toLowerCase().includes(t) || s.slug.includes(t) || (s.category || "").toLowerCase().includes(t) || (s.kind || "").toLowerCase().includes(t));
    if (selected) {
      const sel = hits.find((s) => s.slug === selected);
      if (sel) hits = [sel, ...hits.filter((s) => s.slug !== selected)];
    }
    return hits.slice(0, 40);
  }

  function renderSuggest() {
    const q = $("#ma-q");
    const list = $("#ma-suggest");
    const n = $("#ma-n");
    const hits = hitsFor(q.value);
    n.textContent = (q.value || "").trim() ? hits.length + " shown" : SKILLS.length + " listings";
    if (!hits.length) {
      list.innerHTML = `<li class="muted">No matches</li>`;
      list.hidden = false;
      return;
    }
    list.innerHTML = hits.map((s, i) => {
      const ready = readiness(s);
      return `<li role="option" id="ma-opt-${esc(s.slug)}" aria-selected="${s.slug === selected ? "true" : "false"}"><button type="button" class="ma-pick${s.slug === selected ? " on" : ""}${i === activeIndex ? " active" : ""}" data-slug="${esc(s.slug)}"><b>${esc(s.name)}</b><small>${esc(s.slug)} · ${esc(s.kind)} · ${esc(ready.label)}</small></button></li>`;
    }).join("");
    list.hidden = false;
  }

  function setMode(next) {
    mode = next === "batch" ? "batch" : "single";
    $$("[data-mode]").forEach((b) => {
      const on = b.dataset.mode === mode;
      b.classList.toggle("on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    $("#ma-single").hidden = mode !== "single";
    $("#ma-batch").hidden = mode !== "batch";
  }

  function syncUrl(slug) {
    const path = slug ? location.pathname + "?skill=" + encodeURIComponent(slug) : location.pathname;
    history.replaceState(null, "", path);
  }

  function showSingle(slug, push) {
    const skill = BY_SLUG[slug];
    const empty = $("#ma-empty");
    const out = $("#ma-out");
    if (!skill) {
      selected = "";
      lastSingle = null;
      empty.hidden = false;
      empty.textContent = slug ? "No catalog add-on matched that slug. Search the list or pick an example." : "Search the catalog or pick an example to run a pre-install audit.";
      out.hidden = true;
      out.innerHTML = "";
      if (push !== false) syncUrl("");
      renderSuggest();
      return;
    }
    selected = skill.slug;
    lastSingle = skill;
    $("#ma-q").value = skill.name;
    empty.hidden = true;
    out.hidden = false;
    out.innerHTML = cardHtml(skill);
    $("#ma-suggest").hidden = true;
    if (push !== false) syncUrl(skill.slug);
  }

  function hostOf(url) {
    try { return new URL(String(url).replace(/^git\+/, "")).hostname.replace(/^www\./, "").toLowerCase(); }
    catch { return ""; }
  }

  function tokensFromSpec(name, spec) {
    const keys = new Set();
    const packages = new Set();
    const urls = new Set();
    const hosts = new Set();
    const add = (set, v) => {
      const s = String(v || "").trim().toLowerCase().replace(/\/+$/, "");
      if (s && s.length >= 2) set.add(s);
    };
    add(keys, name);
    add(keys, String(name || "").replace(/^@[^/]+\//, ""));
    const cmd = spec && spec.command;
    const args = Array.isArray(spec && spec.args) ? spec.args : [];
    if (cmd && !SKIP_PKG.has(String(cmd).toLowerCase())) add(packages, cmd);
    for (const a of args) {
      const raw = String(a || "");
      if (!raw || raw.startsWith("-")) continue;
      if (/^https?:\/\//i.test(raw)) {
        add(urls, raw);
        const h = hostOf(raw);
        if (h) add(hosts, h);
      } else {
        const pkg = raw.replace(/@[\d^~*].*$/, "").replace(/@latest$/i, "");
        if (!SKIP_PKG.has(pkg.toLowerCase())) add(packages, pkg);
      }
    }
    if (spec && spec.url) {
      add(urls, spec.url);
      const h = hostOf(spec.url);
      if (h) add(hosts, h);
    }
    return { keys, packages, urls, hosts };
  }

  function lookupBySlug(slug) {
    return LOOKUP.find((s) => s.s === slug) || null;
  }

  function scoreMatch(name, spec, skill) {
    const t = tokensFromSpec(name, spec);
    const look = lookupBySlug(skill.slug) || {};
    const lookKeys = (look.keys || []).map((k) => String(k).toLowerCase());
    const lookPkg = (look.pkg || []).map((k) => String(k).toLowerCase());
    const lookUrls = (look.urls || []).map((k) => String(k).toLowerCase());
    const lookHosts = (look.hosts || []).map((k) => String(k).toLowerCase());
    let score = 0;
    const why = [];
    const keyHit = [...t.keys].find((k) => k === skill.slug || k === String(skill.name || "").toLowerCase() || lookKeys.includes(k));
    if (keyHit) { score += 8; why.push("server key"); }
    const pkgHit = [...t.packages].find((p) => lookPkg.includes(p) || lookPkg.some((sp) => sp.endsWith("/" + p) || p.endsWith("/" + sp)) || p.includes(skill.slug));
    if (pkgHit) { score += 10; why.push("package " + pkgHit); }
    const urlHit = [...t.urls].find((u) => lookUrls.some((su) => u.includes(su) || su.includes(u)) || (skill.repo_url && u.includes(String(skill.repo_url).toLowerCase())) || u.includes(skill.slug));
    if (urlHit) { score += 9; why.push("URL"); }
    const hostHit = [...t.hosts].find((h) => lookHosts.includes(h) && h !== "github.com" && h !== "npmjs.com" && h !== "www.npmjs.com");
    if (hostHit) { score += 6; why.push("domain " + hostHit); }
    return { score, why };
  }

  function matchSkill(name, spec) {
    let best = null;
    for (const skill of SKILLS) {
      const { score, why } = scoreMatch(name, spec, skill);
      if (score <= 0) continue;
      if (!best || score > best.score) best = { skill, score, why };
    }
    return best && best.score >= 6 ? best : null;
  }

  function parseServers(text) {
    const raw = String(text || "").trim();
    if (!raw) throw new Error("Paste a .mcp.json or .cursor/mcp.json snippet first.");
    let obj;
    try { obj = JSON.parse(raw); }
    catch (e) { throw new Error("That snippet is not valid JSON. Paste a .mcp.json object with mcpServers."); }
    const servers = obj.mcpServers || obj.servers || (obj.mcp && obj.mcp.servers) || null;
    if (!servers || typeof servers !== "object" || Array.isArray(servers)) {
      throw new Error("No mcpServers object found. Claude Code uses mcpServers; Cursor uses the same object in .cursor/mcp.json.");
    }
    return servers;
  }

  function runBatch() {
    const err = $("#ma-batch-err");
    const out = $("#ma-batch-out");
    const sum = $("#ma-batch-sum");
    err.hidden = true;
    try {
      const servers = parseServers($("#ma-json").value);
      const names = Object.keys(servers);
      if (!names.length) throw new Error("The mcpServers object is empty.");
      const rows = names.map((name) => {
        const spec = servers[name] || {};
        const hit = matchSkill(name, spec);
        return { name, spec, skill: hit ? hit.skill : null, why: hit ? hit.why.join(", ") : "" };
      });
      lastBatch = rows;
      const flags = { Passing: 0, "Requires API key / OAuth": 0, "Mixed / Partial": 0, Failing: 0, "Unlisted in SkillMaxx": 0 };
      for (const row of rows) {
        const flag = row.skill ? readiness(row.skill).flag : "Unlisted in SkillMaxx";
        flags[flag] = (flags[flag] || 0) + 1;
      }
      sum.textContent = names.length + " server" + (names.length === 1 ? "" : "s") + " audited. " +
        Object.entries(flags).filter(([, n]) => n).map(([k, n]) => n + " " + k).join(" · ") +
        ". Requires API key / OAuth stays amber, never Failed.";
      out.hidden = false;
      out.innerHTML = rows.map((row) => row.skill ? cardHtml(row.skill, { server: row.name, match: row.why, spec: row.spec }) : unlistedHtml(row.name)).join("") +
        `<div class="stack-actions ma-actions">
          <button class="btn sm" type="button" id="ma-batch-md">Copy Markdown Team Approval Summary</button>
          <button class="btn ghost sm" type="button" id="ma-batch-link">Copy Shareable Audit Link</button>
        </div>`;
    } catch (e) {
      lastBatch = null;
      out.hidden = true;
      out.innerHTML = "";
      err.hidden = false;
      err.textContent = e.message || "Could not audit that config.";
    }
  }

  function bind() {
    $$("[data-mode]").forEach((b) => b.addEventListener("click", () => setMode(b.dataset.mode)));
    $$("[data-quick]").forEach((b) => b.addEventListener("click", () => {
      setMode("single");
      showSingle(b.dataset.quick);
    }));
    const q = $("#ma-q");
    q.addEventListener("input", () => { activeIndex = -1; renderSuggest(); });
    q.addEventListener("focus", renderSuggest);
    q.addEventListener("keydown", (e) => {
      const hits = hitsFor(q.value);
      if (e.key === "ArrowDown") { e.preventDefault(); activeIndex = Math.min(hits.length - 1, activeIndex + 1); renderSuggest(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); activeIndex = Math.max(0, activeIndex - 1); renderSuggest(); }
      else if (e.key === "Enter") {
        e.preventDefault();
        const pick = hits[activeIndex] || hits[0];
        if (pick) showSingle(pick.slug);
      } else if (e.key === "Escape") {
        $("#ma-suggest").hidden = true;
      }
    });
    $("#ma-suggest").addEventListener("click", (e) => {
      const b = e.target.closest("[data-slug]");
      if (b) showSingle(b.dataset.slug);
    });
    document.addEventListener("click", (e) => {
      if (!e.target.closest(".ma-combo")) $("#ma-suggest").hidden = true;
    });
    $("#ma-sample").addEventListener("click", () => {
      $("#ma-json").value = SAMPLE;
      runBatch();
    });
    $("#ma-audit").addEventListener("click", runBatch);
    $("#ma-clear").addEventListener("click", () => {
      $("#ma-json").value = "";
      $("#ma-batch-out").hidden = true;
      $("#ma-batch-out").innerHTML = "";
      $("#ma-batch-err").hidden = true;
      $("#ma-batch-sum").textContent = "Paste a config or load the sample .mcp.json.";
      lastBatch = null;
    });
    root.addEventListener("click", (e) => {
      const md = e.target.closest("[data-copy-md]");
      if (md) {
        const skill = BY_SLUG[md.dataset.copyMd];
        if (!skill) return;
        const row = (lastBatch || []).find((r) => r.skill && r.skill.slug === skill.slug);
        toastCopy(markdownForSkill(skill, row || {}), md);
        return;
      }
      const link = e.target.closest("[data-copy-link]");
      if (link) {
        toastCopy(shareUrl(link.dataset.copyLink), link);
        return;
      }
      if (e.target.id === "ma-batch-md" && lastBatch) toastCopy(markdownForBatch(lastBatch), e.target);
      if (e.target.id === "ma-batch-link") toastCopy(location.origin + location.pathname, e.target);
    });
  }

  async function boot() {
    const note = $("#ma-load");
    try {
      const [skills, changelog, trends, lookup] = await Promise.all([
        loadJson("/api/skills.json"),
        loadJson("/api/changelog.json"),
        loadJson("/api/trends.json"),
        loadJson("/tools/mcp-lookup.json").catch(() => ({ skills: [] })),
      ]);
      SKILLS = skills.items || [];
      BY_SLUG = Object.fromEntries(SKILLS.map((s) => [s.slug, s]));
      LOOKUP = lookup.skills || [];
      CHANGELOG = changelog;
      TRENDS = trends;
      RUN_DATE = skills.run_date || changelog.run_date || trends.run_date || "";
      note.textContent = SKILLS.length + " catalog add-ons from /api/skills.json" + (RUN_DATE ? " · last tested " + RUN_DATE : "") + ".";
      bind();
      $("#ma-n").textContent = SKILLS.length + " listings";
      const start = new URLSearchParams(location.search).get("skill");
      if (start) showSingle(start.trim());
    } catch (e) {
      note.textContent = "Could not load /api/skills.json, /api/changelog.json, or /api/trends.json. Reload the page.";
    }
  }

  boot();
})();
