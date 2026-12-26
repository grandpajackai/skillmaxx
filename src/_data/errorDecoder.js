// Build-time catalog for /tools/error-decoder/.
// Classifies the latest nightly logs into eight failure patterns and lists
// matching SkillMaxx add-ons. Auth-gated results stay needs_key (amber), never Failed.
import fs from "fs";
import skills from "./skills.js";

const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };

const AUTH = /(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|\b403\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token|missing api key)/i;

const latestFile = (() => {
  try {
    const dir = new URL("../../testing/results/", import.meta.url);
    const files = fs.readdirSync(dir).filter((x) => /^\d{4}-\d\d-\d\d\.json$/.test(x)).sort();
    return files.length ? files[files.length - 1] : null;
  } catch {
    return null;
  }
})();

const latest = (() => {
  if (!latestFile) return { date: null, results: [] };
  try {
    const raw = JSON.parse(fs.readFileSync(new URL("../../testing/results/" + latestFile, import.meta.url)));
    return { date: latestFile.slice(0, 10), results: raw.results || [] };
  } catch {
    return { date: null, results: [] };
  }
})();

const skillBySlug = Object.fromEntries(skills.map((s) => [s.slug, s]));

function excerpt(log) {
  const t = String(log || "").replace(/\s+/g, " ").trim();
  if (t.length <= 220) return t;
  return t.slice(0, 217).replace(/\s+\S*$/, "") + "…";
}

function classify(status, log) {
  const text = String(log || "");
  if (status === "needs_key" || AUTH.test(text)) return "auth";
  if (/\bEACCES\b|permission denied/i.test(text)) return "eacces";
  if (/MODULE_NOT_FOUND|Cannot find package|Cannot find module/i.test(text)) return "module";
  if (/\bENOENT\b|command not found|executable not found|not found on PATH|FileNotFoundError|spawn \S+ ENOENT|npx: not found|uvx: not found|node: not found/i.test(text)) return "enoent";
  if (/invalid json|unexpected token|json\.parse|toml parse error|invalid toml|syntax error/i.test(text)) return "syntax";
  if (/\b404\b|\b429\b|rate limit|ENOTFOUND|ECONNREFUSED|getaddrinfo|npm err! 404|registry\.npmjs|plugin ".+" not found in marketplace/i.test(text)) return "network";
  if (/TIMEOUT after 300s|timed out|connection timed out|no response within|MCP request timed out/i.test(text)) return "timeout";
  if (/connection closed|CONNECTION_CLOSED|handshake failed|PROBE FAIL|tools\/list failed|Transport closed|Failed to list tools|stdio/i.test(text)) return "stdio";
  return null;
}

