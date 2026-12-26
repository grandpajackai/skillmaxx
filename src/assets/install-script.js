(() => {
  const root = document.querySelector("[data-tool=install-script]");
  if (!root) return;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const BASE = window.SMX_BASE || "";
  const SITE = "https://skillmaxx.gilventures.ai";
  const AGENT_IDS = ["claude_code", "cursor", "codex", "grok_build", "pi"];
  const AGENT_SLUG = {
    claude_code: "claude-code",
    cursor: "cursor",
    codex: "codex",
    grok_build: "grok-build",
    pi: "pi",
    all: "all",
  };
  const SLUG_AGENT = {
    "claude-code": "claude_code",
    claude_code: "claude_code",
    cursor: "cursor",
    codex: "codex",
    "grok-build": "grok_build",
    grok_build: "grok_build",
    pi: "pi",
    all: "all",
  };
  const AGENT_BIN = {
    claude_code: "claude",
    cursor: "python3",
    codex: "codex",
    grok_build: "grok",
    pi: "pi",
  };
  const STATUS = {
    tested: "Passing",
    needs_key: "Requires API key / OAuth",
    failed: "Failing",
    documented: "Verified from docs",
    unknown: "Not yet tested",
  };
  const PRESETS = {
    starter: ["mcp-git", "github", "context7", "mcp-memory", "mcp-fetch"],
    web: ["playwright", "chrome-devtools-mcp", "browser-devtools-mcp", "browserless"],
    db: ["yawlabs-postgres-mcp", "supabase", "prisma", "duckdb-skills", "nestjs"],
    github: ["github", "mcp-git", "linear", "slack", "notion"],
  };
  const ENV_HINTS = {
    "postman-postman-mcp-server": ["POSTMAN_API_KEY"],
    "zereight-mcp-gitlab": ["GITLAB_PERSONAL_ACCESS_TOKEN"],
    "taazkareem-clickup-mcp-server": ["CLICKUP_API_KEY", "CLICKUP_TEAM_ID"],
    "currents-mcp": ["CURRENTS_API_KEY"],
    browserless: ["BROWSERLESS_TOKEN"],
    xainvault: ["XAINVAULT_ACCESS_KEY"],
    superagnt: ["SUPERAGNT_OAUTH"],
    qovia: ["QOVIA_API_KEY"],
  };
  const GENERIC_MCP = { mcp: 1, server: 1, mcp_server: 1, "mcp-server": 1 };

  let DATA = JSON.parse($("#is-data").textContent);
  let selected = [];
  let filter = "all";
  let tab = "sh";
  let shText = "";
  let envText = "";
  let urlText = SITE + "/tools/install-script/";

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
  function downloadFile(name, text, mime) {
    const blob = new Blob([text], { type: mime || "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }
  function agentSlug() {
    const el = $("input[name=is-agent]:checked");
    return (el && el.value) || "claude-code";
  }
  function agentId() {
    return SLUG_AGENT[agentSlug()] || "claude_code";
  }
  function agentMeta(id) {
    if (id === "all") return { id: "all", name: "All 5 Agents", color: "#C6F432" };
    return DATA.agents.filter((a) => a.id === id)[0] || DATA.agents[0];
  }
  function skillBySlug(slug) {
    return DATA.skills.filter((s) => s.s === slug)[0] || null;
  }
  function mapApiStatus(st) {
    if (st === "passed" || st === "tested" || st === "pass") return "tested";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "fail" || st === "broken" || st === "pending" || st === "flaky") return "failed";
    if (st === "documented") return "documented";
    if (st === "not_applicable" || st === "n/a") return "unknown";
    return st || "unknown";
  }
  function statusOf(skill, id) {
    const agent = id || agentId();
    if (agent === "all") {
      const sts = AGENT_IDS.map((a) => mapApiStatus((skill.e || {})[a]));
      if (sts.some((s) => s === "failed")) return "failed";
      if (sts.some((s) => s === "needs_key")) return "needs_key";
      if (sts.some((s) => s === "tested")) return "tested";
      if (sts.some((s) => s === "documented")) return "documented";
      return "unknown";
    }
    return mapApiStatus((skill.e || {})[agent]);
  }
  function statusClass(st) {
    if (st === "tested") return "tested";
    if (st === "needs_key") return "needs_key";
    if (st === "failed") return "failed";
    if (st === "documented") return "documented";
    return "unknown";
  }
  function statusLabel(st) {
    return STATUS[st] || st;
  }
  function matchesFilter(skill) {
    if (filter === "all") return true;
    const id = agentId();
    if (id === "all") {
      const sts = AGENT_IDS.map((a) => mapApiStatus((skill.e || {})[a]));
      if (filter === "passing") return sts.some((s) => s === "tested");
      if (filter === "needs_key") return sts.some((s) => s === "needs_key");
      return true;
    }
    const st = statusOf(skill, id);
    if (filter === "passing") return st === "tested";
    if (filter === "needs_key") return st === "needs_key";
    return true;
  }

  function envNames(skill) {
    const names = [];
    const blob = [skill.o || "", skill.d || ""].concat(Object.keys(skill.i || {}).map((k) => skill.i[k] || "")).join("\n");
    blob.replace(/\$\{?([A-Z][A-Z0-9_]{2,})\}?/g, (_, n) => { if (!names.includes(n)) names.push(n); return _; });
    blob.replace(/\b([A-Z][A-Z0-9_]*(?:API_KEY|ACCESS_KEY|TOKEN|SECRET|PAT))\b/g, (_, n) => { if (!names.includes(n)) names.push(n); return _; });
    (ENV_HINTS[skill.s] || []).forEach((n) => { if (!names.includes(n)) names.push(n); });
    const keyed = AGENT_IDS.some((a) => mapApiStatus((skill.e || {})[a]) === "needs_key") || statusOf(skill) === "needs_key";
    if (!names.length && keyed) names.push("YOUR_API_KEY_HERE");
    return names;
  }

  function isSafeShell(cmd) {
    const s = String(cmd || "");
    if (!s || /[\n\r]/.test(s)) return false;
    if (/[;|`]/.test(s) || /\$\(/.test(s) || /&&|\|\|/.test(s)) return false;
    if (/(^|[^\\])&/.test(s.replace(/"[^"]*"/g, "").replace(/'[^']*'/g, ""))) return false;
    return true;
  }

  function parseJsonBlob(cmd) {
    const m = String(cmd || "").match(/\{[\s\S]*"mcpServers"[\s\S]*\}/);
    if (!m) return null;
    try {
      const obj = JSON.parse(m[0]);
      const servers = obj.mcpServers || {};
      const name = Object.keys(servers)[0];
      if (!name) return null;
      return { name, spec: servers[name] };
    } catch (e) {
      return null;
    }
  }

  function uniqueName(base, used, slug) {
    let name = (!base || GENERIC_MCP[String(base).toLowerCase()]) ? slug.replace(/[^A-Za-z0-9_-]+/g, "-") : base;
    if (!used[name]) { used[name] = slug; return name; }
    const alt = slug.replace(/[^A-Za-z0-9_-]+/g, "-");
    if (!used[alt]) { used[alt] = slug; return alt; }
    let i = 2;
    while (used[alt + "-" + i]) i += 1;
    used[alt + "-" + i] = slug;
    return alt + "-" + i;
  }

  function commentStatus(skill, id) {
    const date = DATA.date ? " " + DATA.date : "";
    if (id === "all") {
      return AGENT_IDS.map((a) => agentMeta(a).name + ": " + statusLabel(statusOf(skill, a))).join(" · ") + (date ? " · nightly" + date : "");
    }
    return agentMeta(id).name + ": " + statusLabel(statusOf(skill, id)) + (date ? " · SkillMaxx nightly" + date : "");
  }

  function planFor(skill, id) {
    const raw = ((skill.i || {})[id] || "").trim();
    const st = statusOf(skill, id);
    const head = "# " + skill.n + " (" + skill.s + ") — " + commentStatus(skill, id);
    if (!raw) return { lines: [head, "# No official " + agentMeta(id).name + " install command on the listing."], bins: [], needsPython: false, needsNode: false, needsUvx: false };
    if (/^Auto-loaded/i.test(raw)) return { lines: [head, "# " + raw], bins: [], needsPython: false, needsNode: false, needsUvx: false };
    if (id === "cursor" && /mcp\.json/.test(raw)) {
      const parsed = parseJsonBlob(raw);
      if (!parsed) return { lines: [head, "# Cursor listing: " + raw.replace(/\n/g, " ")], bins: [], needsPython: false, needsNode: false, needsUvx: false };
      return { lines: [head], cursor: parsed, bins: [], needsPython: true, needsNode: false, needsUvx: false };
    }
    if (id === "codex" && /config\.toml/.test(raw)) {
      return { lines: [head], toml: raw.replace(/^~\/\.codex\/config\.toml:\s*/, ""), bins: ["codex"], needsPython: true, needsNode: false, needsUvx: false };
    }
    let cmd = raw;
    if (id === "claude_code" && cmd.indexOf("/plugin install ") === 0) cmd = "claude plugin install " + cmd.slice("/plugin install ".length);
    if (!isSafeShell(cmd)) return { lines: [head, "# Catalog command held back because it is not a single safe shell line.", "# " + raw.replace(/\n/g, " ")], bins: [], needsPython: false, needsNode: false, needsUvx: false };
    const bins = [];
    if (id !== "cursor") bins.push(AGENT_BIN[id]);
    const needsNode = /\bnpx\b/.test(cmd);
    const needsUvx = /\buvx\b/.test(cmd);
    const lines = [head];
    if (st === "needs_key") lines.push("# Requires API key / OAuth — export values from .env before starting the agent.");
    if (st === "failed") lines.push("# Last night this add-on failed in " + agentMeta(id).name + ". The command is listed so the team can retry after an upstream fix.");
    lines.push(cmd);
    return { lines, bins, needsPython: false, needsNode, needsUvx };
  }

  function cursorMergeBlock(entries) {
    const payload = JSON.stringify(entries);
    return [
      "# Merge selected Cursor MCP servers into ~/.cursor/mcp.json without dropping existing servers.",
      "python3 - \"$HOME/.cursor/mcp.json\" <<'PY'",
      "import json, os, sys",
      "path = sys.argv[1]",
      "os.makedirs(os.path.dirname(path), exist_ok=True)",
      "data = {\"mcpServers\": {}}",
      "if os.path.exists(path):",
      "    with open(path, encoding=\"utf-8\") as fh:",
      "        data = json.load(fh)",
      "servers = data.setdefault(\"mcpServers\", {})",
      "incoming = json.loads(" + JSON.stringify(payload) + ")",
      "for name, spec in incoming:",
      "    servers[name] = spec",
      "with open(path, \"w\", encoding=\"utf-8\") as fh:",
      "    json.dump(data, fh, indent=2)",
      "    fh.write(\"\\n\")",
      "print(\"Updated\", path)",
      "PY",
    ];
  }

  function tomlAppendBlock(chunks) {
    const payload = JSON.stringify(chunks);
    return [
      "# Append Codex MCP tables that are not already in ~/.codex/config.toml.",
      "python3 - \"$HOME/.codex/config.toml\" <<'PY'",
      "import json, os, sys",
      "path = sys.argv[1]",
      "os.makedirs(os.path.dirname(path), exist_ok=True)",
      "text = open(path, encoding=\"utf-8\").read() if os.path.exists(path) else \"\"",
      "chunks = json.loads(" + JSON.stringify(payload) + ")",
      "added = []",
      "for chunk in chunks:",
      "    header = chunk.splitlines()[0].strip() if chunk.splitlines() else \"\"",
      "    if header and header not in text:",
      "        added.append(chunk.rstrip())",
      "if added:",
      "    with open(path, \"a\", encoding=\"utf-8\") as fh:",
      "        if text and not text.endswith(\"\\n\"): fh.write(\"\\n\")",
      "        fh.write(\"\\n\".join(added) + \"\\n\")",
      "print(\"Updated\", path)",
      "PY",
    ];
  }

  function agentsInScope() {
    return agentId() === "all" ? AGENT_IDS.slice() : [agentId()];
  }

  function buildScript() {
    const items = selected.map(skillBySlug).filter(Boolean);
    const scope = agentsInScope();
    const date = DATA.date || "unknown";
    const lines = [
      "#!/usr/bin/env bash",
      "set -euo pipefail",
      "",
      "# SkillMaxx team MCP onboarding script",
      "# Nightly catalog date: " + date,
      "# Target: " + agentMeta(agentId()).name,
      "# Requires API key / OAuth is auth-gated, never Failed.",
      "# Generated by " + SITE + "/tools/install-script/",
      "",
      "need() {",
      "  command -v \"$1\" >/dev/null 2>&1 || { echo \"Missing prerequisite: $1\" >&2; exit 1; }",
      "}",
      "",
      "echo \"Checking prerequisites...\"",
      "need bash",
    ];
    if (!items.length) {
      lines.push("echo \"No add-ons selected. Re-run the SkillMaxx generator and pick a team stack.\"");
      lines.push("exit 0");
      return lines.join("\n") + "\n";
    }

    const bins = new Set();
    let needsNode = false;
    let needsUvx = false;
    let needsPython = false;
    const body = [];

    scope.forEach((id) => {
      const used = {};
      const cursorEntries = [];
      const tomlChunks = [];
      const section = [];
      if (scope.length > 1) {
        section.push("");
        section.push("# ===== " + agentMeta(id).name + " =====");
      }
      items.forEach((skill) => {
        const plan = planFor(skill, id);
        (plan.bins || []).forEach((b) => bins.add(b));
        needsNode = needsNode || plan.needsNode;
        needsUvx = needsUvx || plan.needsUvx;
        needsPython = needsPython || plan.needsPython;
        plan.lines.forEach((ln) => section.push(ln));
        if (plan.cursor) {
          const name = uniqueName(plan.cursor.name, used, skill.s);
          cursorEntries.push([name, plan.cursor.spec]);
        }
        if (plan.toml) tomlChunks.push(plan.toml);
        section.push("");
      });
      if (cursorEntries.length) cursorMergeBlock(cursorEntries).forEach((ln) => section.push(ln));
      if (tomlChunks.length) {
        needsPython = true;
        bins.add("codex");
        tomlAppendBlock(tomlChunks).forEach((ln) => section.push(ln));
      }
      if (id === "claude_code") {
        section.push("echo \"Verifying Claude Code...\"");
        section.push("claude plugin list");
        section.push("claude mcp list");
      } else if (id === "cursor") {
        section.push("echo \"Verifying Cursor MCP config...\"");
        section.push("test -f \"$HOME/.cursor/mcp.json\"");
      } else if (id === "codex") {
        section.push("echo \"Verifying Codex...\"");
        section.push("codex mcp list");
      } else if (id === "grok_build") {
        section.push("echo \"Verifying Grok Build...\"");
        section.push("grok mcp list");
      } else if (id === "pi") {
        section.push("echo \"Verifying Pi...\"");
        section.push("pi mcp list");
      }
      body.push.apply(body, section);
    });

    if (needsPython) bins.add("python3");
    if (needsNode) { bins.add("node"); bins.add("npx"); }
    if (needsUvx) bins.add("uvx");
    [...bins].sort().forEach((b) => lines.push("need " + b));
    if (items.some((s) => AGENT_IDS.some((a) => statusOf(s, a) === "needs_key"))) {
      lines.push("if [ -f .env ]; then set -a; . ./.env; set +a; fi");
    }
    lines.push.apply(lines, body);
    lines.push("");
    lines.push("echo \"SkillMaxx onboarding finished. Requires API key / OAuth add-ons still need values from .env.example.\"");
    return lines.join("\n") + "\n";
  }

  function buildEnv() {
    const items = selected.map(skillBySlug).filter(Boolean);
    const keyed = items.filter((s) => AGENT_IDS.some((a) => statusOf(s, a) === "needs_key") || statusOf(s) === "needs_key");
    const lines = [
      "# Requires API key / OAuth — never commit real keys",
      "# SkillMaxx team onboarding placeholders" + (DATA.date ? " · nightly " + DATA.date : ""),
      "# Copy to .env and fill values locally. Do not commit .env.",
      "",
    ];
    if (!keyed.length) {
      lines.push("# No selected add-on required an API key or OAuth in the latest SkillMaxx nightly run.");
      return lines.join("\n") + "\n";
    }
    const seen = {};
    keyed.forEach((skill) => {
      lines.push("# " + skill.n + " (" + skill.s + ") — Requires API key / OAuth");
      envNames(skill).forEach((n) => {
        if (n === "SUPERAGNT_OAUTH") {
          lines.push("# Complete SuperAGNT OAuth in the agent session after install.");
          return;
        }
        if (seen[n]) return;
        seen[n] = 1;
        lines.push(n + "=YOUR_API_KEY_HERE");
      });
      lines.push("");
    });
    return lines.join("\n");
  }

  function sharePath() {
    let q = "agent=" + encodeURIComponent(agentSlug());
    if (selected.length) q += "&skills=" + selected.map(encodeURIComponent).join(",");
    return "/tools/install-script/?" + q;
  }

  function syncUrl() {
    const next = sharePath();
    urlText = SITE + next;
    $("#is-url").textContent = urlText;
    if (history.replaceState) history.replaceState(null, "", next);
  }

  function renderWarnings() {
    const items = selected.map(skillBySlug).filter(Boolean);
    const list = $("#is-warn-list");
    const empty = $("#is-warn-empty");
    if (!items.length) {
      empty.hidden = false;
      list.innerHTML = "";
      return;
    }
    empty.hidden = true;
    const id = agentId();
    list.innerHTML = items.map((skill) => {
      if (id === "all") {
        const pills = AGENT_IDS.map((a) => {
          const st = statusOf(skill, a);
          return "<span class=\"st " + statusClass(st) + "\">" + esc(agentMeta(a).name) + ": " + esc(statusLabel(st)) + "</span>";
        }).join(" ");
        return "<li><b>" + esc(skill.n) + "</b> " + pills + "</li>";
      }
      const st = statusOf(skill, id);
      return "<li><b>" + esc(skill.n) + "</b> <span class=\"st " + statusClass(st) + "\">" + esc(statusLabel(st)) + "</span></li>";
    }).join("");
  }

  function renderSummary() {
    const items = selected.map(skillBySlug).filter(Boolean);
    if (!items.length) {
      $("#is-sum").textContent = "Nothing selected yet. Pick add-ons or use a preset.";
      $("#is-selected").innerHTML = "";
      return;
    }
    const id = agentId();
    const pass = items.filter((s) => statusOf(s, id === "all" ? "claude_code" : id) === "tested" || (id === "all" && AGENT_IDS.some((a) => statusOf(s, a) === "tested"))).length;
    const keyn = items.filter((s) => id === "all" ? AGENT_IDS.some((a) => statusOf(s, a) === "needs_key") : statusOf(s, id) === "needs_key").length;
    const failed = items.filter((s) => id === "all" ? AGENT_IDS.some((a) => statusOf(s, a) === "failed") : statusOf(s, id) === "failed").length;
    let t = items.length + " add-on" + (items.length === 1 ? "" : "s") + " selected for " + agentMeta(id).name + ".";
    if (id !== "all") t = pass + " of " + items.length + " selected add-on" + (items.length === 1 ? "" : "s") + " passed last night in " + agentMeta(id).name + ".";
    if (keyn) t += " " + keyn + " require" + (keyn === 1 ? "s" : "") + " API key / OAuth.";
    if (failed) t += " " + failed + " failed last night.";
    if (DATA.date) t += " Run date " + DATA.date + ".";
    $("#is-sum").textContent = t;
    $("#is-selected").innerHTML = items.map((s) => {
      const st = statusOf(s);
      return "<li><span>" + esc(s.n) + "</span> <span class=\"st " + statusClass(st) + "\">" + esc(statusLabel(st)) + "</span><button type=\"button\" data-remove=\"" + esc(s.s) + "\" aria-label=\"Remove " + esc(s.n) + "\">×</button></li>";
    }).join("");
  }

  function renderList() {
    const t = ($("#is-q").value || "").toLowerCase().trim();
    const c = $("#is-cat").value;
    const hits = DATA.skills.filter((s) => {
      if (!matchesFilter(s)) return false;
      if (c && s.c !== c) return false;
      if (!t) return true;
      return (s.n || "").toLowerCase().indexOf(t) >= 0 || (s.s || "").indexOf(t) >= 0 || (s.cl || "").toLowerCase().indexOf(t) >= 0 || (s.tl || "").toLowerCase().indexOf(t) >= 0;
    });
    $("#is-n").textContent = hits.length + " shown · " + DATA.skills.length + " catalog add-ons";
    $("#is-list").innerHTML = hits.map((s) => {
      const on = selected.indexOf(s.s) >= 0;
      let badge;
      if (agentId() === "all") {
        const pass = AGENT_IDS.filter((a) => statusOf(s, a) === "tested").length;
        const keys = AGENT_IDS.filter((a) => statusOf(s, a) === "needs_key").length;
        const fail = AGENT_IDS.filter((a) => statusOf(s, a) === "failed").length;
        const cls = fail ? "failed" : keys ? "needs_key" : pass ? "tested" : "unknown";
        const label = pass + "/5 passing" + (keys ? " · Requires API key / OAuth" : "") + (fail ? " · " + fail + " failing" : "");
        badge = "<span class=\"st " + cls + "\">" + esc(label) + "</span>";
      } else {
        const st = statusOf(s);
        badge = "<span class=\"st " + statusClass(st) + "\">" + esc(statusLabel(st)) + "</span>";
      }
      return "<li><button type=\"button\" class=\"pick" + (on ? " on" : "") + "\" data-add=\"" + esc(s.s) + "\"><b>" + esc(s.n) + "</b><small>" + esc(s.tl) + " · " + esc(s.cl) + " · " + badge + "</small></button></li>";
    }).join("") || "<li class=\"muted\">No add-ons match these filters.</li>";
  }

  function renderOutputs() {
    shText = buildScript();
    envText = buildEnv();
    $("#is-sh").textContent = shText;
    $("#is-env").textContent = envText;
    syncUrl();
  }

  function fillCats() {
    const map = {};
    DATA.skills.forEach((s) => { map[s.c] = s.cl; });
    const keys = Object.keys(map).sort((a, b) => map[a].localeCompare(map[b]));
    $("#is-cat").innerHTML = "<option value=\"\">All categories</option>" + keys.map((k) => "<option value=\"" + esc(k) + "\">" + esc(map[k]) + "</option>").join("");
  }

  function setTab(next) {
    tab = next;
    $$("[data-tab]").forEach((btn) => {
      const on = btn.getAttribute("data-tab") === tab;
      btn.classList.toggle("on", on);
      btn.setAttribute("aria-selected", on ? "true" : "false");
    });
    $("#is-panel-sh").hidden = tab !== "sh";
    $("#is-panel-env").hidden = tab !== "env";
    $("#is-panel-url").hidden = tab !== "url";
  }

  function refresh() {
    renderList();
    renderSummary();
    renderWarnings();
    renderOutputs();
  }

  function toggle(slug) {
    if (!skillBySlug(slug)) return;
    const i = selected.indexOf(slug);
    if (i >= 0) selected.splice(i, 1);
    else selected.push(slug);
    refresh();
  }

  function applyPreset(id) {
    selected = (PRESETS[id] || []).filter((slug) => !!skillBySlug(slug));
    refresh();
  }

  function readUrl() {
    const q = new URLSearchParams(location.search);
    const agent = SLUG_AGENT[q.get("agent") || ""] || "";
    if (agent) {
      const slug = AGENT_SLUG[agent] || agent;
      const radio = $("input[name=is-agent][value=\"" + slug + "\"]");
      if (radio) radio.checked = true;
    }
    const skills = (q.get("skills") || "").split(",").map((s) => s.trim()).filter(Boolean);
    selected = skills.filter((slug) => !!skillBySlug(slug));
  }

  async function loadJson(path) {
    const r = await fetch(BASE + path);
    if (!r.ok) throw new Error(path + " " + r.status);
    return r.json();
  }

  async function refreshLive() {
    try {
      const api = await loadJson("/api/skills.json");
      const rows = Array.isArray(api) ? api : (api && api.items) || [];
      const by = {};
      rows.forEach((row) => { by[row.slug] = row; });
      DATA.skills.forEach((skill) => {
        const row = by[skill.s];
        if (!row || !row.agents) return;
        skill.e = skill.e || {};
        AGENT_IDS.forEach((a) => {
          if (row.agents[a] && row.agents[a] !== "not_applicable") skill.e[a] = mapApiStatus(row.agents[a]);
        });
      });
      if (api && api.run_date) DATA.date = api.run_date;
      try {
        const summary = await loadJson("/api/summary.json");
        if (summary && (summary.run_date || summary.date)) DATA.date = summary.run_date || summary.date;
      } catch (e) {}
      const load = $("#is-load");
      if (load) load.textContent = DATA.skills.length + " catalog add-ons from /api/skills.json";
      refresh();
    } catch (e) {
      const load = $("#is-load");
      if (load) load.textContent = DATA.skills.length + " catalog add-ons (embedded nightly data)";
    }
  }

  fillCats();
  readUrl();
  $$("input[name=is-agent]").forEach((r) => r.addEventListener("change", refresh));
  $("#is-q").addEventListener("input", renderList);
  $("#is-cat").addEventListener("change", renderList);
  $$("[data-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      filter = btn.getAttribute("data-filter");
      $$("[data-filter]").forEach((b) => {
        const on = b === btn;
        b.classList.toggle("on", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      renderList();
    });
  });
  $("#is-list").addEventListener("click", (e) => {
    const b = e.target.closest("[data-add]");
    if (b) toggle(b.getAttribute("data-add"));
  });
  $("#is-selected").addEventListener("click", (e) => {
    const b = e.target.closest("[data-remove]");
    if (b) toggle(b.getAttribute("data-remove"));
  });
  $("#is-clear").addEventListener("click", () => { selected = []; refresh(); });
  $$("[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => applyPreset(btn.getAttribute("data-preset")));
  });
  $$("[data-tab]").forEach((btn) => btn.addEventListener("click", () => setTab(btn.getAttribute("data-tab"))));
  $("#is-copy-sh").addEventListener("click", (e) => toastCopy(shText, e.currentTarget));
  $("#is-copy-sh-btn").addEventListener("click", (e) => toastCopy(shText, e.currentTarget));
  $("#is-copy-env").addEventListener("click", (e) => toastCopy(envText, e.currentTarget));
  $("#is-copy-env-btn").addEventListener("click", (e) => toastCopy(envText, e.currentTarget));
  $("#is-copy-url").addEventListener("click", (e) => toastCopy(urlText, e.currentTarget));
  $("#is-dl-sh").addEventListener("click", () => downloadFile("setup-mcp.sh", shText, "text/x-shellscript"));
  $("#is-dl-env").addEventListener("click", () => downloadFile(".env.example", envText, "text/plain"));
  refresh();
  refreshLive();
})();
