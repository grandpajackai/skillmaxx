// Build-time data for /use-cases/, /use-cases/<slug>/, and /tools/agent-picker/.
// Every count comes from skills.js + latestRows.json. needs_key stays auth-gated, never Failed.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
const COLOR = { claude_code: "#D97757", codex: "#9CA3AF", grok_build: "#EDEDEF", cursor: "#60A5FA", pi: "#A78BFA" };
const MCP = new Set(["mcp-server", "npm-mcp-package"]);
const URL0 = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const ORG = { "@type": "Organization", name: "SkillMaxx", url: URL0 + "/" };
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
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const isFail = v => v && v !== "pass" && v !== "needs_key";
const rateOf = (pass, tested) => (tested ? Math.round(pass * 1000 / tested) / 10 : 0);
const byName = (x, y) => x.name.replace(/^@/, "").localeCompare(y.name.replace(/^@/, ""), "en", { sensitivity: "base" });
const slugName = s => `${s.slug} ${s.name}`;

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
  if (s && !/[.!?]$/.test(s) && s.length < 155) s += ".";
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
  itemListElement: items.slice(0, 100).map((s, i) => ({
    "@type": "ListItem",
    position: i + 1,
    name: s.name,
    url: s.url ? (s.url.startsWith("http") ? s.url : URL0 + s.url) : `${URL0}/skills/${s.slug}/`
  }))
});

const LABEL = {
  pass: "Tested ✓",
  needs_key: "Requires API key / OAuth",
  broken: "Failed",
  pending: "Pending (re-checking)",
  flaky: "Flaky"
};
const UI = { pass: "tested", needs_key: "needs_key", broken: "failed", pending: "failed", flaky: "failed" };

const BROWSER_SLUGS = new Set([
  "browserless", "playwright", "firecrawl", "browser-use", "chrome-devtools", "chrome-devtools-mcp",
  "browser-devtools-mcp", "mozilla-firefox-devtools-mcp", "mozilla-firefox-devtools-mcp-moz",
  "safari-mcp", "skyvern", "zyte-web-data", "brightdata-plugin", "mcp-fetch", "nimble", "tinyfish"
]);
const BROWSER_RE = /playwright|puppeteer|browserless|firecrawl|browser-use|chrome-devtools|browser-devtools|firefox-devtools|skyvern|zyte|brightdata/i;
const GIT_SLUGS = new Set([
  "agent-postbox", "code-review", "coderabbit", "commit-commands", "cyanheads-git-mcp-server",
  "github", "gitkraken", "gitlab", "greptile", "mcp-git", "mergify", "pr-review-toolkit",
  "qodo", "qodo-standards", "zereight-mcp-gitlab", "sourcegraph"
]);
const DB_MCP = new Set(["benborla29-mcp-server-mysql", "yawlabs-postgres-mcp", "prisma"]);
const DOC_SLUGS = new Set([
  "context7", "microsoft-docs", "mintlify", "cds-mcp", "sap-cds-mcp", "mcp-local-rag",
  "mcp-memory", "pinecone", "qdrant-skills", "zilliz", "knowledge-catalog", "bitbonsai-mcpvault"
]);
const DESIGN_SLUGS = new Set([
  "figma", "frontend-design", "modern-web-guidance", "ui-theme-designer", "canva",
  "adobe-for-creativity", "superdesign", "product-design", "build-web-apps", "expo",
  "4sh-ui-kit", "magicpath", "typescript-lsp"
]);
const DEVOPS_SLUGS = new Set([
  "aws-agents", "aws-agents-for-devsecops", "aws-amplify", "aws-core", "aws-serverless",
  "aws-startup-advisor", "aws-transform", "deploy-on-aws", "migration-to-aws", "cloudflare",
  "vercel", "terraform", "azure", "netlify", "netlify-skills", "railway", "render",
  "hostinger", "valtown", "google-cloud-storage", "datadog", "sentry", "grafana-mcp",
  "grafana-cloud-mcp", "pagerduty", "buildkite", "circleci"
]);
const WORK_SLUGS = new Set([
  "notion", "notion-mcp-server", "slack", "linear", "atlassian", "atlassian-rovo",
  "atlassian-twg-cli", "asana", "clickup", "taazkareem-clickup-mcp-server", "monday-com",
  "monday-crm", "airtable", "gmail", "google-calendar", "google-drive"
]);