const PATTERNS = [
  {
    id: "timeout",
    chip: "TIMEOUT after 300s",
    title: "TIMEOUT after 300s / sandbox hang",
    sample: "TIMEOUT after 300s\nMCP server \"filesystem\" connection timed out after 30000ms\nserver timed out (no response within 30s)",
    cause: "The harness started the add-on, then waited for an MCP initialize or tools/list reply that never arrived. SkillMaxx sandboxes kill a hung install after 300 seconds. A 30s MCP handshake timeout is the same class: the process is alive, but it never speaks JSON-RPC on stdio. Common triggers are a first-run npx download, a server that waits on a TTY prompt, or a plugin install that never returns.",
    fixes: {
      claude_code: [
        { text: "Confirm the server is listed, then rerun the handshake outside Claude Code.", cmd: "claude mcp list\nclaude mcp get filesystem" },
        { text: "Run the same command in a terminal. If npx is still downloading, wait for it to finish, then retry.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      codex: [
        { text: "List Codex MCP servers and probe the one that hung.", cmd: "codex mcp list\ncodex mcp get filesystem" },
        { text: "If the first npx run is slow, prewarm the package, then restart Codex.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      cursor: [
        { text: "Open Cursor MCP settings, disable and re-enable the server, then check Output → MCP.", cmd: "cursor-agent mcp list\ncursor-agent mcp list-tools filesystem" },
        { text: "Run the configured command yourself. A hang here is the server, not Cursor.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      grok_build: [
        { text: "Inspect Grok Build MCP status and the stdio command in ~/.grok/config.toml.", cmd: "grok mcp list\ngrok mcp get filesystem" },
        { text: "If the log says no response within 30s, prewarm npx and retry the install.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      pi: [
        { text: "Pi reports TIMEOUT after 300s when the sandbox install never returns. List servers and rerun the command.", cmd: "pi mcp list\npi install git:github.com/org/repo" },
        { text: "Run the MCP command in the same environment Pi uses.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
    },
  },
  {
    id: "auth",
    chip: "401 / Missing API Key",
    title: "401 / 403 / Missing API Key / OAuth",
    sample: "HTTP 401 Unauthorized\nCURRENTS_API_KEY is not set\nMissing required environment variables\nOAuth login required",
    cause: "The add-on installed, then stopped because a credential was missing or rejected. SkillMaxx sandboxes run with no API keys on purpose, so these results are Requires API key / OAuth, shown in amber. They are not Failed installs. A 401 or 403 at runtime is the same class: the process started, but the upstream API refused the call.",
    fixes: {
      claude_code: [
        { text: "Export the key in the same shell that launches Claude Code, then restart the session.", cmd: "export CURRENTS_API_KEY=your-key\nclaude mcp list" },
        { text: "Put non-secret env names in mcp.json and keep values in the environment.", cmd: "claude mcp add currents --env CURRENTS_API_KEY=$CURRENTS_API_KEY -- npx -y @currents/mcp" },
      ],
      codex: [
        { text: "Set the variable Codex inherits, then reload MCP servers.", cmd: "export POSTMAN_API_KEY=your-key\ncodex mcp list" },
        { text: "In ~/.codex/config.toml, reference env vars instead of pasting secrets.", cmd: "[mcp_servers.postman]\ncommand = \"npx\"\nargs = [\"-y\", \"@postman/postman-mcp-server\"]\nenv = { POSTMAN_API_KEY = \"${POSTMAN_API_KEY}\" }" },
      ],
      cursor: [
        { text: "Add the key to Cursor MCP env, or export it before launching Cursor from a terminal.", cmd: "export GITLAB_PERSONAL_ACCESS_TOKEN=your-token\ncursor-agent mcp list-tools gitlab" },
        { text: "Cursor .cursor/mcp.json env block:", cmd: "{\n  \"mcpServers\": {\n    \"gitlab\": {\n      \"command\": \"npx\",\n      \"args\": [\"-y\", \"@zereight/mcp-gitlab\"],\n      \"env\": { \"GITLAB_PERSONAL_ACCESS_TOKEN\": \"${GITLAB_PERSONAL_ACCESS_TOKEN}\" }\n    }\n  }\n}" },
      ],
      grok_build: [
        { text: "Export the key, then confirm Grok Build can see the server.", cmd: "export CURRENTS_API_KEY=your-key\ngrok mcp list" },
        { text: "Keep secrets out of ~/.grok/config.toml; pass them through the environment.", cmd: "grok mcp add currents -- npx -y @currents/mcp" },
      ],
      pi: [
        { text: "Pi inherits the shell environment. Export the key, then list MCP servers.", cmd: "export CURRENTS_API_KEY=your-key\npi mcp list" },
        { text: "If the server needs OAuth, complete the provider login in a browser, then retry.", cmd: "pi mcp list" },
      ],
    },
  },
  {
    id: "enoent",
    chip: "ENOENT npx / uvx / node",
    title: "ENOENT npx / uvx / node — missing runtime or PATH",
    sample: "spawn npx ENOENT\nuvx: command not found\nENOENT: Executable not found in $PATH: \"snyk\"\nFileNotFoundError: [Errno 2] No such file or directory: 'snyk'",
    cause: "The harness tried to spawn a binary that is not on PATH. Typical cases are npx, node, uvx, or a vendor CLI such as snyk. GUI apps often start with a smaller PATH than your terminal, so a command that works in iTerm can still ENOENT inside Cursor or Claude Desktop.",
    fixes: {
      claude_code: [
        { text: "Check that the runtime exists in the same environment Claude Code uses.", cmd: "which node npx uvx\nnode -v\nnpx -v" },
        { text: "If a vendor CLI is missing, install it, then retry.", cmd: "npm install -g snyk\nclaude mcp list" },
      ],
      codex: [
        { text: "Codex MCP spawn uses PATH from the launching shell.", cmd: "which npx uvx node\ncodex mcp list" },
        { text: "Install uv if the server command is uvx.", cmd: "curl -LsSf https://astral.sh/uv/install.sh | sh\nuvx --version" },
      ],
      cursor: [
        { text: "Cursor launched from the Dock may not see nvm or Homebrew. Start it from a terminal once, or set an absolute command path.", cmd: "which npx\n# then put the full path in .cursor/mcp.json, e.g. /usr/local/bin/npx" },
        { text: "Confirm the binary Cursor will spawn.", cmd: "cursor-agent mcp list\nspawn() { command -v \"$1\"; }\nspawn npx" },
      ],
      grok_build: [
        { text: "Grok Build logs command not found when the stdio binary is missing.", cmd: "which snyk npx uvx\ngrok mcp list" },
        { text: "Install Node.js LTS if npx is missing.", cmd: "node -v || echo 'install Node.js LTS, then reopen the shell'" },
      ],
      pi: [
        { text: "Pi reports spawn <bin> ENOENT when the MCP command is absent.", cmd: "which npx uvx node\npi mcp list" },
        { text: "Install the missing runtime, then rerun the MCP add.", cmd: "npx -v && pi mcp list" },
      ],
    },
  },
  {
    id: "stdio",
    chip: "Connection closed / MCP crash",
    title: "Connection closed / MCP stdio crash",
    sample: "MCP error -32000: Connection closed\nCONNECTION_CLOSED: Connection closed\nhandshake failed (connection closed: initialize response)\nPROBE FAIL no initialize result",
    cause: "The MCP host spawned the server, then the stdio pipe closed before a valid JSON-RPC initialize or tools/list response. The process may have crashed, printed logs on stdout, exited because a required argument was missing, or written non-JSON text before the handshake. Auth-gated servers can also close the connection; if the log asks for an API key, treat it as Requires API key / OAuth.",
    fixes: {
      claude_code: [
        { text: "Reproduce the crash by running the exact MCP command in a terminal.", cmd: "claude mcp get filesystem\nnpx -y @modelcontextprotocol/server-filesystem /tmp" },
        { text: "If the server prints banners on stdout, send logs to stderr and keep stdout for JSON-RPC only.", cmd: "claude mcp list" },
      ],
      codex: [
        { text: "Codex PROBE FAIL no initialize result means the process never completed MCP handshake.", cmd: "codex mcp list\ncodex mcp get filesystem" },
        { text: "Run the command Codex stored and watch for an immediate exit.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      cursor: [
        { text: "Cursor Failed to list tools / Connection closed is a stdio crash until proven otherwise.", cmd: "cursor-agent mcp list-tools filesystem" },
        { text: "Check the MCP output panel, then run the command from .cursor/mcp.json.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      grok_build: [
        { text: "Grok Build handshake failed (connection closed) is the same stdio class.", cmd: "grok mcp list\ngrok mcp get filesystem" },
        { text: "Confirm the command in ~/.grok/config.toml starts and stays alive.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      pi: [
        { text: "Pi marks the server failed when stdio closes. List servers and rerun the command.", cmd: "pi mcp list" },
        { text: "If the package needs a subcommand such as stdio, add it to the args.", cmd: "npx -y some-mcp-server stdio" },
      ],
    },
  },
  {
    id: "eacces",
    chip: "EACCES / Permission denied",
    title: "EACCES / Permission denied",
    sample: "EACCES: permission denied, open '/usr/local/lib/node_modules'\nError: EACCES: permission denied\n/Users: Permission denied",
    cause: "The install or MCP process could not read or write a path. Common causes are a global npm directory owned by root, a config file the harness cannot write, or a binary checked out without execute permission. The fix is to correct ownership or point the tool at a user-writable directory.",
    fixes: {
      claude_code: [
        { text: "See which path was denied, then fix ownership for your user account.", cmd: "ls -l ~/.claude.json\nnpm config get prefix" },
        { text: "Prefer a user-level npm prefix over sudo npm install -g.", cmd: "mkdir -p ~/.npm-global\nnpm config set prefix ~/.npm-global\nexport PATH=\"$HOME/.npm-global/bin:$PATH\"" },
      ],
      codex: [
        { text: "Check Codex config permissions and the npm prefix.", cmd: "ls -l ~/.codex/config.toml\nnpm config get prefix" },
        { text: "Make the config writable by your user.", cmd: "chmod u+rw ~/.codex/config.toml" },
      ],
      cursor: [
        { text: "Cursor MCP logs Permission denied when the spawned binary or a hard-coded path is not executable.", cmd: "ls -l .cursor/mcp.json\ncursor-agent mcp list" },
        { text: "Avoid machine-specific absolute paths from another computer.", cmd: "chmod u+x ./node_modules/.bin/*" },
      ],
      grok_build: [
        { text: "Confirm Grok Build can write ~/.grok/config.toml.", cmd: "ls -l ~/.grok/config.toml\ngrok mcp list" },
        { text: "Fix a root-owned npm prefix.", cmd: "npm config get prefix\nls -ld \"$(npm config get prefix)\"" },
      ],
      pi: [
        { text: "Pi stores MCP config under ~/.pi. Check ownership.", cmd: "ls -l ~/.pi/agent/mcp.json\npi mcp list" },
        { text: "Restore user ownership if a previous sudo install locked the files.", cmd: "chmod -R u+rwX ~/.pi" },
      ],
    },
  },
  {
    id: "module",
    chip: "MODULE_NOT_FOUND",
    title: "MODULE_NOT_FOUND / Cannot find package",
    sample: "Error: Cannot find module 'foo'\nError: Cannot find package '/home/user/.npm/_npx/.../node_modules/bar'\ncode: 'MODULE_NOT_FOUND'",
    cause: "Node started, then failed to resolve a package the MCP server imports. This is usually a broken npx cache, a package that did not install its dependencies, or a config that points at a local path that does not exist. It is distinct from ENOENT: the runtime is present, but a module inside the tree is missing.",
    fixes: {
      claude_code: [
        { text: "Clear the npx cache for the broken package, then rerun.", cmd: "rm -rf ~/.npm/_npx\nnpx -y @haven_ai/mcp" },
        { text: "If the config uses a local path, confirm the file exists.", cmd: "ls node_modules/@modelcontextprotocol\nclaude mcp list" },
      ],
      codex: [
        { text: "Reinstall the package Codex is spawning.", cmd: "npm cache verify\nnpx -y @haven_ai/mcp" },
        { text: "Check the args in ~/.codex/config.toml.", cmd: "codex mcp get haven" },
      ],
      cursor: [
        { text: "Cursor Cannot find package usually means a stale npx tree. Clear it and reload MCP.", cmd: "rm -rf ~/.npm/_npx\ncursor-agent mcp list-tools haven" },
        { text: "Install the package locally if the config points at node_modules.", cmd: "npm install @modelcontextprotocol/server-filesystem" },
      ],
      grok_build: [
        { text: "Rebuild the npx cache Grok Build uses.", cmd: "rm -rf ~/.npm/_npx\ngrok mcp list" },
        { text: "Run the same npx command Grok stored.", cmd: "npx -y @haven_ai/mcp" },
      ],
      pi: [
        { text: "Clear Pi's view of a broken npx install and retry.", cmd: "rm -rf ~/.npm/_npx\npi mcp list" },
        { text: "Confirm Node can resolve the package.", cmd: "node -e \"import('@modelcontextprotocol/server-filesystem').then(()=>console.log('ok'))\"" },
      ],
    },
  },
  {
    id: "syntax",
    chip: "Invalid JSON / TOML syntax",
    title: "Invalid JSON / TOML syntax",
    sample: "SyntaxError: Unexpected token } in JSON\nInvalid JSON in mcp.json\nTOML parse error: expected newline\nSyntax error: \"(\" unexpected",
    cause: "The harness could not parse a config file or a generated script. Trailing commas, comments in JSON, a missing quote, or Codex TOML that used JSON syntax will stop MCP loading before any server starts. A spawned binary can also fail with a shell Syntax error when its launcher script is invalid.",
    fixes: {
      claude_code: [
        { text: "Validate Claude MCP JSON before restarting.", cmd: "python3 -m json.tool ~/.claude.json >/dev/null && echo JSON_OK\npython3 -m json.tool .mcp.json >/dev/null && echo JSON_OK" },
        { text: "JSON does not allow comments or trailing commas.", cmd: "claude mcp list" },
      ],
      codex: [
        { text: "Codex MCP config is TOML. Validate it with a TOML parser.", cmd: "python3 -c \"import tomllib,pathlib; tomllib.loads(pathlib.Path.home().joinpath('.codex/config.toml').read_text()); print('TOML_OK')\"" },
        { text: "Use [mcp_servers.name] tables, not a JSON mcpServers object.", cmd: "codex mcp list" },
      ],
      cursor: [
        { text: "Validate Cursor project MCP JSON.", cmd: "python3 -m json.tool .cursor/mcp.json >/dev/null && echo JSON_OK" },
        { text: "Reload the window after fixing the file.", cmd: "cursor-agent mcp list" },
      ],
      grok_build: [
        { text: "Grok Build user config is TOML at ~/.grok/config.toml.", cmd: "python3 -c \"import tomllib,pathlib; tomllib.loads(pathlib.Path.home().joinpath('.grok/config.toml').read_text()); print('TOML_OK')\"" },
        { text: "Fix the parse error, then list servers.", cmd: "grok mcp list" },
      ],
      pi: [
        { text: "Validate Pi MCP JSON.", cmd: "python3 -m json.tool ~/.pi/agent/mcp.json >/dev/null && echo JSON_OK" },
        { text: "If a spawned script reports Syntax error, the package launcher is invalid on this OS.", cmd: "pi mcp list" },
      ],
    },
  },
  {
    id: "network",
    chip: "Network / Registry 404",
    title: "Network / Registry 404 or rate limit",
    sample: "npm error code E404\nnpm ERR! 404 Not Found - GET https://registry.npmjs.org/...\nHTTP 429 Too Many Requests\ngetaddrinfo ENOTFOUND registry.npmjs.org\nPlugin \"convex\" not found in marketplace",
    cause: "The install never reached a working package or marketplace entry. npm 404 means the package name or version is wrong or unpublished. HTTP 429 is a registry rate limit. ENOTFOUND is DNS or offline networking. Marketplace not found means the plugin id is missing from that agent's catalog.",
    fixes: {
      claude_code: [
        { text: "Confirm the plugin id exists in the marketplace Claude Code is using.", cmd: "claude plugin marketplace list\nclaude plugin install convex@claude-plugins-official" },
        { text: "If npm is rate-limited, wait and retry, or set a registry mirror.", cmd: "npm ping\nnpm view @modelcontextprotocol/server-filesystem version" },
      ],
      codex: [
        { text: "Check network access to npm and the plugin source.", cmd: "npm ping\ncodex mcp list" },
        { text: "A 404 on npx means the package name in args is wrong.", cmd: "npm view @modelcontextprotocol/server-filesystem version" },
      ],
      cursor: [
        { text: "Cursor MCP npx installs need registry access on first run.", cmd: "npm ping\ncursor-agent mcp list" },
        { text: "Retry after a 429, and confirm the package name.", cmd: "npx -y @modelcontextprotocol/server-filesystem /tmp" },
      ],
      grok_build: [
        { text: "Grok Build marketplace misses show as no plugin named …. Confirm the qualifier.", cmd: "grok plugin marketplace list\ngrok plugin install --help" },
        { text: "Check npm registry reachability.", cmd: "npm ping\nnpm view snyk version" },
      ],
      pi: [
        { text: "Pi git installs need GitHub access; npm MCP servers need the registry.", cmd: "npm ping\npi mcp list" },
        { text: "Retry a clone if the network dropped mid-install.", cmd: "pi install git:github.com/org/repo" },
      ],
    },
  },
];

const buckets = Object.fromEntries(PATTERNS.map((p) => [p.id, []]));
const seen = Object.fromEntries(PATTERNS.map((p) => [p.id, new Set()]));

for (const row of latest.results) {
  if (!row || row.status === "pass") continue;
  const id = classify(row.status, row.log);
  if (!id || !buckets[id]) continue;
  const key = row.slug;
  if (seen[id].has(key)) continue;
  seen[id].add(key);
  const skill = skillBySlug[row.slug];
  const needsKey = row.status === "needs_key" || id === "auth" && (row.status === "needs_key" || AUTH.test(row.log || ""));
  buckets[id].push({
    slug: row.slug,
    name: (skill && skill.name) || row.slug,
    agent: row.agent,
    agentName: NAME[row.agent] || row.agent,
    status: needsKey || row.status === "needs_key" ? "needs_key" : "failed",
    label: needsKey || row.status === "needs_key" ? "Requires API key / OAuth" : "Failed",
    log: excerpt(row.log),
    href: "/skills/" + row.slug + "/",
  });
}

for (const p of PATTERNS) {
  buckets[p.id].sort((a, b) => a.name.localeCompare(b.name, "en", { sensitivity: "base" }));
  p.examples = buckets[p.id].slice(0, 8);
  p.exampleCount = buckets[p.id].length;
}

function safeJson(value) {
  return JSON.stringify(value).replace(/</g, "\\u003c");
}

export default {
  date: latest.date,
  patterns: PATTERNS,
  agents: A.map((id) => ({ id, name: NAME[id] })),
  json: safeJson({
    date: latest.date,
    patterns: PATTERNS,
    agents: A.map((id) => ({ id, name: NAME[id] })),
  }),
};
