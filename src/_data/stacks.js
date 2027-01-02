// Build-time data for /stacks/ and /stacks/<slug>/.
// Curated role lists name catalog slugs only. Names, install commands, categories
// and nightly statuses are resolved from skills.js + latestRows.json. Nothing here
// invents a slug, command, or pass rate. needs_key stays auth-gated, never Failed.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
const MCP = new Set(["mcp-server", "npm-mcp-package"]);
const URL0 = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const SPONSOR = "browserless";

const fmt = d => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
};
const date = LR.date;
const dateLabel = fmt(date);
const st = {};
for (const r of LR.rows || []) st[`${r.s}|${r.a}`] = r.st;
const bySlug = Object.fromEntries(skills.map(s => [s.slug, s]));
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const isFail = v => v && v !== "pass" && v !== "needs_key";

const fit = t => {
  let s = String(t || "").replace(/\s+/g, " ").trim();
  if (s.length > 155) {
    let cut = s.slice(0, 155);
    const sp = cut.lastIndexOf(" ");
    if (sp >= 120) cut = cut.slice(0, sp);
    s = cut.replace(/[.,;:!?-]+$/, "");
  }
  const pads = [" Updated after each nightly run.", " Full lists on SkillMaxx.", " See how we test."];
  let i = 0;
  while (s.length < 120 && i < 12) {
    const p = pads[i % pads.length];
    if (s.length + p.length <= 155) s += p;
    else break;
    i++;
  }
  if (s.length > 155) s = s.slice(0, 155).replace(/\s+\S*$/, "").replace(/[.,;:!?-]+$/, "");
  return s;
};

const crumbs = items => ({
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: items.map(([n, u], i) => ({ "@type": "ListItem", position: i + 1, name: n, item: URL0 + u }))
});
const itemList = (name, items) => ({
  "@context": "https://schema.org",
  "@type": "ItemList",
  name,
  numberOfItems: items.length,
  itemListElement: items.map((s, i) => ({
    "@type": "ListItem",
    position: i + 1,
    name: s.name,
    url: s.url.startsWith("http") ? s.url : URL0 + s.url
  }))
});

const uiOf = raw => {
  if (raw === "pass") return "tested";
  if (raw === "needs_key") return "needs_key";
  if (raw === "broken") return "failed";
  if (raw === "pending" || raw === "flaky") return raw;
  return "unknown";
};
const labelOf = raw => {
  if (raw === "pass") return "Tested ✓";
  if (raw === "needs_key") return "Requires API key / OAuth";
  if (raw === "broken") return "Failed";
  if (raw === "pending") return "Pending (re-checking)";
  if (raw === "flaky") return "Flaky";
  return "Not tested";
};

function parseMcp(cmd) {
  if (!cmd) return null;
  const jsonMatch = String(cmd).match(/\{[\s\S]*"mcpServers"[\s\S]*\}/);
  if (jsonMatch) {
    try {
      const obj = JSON.parse(jsonMatch[0]);
      const servers = obj.mcpServers || {};
      const name = Object.keys(servers)[0];
      if (name) return { name, spec: servers[name] };
    } catch { /* catalog snippet was not JSON */ }
  }
  const urlHttp = String(cmd).match(/mcp add(?:\s+--transport\s+\S+)?\s+(\S+)\s+(https?:\/\/\S+)/i);
  if (urlHttp) return { name: urlHttp[1], spec: { url: urlHttp[2] } };
  const urlFlag = String(cmd).match(/mcp add\s+(\S+)\s+--url\s+(\S+)/i);
  if (urlFlag) return { name: urlFlag[1], spec: { url: urlFlag[2] } };
  const dashed = String(cmd).match(/mcp add\s+(\S+)\s+--\s+(.+)$/i);
  if (dashed) {
    const parts = dashed[2].trim().split(/\s+/);
    return { name: dashed[1], spec: { command: parts[0], args: parts.slice(1) } };
  }
  return null;
}

function parseMcpSkill(skill) {
  const install = skill.install || {};
  return parseMcp(install.cursor) || parseMcp(install.claude_code) || parseMcp(install.codex) || parseMcp(install.grok_build) || parseMcp(install.pi);
}

