(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = $("[data-tool=mcp-validator]");
  if (!root) return;

  const AGENTS = [
    { id: "claude_code", name: "Claude Code", color: "#D97757" },
    { id: "codex", name: "Codex", color: "#9CA3AF" },
    { id: "cursor", name: "Cursor", color: "#60A5FA" },
    { id: "grok_build", name: "Grok Build", color: "#EDEDEF" },
    { id: "pi", name: "Pi", color: "#A78BFA" },
  ];
  const STATUS = {
    tested: "Tested ✓",
    needs_key: "Requires API key / OAuth",
    failed: "Failed",
    documented: "Verified from docs",
    unknown: "Not yet tested",
  };
  const SECRET_RE = [
    { re: /\bsk-[A-Za-z0-9_\-]{8,}/, label: "sk- API key" },
    { re: /\bghp_[A-Za-z0-9]{8,}/, label: "GitHub personal access token (ghp_)" },
    { re: /\bgithub_pat_[A-Za-z0-9_]{8,}/, label: "GitHub fine-grained token" },
    { re: /\bxox[baprs]-[A-Za-z0-9-]{8,}/, label: "Slack token (xoxb-)" },
    { re: /\bBearer\s+[A-Za-z0-9._\-+/=]{8,}/i, label: "Bearer token" },
    { re: /\bAKIA[0-9A-Z]{16}\b/, label: "AWS access key" },
  ];
  const PLACEHOLDER_RE = /^(\$\{?[A-Z0-9_]+\}?|env:[A-Z0-9_]+|<[^>]+>|YOUR_[A-Z0-9_]+|changeme|placeholder|xxx+)$/i;

  const PRESETS = {
    json: `{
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
    }
  }
}`,
    toml: `[mcp_servers.filesystem]
command = "npx"
args = ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]

[mcp_servers.fetch]
command = "uvx"
args = ["mcp-server-fetch"]

[mcp_servers.browserless]
url = "https://mcp.browserless.io/mcp"
`,
    broken: `{
  "servers": {
    "filesystem": {
      "command": "npx",
      "args": "@modelcontextprotocol/server-filesystem"
    },
    "github": {
      "command": "cmd",
      "args": ["/c", "npx", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "ghp_exampleHardcodedTokenValue123456",
        "OPENAI_API_KEY": "sk-exampleHardcodedSecretKeyValue",
        "SLACK_BOT_TOKEN": "xoxb-1234567890-exampletoken",
        "AUTH_HEADER": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.demo"
      }
    },
    "remote": {
      "url": "ftp://mcp.example.com/sse"
    }
  }
}`,
  };

  let LOOKUP = null;
  let parsed = null;
  let lastTarget = "claude";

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

  function detectFormat(text, forced) {
    if (forced === "json" || forced === "toml") return forced;
    const t = text.trim();
    if (!t) return "json";
    if (t.startsWith("{") || t.startsWith("[")) return "json";
    if (/^\s*\[mcp_servers[\].]/m.test(t) || /^\s*mcp_servers\./m.test(t) || /=\s*["'\[]/.test(t)) return "toml";
    return "json";
  }

  function findDuplicateJsonKeys(text) {
    const start = text.search(/"mcpServers"\s*:\s*\{/);
    if (start < 0) return [];
    let i = text.indexOf("{", start);
    if (i < 0) return [];
    i += 1;
    let depth = 1;
    let inStr = false;
    let escCh = false;
    let readingKey = true;
    let cur = "";
    const keys = [];
    for (; i < text.length && depth > 0; i++) {
      const c = text[i];
      if (inStr) {
        if (escCh) { escCh = false; cur += c; continue; }
        if (c === "\\") { escCh = true; continue; }
        if (c === '"') {
          inStr = false;
          if (readingKey && depth === 1) keys.push(cur);
          cur = "";
          continue;
        }
        cur += c;
        continue;
      }
      if (c === '"') { inStr = true; cur = ""; continue; }
      if (c === "{") { depth += 1; continue; }
      if (c === "}") { depth -= 1; continue; }
      if (c === ":" && depth === 1) readingKey = false;
      if (c === "," && depth === 1) readingKey = true;
    }
    const seen = new Set();
    const dups = [];
    for (const k of keys) {
      if (seen.has(k)) dups.push(k);
      seen.add(k);
    }
    return [...new Set(dups)];
  }

  function parseTomlValue(raw) {
    const s = raw.trim();
    if (!s) return "";
    if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
      return s.slice(1, -1).replace(/\\"/g, '"').replace(/\\n/g, "\n");
    }
    if (s === "true") return true;
    if (s === "false") return false;
    if (/^-?\d+(\.\d+)?$/.test(s)) return Number(s);
    if (s.startsWith("[") && s.endsWith("]")) {
      const inner = s.slice(1, -1).trim();
      if (!inner) return [];
      const parts = [];
      let cur = "";
      let q = null;
      for (let i = 0; i < inner.length; i++) {
        const c = inner[i];
        if (q) {
          if (c === "\\" && q === '"') { cur += inner[++i] || ""; continue; }
          if (c === q) { q = null; continue; }
          cur += c;
          continue;
        }
        if (c === '"' || c === "'") { q = c; continue; }
        if (c === ",") { parts.push(parseTomlValue(cur)); cur = ""; continue; }
        cur += c;
      }
      if (cur.trim()) parts.push(parseTomlValue(cur));
      return parts;
    }
    if (s.startsWith("{") && s.endsWith("}")) {
      const inner = s.slice(1, -1).trim();
      const obj = {};
      if (!inner) return obj;
      let cur = "";
      let q = null;
      let depth = 0;
      const pairs = [];
      for (let i = 0; i < inner.length; i++) {
        const c = inner[i];
        if (q) {
          cur += c;
          if (c === "\\" && q === '"') { cur += inner[++i] || ""; continue; }
          if (c === q) q = null;
          continue;
        }
        if (c === '"' || c === "'") { q = c; cur += c; continue; }
        if (c === "{" || c === "[") { depth++; cur += c; continue; }
        if (c === "}" || c === "]") { depth--; cur += c; continue; }
        if (c === "," && depth === 0) { pairs.push(cur); cur = ""; continue; }
        cur += c;
      }
      if (cur.trim()) pairs.push(cur);
      for (const p of pairs) {
        const eq = p.indexOf("=");
        if (eq < 0) continue;
        const k = p.slice(0, eq).trim().replace(/^["']|["']$/g, "");
        obj[k] = parseTomlValue(p.slice(eq + 1));
      }
      return obj;
    }
    return s;
  }

  function parseToml(text) {
    const servers = {};
    const dups = [];
    const issues = [];
    const lines = text.split(/\r?\n/);
    let current = null;
    let envMode = false;
    let headersMode = false;
    const seenTables = new Set();
    for (let ln = 0; ln < lines.length; ln++) {
      let line = lines[ln];
      const hash = line.search(/(^|[^\\])#/);
      if (hash >= 0) {
        const before = line.slice(0, hash + (line[hash] === "#" ? 0 : 1));
        if ((before.match(/"/g) || []).length % 2 === 0) line = line.slice(0, line.indexOf("#"));
      }
      line = line.trim();
      if (!line) continue;
      const table = line.match(/^\[([^\]]+)\]$/);
      if (table) {
        const path = table[1].trim();
        envMode = false;
        headersMode = false;
        current = null;
        const m = path.match(/^mcp_servers\.(?:"([^"]+)"|'([^']+)'|([A-Za-z0-9_.-]+))(?:\.(env|headers|http_headers))?$/);
        if (!m) {
          if (path === "mcp_servers") continue;
          continue;
        }
        const name = m[1] || m[2] || m[3];
        const sub = m[4];
        if (!sub) {
          if (seenTables.has(name) || servers[name]) dups.push(name);
          seenTables.add(name);
          servers[name] = servers[name] || {};
        } else {
          servers[name] = servers[name] || {};
          servers[name][sub === "http_headers" ? "headers" : sub] = servers[name][sub === "http_headers" ? "headers" : sub] || {};
        }
        current = name;
        envMode = sub === "env";
        headersMode = sub === "headers" || sub === "http_headers";
        continue;
      }
      const kv = line.match(/^([A-Za-z0-9_.-]+)\s*=\s*(.+)$/);
      if (!kv) {
        issues.push({ level: "error", msg: `TOML syntax: could not parse line ${ln + 1}: ${line}` });
        continue;
      }
      const key = kv[1];
      const dotted = key.match(/^mcp_servers\.([A-Za-z0-9_.-]+)\.(.+)$/);
      if (dotted) {
        const name = dotted[1];
        servers[name] = servers[name] || {};
        servers[name][dotted[2]] = parseTomlValue(kv[2]);
        continue;
      }
      if (!current) {
        issues.push({ level: "warn", msg: `Ignored TOML key "${key}" outside an [mcp_servers.*] table.` });
        continue;
      }
      const val = parseTomlValue(kv[2]);
      if (envMode) {
        servers[current].env = servers[current].env || {};
        servers[current].env[key] = val;
      } else if (headersMode) {
        servers[current].headers = servers[current].headers || {};
        servers[current].headers[key] = val;
      } else {
        servers[current][key] = val;
      }
    }
    if (!Object.keys(servers).length) {
      issues.push({ level: "error", msg: "No [mcp_servers.<name>] tables found. Codex configs list each server under mcp_servers." });
    }
    return { servers, dups: [...new Set(dups)], issues, wrapper: true };
  }

  function extractServersFromJson(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
      return { servers: {}, wrapper: false, alt: null };
    }
    if (obj.mcpServers && typeof obj.mcpServers === "object" && !Array.isArray(obj.mcpServers)) {
      return { servers: obj.mcpServers, wrapper: true, alt: null };
    }
    if (obj.servers && typeof obj.servers === "object" && !Array.isArray(obj.servers)) {
      return { servers: obj.servers, wrapper: false, alt: "servers" };
    }
    if (obj.mcp_servers && typeof obj.mcp_servers === "object" && !Array.isArray(obj.mcp_servers)) {
      return { servers: obj.mcp_servers, wrapper: false, alt: "mcp_servers" };
    }
    const keys = Object.keys(obj);
    const looksLikeServer = keys.length && keys.every((k) => obj[k] && typeof obj[k] === "object" && (obj[k].command || obj[k].url || obj[k].args));
    if (looksLikeServer) return { servers: obj, wrapper: false, alt: "(top-level server map)" };
    return { servers: {}, wrapper: false, alt: null };
  }

  function isStringMap(v) {
    if (!v || typeof v !== "object" || Array.isArray(v)) return false;
    return Object.values(v).every((x) => typeof x === "string");
  }

  function looksPlaceholder(v) {
    const s = String(v || "").trim();
    if (!s) return true;
    if (PLACEHOLDER_RE.test(s)) return true;
    if (/^\$\{?[A-Z][A-Z0-9_]*\}?$/.test(s)) return true;
    return false;
  }

  function secretHits(value) {
    const s = String(value || "");
    if (looksPlaceholder(s)) return [];
    return SECRET_RE.filter((p) => p.re.test(s)).map((p) => p.label);
  }

  function validateServers(servers, ctx) {
    const issues = [...(ctx.issues || [])];
    const names = Object.keys(servers);
    if (ctx.format === "json" && !ctx.wrapper) {
      issues.push({
        level: "error",
        msg: ctx.alt
          ? `JSON is missing the mcpServers wrapper (found ${ctx.alt}). Claude Code, Claude Desktop and Cursor expect { "mcpServers": { ... } }.`
          : `JSON is missing the mcpServers wrapper. Claude Code, Claude Desktop and Cursor expect { "mcpServers": { ... } }.`,
      });
    }
    if (!names.length) {
      issues.push({ level: "error", msg: "No MCP servers found in this config." });
    }
    for (const dup of ctx.dups || []) {
      issues.push({ level: "error", msg: `Duplicate server name "${dup}". Each MCP server name must be unique.` });
    }
    for (const name of names) {
      const spec = servers[name];
      const prefix = `Server "${name}"`;
      if (!spec || typeof spec !== "object" || Array.isArray(spec)) {
        issues.push({ level: "error", msg: `${prefix}: entry must be an object with command/args or url.` });
        continue;
      }
      const hasCmd = typeof spec.command === "string" && spec.command.trim();
      const hasUrl = typeof spec.url === "string" && spec.url.trim();
      if (!hasCmd && !hasUrl) {
        issues.push({ level: "error", msg: `${prefix}: needs command/args or url.` });
      }
      if (spec.command != null && typeof spec.command !== "string") {
        issues.push({ level: "error", msg: `${prefix}: command must be a string.` });
      }
      if (spec.args != null) {
        if (!Array.isArray(spec.args)) {
          issues.push({ level: "error", msg: `${prefix}: args must be an array of strings.` });
        } else if (spec.args.some((a) => typeof a !== "string")) {
          issues.push({ level: "error", msg: `${prefix}: args must be an array of strings.` });
        }
      }
      if (spec.env != null) {
        if (!isStringMap(spec.env)) {
          issues.push({ level: "error", msg: `${prefix}: env must be a map of string keys to string values.` });
        } else {
          for (const [ek, ev] of Object.entries(spec.env)) {
            const hits = secretHits(ev);
            if (hits.length) {
              issues.push({
                level: "warn",
                msg: `${prefix}: env ${ek} looks like a hardcoded secret (${hits.join(", ")}). Use an environment placeholder instead of committing the key.`,
              });
            }
          }
        }
      }
      if (spec.headers && typeof spec.headers === "object") {
        for (const [hk, hv] of Object.entries(spec.headers)) {
          const hits = secretHits(hv);
          if (hits.length) {
            issues.push({
              level: "warn",
              msg: `${prefix}: header ${hk} looks like a hardcoded secret (${hits.join(", ")}). Prefer an env placeholder.`,
            });
          }
        }
      }
      const cmd = String(spec.command || "").trim();
      const args = Array.isArray(spec.args) ? spec.args.map(String) : [];
      const cmdBase = cmd.split(/[\\/]/).pop().toLowerCase();
      if ((cmdBase === "npx" || cmdBase === "npx.cmd") && !args.includes("-y") && !args.includes("--yes")) {
        issues.push({
          level: "warn",
          msg: `${prefix}: npx is missing -y. Non-interactive runners can hang on the install prompt. Prefer npx -y <package>.`,
        });
      }
      if ((cmdBase === "cmd" || cmdBase === "cmd.exe") && args.some((a) => a.toLowerCase() === "/c") && args.some((a) => /^npx(\.cmd)?$/i.test(a))) {
        issues.push({
          level: "warn",
          msg: `${prefix}: Windows cmd /c npx wrapper detected. On macOS and Linux use command "npx" directly; keep cmd /c only for Windows shells that cannot spawn npx.cmd.`,
        });
        if (!args.includes("-y") && !args.includes("--yes")) {
          issues.push({
            level: "warn",
            msg: `${prefix}: npx is missing -y. Non-interactive runners can hang on the install prompt. Prefer npx -y <package>.`,
          });
        }
      }
      if (hasUrl) {
        let ok = false;
        try {
          const u = new URL(spec.url);
          ok = u.protocol === "http:" || u.protocol === "https:";
          if (!ok) {
            issues.push({ level: "error", msg: `${prefix}: URL scheme must be http or https (SSE/HTTP). Got ${u.protocol.replace(":", "")}.` });
          }
        } catch {
          issues.push({ level: "error", msg: `${prefix}: url is not a valid absolute URL.` });
        }
        const transport = String(spec.type || spec.transport || "").toLowerCase();
        if (transport && !["http", "sse", "stdio", "streamable-http", "streamable_http"].includes(transport)) {
          issues.push({ level: "warn", msg: `${prefix}: unknown transport "${spec.type || spec.transport}". Use stdio, http or sse.` });
        }
      }
    }
    return issues;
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
      if (clean && !clean.startsWith("-") && !SKIP_ARG(clean)) packages.add(clean.toLowerCase());
      const gh = a.match(/^github:([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+)/i);
      if (gh) packages.add(("github:" + gh[1]).toLowerCase());
    }
    if (spec && spec.url) {
      urls.add(String(spec.url).toLowerCase());
      try { hosts.add(new URL(spec.url).hostname.replace(/^www\./, "").toLowerCase()); } catch {}
    }
    const npx = blob.match(/\b(?:npx|uvx)\s+(?:-y\s+|--yes\s+)?(@?[A-Za-z0-9._/-]+)/);
    if (npx) packages.add(npx[1].toLowerCase());
    return { keys, packages, hosts, urls };
  }

  function SKIP_ARG(a) {
    return ["-y", "--yes", "/c", "serve"].includes(a.toLowerCase()) || a.startsWith("/");
  }

  function scoreMatch(serverName, spec, skill) {
    const t = tokensFromServer(serverName, spec || {});
    let score = 0;
    const why = [];
    const keyHit = [...t.keys].find((k) => (skill.keys || []).includes(k) || k === skill.s);
    if (keyHit) { score += 8; why.push("server key"); }
    const pkgHit = [...t.packages].find((p) => (skill.pkg || []).includes(p) || (skill.pkg || []).some((sp) => sp.endsWith("/" + p) || p.endsWith("/" + sp)));
    if (pkgHit) { score += 10; why.push("package " + pkgHit); }
    const urlHit = [...t.urls].find((u) => (skill.urls || []).some((su) => u.includes(su) || su.includes(u)));
    if (urlHit) { score += 9; why.push("URL"); }
    const hostHit = [...t.hosts].find((h) => (skill.hosts || []).includes(h) && h !== "github.com" && h !== "www.npmjs.com" && h !== "npmjs.com");
    if (hostHit) { score += 6; why.push("domain " + hostHit); }
    return { score, why };
  }

  function matchSkill(serverName, spec) {
    if (!LOOKUP) return null;
    let best = null;
    for (const skill of LOOKUP.skills || []) {
      const { score, why } = scoreMatch(serverName, spec, skill);
      if (score <= 0) continue;
      if (!best || score > best.score) best = { skill, score, why };
    }
    return best && best.score >= 6 ? best : null;
  }

  function tomlEscape(s) {
    return `"${String(s).replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
  }

  function tomlKey(name) {
    return /^[A-Za-z0-9_-]+$/.test(name) ? name : tomlEscape(name);
  }

  function toJson(servers) {
    const out = { mcpServers: {} };
    for (const [name, spec] of Object.entries(servers)) {
      const row = {};
      if (spec.command) row.command = spec.command;
      if (Array.isArray(spec.args)) row.args = spec.args;
      if (spec.env && typeof spec.env === "object") row.env = spec.env;
      if (spec.url) row.url = spec.url;
      if (spec.headers && typeof spec.headers === "object") row.headers = spec.headers;
      if (spec.type) row.type = spec.type;
      if (spec.transport) row.transport = spec.transport;
      out.mcpServers[name] = row;
    }
    return JSON.stringify(out, null, 2) + "\n";
  }

  function toToml(servers) {
    const chunks = [];
    for (const [name, spec] of Object.entries(servers)) {
      const lines = [`[mcp_servers.${tomlKey(name)}]`];
      if (spec.command) lines.push(`command = ${tomlEscape(spec.command)}`);
      if (Array.isArray(spec.args)) lines.push(`args = [${spec.args.map(tomlEscape).join(", ")}]`);
      if (spec.url) lines.push(`url = ${tomlEscape(spec.url)}`);
      if (spec.type) lines.push(`type = ${tomlEscape(spec.type)}`);
      if (spec.transport) lines.push(`transport = ${tomlEscape(spec.transport)}`);
      if (spec.env && typeof spec.env === "object" && Object.keys(spec.env).length) {
        const pairs = Object.entries(spec.env).map(([k, v]) => `${k} = ${tomlEscape(v)}`);
        lines.push(`env = { ${pairs.join(", ")} }`);
      }
      if (spec.headers && typeof spec.headers === "object" && Object.keys(spec.headers).length) {
        const pairs = Object.entries(spec.headers).map(([k, v]) => `${tomlEscape(k)} = ${tomlEscape(v)}`);
        lines.push(`headers = { ${pairs.join(", ")} }`);
      }
      chunks.push(lines.join("\n"));
    }
    return chunks.join("\n\n") + (chunks.length ? "\n" : "");
  }

  function renderIssues(issues) {
    const list = $("#mv-issues");
    if (!issues.length) {
      list.innerHTML = `<li class="ok">No syntax, structure or pitfall issues found.</li>`;
      return;
    }
    list.innerHTML = issues.map((i) => `<li class="${esc(i.level)}"><b>${i.level === "error" ? "Error" : "Warning"}:</b> ${esc(i.msg)}</li>`).join("");
  }

  function statusClass(st) {
    if (st === "tested") return "tested";
    if (st === "needs_key") return "needs_key";
    if (st === "failed") return "failed";
    if (st === "documented") return "documented";
    return "unknown";
  }

  function renderMatches(servers) {
    const box = $("#mv-matches");
    const names = Object.keys(servers);
    if (!names.length) {
      box.innerHTML = `<p class="muted">No servers to match.</p>`;
      return;
    }
    box.innerHTML = names.map((name) => {
      const hit = matchSkill(name, servers[name]);
      if (!hit) {
        return `<article class="matchcard"><h3 class="h3">${esc(name)}</h3><p class="muted">No SkillMaxx listing matched this server key, package or URL.</p></article>`;
      }
      const s = hit.skill;
      const rows = AGENTS.map((a) => {
        const st = (s.e && s.e[a.id]) || "unknown";
        const label = st === "needs_key" ? STATUS.needs_key : (STATUS[st] || STATUS.unknown);
        return `<li><span><i class="ad" style="--c:${a.color}"></i>${esc(a.name)}</span><span class="st ${statusClass(st)}">${esc(label)}</span></li>`;
      }).join("");
      return `<article class="matchcard" data-slug="${esc(s.s)}">
        <h3 class="h3"><a href="${esc(s.href)}">${esc(s.n)}</a></h3>
        <p class="muted">Matched on ${esc(hit.why.join(", "))} · ${s.p}/${s.r || 0} passing last night${LOOKUP.date ? " (" + esc(LOOKUP.date) + ")" : ""}</p>
        <ul class="agentbreak">${rows}</ul>
        <p class="matchlinks"><a href="${esc(s.href)}">Open /skills/${esc(s.s)}/</a> · <a href="${esc(s.badge)}">Badge generator</a></p>
      </article>`;
    }).join("");
  }

  function convert(target) {
    if (!parsed) return;
    lastTarget = target;
    const text = target === "codex" ? toToml(parsed.servers) : toJson(parsed.servers);
    $("#mv-out").textContent = text;
    const labels = {
      claude: "Claude Code / Claude Desktop mcpServers JSON",
      cursor: "Cursor .cursor/mcp.json",
      codex: "Codex CLI config.toml",
    };
    $("#mv-out-label").textContent = labels[target] || "Converted output";
    $$("[data-target]").forEach((b) => b.classList.toggle("on", b.dataset.target === target));
  }

  function download() {
    const text = $("#mv-out").textContent || "";
    if (!text) return;
    const name = lastTarget === "codex" ? "config.toml" : lastTarget === "cursor" ? "mcp.json" : "mcp.json";
    const blob = new Blob([text], { type: lastTarget === "codex" ? "text/plain" : "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = lastTarget === "cursor" ? "mcp.json" : name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 500);
  }

  function forcedFormat() {
    return ($("input[name=mv-fmt]:checked") || {}).value || "auto";
  }

  function run() {
    const text = $("#mv-input").value || "";
    const format = detectFormat(text, forcedFormat());
    $("#mv-detected").textContent = text.trim()
      ? `Detected ${format === "toml" ? "Codex TOML" : "JSON"} input.`
      : "Waiting for a config.";
    const issues = [];
    let servers = {};
    let wrapper = false;
    let alt = null;
    let dups = [];
    parsed = null;

    if (!text.trim()) {
      issues.push({ level: "error", msg: "Paste an MCP config or pick a sample preset." });
    } else if (format === "json") {
      try {
        const obj = JSON.parse(text);
        const extracted = extractServersFromJson(obj);
        servers = extracted.servers || {};
        wrapper = extracted.wrapper;
        alt = extracted.alt;
        dups = findDuplicateJsonKeys(text);
      } catch (err) {
        issues.push({ level: "error", msg: `JSON syntax error: ${err.message}` });
      }
    } else {
      const t = parseToml(text);
      servers = t.servers;
      wrapper = true;
      dups = t.dups;
      issues.push(...t.issues);
    }

    const all = validateServers(servers, { format, wrapper, alt, dups, issues });
    const errors = all.filter((i) => i.level === "error").length;
    const warns = all.filter((i) => i.level === "warn").length;
    $("#mv-results").hidden = false;
    $("#mv-sum").textContent = `${Object.keys(servers).length} server${Object.keys(servers).length === 1 ? "" : "s"} · ${errors} error${errors === 1 ? "" : "s"} · ${warns} warning${warns === 1 ? "" : "s"}`;
    renderIssues(all);

    const canUse = Object.keys(servers).length > 0 && !all.some((i) => i.level === "error" && /syntax error/i.test(i.msg));
    $("#mv-catalog").hidden = !canUse;
    $("#mv-convert").hidden = !canUse;
    if (canUse) {
      parsed = { servers, format };
      renderMatches(servers);
      convert(format === "toml" ? "claude" : "codex");
    }
  }

  function loadPreset(id) {
    const fmt = id === "toml" ? "toml" : "json";
    $("#mv-input").value = PRESETS[id] || "";
    const radio = $(`input[name=mv-fmt][value="${id === "toml" ? "toml" : "json"}"]`);
    if (radio) radio.checked = true;
    if (id === "json" || id === "broken") {
      const jsonRadio = $(`input[name=mv-fmt][value="json"]`);
      if (jsonRadio) jsonRadio.checked = true;
    }
    run();
    void fmt;
  }

  $("#mv-validate").addEventListener("click", run);
  $("#mv-clear").addEventListener("click", () => {
    $("#mv-input").value = "";
    $("#mv-results").hidden = true;
    $("#mv-catalog").hidden = true;
    $("#mv-convert").hidden = true;
    $("#mv-detected").textContent = "Waiting for a config.";
    const auto = $(`input[name=mv-fmt][value="auto"]`);
    if (auto) auto.checked = true;
  });
  $$("[data-preset]").forEach((b) => b.addEventListener("click", () => loadPreset(b.dataset.preset)));
  $$("[data-target]").forEach((b) => b.addEventListener("click", () => convert(b.dataset.target)));
  $("#mv-copy").addEventListener("click", (e) => toastCopy($("#mv-out").textContent, e.currentTarget));
  $("#mv-download").addEventListener("click", download);
  $$("input[name=mv-fmt]").forEach((r) => r.addEventListener("change", () => { if ($("#mv-input").value.trim()) run(); }));

  const lookupUrl = (window.SMX_BASE || "") + "/tools/mcp-lookup.json";
  fetch(lookupUrl).then((r) => r.json()).then((j) => {
    LOOKUP = j;
    if (parsed) renderMatches(parsed.servers);
  }).catch(() => {
    const n = $("#mv-catalog-note");
    if (n) n.textContent = "Could not load the SkillMaxx lookup map. Validation and conversion still work locally.";
  });
})();