const matchBrowser = s => BROWSER_SLUGS.has(s.slug) || BROWSER_RE.test(s.slug + " " + s.name);
const matchGit = s => GIT_SLUGS.has(s.slug) || (/(^|[^a-z])(git|github|gitlab|gitkraken|pr-review|code-review)([^a-z]|$)/i.test(slugName(s)) && !/govisit/i.test(s.slug));
const matchDatabase = s => s.category === "database" || DB_MCP.has(s.slug) || /postgres|mysql|sqlite|duckdb|clickhouse|snowflake|bigquery|sql/i.test(slugName(s));
const matchDocs = s => DOC_SLUGS.has(s.slug) || ((/documentation lookup|docs mcp|context7|microsoft docs|developer documentation|knowledge.?graph|vector search|local rag|\brag\b|persistent memory/i.test(`${slugName(s)} ${s.description || ""}`)) && !/govisit|sql developer|cosmos/i.test(slugName(s)));
const matchDesign = s => s.category === "design" || DESIGN_SLUGS.has(s.slug) || /figma|frontend|ui kit|theme designer|css|tailwind/i.test(slugName(s));
const matchDevops = s => s.category === "deployment" || s.category === "monitoring" || DEVOPS_SLUGS.has(s.slug) || /^(aws-|deploy-on-aws|migration-to-aws)/.test(s.slug) || /cloudflare|vercel|terraform|kubernetes|docker|datadog|pagerduty/i.test(slugName(s));
const matchWork = s => WORK_SLUGS.has(s.slug) || /notion|slack|linear|jira|confluence|clickup|asana|monday\.com/i.test(slugName(s));
const matchMcp = s => MCP.has(s.type);
const isKeyed = s => A.some(a => statusOf(s.slug, a) === "needs_key");
const passedAnywhere = s => A.some(a => statusOf(s.slug, a) === "pass");
const matchZeroKey = s => passedAnywhere(s) && !isKeyed(s);

const WORKFLOW_CATS = {
  fullstack: ["development", "database", "deployment", "design"],
  frontend: ["design", "development"],
  backend: ["database", "development"],
  devops: ["deployment", "monitoring"],
  security: ["security"],
  research: ["education & research", "productivity", "utilities"]
};
const matchWorkflow = (wf, s) => (WORKFLOW_CATS[wf] || []).includes(s.category);
const ADDON_MATCH = {
  mcp: matchMcp,
  browser: matchBrowser,
  git: matchGit,
  database: matchDatabase,
  docs: matchDocs,
  any: () => true
};

const rowFor = s => {
  const cells = A.map(a => {
    const v = statusOf(s.slug, a);
    return { a, name: NAME[a], slug: SLUG[a], st: v, label: v ? LABEL[v] : "Not tested", ui: v ? UI[v] : "unknown" };
  });
  const tested = cells.filter(c => c.st);
  const passed = tested.filter(c => c.st === "pass");
  const keyed = tested.filter(c => c.st === "needs_key");
  const failed = tested.filter(c => isFail(c.st));
  const install = A.map(a => s.install && s.install[a]).find(Boolean) || "";
  let bucket = "other";
  if (passed.length) bucket = "passing";
  else if (keyed.length) bucket = "auth";
  return {
    slug: s.slug,
    name: s.name,
    type: s.type,
    typeLabel: s.typeLabel,
    catLabel: s.catLabel,
    category: s.category,
    description: s.description || "",
    sponsor: s.slug === SPONSOR,
    cells,
    tested: tested.length,
    passed: passed.length,
    keyed: keyed.length,
    failed: failed.length,
    passNames: passed.map(c => c.name),
    keyNames: keyed.map(c => c.name),
    install,
    bucket,
    url: `/skills/${s.slug}/`
  };
};