function resolveAddon(entry, { zeroKey }) {
  const skill = bySlug[entry.slug];
  if (!skill) throw new Error(`stacks.js: catalog has no slug "${entry.slug}"`);
  const cells = A.map(a => {
    const raw = statusOf(skill.slug, a);
    return { a, name: NAME[a], slug: SLUG[a], raw, ui: uiOf(raw), label: labelOf(raw) };
  });
  const tested = cells.filter(c => c.raw);
  const passed = tested.filter(c => c.raw === "pass");
  const keyed = tested.filter(c => c.raw === "needs_key");
  const failed = tested.filter(c => isFail(c.raw));
  if (zeroKey) {
    if (keyed.length) throw new Error(`stacks.js: zero-api-key stack cannot include "${skill.slug}" (needs_key on ${keyed.map(c => c.name).join(", ")})`);
    if (!passed.length) throw new Error(`stacks.js: zero-api-key stack requires a keyless pass for "${skill.slug}"`);
  } else if (!passed.length && !keyed.length) {
    throw new Error(`stacks.js: "${skill.slug}" neither passed nor stopped at API key / OAuth on ${date}`);
  }
  const sponsor = skill.slug === SPONSOR;
  return {
    slug: skill.slug,
    name: skill.name,
    description: skill.description,
    category: skill.category,
    catLabel: skill.catLabel,
    type: skill.type,
    typeLabel: skill.typeLabel,
    logo: skill.logo,
    mono: skill.mono,
    install: { ...(skill.install || {}) },
    url: `/skills/${skill.slug}/`,
    why: entry.why,
    role: entry.role,
    sponsor,
    cells,
    tested: tested.length,
    passed: passed.length,
    keyed: keyed.length,
    failed: failed.length,
    passNames: passed.map(c => c.name),
    keyNames: keyed.map(c => c.name),
    mcp: MCP.has(skill.type) ? parseMcpSkill(skill) : null
  };
}

function configsFor(items) {
  const claudeLines = [`# Claude Code starter commands from the SkillMaxx catalog`];
  const cliLines = [`# Catalog install commands for this starter stack`];
  const servers = {};
  const collisions = [];
  const cursorSnippets = [];
  const pluginNotes = [];
  for (const item of items) {
    const cc = item.install.claude_code;
    claudeLines.push(`# ${item.name} (${item.slug})`);
    claudeLines.push(cc || `# No official Claude Code install command on the ${item.name} listing.`);
    cliLines.push("");
    cliLines.push(`# ${item.name} (${item.slug})`);
    for (const a of A) {
      const cmd = item.install[a];
      cliLines.push(cmd ? `${NAME[a]}: ${cmd}` : `${NAME[a]}: no official install command on the listing`);
    }
    if (item.mcp) {
      cursorSnippets.push({ name: item.name, slug: item.slug, server: item.mcp.name, spec: item.mcp.spec, cursor: item.install.cursor || null });
      if (servers[item.mcp.name]) collisions.push({ name: item.mcp.name, first: servers[item.mcp.name]._from, second: item.slug });
      else servers[item.mcp.name] = { ...item.mcp.spec, _from: item.slug };
    } else {
      pluginNotes.push({ name: item.name, slug: item.slug, cursor: item.install.cursor || null, claude: item.install.claude_code || null });
    }
  }
  const cleanServers = {};
  for (const [k, v] of Object.entries(servers)) {
    const { _from, ...spec } = v;
    cleanServers[k] = spec;
  }
  const mcpJson = JSON.stringify({ mcpServers: cleanServers }, null, 2);
  const cursorLines = [];
  if (Object.keys(cleanServers).length) {
    cursorLines.push(mcpJson);
  } else {
    cursorLines.push("{");
    cursorLines.push('  "mcpServers": {}');
    cursorLines.push("}");
  }
  if (collisions.length) {
    cursorLines.push("");
    cursorLines.push("# Catalog MCP server keys collided; snippets below are the listing commands, unchanged:");
    for (const c of collisions) cursorLines.push(`# key "${c.name}" used by ${c.first} and ${c.second}`);
  }
  if (cursorSnippets.length) {
    cursorLines.push("");
    cursorLines.push("# Per-listing Cursor commands from the catalog:");
    for (const s of cursorSnippets) cursorLines.push(s.cursor || `# ${s.name}: no Cursor mcp.json line on the listing`);
  }
  if (pluginNotes.length) {
    cursorLines.push("");
    cursorLines.push("# Plugins and Agent Skills are not mcp.json servers. Catalog Cursor / Claude Code commands:");
    for (const p of pluginNotes) {
      cursorLines.push(`# ${p.name}`);
      cursorLines.push(p.cursor ? p.cursor : (p.claude ? `# Claude Code: ${p.claude}` : `# No Cursor install command on the ${p.name} listing.`));
    }
  }
  return {
    claude: claudeLines.join("\n"),
    cursor: cursorLines.join("\n"),
    cli: cliLines.join("\n").trim() + "\n",
    mcpJson,
    collisions: collisions.length
  };
}

