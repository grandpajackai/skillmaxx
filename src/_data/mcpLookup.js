// Lightweight MCP matching map for /tools/mcp-validator/.
// Built from skills.js + latest nightly statuses. Never typed by hand.
import fs from "fs";
import skills from "./skills.js";

const latestRows = (() => {
  try {
    return JSON.parse(fs.readFileSync(new URL("./latestRows.json", import.meta.url)));
  } catch {
    return { date: null, rows: [] };
  }
})();

const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const SKIP_PKG = new Set([
  "npx", "uvx", "node", "npm", "pnpm", "yarn", "bun", "python", "python3",
  "uv", "pip", "pipx", "deno", "docker", "cmd", "sh", "bash", "zsh",
]);

function addHint(set, value) {
  const v = String(value || "").trim().toLowerCase().replace(/\/+$/, "");
  if (!v || v.length < 2) return;
  set.add(v);
}

function hostOf(url) {
  try {
    return new URL(url.replace(/^git\+/, "")).hostname.replace(/^www\./, "").toLowerCase();
  } catch {
    return "";
  }
}

function hintsFromText(text, keys, packages, hosts, urls) {
  const s = String(text || "");
  if (!s) return;
  for (const m of s.matchAll(/\bmcp add(?:\s+--transport\s+\S+)?\s+(?:--url\s+)?([A-Za-z0-9._@/-]+)/gi)) {
    if (!m[1].startsWith("-") && !/^https?:/i.test(m[1])) addHint(keys, m[1]);
  }
  for (const m of s.matchAll(/"mcpServers"\s*:\s*\{\s*"([^"]+)"/g)) addHint(keys, m[1]);
  for (const m of s.matchAll(/\b(?:npx|uvx)(?:\s+--yes|\s+-y)?\s+(@?[A-Za-z0-9._/-]+)/g)) {
    const pkg = m[1].replace(/@[\d^~*].*$/, "");
    if (!SKIP_PKG.has(pkg.toLowerCase())) addHint(packages, pkg);
  }
  for (const m of s.matchAll(/\bgithub:([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+)/gi)) {
    addHint(packages, "github:" + m[1]);
    addHint(hosts, "github.com");
  }
  for (const m of s.matchAll(/https?:\/\/[^\s"'\\]+/gi)) {
    const raw = m[0].replace(/[),.;]+$/, "");
    addHint(urls, raw);
    const h = hostOf(raw);
    if (h) addHint(hosts, h);
    const gh = raw.match(/github\.com\/([^/]+)\/([^/#?]+)/i);
    if (gh) addHint(packages, gh[1] + "/" + gh[2].replace(/\.git$/i, ""));
    const npm = raw.match(/npmjs\.com\/package\/(@?[^/?#]+(?:\/[^/?#]+)?)/i);
    if (npm) addHint(packages, npm[1]);
  }
}

function latestCounts(slug) {
  const counts = {};
  for (const a of A) counts[a] = { pass: 0, needs_key: 0, fail: 0 };
  for (const r of latestRows.rows || []) {
    if (r.s !== slug || !counts[r.a]) continue;
    if (r.st === "pass") counts[r.a].pass = 1;
    else if (r.st === "needs_key") counts[r.a].needs_key = 1;
    else counts[r.a].fail = 1;
  }
  return counts;
}

export default {
  date: latestRows.date || null,
  addons: skills.length,
  agents: A,
  skills: skills.map((s) => {
    const keys = new Set();
    const packages = new Set();
    const hosts = new Set();
    const urls = new Set();
    addHint(keys, s.slug);
    addHint(keys, s.name);
    addHint(keys, String(s.name || "").replace(/^@[^/]+\//, ""));
    if (s.name && s.name.startsWith("@")) addHint(packages, s.name);
    hintsFromText(s.source_url, keys, packages, hosts, urls);
    hintsFromText(s.listing_url, keys, packages, hosts, urls);
    for (const l of s.listings || []) hintsFromText(l, keys, packages, hosts, urls);
    if (s.meta && s.meta.repo) hintsFromText(s.meta.repo, keys, packages, hosts, urls);
    for (const cmd of Object.values(s.install || {})) hintsFromText(cmd, keys, packages, hosts, urls);
    const e = {};
    let p = 0, k = 0, f = 0;
    for (const a of A) {
      e[a] = s.eff[a] || "unknown";
      if (e[a] === "tested") p += 1;
      else if (e[a] === "needs_key") k += 1;
      else if (e[a] === "failed") f += 1;
    }
    return {
      s: s.slug,
      n: s.name,
      t: s.type,
      keys: [...keys],
      pkg: [...packages],
      hosts: [...hosts],
      urls: [...urls],
      e,
      c: latestCounts(s.slug),
      p,
      r: A.filter((a) => s.test[a]).length,
      k,
      f,
      href: `/skills/${s.slug}/`,
      badge: `/tools/badge-generator/?skill=${s.slug}`,
    };
  }),
};