const summarize = items => {
  const perAgent = A.map(a => {
    const tested = items.filter(i => statusOf(i.slug, a));
    const pass = tested.filter(i => statusOf(i.slug, a) === "pass").length;
    const needsKey = tested.filter(i => statusOf(i.slug, a) === "needs_key").length;
    const failed = tested.filter(i => isFail(statusOf(i.slug, a))).length;
    return { a, name: NAME[a], slug: SLUG[a], tested: tested.length, pass, needsKey, failed, rate: rateOf(pass, tested.length) };
  }).filter(x => x.tested);
  const passing = items.filter(i => i.bucket === "passing").length;
  const authGated = items.filter(i => i.bucket === "auth").length;
  const installs = items.reduce((n, i) => n + i.tested, 0);
  const passingInstalls = items.reduce((n, i) => n + i.passed, 0);
  return { perAgent, passing, authGated, installs, passingInstalls, addons: items.length, rate: rateOf(passingInstalls, installs) };
};

const USE_DEFS = [
  {
    slug: "browser-automation-scraping",
    title: "Browser automation and scraping add-ons, install-tested",
    h1: "Browser automation and scraping for coding agents",
    kicker: "Browser automation",
    noun: "browser automation add-ons",
    match: matchBrowser,
    sponsor: true,
    setup: "Install the listing command for your agent, then confirm the MCP or plugin loads. Hosted browsers such as Browserless need OAuth or an API token after install. Local DevTools and Playwright add-ons usually run without a key.",
    lead: "Headless browsers, local DevTools, Playwright and scraping add-ons from the SkillMaxx catalog. Results are install-and-load checks, not a ranking of which tool browses best."
  },
  {
    slug: "github-code-review",
    title: "GitHub and code review add-ons, install-tested nightly",
    h1: "GitHub and code review add-ons for coding agents",
    kicker: "GitHub code review",
    noun: "GitHub and code review add-ons",
    match: matchGit,
    setup: "Install the Git, GitHub or review listing for your agent. Some GitLab MCP servers stop at an API key or OAuth prompt in the keyless sandbox; that status is Requires API key / OAuth, not Failed.",
    lead: "Git, GitHub, GitLab and pull-request review add-ons. Open a listing for the catalog install command and last night's per-agent result."
  },
  {
    slug: "database-sql-analytics",
    title: "Database, SQL and analytics add-ons, install-tested",
    h1: "Database, SQL and analytics add-ons for coding agents",
    kicker: "Database and SQL",
    noun: "database and SQL add-ons",
    match: matchDatabase,
    setup: "Install the database plugin or MCP server, then point it at a local or hosted database. Keyless sandbox passes mean install and load only. Live queries still need your database credentials.",
    lead: "Postgres, MySQL, warehouses, ORMs and local SQL add-ons. Counts below are last night's install tests across Claude Code, Codex, Grok Build, Cursor and Pi."
  },
  {
    slug: "docs-knowledge-rag",
    title: "Docs, knowledge and RAG add-ons, install-tested nightly",
    h1: "Docs, knowledge bases and RAG add-ons for coding agents",
    kicker: "Docs and RAG",
    noun: "docs and RAG add-ons",
    match: matchDocs,
    setup: "Install the docs or memory listing, then confirm it loads. Retrieval add-ons that need a vendor API key show Requires API key / OAuth when the sandbox has no credentials.",
    lead: "Documentation lookup, knowledge catalogs, vector stores and local RAG add-ons from the SkillMaxx catalog, with nightly install results."
  },
  {
    slug: "design-frontend-ui",
    title: "Design, frontend and UI add-ons, install-tested nightly",
    h1: "Design, frontend and UI add-ons for coding agents",
    kicker: "Design and UI",
    noun: "design and frontend add-ons",
    match: matchDesign,
    setup: "Install the design or frontend listing for your agent. Figma and similar hosted design tools may need sign-in after the plugin loads. Local UI skills usually install without a key.",
    lead: "Figma, frontend implementation, UI kits and related design add-ons. Status badges are install-and-load results, not a visual QA score."
  },
  {
    slug: "devops-cloud-infra",
    title: "DevOps, cloud and infra add-ons, install-tested nightly",
    h1: "DevOps, cloud and infrastructure add-ons for coding agents",
    kicker: "DevOps and cloud",
    noun: "DevOps and cloud add-ons",
    match: matchDevops,
    setup: "Install the cloud, deploy or monitoring listing, then add the provider credentials your account requires. A keyless pass means the add-on installed and loaded, not that a deploy succeeded.",
    lead: "Cloud providers, deploy targets, Terraform, observability and incident add-ons. Each row uses last night's SkillMaxx install result."
  },
  {
    slug: "productivity-slack-linear",
    title: "Slack, Linear and productivity add-ons, install-tested",
    h1: "Slack, Linear and productivity add-ons for coding agents",
    kicker: "Productivity",
    noun: "productivity add-ons",
    match: matchWork,
    setup: "Install the Slack, Linear, Notion or tracker listing. Workspace tools often need OAuth after install. If last night's sandbox stopped at sign-in, the badge is Requires API key / OAuth.",
    lead: "Chat, issue trackers, docs workspaces and calendars that coding agents can call. Results are nightly install tests, not a workflow benchmark."
  },
  {
    slug: "zero-config-no-api-key",
    title: "Zero-config add-ons that passed with no API key",
    h1: "Zero-config add-ons that passed with no API key",
    kicker: "No API key",
    noun: "keyless add-ons",
    match: matchZeroKey,
    setup: "These listings installed and loaded in at least one agent with no credentials, and none of last night's results were Requires API key / OAuth. Copy the catalog install command from the listing page.",
    lead: "Catalog add-ons that passed a keyless SkillMaxx install in at least one agent, with no auth-gated result on the latest nightly run."
  }
];