function summarize(items) {
  const perAgent = A.map(a => {
    const tested = items.filter(i => statusOf(i.slug, a));
    const pass = tested.filter(i => statusOf(i.slug, a) === "pass").length;
    const needsKey = tested.filter(i => statusOf(i.slug, a) === "needs_key").length;
    const failed = tested.filter(i => isFail(statusOf(i.slug, a))).length;
    return { a, name: NAME[a], slug: SLUG[a], tested: tested.length, pass, needsKey, failed };
  });
  const passing = items.filter(i => i.passed).length;
  const authGated = items.filter(i => i.keyed).length;
  const installs = items.reduce((n, i) => n + i.tested, 0);
  const passingInstalls = items.reduce((n, i) => n + i.passed, 0);
  const keyedInstalls = items.reduce((n, i) => n + i.keyed, 0);
  return { perAgent, passing, authGated, installs, passingInstalls, keyedInstalls, addons: items.length };
}

const STACK_DEFS = [
  {
    slug: "solo-fullstack-dev",
    title: "Verified AI Agent Stack for Solo Full-Stack Developers",
    h1: "Verified AI Agent Stack for Solo Full-Stack Developers",
    kicker: "Solo full-stack",
    desc: "Verified starter stack for solo full-stack developers: Git, docs, browser checks, data, deploy and errors, with nightly SkillMaxx install results.",
    lead: "A compact starter set for one developer shipping UI, APIs, data and deploys. Every listing below is resolved from the SkillMaxx catalog and last night's install tests.",
    zeroKey: false,
    groups: [
      { role: "Source control", items: [
        { slug: "mcp-git", why: "Reference Git MCP server for reading history, diffs and repo state from the agent." },
        { slug: "github", why: "Official GitHub plugin for issues, pull requests and repository search." }
      ]},
      { role: "Docs and product context", items: [
        { slug: "context7", why: "Pulls current library documentation into the coding agent while you implement." }
      ]},
      { role: "Browser checks", items: [
        { slug: "browser-devtools-mcp", why: "Local browser DevTools MCP that passed the keyless install test in all five agents." },
        { slug: "browserless", why: "Hosted cloud browser MCP for scraping, screenshots and authenticated sessions. SkillMaxx Founding Sponsor." }
      ]},
      { role: "Data, deploy and errors", items: [
        { slug: "supabase", why: "Backend platform plugin covering database, auth and project operations." },
        { slug: "vercel", why: "Deploy and inspect frontend or full-stack apps from the agent." },
        { slug: "sentry", why: "Error and performance signals after a change ships." }
      ]}
    ]
  },
  {
    slug: "frontend-ui-engineer",
    title: "Verified AI Agent Stack for Frontend & UI Engineers",
    h1: "Verified AI Agent Stack for Frontend & UI Engineers",
    kicker: "Frontend and UI",
    desc: "Verified frontend and UI starter stack: Figma, UI work, TypeScript, Playwright and browser checks, with nightly SkillMaxx install results.",
    lead: "Design handoff, UI implementation, TypeScript feedback and browser checks for frontend work. Status badges are last night's install results, not a visual QA score.",
    zeroKey: false,
    groups: [
      { role: "Design and UI implementation", items: [
        { slug: "figma", why: "Design-file context so the agent can read frames, components and specs." },
        { slug: "frontend-design", why: "UI implementation plugin aimed at layout, visual hierarchy and frontend polish." },
        { slug: "modern-web-guidance", why: "Current web platform guidance while building interfaces." }
      ]},
      { role: "Language feedback", items: [
        { slug: "typescript-lsp", why: "TypeScript language-server plugin for types, diagnostics and navigation." }
      ]},
      { role: "Browser and end-to-end checks", items: [
        { slug: "playwright", why: "Browser automation and end-to-end testing plugin from the catalog." },
        { slug: "chrome-devtools-mcp", why: "Chrome DevTools MCP plugin for inspecting a running page." },
        { slug: "browser-devtools-mcp", why: "Keyless browser DevTools MCP with a five-agent pass on the latest nightly run." },
        { slug: "browserless", why: "Hosted browser MCP for screenshots and flows that need a cloud browser. SkillMaxx Founding Sponsor." }
      ]}
    ]
  },
  {
    slug: "backend-data-engineer",
    title: "Verified AI Agent Stack for Backend & Data Engineers",
    h1: "Verified AI Agent Stack for Backend & Data Engineers",
    kicker: "Backend and data",
    desc: "Verified starter stack for backend and data engineers: Postgres, Supabase, Prisma, DuckDB, warehouses and NestJS, with nightly SkillMaxx install results.",
    lead: "Database access, schema work, analytics and API services. Each add-on is in the SkillMaxx catalog and currently passing the nightly install test in at least one agent.",
    zeroKey: false,
    groups: [
      { role: "Databases", items: [
        { slug: "yawlabs-postgres-mcp", why: "Postgres MCP package that passed the keyless install test in all five agents." },
        { slug: "supabase", why: "Managed Postgres and backend platform plugin for app data." },
        { slug: "clickhouse", why: "Columnar warehouse plugin for analytical queries." }
      ]},
      { role: "Schema and local analytics", items: [
        { slug: "prisma", why: "ORM and schema plugin for application data models." },
        { slug: "duckdb-skills", why: "Local analytical SQL skills for inspecting files and query results." }
      ]},
      { role: "Pipelines and services", items: [
        { slug: "data-engineering", why: "Data-engineering plugin for pipeline and warehouse workflows." },
        { slug: "nestjs", why: "Official NestJS agent skill for backend service structure. Passed in all five agents." }
      ]}
    ]
  },
  {
    slug: "devops-sre",
    title: "Verified AI Agent Stack for DevOps & SRE Teams",
    h1: "Verified AI Agent Stack for DevOps & SRE Teams",
    kicker: "DevOps and SRE",
    desc: "Verified DevOps and SRE starter stack: Terraform, Cloudflare, AWS, Grafana, Datadog, Sentry and incidents, with nightly SkillMaxx install results.",
    lead: "Infrastructure, edge deploys, observability and incident response. Pass means the add-on installed and loaded; it is not an uptime or on-call benchmark.",
    zeroKey: false,
    groups: [
      { role: "Infrastructure and deploy", items: [
        { slug: "terraform", why: "Infrastructure-as-code plugin for plans and resource changes." },
        { slug: "cloudflare", why: "Edge, DNS and deploy plugin with a four-agent pass on the latest run." },
        { slug: "aws-core", why: "Core AWS plugin for account and service operations." },
        { slug: "vercel", why: "Application deploy plugin used alongside infrastructure changes." }
      ]},
      { role: "Observability", items: [
        { slug: "grafana-mcp", why: "Grafana MCP plugin for dashboards and metrics context." },
        { slug: "datadog", why: "Monitoring plugin for metrics, traces and service health." },
        { slug: "sentry", why: "Error tracking plugin after a release." }
      ]},
      { role: "Incidents", items: [
        { slug: "incident-io", why: "Incident workflow plugin for on-call context inside the agent." }
      ]}
    ]
  },
  {
    slug: "security-appsec",
    title: "Verified AI Agent Stack for Security & AppSec Engineers",
    h1: "Verified AI Agent Stack for Security & AppSec Engineers",
    kicker: "Security and AppSec",
    desc: "Verified security and AppSec starter stack: secure coding, scanners, API tests and dependency guidance, with nightly SkillMaxx install results.",
    lead: "Code scanning, API security, dependency guidance and runtime checks. A pass is an install-and-load result, not a claim that a scan found every issue.",
    zeroKey: false,
    groups: [
      { role: "Secure coding guidance", items: [
        { slug: "claude-security", why: "Security-focused plugin for reviewing code with a security lens." },
        { slug: "security-guidance", why: "Security guidance plugin for safer defaults while writing code." }
      ]},
      { role: "Scanning", items: [
        { slug: "aikido", why: "Application security plugin that passed in every agent we tested it in." },
        { slug: "sonarqube", why: "Static analysis plugin for code quality and security findings." },
        { slug: "42crunch-api-security-testing", why: "API security testing plugin for contract and endpoint checks." },
        { slug: "nightvision", why: "API and application security plugin with a three-agent pass." }
      ]},
      { role: "Dependencies and access", items: [
        { slug: "sonatype-guide", why: "Dependency and component guidance plugin." },
        { slug: "zscaler", why: "Access and security plugin that passed in every agent we tested it in." }
      ]}
    ]
  },
  {
    slug: "zero-api-key-free",
    title: "Best Zero-API-Key (100% Free, No Auth Required) MCP Servers & Skills",
    h1: "Best Zero-API-Key MCP Servers & Skills",
    kicker: "Zero API key",
    desc: "Zero-API-key MCP servers and skills that passed SkillMaxx keyless install tests. No listing on this page recorded Requires API key or OAuth.",
    lead: "Every add-on on this page passed last night's keyless sandbox in at least one agent, and none recorded Requires API key / OAuth. No hosted sign-in and no API key in our install test.",
    zeroKey: true,
    groups: [
      { role: "Repo, memory and reasoning", items: [
        { slug: "mcp-git", why: "Reference Git MCP. Passed the keyless install in all five agents." },
        { slug: "mcp-memory", why: "Reference memory MCP for a local knowledge graph. Five-agent keyless pass." },
        { slug: "mcp-sequential-thinking", why: "Reference sequential-thinking MCP. Five-agent keyless pass." }
      ]},
      { role: "Fetch, time and browser", items: [
        { slug: "mcp-fetch", why: "Reference fetch MCP for retrieving public web content without a vendor key in our test." },
        { slug: "mcp-time", why: "Reference time MCP. Five-agent keyless pass." },
        { slug: "browser-devtools-mcp", why: "Browser DevTools MCP with a five-agent keyless pass and no needs_key result." }
      ]},
      { role: "Agent Skills", items: [
        { slug: "nestjs", why: "Official NestJS skill. Passed the keyless install in all five agents." },
        { slug: "angular-testing", why: "Angular testing skill. Passed the keyless install in all five agents." }
      ]}
    ]
  }
];

