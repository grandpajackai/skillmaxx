(() => {
  const root = document.querySelector("[data-tool=ci-snippet]");
  if (!root) return;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const BASE = window.SMX_BASE || "";
  const SITE = "https://skillmaxx.gilventures.ai";
  const API = SITE + "/api/skills.json";
  const AGENTS = [
    { id: "claude_code", slug: "claude-code", name: "Claude Code" },
    { id: "codex", slug: "codex", name: "Codex" },
    { id: "grok_build", slug: "grok-build", name: "Grok Build" },
    { id: "cursor", slug: "cursor", name: "Cursor" },
    { id: "pi", slug: "pi", name: "Pi" },
  ];
  const AGENT_BY = Object.fromEntries(AGENTS.flatMap((a) => [[a.id, a], [a.slug, a]]));
  const DEFAULT_AGENTS = ["claude_code", "cursor"];
  const PRESETS = {
    core: ["github", "mcp-git", "context7", "mcp-filesystem"],
    browser: ["playwright", "chrome-devtools-mcp", "browser-devtools-mcp", "browserless"],
    zerokey: ["mcp-git", "mcp-memory", "mcp-fetch", "mcp-time", "browser-devtools-mcp"],
  };
  const SAMPLE = `{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]
    },
    "fetch": {
      "command": "uvx",
      "args": ["mcp-server-fetch"]
    },
    "browserless": {
      "url": "https://mcp.browserless.io/mcp"
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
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
  let RUN_DATE = "";
  let selected = [];
  let yamlText = "";
  let shText = "";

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
    const blob = new Blob([text], { type: mime || "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }

  async function loadJson(path) {
    const r = await fetch(BASE + path);
    if (!r.ok) throw new Error(path + " " + r.status);
    return r.json();
  }

  function selectedAgents() {
    const ids = $$("input[name=ci-agent]:checked").map((el) => el.value).filter((id) => AGENT_BY[id]);
    return ids.length ? ids : [];
  }

  function keyPolicy() {
    return ($("input[name=ci-key]:checked") || {}).value === "fail" ? "fail" : "warn";
  }

  function schedule() {
    const v = ($("input[name=ci-schedule]:checked") || {}).value;
    return v === "pr" || v === "daily" ? v : "pr-weekly";
  }

  function skillBySlug(slug) {
    return BY_SLUG[slug] || null;
  }

  function apiStatus(st) {
    if (st === "passed" || st === "tested" || st === "pass") return "passed";
    if (st === "needs_key") return "needs_key";
    if (st === "failed" || st === "fail") return "failed";
    return "not_applicable";
  }

  function classify(status, policy) {
    const st = apiStatus(status);
    if (st === "passed") return { key: "pass", label: "Pass", cls: "tested", fail: false };
    if (st === "needs_key") {
      if (policy === "fail") return { key: "fail", label: "Requires API key / OAuth", cls: "needs_key", fail: true, ci: "Fail CI" };
      return { key: "warn", label: "Requires API key / OAuth", cls: "needs_key", fail: false, ci: "Warning" };
    }
    if (st === "failed") return { key: "fail", label: "Fail", cls: "failed", fail: true };
    return { key: "info", label: "Not tested", cls: "unknown", fail: false };
  }

  function listingUrl(skill, slug) {
    return (skill && skill.url) || (SITE + "/skills/" + slug + "/");
  }

  function runCheck(catalog, slugs, agents, policy) {
    const items = (catalog && catalog.items) || [];
    const by = Object.fromEntries(items.map((s) => [s.slug, s]));
    const rows = [];
    let pass = 0, warn = 0, fail = 0, info = 0;
    for (const slug of slugs) {
      const skill = by[slug];
      if (!skill) {
        rows.push({
          slug,
          name: slug,
          agent: "—",
          agentName: "—",
          result: { key: "fail", label: "Fail", cls: "failed", fail: true },
          note: "Slug not found in SkillMaxx catalog",
          url: SITE + "/skills/" + slug + "/",
        });
        fail += 1;
        continue;
      }
      for (const agent of agents) {
        const meta = AGENT_BY[agent] || { id: agent, name: agent };
        const result = classify((skill.agents || {})[meta.id], policy);
        if (result.key === "pass") pass += 1;
        else if (result.key === "warn") warn += 1;
        else if (result.key === "fail") fail += 1;
        else info += 1;
        rows.push({
          slug,
          name: skill.name || slug,
          agent: meta.id,
          agentName: meta.name,
          result,
          note: result.ci || "",
          url: listingUrl(skill, slug),
        });
      }
    }
    const overall = fail ? "fail" : warn ? "warn" : slugs.length && agents.length ? "pass" : "empty";
    return {
      runDate: (catalog && catalog.run_date) || RUN_DATE || "",
      rows,
      pass,
      warn,
      fail,
      info,
      overall,
      exitCode: fail ? 1 : 0,
    };
  }

  function pyList(values) {
    return "[" + values.map((v) => JSON.stringify(v)).join(", ") + "]";
  }

  function checkerPython(slugs, agents, policy) {
    return [
      "import json, os, sys",
      "from pathlib import Path",
      "",
      "SITE = " + JSON.stringify(SITE),
      "API = " + JSON.stringify(API),
      "SLUGS = " + pyList(slugs),
      "AGENTS = " + pyList(agents),
      "AGENT_NAME = {",
      '    "claude_code": "Claude Code",',
      '    "codex": "Codex",',
      '    "grok_build": "Grok Build",',
      '    "cursor": "Cursor",',
      '    "pi": "Pi",',
      "}",
      "KEY_POLICY = " + JSON.stringify(policy) + "  # warn | fail",
      "",
      "def load_catalog():",
      '    path = os.environ.get("SKILLMAXX_CATALOG")',
      "    if path and Path(path).is_file():",
      '        return json.loads(Path(path).read_text(encoding="utf-8"))',
      "    import urllib.request",
      "    with urllib.request.urlopen(API) as resp:",
      '        return json.loads(resp.read().decode("utf-8"))',
      "",
      "def classify(status):",
      '    st = str(status or "")',
      '    if st in ("passed", "tested", "pass"):',
      '        return "pass", "Pass", False',
      '    if st == "needs_key":',
      '        if KEY_POLICY == "fail":',
      '            return "fail", "Requires API key / OAuth", True',
      '        return "warn", "Requires API key / OAuth", False',
      '    if st in ("failed", "fail"):',
      '        return "fail", "Fail", True',
      '    return "info", "Not tested", False',
      "",
      "def md_escape(text):",
      '    return str(text or "").replace("|", "\\\\|")',
      "",
      "catalog = load_catalog()",
      'items = {row.get("slug"): row for row in catalog.get("items") or []}',
      'run_date = catalog.get("run_date") or "unknown"',
      "rows = []",
      "failed = warned = passed = info = 0",
      "for slug in SLUGS:",
      "    skill = items.get(slug)",
      "    if not skill:",
      '        rows.append((slug, slug, "—", "Fail", True, SITE + "/skills/" + slug + "/", "Slug not found in SkillMaxx catalog"))',
      "        failed += 1",
      "        continue",
      '    name = skill.get("name") or slug',
      '    url = skill.get("url") or (SITE + "/skills/" + slug + "/")',
      "    agents = skill.get(\"agents\") or {}",
      "    for agent in AGENTS:",
      "        key, label, is_fail = classify(agents.get(agent))",
      '        if key == "pass":',
      "            passed += 1",
      '        elif key == "warn":',
      "            warned += 1",
      '        elif key == "fail":',
      "            failed += 1",
      "        else:",
      "            info += 1",
      "        rows.append((slug, name, AGENT_NAME.get(agent, agent), label, is_fail, url, key))",
      "",
      'print("SkillMaxx MCP reliability check")',
      'print("Catalog: " + API)',
      'print("Run date: " + str(run_date))',
      'print("Agents: " + ", ".join(AGENT_NAME.get(a, a) for a in AGENTS))',
      'print("needs_key policy: " + ("Fail CI" if KEY_POLICY == "fail" else "Warning / Info"))',
      'print("")',
      'print(f"{passed} pass, {warned} warning, {failed} fail, {info} not tested")',
      "print(\"\")",
      'print(f"{\'Add-on\':<28} {\'Agent\':<14} Result")',
      'print("-" * 64)',
      "for slug, name, agent, label, is_fail, url, key in rows:",
      '    mark = "FAIL" if is_fail else ("WARN" if key == "warn" else ("PASS" if key == "pass" else "INFO"))',
      '    print(f"{name[:28]:<28} {agent:<14} {mark}  {label}")',
      '    print("  " + url)',
      "",
      'summary_path = os.environ.get("GITHUB_STEP_SUMMARY")',
      "if summary_path:",
      "    lines = [",
      '        "## SkillMaxx MCP reliability check",',
      '        "",',
      '        f"Nightly catalog: [{API}]({API})  ",',
      '        f"Run date: **{run_date}**  ",',
      '        f"Agents: {\', \'.join(AGENT_NAME.get(a, a) for a in AGENTS)}  ",',
      '        f"`needs_key` policy: **{\'Fail CI\' if KEY_POLICY == \'fail\' else \'Warning / Info\'}**",',
      '        "",',
      '        f"{passed} pass · {warned} warning · {failed} fail · {info} not tested",',
      '        "",',
      '        "| Add-on | Agent | Result | Listing |",',
      '        "|---|---|---|---|",',
      "    ]",
      "    for slug, name, agent, label, is_fail, url, key in rows:",
      '        result = label + " (Fail CI)" if is_fail and label != "Fail" else label',
      '        lines.append(f"| {md_escape(name)} (`{md_escape(slug)}`) | {md_escape(agent)} | {md_escape(result)} | [{md_escape(url)}]({url}) |")',
      '    lines.append("")',
      '    lines.append("Pass means install and load in a clean SkillMaxx sandbox. Requires API key / OAuth is amber, not Failed, unless this workflow is set to Fail CI.")',
      '    lines.append("")',
      '    lines.append("Generator: " + SITE + "/tools/ci-snippet/")',
      '    Path(summary_path).write_text("\\n".join(lines) + "\\n", encoding="utf-8")',
      "",
      "if failed:",
      '    print("")',
      '    print("SkillMaxx check failed: " + str(failed) + " real failure(s).")',
      "    sys.exit(1)",
      'print("")',
      'print("SkillMaxx check passed" + (" with warnings." if warned else "."))',
    ].join("\n");
  }

  function indentBlock(text, spaces) {
    const pad = " ".repeat(spaces);
    return text.split("\n").map((line) => (line ? pad + line : "")).join("\n");
  }

  function triggerYaml(kind) {
    const paths = [
      "      - \".mcp.json\"",
      "      - \"**/.mcp.json\"",
      "      - \"mcp.json\"",
      "      - \"**/mcp.json\"",
      "      - \".cursor/mcp.json\"",
      "      - \"**/.cursor/mcp.json\"",
    ];
    const pr = ["  pull_request:", "    paths:"].concat(paths);
    if (kind === "pr") {
      return ["on:"].concat(pr, ["  workflow_dispatch:"]).join("\n");
    }
    if (kind === "daily") {
      return ["on:", "  schedule:", "    - cron: \"0 9 * * *\"", "  workflow_dispatch:"].join("\n");
    }
    return ["on:", "  schedule:", "    - cron: \"0 9 * * 1\""].concat(pr, ["  workflow_dispatch:"]).join("\n");
  }

  function workflowYaml() {
    if (!selected.length || !selectedAgents().length) {
      return "Select at least one add-on and one agent to generate YAML.\n";
    }
    const py = checkerPython(selected, selectedAgents(), keyPolicy());
    return [
      "# Generated by " + SITE + "/tools/ci-snippet/",
      "# Zero third-party actions. Zero API keys. Uses curl + python3 and the public SkillMaxx JSON.",
      "name: SkillMaxx MCP reliability check",
      triggerYaml(schedule()),
      "permissions:",
      "  contents: read",
      "jobs:",
      "  skillmaxx-mcp-check:",
      "    runs-on: ubuntu-latest",
      "    steps:",
      "      - name: Fetch SkillMaxx catalog",
      "        run: curl -fsSL " + API + " -o \"$RUNNER_TEMP/skillmaxx-skills.json\"",
      "      - name: Check selected add-ons",
      "        env:",
      "          SKILLMAXX_CATALOG: ${{ runner.temp }}/skillmaxx-skills.json",
      "        run: |",
      "          python3 <<'PY'",
      indentBlock(py, 10),
      "          PY",
      "",
    ].join("\n");
  }

  function shellScript() {
    if (!selected.length || !selectedAgents().length) {
      return "Select at least one add-on and one agent to generate the shell script.\n";
    }
    const py = checkerPython(selected, selectedAgents(), keyPolicy());
    return [
      "#!/usr/bin/env bash",
      "# Generated by " + SITE + "/tools/ci-snippet/",
      "# Run: bash scripts/check-mcp-health.sh",
      "set -euo pipefail",
      'TMP="$(mktemp)"',
      "trap 'rm -f \"$TMP\"' EXIT",
      "curl -fsSL " + API + " -o \"$TMP\"",
      'SKILLMAXX_CATALOG="$TMP" python3 <<\'PY\'',
      py,
      "PY",
      "",
    ].join("\n");
  }

  function renderLive() {
    const box = $("#ci-live");
    const agents = selectedAgents();
    if (!selected.length || !agents.length) {
      box.innerHTML = '<p class="muted">Select at least one add-on and one agent to preview today\'s CI result.</p>';
      return;
    }
    const report = runCheck({ items: SKILLS, run_date: RUN_DATE }, selected, agents, keyPolicy());
    const overallLabel = report.overall === "fail"
      ? "CI would fail today"
      : report.overall === "warn"
        ? "CI would pass with warnings today"
        : "CI would pass today";
    const rows = report.rows.map((row) => {
      const extra = row.result.fail && row.result.label !== "Fail" ? " · Fail CI" : (row.note && row.result.key === "warn" ? " · Warning" : "");
      return "<tr><td><a href=\"" + esc(row.url.replace(SITE, "") || ("/skills/" + row.slug + "/")) + "\">" + esc(row.name) + "</a><br><span class=\"muted\">" + esc(row.slug) + "</span></td><td>" + esc(row.agentName) + "</td><td><span class=\"st " + esc(row.result.cls) + "\">" + esc(row.result.label) + "</span>" + (extra ? "<br><span class=\"muted\">" + esc(extra.replace(/^ · /, "")) + "</span>" : "") + "</td><td><a href=\"" + esc(row.url) + "\">SkillMaxx listing</a></td></tr>";
    }).join("");
    box.innerHTML =
      '<p class="ci-overall ' + esc(report.overall) + '">' + esc(overallLabel) +
      (report.runDate ? " · run " + esc(report.runDate) : "") +
      " · " + report.pass + " pass · " + report.warn + " warning · " + report.fail + " fail · " + report.info + " not tested. Exit code " + report.exitCode + ".</p>" +
      "<table><thead><tr><th>Add-on</th><th>Agent</th><th>Result</th><th>Listing</th></tr></thead><tbody>" + rows + "</tbody></table>" +
      '<p class="muted" style="margin:10px 0 0">This preview uses the same pass / needs_key / fail rules as the generated YAML and shell script.</p>';
  }

  function renderList() {
    const t = ($("#ci-q").value || "").toLowerCase().trim();
    const hits = SKILLS.filter((s) => {
      if (!t) return true;
      return (s.name || "").toLowerCase().includes(t) || (s.slug || "").includes(t) || (s.category || "").toLowerCase().includes(t) || (s.kind || "").toLowerCase().includes(t);
    });
    $("#ci-n").textContent = hits.length + " shown · " + SKILLS.length + " catalog add-ons";
    $("#ci-list").innerHTML = hits.map((s) => {
      const on = selected.includes(s.slug);
      return '<li><button type="button" class="pick' + (on ? " on" : "") + '" data-add="' + esc(s.slug) + '"><b>' + esc(s.name) + "</b><small>" + esc(s.kind || "skill") + " · " + esc(s.category || "") + " · " + esc(s.slug) + "</small></button></li>";
    }).join("") || '<li class="muted">No add-ons match this search.</li>';
  }

  function renderSelected() {
    const items = selected.map(skillBySlug).filter(Boolean);
    if (!items.length) {
      $("#ci-sum").textContent = "Nothing selected yet. Pick add-ons, use a preset, or paste mcp.json.";
      $("#ci-selected").innerHTML = "";
      return;
    }
    $("#ci-sum").textContent = items.length + " add-on" + (items.length === 1 ? "" : "s") + " will be checked in " + selectedAgents().map((id) => AGENT_BY[id].name).join(", ") + ".";
    $("#ci-selected").innerHTML = items.map((s) => {
      return "<li><span>" + esc(s.name) + '</span><button type="button" data-remove="' + esc(s.slug) + '" aria-label="Remove ' + esc(s.name) + '">×</button></li>';
    }).join("");
  }

  function writeUrl() {
    const params = new URLSearchParams();
    if (selected.length) params.set("skills", selected.join(","));
    const agents = selectedAgents();
    if (agents.length) params.set("agents", agents.join(","));
    if (keyPolicy() !== "warn") params.set("keys", keyPolicy());
    if (schedule() !== "pr-weekly") params.set("schedule", schedule());
    const q = params.toString();
    history.replaceState(null, "", location.pathname + (q ? "?" + q : ""));
  }

  function shareUrl() {
    return location.origin + location.pathname + location.search;
  }

  function refresh() {
    renderList();
    renderSelected();
    yamlText = workflowYaml();
    shText = shellScript();
    $("#ci-yml").textContent = yamlText;
    $("#ci-sh").textContent = shText;
    renderLive();
    writeUrl();
  }

  function setSelected(slugs, note) {
    const next = [];
    for (const slug of slugs) {
      if (!skillBySlug(slug) || next.includes(slug)) continue;
      next.push(slug);
    }
    selected = next;
    if (note) $("#ci-match-note").textContent = note;
    refresh();
  }

  function toggle(slug) {
    if (!skillBySlug(slug)) return;
    if (selected.includes(slug)) selected = selected.filter((s) => s !== slug);
    else selected = selected.concat(slug);
    refresh();
  }

  function applyPreset(id) {
    selected = (PRESETS[id] || []).filter((slug) => !!skillBySlug(slug));
    $("#ci-match-note").textContent = "";
    refresh();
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
    const keyHit = [...t.keys].find((k) => k === skill.slug || k === String(skill.name || "").toLowerCase() || lookKeys.includes(k));
    if (keyHit) score += 8;
    const pkgHit = [...t.packages].find((p) => lookPkg.includes(p) || lookPkg.some((sp) => sp.endsWith("/" + p) || p.endsWith("/" + sp)) || p.includes(skill.slug));
    if (pkgHit) score += 10;
    const urlHit = [...t.urls].find((u) => lookUrls.some((su) => u.includes(su) || su.includes(u)) || (skill.repo_url && u.includes(String(skill.repo_url).toLowerCase())) || u.includes(skill.slug));
    if (urlHit) score += 9;
    const hostHit = [...t.hosts].find((h) => lookHosts.includes(h) && h !== "github.com" && h !== "npmjs.com" && h !== "www.npmjs.com");
    if (hostHit) score += 6;
    return score;
  }

  function matchSkill(name, spec) {
    let best = null;
    for (const skill of SKILLS) {
      const score = scoreMatch(name, spec, skill);
      if (score <= 0) continue;
      if (!best || score > best.score) best = { skill, score };
    }
    return best && best.score >= 6 ? best.skill : null;
  }

  function extractServers(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj)) return {};
    if (obj.mcpServers && typeof obj.mcpServers === "object") return obj.mcpServers;
    if (obj.servers && typeof obj.servers === "object") return obj.servers;
    if (obj.mcp_servers && typeof obj.mcp_servers === "object") return obj.mcp_servers;
    return {};
  }

  function matchMcp() {
    const err = $("#ci-match-err");
    err.hidden = true;
    const raw = ($("#ci-mcp").value || "").trim();
    if (!raw) {
      err.hidden = false;
      err.textContent = "Paste a .mcp.json file first.";
      return;
    }
    let obj;
    try { obj = JSON.parse(raw); }
    catch (e) {
      err.hidden = false;
      err.textContent = "Could not parse JSON: " + e.message;
      return;
    }
    const servers = extractServers(obj);
    const names = Object.keys(servers);
    if (!names.length) {
      err.hidden = false;
      err.textContent = "No mcpServers object found in that JSON.";
      return;
    }
    const matched = [];
    const missed = [];
    for (const name of names) {
      const hit = matchSkill(name, servers[name] || {});
      if (hit) matched.push(hit.slug);
      else missed.push(name);
    }
    const unique = [...new Set(matched)];
    setSelected(unique, "Matched " + unique.length + " catalog add-on" + (unique.length === 1 ? "" : "s") + (missed.length ? ". No match for: " + missed.join(", ") : "."));
  }

  function showTab(id) {
    const tabs = [
      ["ci-tab-yml", "ci-panel-yml"],
      ["ci-tab-sh", "ci-panel-sh"],
      ["ci-tab-live", "ci-panel-live"],
    ];
    for (const [tab, panel] of tabs) {
      const on = tab === id;
      $("#" + tab).setAttribute("aria-selected", on ? "true" : "false");
      $("#" + panel).hidden = !on;
    }
  }

  function applyUrl() {
    const params = new URLSearchParams(location.search);
    const skills = (params.get("skills") || "").split(",").map((s) => s.trim()).filter(Boolean);
    if (skills.length) selected = skills.filter((slug) => !!skillBySlug(slug));
    const agents = (params.get("agents") || "").split(",").map((s) => s.trim()).filter(Boolean);
    if (agents.length) {
      const ids = agents.map((a) => (AGENT_BY[a] || {}).id).filter(Boolean);
      $$("input[name=ci-agent]").forEach((el) => { el.checked = ids.includes(el.value); });
    } else {
      $$("input[name=ci-agent]").forEach((el) => { el.checked = DEFAULT_AGENTS.includes(el.value); });
    }
    const keys = params.get("keys");
    if (keys === "fail" || keys === "warn") {
      const el = $("input[name=ci-key][value=" + keys + "]");
      if (el) el.checked = true;
    }
    const sched = params.get("schedule");
    if (sched === "pr" || sched === "daily" || sched === "pr-weekly") {
      const el = $("input[name=ci-schedule][value=" + sched + "]");
      if (el) el.checked = true;
    }
  }

  function bind() {
    $$("input[name=ci-agent]").forEach((el) => el.addEventListener("change", refresh));
    $$("input[name=ci-key]").forEach((el) => el.addEventListener("change", refresh));
    $$("input[name=ci-schedule]").forEach((el) => el.addEventListener("change", refresh));
    $("#ci-q").addEventListener("input", renderList);
    $("#ci-list").addEventListener("click", (e) => {
      const b = e.target.closest("[data-add]");
      if (b) toggle(b.getAttribute("data-add"));
    });
    $("#ci-selected").addEventListener("click", (e) => {
      const b = e.target.closest("[data-remove]");
      if (b) toggle(b.getAttribute("data-remove"));
    });
    $("#ci-clear").addEventListener("click", () => { selected = []; $("#ci-match-note").textContent = ""; refresh(); });
    $$("[data-preset]").forEach((btn) => btn.addEventListener("click", () => applyPreset(btn.getAttribute("data-preset"))));
    $("#ci-match").addEventListener("click", matchMcp);
    $("#ci-sample").addEventListener("click", () => { $("#ci-mcp").value = SAMPLE; matchMcp(); });
    $("#ci-tab-yml").addEventListener("click", () => showTab("ci-tab-yml"));
    $("#ci-tab-sh").addEventListener("click", () => showTab("ci-tab-sh"));
    $("#ci-tab-live").addEventListener("click", () => showTab("ci-tab-live"));
    $("#ci-copy-yml").addEventListener("click", (e) => toastCopy(yamlText, e.currentTarget));
    $("#ci-copy-yml-btn").addEventListener("click", (e) => toastCopy(yamlText, e.currentTarget));
    $("#ci-copy-sh").addEventListener("click", (e) => toastCopy(shText, e.currentTarget));
    $("#ci-copy-sh-btn").addEventListener("click", (e) => toastCopy(shText, e.currentTarget));
    $("#ci-copy-link").addEventListener("click", (e) => toastCopy(shareUrl(), e.currentTarget));
    $("#ci-download-yml").addEventListener("click", () => {
      if (!selected.length) return;
      downloadFile("skillmaxx-mcp-check.yml", yamlText, "text/yaml;charset=utf-8");
    });
    $("#ci-download-sh").addEventListener("click", () => {
      if (!selected.length) return;
      downloadFile("check-mcp-health.sh", shText, "text/x-shellscript;charset=utf-8");
    });
  }

  async function boot() {
    const note = $("#ci-load");
    try {
      const [skills, lookup] = await Promise.all([
        loadJson("/api/skills.json"),
        loadJson("/tools/mcp-lookup.json").catch(() => ({ skills: [] })),
      ]);
      SKILLS = skills.items || [];
      BY_SLUG = Object.fromEntries(SKILLS.map((s) => [s.slug, s]));
      LOOKUP = lookup.skills || [];
      RUN_DATE = skills.run_date || "";
      note.textContent = SKILLS.length + " catalog add-ons from /api/skills.json" + (RUN_DATE ? " · last tested " + RUN_DATE : "");
      applyUrl();
      bind();
      refresh();
    } catch (e) {
      note.textContent = "Could not load /api/skills.json. Reload the page.";
    }
  }

  boot();
})();