const list = USE_DEFS.map(def => {
  const pool = skills.filter(s => def.match(s) && A.some(a => statusOf(s.slug, a)));
  const items = pool.map(rowFor);
  const passingAddons = items.filter(r => r.bucket === "passing").sort((x, y) => y.passed - x.passed || byName(x, y));
  const authAddons = items.filter(r => r.bucket === "auth").sort((x, y) => y.keyed - x.keyed || byName(x, y));
  const otherAddons = items.filter(r => r.bucket === "other").sort(byName);
  // Browserless is a labeled Founding Sponsor, never ranked as #1 and never listed by a weak metric.
  const ranked = def.sponsor
    ? [...passingAddons.filter(r => !r.sponsor), ...authAddons.filter(r => !r.sponsor), ...otherAddons.filter(r => !r.sponsor)]
    : [...passingAddons, ...authAddons, ...otherAddons];
  const sponsor = def.sponsor ? items.find(r => r.sponsor) || null : null;
  const summary = summarize(items);
  const url = `/use-cases/${def.slug}/`;
  const desc = fit(`${summary.passing} of ${summary.addons} ${def.noun} passed a SkillMaxx install on ${dateLabel}. ${summary.passingInstalls} of ${summary.installs} installs passed.`);
  const ldItems = (passingAddons.length ? passingAddons : items).filter(r => !(def.sponsor && r.sponsor));
  return {
    ...def,
    url,
    desc,
    items: ranked,
    allItems: items,
    passingAddons: passingAddons.filter(r => !(def.sponsor && r.sponsor)),
    authAddons: authAddons.filter(r => !(def.sponsor && r.sponsor)),
    otherAddons: otherAddons.filter(r => !(def.sponsor && r.sponsor)),
    sponsorRow: sponsor,
    summary,
    ld: [
      itemList(def.h1, ldItems),
      crumbs([["SkillMaxx", "/"], ["Use cases", "/use-cases/"], [def.kicker, url]])
    ]
  };
});