const catalogPass = {};
const catalogKey = {};
const catalogTested = {};
for (const a of A) {
  const rows = (LR.rows || []).filter(r => r.a === a);
  catalogTested[a] = rows.length;
  catalogPass[a] = rows.filter(r => r.st === "pass").length;
  catalogKey[a] = rows.filter(r => r.st === "needs_key").length;
}
const catalogInstalls = (LR.rows || []).length;
const catalogPasses = (LR.rows || []).filter(r => r.st === "pass").length;
const catalogNeedsKey = (LR.rows || []).filter(r => r.st === "needs_key").length;

const list = STACK_DEFS.map(def => {
  const groups = def.groups.map(g => ({
    role: g.role,
    items: g.items.map(entry => resolveAddon({ ...entry, role: g.role }, { zeroKey: def.zeroKey }))
  }));
  const items = groups.flatMap(g => g.items);
  const seen = new Set();
  for (const item of items) {
    if (seen.has(item.slug)) throw new Error(`stacks.js: duplicate slug "${item.slug}" on ${def.slug}`);
    seen.add(item.slug);
  }
  if (items.length < 5 || items.length > 8) throw new Error(`stacks.js: ${def.slug} must list 5-8 add-ons, got ${items.length}`);
  if (def.zeroKey && items.some(i => i.keyed)) throw new Error(`stacks.js: ${def.slug} contains a needs_key add-on`);
  const summary = summarize(items);
  const configs = configsFor(items);
  const sponsor = items.find(i => i.sponsor) || null;
  const builder = `/tools/stack-builder/?skills=${items.map(i => i.slug).join(",")}`;
  const u = `/stacks/${def.slug}/`;
  const desc = fit(def.desc);
  const ld = [
    itemList(def.h1, items.map(i => ({ name: i.name, url: i.url }))),
    crumbs([["SkillMaxx", "/"], ["Starter stacks", "/stacks/"], [def.h1, u]])
  ];
  return {
    ...def,
    groups,
    items,
    summary,
    configs,
    sponsor,
    builder,
    url: u,
    desc,
    ld,
    count: items.length
  };
});

const unique = new Set(list.flatMap(s => s.items.map(i => i.slug)));
const bySlugOut = Object.fromEntries(list.map(s => [s.slug, s]));
const hubDesc = fit(`Six verified SkillMaxx starter stacks of catalog add-ons, install-tested nightly in Claude Code, Codex, Grok Build, Cursor and Pi. Latest run ${dateLabel}.`);
const hub = {
  title: "Verified Starter Stacks",
  h1: "Verified Starter Stacks",
  desc: hubDesc,
  ld: [
    itemList("SkillMaxx Verified Starter Stacks", list.map(s => ({ name: s.h1, url: s.url }))),
    crumbs([["SkillMaxx", "/"], ["Starter stacks", "/stacks/"]])
  ]
};

export default {
  date,
  dateLabel,
  list,
  bySlug: bySlugOut,
  hub,
  catalog: {
    addons: skills.length,
    installs: catalogInstalls,
    pass: catalogPasses,
    needsKey: catalogNeedsKey,
    perAgent: A.map(a => ({
      a, name: NAME[a], slug: SLUG[a],
      tested: catalogTested[a],
      pass: catalogPass[a],
      needsKey: catalogKey[a]
    }))
  },
  uniqueAddons: unique.size,
  stackCount: list.length
};