const bySlug = Object.fromEntries(list.map(c => [c.slug, c]));
const unique = new Map();
for (const c of list) for (const i of c.allItems) unique.set(i.slug, i);
const uniqueItems = [...unique.values()];
const totals = {
  addons: uniqueItems.length,
  passing: uniqueItems.filter(i => i.bucket === "passing").length,
  authGated: uniqueItems.filter(i => i.bucket === "auth").length,
  installs: uniqueItems.reduce((n, i) => n + i.tested, 0),
  passingInstalls: uniqueItems.reduce((n, i) => n + i.passed, 0)
};

const hubTitle = "Agent add-on use cases, install-tested nightly";
const hubH1 = "Coding agent use cases with nightly install results";
const hubDesc = fit(`Eight SkillMaxx use-case pages covering browser automation, GitHub review, databases, docs, UI, DevOps, Slack and keyless installs. Last tested ${dateLabel}.`);
const hub = {
  title: hubTitle,
  h1: hubH1,
  desc: hubDesc,
  ld: [
    itemList(hubH1, list.map(c => ({ name: c.h1, url: c.url, slug: c.slug }))),
    crumbs([["SkillMaxx", "/"], ["Use cases", "/use-cases/"]])
  ]
};

const agentStats = A.map(a => {
  const tested = skills.filter(s => statusOf(s.slug, a));
  const pass = tested.filter(s => statusOf(s.slug, a) === "pass").length;
  const needsKey = tested.filter(s => statusOf(s.slug, a) === "needs_key").length;
  const failed = tested.filter(s => isFail(statusOf(s.slug, a))).length;
  return {
    key: a,
    slug: SLUG[a],
    name: NAME[a],
    color: COLOR[a],
    tested: tested.length,
    pass,
    needsKey,
    failed,
    rate: rateOf(pass, tested.length)
  };
});

const catCompat = {};
for (const [wf, cats] of Object.entries(WORKFLOW_CATS)) {
  catCompat[wf] = {};
  for (const a of A) {
    const pool = skills.filter(s => cats.includes(s.category) && statusOf(s.slug, a));
    const pass = pool.filter(s => statusOf(s.slug, a) === "pass").length;
    const needsKey = pool.filter(s => statusOf(s.slug, a) === "needs_key").length;
    catCompat[wf][a] = { tested: pool.length, pass, needsKey, rate: rateOf(pass, pool.length) };
  }
}

const addonCompat = {};
for (const [key, match] of Object.entries(ADDON_MATCH)) {
  addonCompat[key] = {};
  for (const a of A) {
    const pool = skills.filter(s => match(s) && statusOf(s.slug, a));
    const pass = pool.filter(s => statusOf(s.slug, a) === "pass").length;
    const needsKey = pool.filter(s => statusOf(s.slug, a) === "needs_key").length;
    addonCompat[key][a] = { tested: pool.length, pass, needsKey, rate: rateOf(pass, pool.length) };
  }
}

const pickerAddons = skills.filter(s => A.some(a => statusOf(s.slug, a))).map(s => {
  const pass = A.filter(a => statusOf(s.slug, a) === "pass");
  const keyed = A.filter(a => statusOf(s.slug, a) === "needs_key");
  return {
    s: s.slug,
    n: s.name,
    c: s.category,
    t: s.type,
    mcp: matchMcp(s) ? 1 : 0,
    br: matchBrowser(s) ? 1 : 0,
    git: matchGit(s) ? 1 : 0,
    db: matchDatabase(s) ? 1 : 0,
    docs: matchDocs(s) ? 1 : 0,
    p: pass,
    k: keyed
  };
});

const picker = {
  date,
  dateLabel,
  agents: agentStats,
  workflows: WORKFLOW_CATS,
  catCompat,
  addonCompat,
  addons: pickerAddons,
  env: {
    cli: ["claude_code", "codex", "grok_build", "pi"],
    ide: ["cursor"],
    cloud: []
  }
};

export default {
  date,
  dateLabel,
  list,
  bySlug,
  totals,
  hub,
  picker,
  agents: A.map(a => ({ key: a, name: NAME[a], slug: SLUG[a] }))
};
