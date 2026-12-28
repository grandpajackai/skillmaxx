// Build-time data for /compare/ head-to-head and category comparison pages.
// Every number comes from the latest nightly run (src/_data/latestRows.json) and the
// catalog in skills.js. Nothing here is typed by hand or invented.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
const MCP = new Set(["mcp-server", "npm-mcp-package"]);
const URL0 = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const ORG = { "@type": "Organization", name: "SkillMaxx", url: URL0 + "/" };

const fmt = d => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
};
const date = LR.date;
const dateLabel = fmt(date);
const st = {};
for (const r of LR.rows || []) st[`${r.s}|${r.a}`] = r.st;

const rateOf = (pass, tested) => (tested ? Math.round(pass * 1000 / tested) / 10 : 0);
const list = a => (a.length <= 1 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]);
const byName = (x, y) => x.name.replace(/^@/, "").localeCompare(y.name.replace(/^@/, ""), "en", { sensitivity: "base" });

// Descriptions must land in 120-155 characters with no ellipsis. Numbers come from the nightly run.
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
  itemListElement: items.slice(0, 100).map((s, i) => ({
    "@type": "ListItem",
    position: i + 1,
    name: s.name,
    url: `${URL0}/skills/${s.slug}/`
  }))
});
const pickCompare = (items, preferred) => {
  const have = new Set(items.map(i => i.slug));
  const picked = [];
  for (const slug of preferred || []) {
    if (have.has(slug) && !picked.includes(slug)) picked.push(slug);
    if (picked.length === 4) break;
  }
  for (const i of items) {
    if (picked.length >= 4) break;
    if (!picked.includes(i.slug)) picked.push(i.slug);
  }
  return picked.length >= 2 ? `/tools/compare/?skills=${picked.join(",")}` : null;
};
const faqLd = qs => ({
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: qs.map(f => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } }))
});
const dataset = (name, desc, url) => ({
  "@context": "https://schema.org",
  "@type": "Dataset",
  name,
  description: desc,
  url: URL0 + url,
  dateModified: date,
  temporalCoverage: date,
  creator: ORG,
  publisher: ORG,
  isAccessibleForFree: true,
  measurementTechnique: "Real install of each add-on in the agent's CLI inside a clean sandbox with no credentials, re-run nightly",
  distribution: { "@type": "DataDownload", encodingFormat: "application/json", contentUrl: URL0 + "/index.json" }
});

const LABEL = {
  pass: "Tested ✓",
  needs_key: "Requires API key / OAuth",
  broken: "Failed",
  pending: "Pending (re-checking)",
  flaky: "Flaky"
};
const UI = { pass: "tested", needs_key: "needs_key", broken: "failed", pending: "failed", flaky: "failed" };

const skillBySlug = Object.fromEntries(skills.map(s => [s.slug, s]));
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const isFail = v => v && v !== "pass" && v !== "needs_key";

const agentStats = A.map(a => {
  const by = { pass: [], needs_key: [], broken: [], pending: [], flaky: [] };
  for (const s of skills) {
    const v = statusOf(s.slug, a);
    if (v && by[v]) by[v].push(s);
  }
  const tested = Object.values(by).reduce((n, x) => n + x.length, 0);
  return {
    key: a,
    name: NAME[a],
    slug: SLUG[a],
    tested,
    pass: by.pass.length,
    needsKey: by.needs_key.length,
    broken: by.broken.length,
    pending: by.pending.length + by.flaky.length,
    rate: rateOf(by.pass.length, tested)
  };
});
const agentByKey = Object.fromEntries(agentStats.map(g => [g.key, g]));

const rowFor = (s, agents) => ({
  slug: s.slug,
  name: s.name,
  typeLabel: s.typeLabel,
  catLabel: s.catLabel,
  category: s.category,
  sponsor: s.slug === "browserless",
  cells: agents.map(a => {
    const v = statusOf(s.slug, a);
    return { a, name: NAME[a], st: v, label: v ? LABEL[v] : "Not tested", ui: v ? UI[v] : "unknown" };
  })
});

// --- 10 unordered agent pairs, canonical order follows site.agents ---
const pairs = [];
for (let i = 0; i < A.length; i++) {
  for (let j = i + 1; j < A.length; j++) {
    const ak = A[i], bk = A[j];
    const a = agentByKey[ak], b = agentByKey[bk];
    const slug = `${a.slug}-vs-${b.slug}`;
    const overlap = [];
    const aOnly = [], bOnly = [], aAuth = [], bAuth = [];
    const bothPass = [];
    for (const s of skills) {
      const sa = statusOf(s.slug, ak), sb = statusOf(s.slug, bk);
      if (!sa || !sb) continue;
      overlap.push(s);
      if (sa === "pass" && sb === "pass") bothPass.push(s);
      if (sa === "pass" && isFail(sb)) aOnly.push({ s, other: sb, otherLabel: LABEL[sb] });
      if (sb === "pass" && isFail(sa)) bOnly.push({ s, other: sa, otherLabel: LABEL[sa] });
      if (sa === "pass" && sb === "needs_key") aAuth.push(s);
      if (sb === "pass" && sa === "needs_key") bAuth.push(s);
    }
    aOnly.sort((x, y) => byName(x.s, y.s));
    bOnly.sort((x, y) => byName(x.s, y.s));
    aAuth.sort(byName);
    bAuth.sort(byName);
    bothPass.sort(byName);

    const cats = {};
    for (const s of overlap) {
      const c = (cats[s.category] ||= { key: s.category, label: s.catLabel, aPass: 0, aTested: 0, bPass: 0, bTested: 0 });
      c.aTested++; c.bTested++;
      if (statusOf(s.slug, ak) === "pass") c.aPass++;
      if (statusOf(s.slug, bk) === "pass") c.bPass++;
    }
    const catRows = Object.values(cats)
      .map(c => ({ ...c, aRate: rateOf(c.aPass, c.aTested), bRate: rateOf(c.bPass, c.bTested) }))
      .sort((x, y) => y.aTested - x.aTested || x.label.localeCompare(y.label));

    const overlapAPass = overlap.filter(s => statusOf(s.slug, ak) === "pass").length;
    const overlapBPass = overlap.filter(s => statusOf(s.slug, bk) === "pass").length;
    const overlapAKey = overlap.filter(s => statusOf(s.slug, ak) === "needs_key").length;
    const overlapBKey = overlap.filter(s => statusOf(s.slug, bk) === "needs_key").length;

    const title = `${a.name} vs ${b.name}: which add-ons install in each agent? (tested)`;
    const h1 = `${a.name} vs ${b.name}`;
    const u = `/compare/${slug}/`;
    const faqs = [
      {
        q: `Which add-ons install in ${a.name} vs ${b.name}?`,
        a: `On ${dateLabel}, ${a.name} passed ${a.pass} of ${a.tested} install tests (${a.rate}%) and ${b.name} passed ${b.pass} of ${b.tested} (${b.rate}%). Those totals are not the same sample: we only test an add-on in an agent when we have an install path. Of the ${overlap.length} add-ons tested in both, ${overlapAPass} passed in ${a.name} and ${overlapBPass} passed in ${b.name}. ${bothPass.length} passed in both.`
      },
      {
        q: `Which skills pass in ${a.name} but fail in ${b.name}?`,
        a: aOnly.length
          ? `On ${dateLabel}, ${aOnly.length} add-on${aOnly.length === 1 ? "" : "s"} passed in ${a.name} and did not pass in ${b.name}: ${list(aOnly.slice(0, 8).map(x => x.s.name))}${aOnly.length > 8 ? ", and others listed on this page" : ""}. Auth-gated results are listed separately as Requires API key / OAuth, not as failures.`
          : `On ${dateLabel}, no add-on that passed in ${a.name} failed in ${b.name} among the ${overlap.length} add-ons tested in both. Some results may still require an API key or OAuth.`
      },
      {
        q: `Which skills pass in ${b.name} but fail in ${a.name}?`,
        a: bOnly.length
          ? `On ${dateLabel}, ${bOnly.length} add-on${bOnly.length === 1 ? "" : "s"} passed in ${b.name} and did not pass in ${a.name}: ${list(bOnly.slice(0, 8).map(x => x.s.name))}${bOnly.length > 8 ? ", and others listed on this page" : ""}. Auth-gated results are listed separately as Requires API key / OAuth, not as failures.`
          : `On ${dateLabel}, no add-on that passed in ${b.name} failed in ${a.name} among the ${overlap.length} add-ons tested in both. Some results may still require an API key or OAuth.`
      },
      {
        q: `What does a pass mean in this ${a.name} vs ${b.name} comparison?`,
        a: `A pass means the add-on installed and loaded in that agent's CLI in a throwaway sandbox with no credentials on ${dateLabel}. We do not run your prompts. Requires API key / OAuth means the keyless sandbox stopped at authentication. See how we test.`
      }
    ];
    const desc = fit(`${a.name} passed ${a.pass}/${a.tested} and ${b.name} passed ${b.pass}/${b.tested} installs on ${dateLabel}. Head-to-head add-on results from SkillMaxx.`);
    pairs.push({
      slug, title, h1, desc, a, b, overlap: overlap.length, bothPass: bothPass.length,
      overlapAPass, overlapBPass, overlapAKey, overlapBKey,
      aOnly, bOnly, aAuth, bAuth, cats: catRows, faqs,
      others: [],
      ld: [
        faqLd(faqs),
        crumbs([["SkillMaxx", "/"], ["Compare", "/compare/"], [`${a.name} vs ${b.name}`, u]]),
        dataset(`${a.name} vs ${b.name} install comparison (SkillMaxx nightly tests)`, `Nightly pass/fail install results comparing ${a.name} and ${b.name} on ${dateLabel}.`, u)
      ]
    });
  }
}
for (const p of pairs) p.others = pairs.filter(o => o.slug !== p.slug).map(o => ({ slug: o.slug, h1: o.h1 }));

// --- Category / stack comparison pages, matched from the live catalog ---
const BROWSER_SLUGS = new Set([
  "browserless", "playwright", "firecrawl", "browser-use", "chrome-devtools", "chrome-devtools-mcp",
  "browser-devtools-mcp", "mozilla-firefox-devtools-mcp", "mozilla-firefox-devtools-mcp-moz",
  "safari-mcp", "skyvern", "zyte-web-data", "brightdata-plugin", "mcp-fetch", "nimble", "tinyfish"
]);
const BROWSER_RE = /playwright|puppeteer|browserless|firecrawl|browser-use|chrome-devtools|browser-devtools|firefox-devtools|skyvern|zyte|brightdata/i;
const DB_MCP = new Set(["benborla29-mcp-server-mysql", "yawlabs-postgres-mcp", "prisma"]);
const DOC_SLUGS = new Set(["context7", "microsoft-docs", "mintlify", "cds-mcp", "sap-cds-mcp", "quarkus-agent", "ui5", "shopify-ai-toolkit", "xcode"]);

const matchBrowser = s => BROWSER_SLUGS.has(s.slug) || BROWSER_RE.test(s.slug + " " + s.name);
const matchDatabase = s => s.category === "database" || DB_MCP.has(s.slug);
const matchSecurity = s => s.category === "security";
const matchDocs = s => DOC_SLUGS.has(s.slug) || (/documentation lookup|docs mcp|context7|microsoft docs|developer documentation/i.test(`${s.slug} ${s.name} ${s.description || ""}`) && !/govisit/i.test(s.slug));

const GIT_SLUGS = new Set([
  "agent-postbox", "code-review", "coderabbit", "commit-commands", "cyanheads-git-mcp-server",
  "github", "gitkraken", "gitlab", "greptile", "mcp-git", "mergify", "pr-review-toolkit",
  "qodo", "zereight-mcp-gitlab"
]);
const SEARCH_SLUGS = new Set([
  "browserless", "playwright", "firecrawl", "browser-use", "chrome-devtools", "chrome-devtools-mcp",
  "browser-devtools-mcp", "mozilla-firefox-devtools-mcp", "mozilla-firefox-devtools-mcp-moz",
  "safari-mcp", "skyvern", "zyte-web-data", "brightdata-plugin", "mcp-fetch", "nimble", "tinyfish",
  "exa", "tavily", "octen", "youdotcom-agent-skills", "ironbee-ai-devtools"
]);
const WORK_SLUGS = new Set([
  "notion", "notion-mcp-server", "slack", "linear", "atlassian", "atlassian-rovo", "atlassian-twg-cli",
  "asana", "clickup", "taazkareem-clickup-mcp-server", "monday-com", "monday-crm", "airtable"
]);
const CLOUD_SLUGS = new Set([
  "aws-agents", "aws-agents-for-devsecops", "aws-amplify", "aws-core", "aws-data-analytics",
  "aws-serverless", "aws-startup-advisor", "aws-transform", "deploy-on-aws", "databases-on-aws",
  "migration-to-aws", "sagemaker-ai", "cloudflare", "vercel", "supabase", "terraform", "azure",
  "netlify", "netlify-skills", "railway", "render", "hostinger", "valtown", "google-cloud-storage"
]);
const MEMORY_SLUGS = new Set([
  "mcp-memory", "mcp-local-rag", "pinecone", "qdrant-skills", "remember",
  "putervision-state-memory-mcp", "putervision-vision-memory-mcp", "pixeltable", "lumen"
]);
const QA_SLUGS = new Set([
  "playwright", "browserless", "chrome-devtools", "chrome-devtools-mcp", "browser-use",
  "angular-testing", "agent-device", "safari-mcp", "mozilla-firefox-devtools-mcp",
  "mozilla-firefox-devtools-mcp-moz", "browser-devtools-mcp", "ironbee-ai-devtools", "build-web-apps"
]);
const slugName = s => `${s.slug} ${s.name}`;
const matchGit = s => GIT_SLUGS.has(s.slug) || (/(^|[^a-z])(git|github|gitlab|gitkraken|pr-review)([^a-z]|$)/i.test(slugName(s)) && !/govisit/i.test(s.slug));
const matchSearch = s => SEARCH_SLUGS.has(s.slug) || (/web search|web scrap|headless browser|firecrawl|tavily|browserless|playwright/i.test(`${slugName(s)} ${s.description || ""}`) && !/govisit/i.test(s.slug));
const matchWork = s => WORK_SLUGS.has(s.slug) || /notion|slack|linear|jira|confluence|clickup|asana|monday\.com/i.test(slugName(s));
const matchCloud = s => CLOUD_SLUGS.has(s.slug) || /^(aws-|deploy-on-aws|databases-on-aws|migration-to-aws)/.test(s.slug) || /cloudflare|vercel|supabase|docker|kubernetes|terraform/i.test(slugName(s));
const matchMemory = s => MEMORY_SLUGS.has(s.slug) || ((/knowledge.?graph|vector search|vector database|local rag|\brag\b|persistent memory|zilliz|pinecone|qdrant/i.test(`${slugName(s)} ${s.description || ""}`)) && !/sql developer|cosmos/i.test(slugName(s)));
const matchQa = s => QA_SLUGS.has(s.slug) || ((s.category === "testing" || /playwright|puppeteer|browserless|e2e test/i.test(slugName(s))) && s.slug !== "mcp-everything" && s.slug !== "growthbook");

const STACK_DEFS = [
  {
    slug: "browser-automation-mcps",
    title: "Browser automation MCP servers and plugins compared (tested)",
    h1: "Browser automation MCP servers compared",
    noun: "browser automation add-ons",
    match: matchBrowser,
    sponsorSlug: "browserless",
    puppeteerNote: true,
    lead: "Browser tools for coding agents: hosted browsers, local automation, scraping and DevTools. Results are install-and-load checks, not a ranking of which tool is best at browsing."
  },
  {
    slug: "database-mcps",
    title: "Database MCP servers and plugins compared (tested)",
    h1: "Database MCP servers and plugins compared",
    noun: "database add-ons",
    match: matchDatabase,
    lead: "Database plugins and MCP servers in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "code-security-skills",
    title: "Code security skills, plugins and MCP servers compared (tested)",
    h1: "Code security skills compared",
    noun: "code security add-ons",
    match: matchSecurity,
    lead: "Security plugins, skills and MCP servers from the catalog, with nightly install results. A pass means the add-on installed and loaded, not that a scan found every issue."
  },
  {
    slug: "developer-docs-mcps",
    title: "Developer docs MCP servers and plugins compared (tested)",
    h1: "Developer docs MCP servers compared",
    noun: "developer docs add-ons",
    match: matchDocs,
    lead: "Add-ons that pull library or product documentation into a coding agent, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "git-github-mcps",
    title: "Git, GitHub, GitLab and PR review MCP servers compared (tested)",
    h1: "Git, GitHub and GitLab MCP servers compared",
    noun: "Git and pull-request add-ons",
    match: matchGit,
    lead: "Git, GitHub, GitLab and pull-request review add-ons from the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "search-web-scraping-mcps",
    title: "Web search, scraping and headless browser MCP servers compared (tested)",
    h1: "Web search, scraping and headless browser MCPs compared",
    noun: "web search, scraping and headless browser add-ons",
    match: matchSearch,
    sponsorSlug: "browserless",
    lead: "Web search, scraping and headless browser tools for coding agents. Results are install-and-load checks, not a ranking of which tool is best at fetching pages."
  },
  {
    slug: "productivity-slack-notion-mcps",
    title: "Notion, Slack, Linear, Jira and workspace MCP servers compared (tested)",
    h1: "Notion, Slack, Linear and Jira MCP servers compared",
    noun: "workspace productivity add-ons",
    match: matchWork,
    lead: "Notion, Slack, Linear, Jira and other workspace add-ons in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "cloud-devops-mcps",
    title: "AWS, Cloudflare, Vercel, Supabase and DevOps MCP servers compared (tested)",
    h1: "Cloud and DevOps MCP servers compared",
    noun: "cloud and DevOps add-ons",
    match: matchCloud,
    catalogNote: "Docker and Kubernetes do not have a dedicated MCP server in the SkillMaxx catalog yet, so this page does not invent a Docker or Kubernetes result.",
    lead: "AWS, Cloudflare, Vercel, Supabase and other cloud or DevOps add-ons from the catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "ai-memory-rag-mcps",
    title: "Memory, knowledge graph and vector RAG MCP servers compared (tested)",
    h1: "Memory, knowledge graph and RAG MCP servers compared",
    noun: "memory, knowledge graph and RAG add-ons",
    match: matchMemory,
    lead: "Memory, knowledge-graph and vector or RAG add-ons in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "testing-qa-mcps",
    title: "Playwright, Browserless and E2E testing MCP servers compared (tested)",
    h1: "Playwright, Browserless and E2E testing MCPs compared",
    noun: "E2E and QA testing add-ons",
    match: matchQa,
    sponsorSlug: "browserless",
    puppeteerNote: true,
    lead: "Playwright, Browserless and other end-to-end or QA testing add-ons. Results are install-and-load checks, not a ranking of which tool is best at running tests."
  }
];

const DESIGN_COMMERCIAL = new Set([
  "figma", "frontend-design", "modern-web-guidance", "ui-theme-designer", "canva",
  "adobe-for-creativity", "superdesign", "product-design", "build-web-apps",
  "4sh-ui-kit", "magicpath", "expo"
]);
const DEVOPS_COMMERCIAL = new Set([
  "aws-agents", "aws-agents-for-devsecops", "aws-amplify", "aws-core", "aws-data-analytics",
  "aws-serverless", "aws-startup-advisor", "aws-transform", "deploy-on-aws", "databases-on-aws",
  "migration-to-aws", "sagemaker-ai", "cloudflare", "vercel", "terraform", "azure",
  "netlify", "netlify-skills", "railway", "render", "hostinger", "valtown", "google-cloud-storage"
]);
const WORK_COMMERCIAL = new Set([
  "notion", "notion-mcp-server", "slack", "linear", "atlassian", "atlassian-rovo", "atlassian-twg-cli",
  "asana", "clickup", "taazkareem-clickup-mcp-server", "monday-com", "monday-crm", "airtable",
  "gmail", "google-calendar", "google-drive", "teams", "zoom", "zoom-plugin", "miro"
]);
const QA_COMMERCIAL = new Set([
  "playwright", "angular-testing", "test-android-apps", "plugin-eval", "deepeval", "codspeed",
  "currents-mcp", "chrome-devtools", "chrome-devtools-mcp", "browser-devtools-mcp",
  "mozilla-firefox-devtools-mcp", "mozilla-firefox-devtools-mcp-moz", "agent-device",
  "postman", "postman-postman-mcp-server"
]);
const matchDatabaseCommercial = s =>
  s.category === "database" || DB_MCP.has(s.slug) ||
  /postgres|mysql|sqlite|neon|supabase|mongodb|redis|duckdb|clickhouse|snowflake|bigquery|prisma|planetscale|cockroach/i.test(slugName(s));
const matchDesignCommercial = s =>
  s.category === "design" || DESIGN_COMMERCIAL.has(s.slug) ||
  /figma|framer|storybook|tailwind|frontend-design|ui-theme|ui kit|superdesign|product-design/i.test(slugName(s));
const matchDevopsCommercial = s =>
  s.category === "deployment" || DEVOPS_COMMERCIAL.has(s.slug) ||
  /^(aws-|deploy-on-aws|databases-on-aws|migration-to-aws)/.test(s.slug) ||
  /cloudflare|vercel|terraform|kubernetes|docker|azure/i.test(slugName(s));
const matchWorkCommercial = s =>
  WORK_COMMERCIAL.has(s.slug) || /notion|slack|linear|jira|confluence|clickup|asana|monday\.com|atlassian/i.test(slugName(s));
const matchQaSecurity = s =>
  s.category === "security" || s.category === "testing" || QA_COMMERCIAL.has(s.slug) ||
  ((/playwright|e2e test|angular-testing|semgrep|sonarqube|snyk|aikido|42crunch|stackhawk|code.?audit/i.test(slugName(s))) &&
    s.slug !== "mcp-everything" && s.slug !== "growthbook");

// Commercial-intent pages. /compare/browser-automation-mcps/ already exists, so this
// browser page uses a nearby slug. Counts still come from the live catalog + nightly rows.
const COMMERCIAL_DEFS = [
  {
    slug: "browser-automation-playwright-mcps",
    commercial: true,
    title: "Browserless, Playwright, Puppeteer and Firecrawl compared (tested)",
    h1: "Browserless, Playwright, Puppeteer and Firecrawl compared",
    noun: "browser automation add-ons",
    match: matchBrowser,
    sponsorSlug: "browserless",
    puppeteerNote: true,
    comparePrefer: ["browserless", "playwright", "firecrawl", "chrome-devtools-mcp"],
    lead: "Browserless, Playwright, Firecrawl and other browser automation add-ons in the SkillMaxx catalog. Results are install-and-load checks from the latest nightly run."
  },
  {
    slug: "database-postgres-supabase-mcps",
    commercial: true,
    title: "Postgres, Supabase, SQLite and Neon MCP servers compared (tested)",
    h1: "Postgres, Supabase, SQLite and Neon MCPs compared",
    noun: "database add-ons",
    match: matchDatabaseCommercial,
    catalogNote: "SQLite does not have a dedicated MCP server or plugin in the SkillMaxx catalog yet, so this page does not invent a SQLite result.",
    comparePrefer: ["yawlabs-postgres-mcp", "supabase", "neon", "prisma"],
    lead: "Postgres, Supabase, Neon and other database add-ons in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "design-figma-ui-mcps",
    commercial: true,
    title: "Figma, Framer, Storybook, Tailwind and UI MCP servers compared (tested)",
    h1: "Figma, Framer, Storybook and UI MCPs compared",
    noun: "design and UI add-ons",
    match: matchDesignCommercial,
    catalogNote: "Framer, Storybook and Tailwind do not have a dedicated MCP server or plugin in the SkillMaxx catalog yet, so this page does not invent those results.",
    comparePrefer: ["figma", "frontend-design", "ui-theme-designer", "canva"],
    lead: "Figma and other UI or design add-ons in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "devops-docker-kubernetes-mcps",
    commercial: true,
    title: "Docker, Kubernetes, Cloudflare, AWS and Terraform MCPs compared (tested)",
    h1: "Docker, Kubernetes, Cloudflare and Terraform MCPs compared",
    noun: "DevOps and cloud add-ons",
    match: matchDevopsCommercial,
    catalogNote: "Docker and Kubernetes do not have a dedicated MCP server in the SkillMaxx catalog yet, so this page does not invent a Docker or Kubernetes result.",
    comparePrefer: ["cloudflare", "terraform", "aws-core", "vercel"],
    lead: "Cloudflare, AWS, Terraform and other DevOps add-ons from the catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "productivity-notion-linear-slack-mcps",
    commercial: true,
    title: "Notion, Linear, Slack, Jira and productivity MCP servers compared (tested)",
    h1: "Notion, Linear, Slack and Jira MCPs compared",
    noun: "team productivity add-ons",
    match: matchWorkCommercial,
    comparePrefer: ["notion", "linear", "slack", "atlassian"],
    lead: "Notion, Linear, Slack, Jira and other team productivity add-ons in the SkillMaxx catalog, with the latest nightly install result in each agent we could test."
  },
  {
    slug: "testing-qa-security-mcps",
    commercial: true,
    title: "Testing, QA, security and code-auditing MCP servers compared (tested)",
    h1: "Testing, QA, security and code-auditing MCPs compared",
    noun: "testing, QA and security add-ons",
    match: matchQaSecurity,
    comparePrefer: ["playwright", "semgrep", "sonarqube", "aikido"],
    lead: "Testing, QA, security and code-auditing add-ons from the catalog, with nightly install results. A pass means the add-on installed and loaded, not that a scan found every issue."
  }
];

const stacks = [...STACK_DEFS, ...COMMERCIAL_DEFS].map(def => {
  const pool = skills.filter(def.match).slice().sort(byName);
  const sponsor = def.sponsorSlug ? pool.find(s => s.slug === def.sponsorSlug) : null;
  const items = pool.map(s => {
    const row = rowFor(s, A);
    const tested = A.filter(a => statusOf(s.slug, a));
    const passed = tested.filter(a => statusOf(s.slug, a) === "pass");
    const keyed = tested.filter(a => statusOf(s.slug, a) === "needs_key");
    return { ...row, s, tested: tested.length, passed: passed.length, keyed: keyed.length, passNames: passed.map(a => NAME[a]), keyNames: keyed.map(a => NAME[a]) };
  });
  const passing = items.filter(i => i.passed);
  const sponsorRow = def.sponsorSlug ? items.find(i => i.slug === def.sponsorSlug) : null;
  const perAgent = A.map(a => {
    const tested = items.filter(i => statusOf(i.slug, a));
    const pass = tested.filter(i => statusOf(i.slug, a) === "pass").length;
    const needsKey = tested.filter(i => statusOf(i.slug, a) === "needs_key").length;
    const broken = tested.filter(i => statusOf(i.slug, a) === "broken").length;
    return { a, name: NAME[a], slug: SLUG[a], tested: tested.length, pass, needsKey, broken, rate: rateOf(pass, tested.length) };
  }).filter(x => x.tested);
  const topPass = passing.slice().sort((x, y) => y.passed - x.passed || byName(x, y)).slice(0, 3);
  const keyedCount = items.filter(i => i.keyed).length;
  const u = `/compare/${def.slug}/`;
  const faqs = [
    {
      q: `Which ${def.noun} install in coding agents?`,
      a: `On ${dateLabel}, SkillMaxx tested ${items.length} ${def.noun} from the catalog. ${passing.length} installed and loaded in at least one of Claude Code, Codex, Grok Build, Cursor or Pi. ${topPass.length ? `Add-ons that passed in the most agents include ${list(topPass.map(i => i.name))}.` : ""} This is an install-and-load check, not a feature ranking.`
    },
    {
      q: `How many ${def.noun} need an API key?`,
      a: `${keyedCount} of ${items.length} ${def.noun} required an API key or OAuth in at least one agent on ${dateLabel}. Those results show as Requires API key / OAuth, not as Failed.`
    },
    {
      q: `How does SkillMaxx compare these ${def.noun}?`,
      a: `Every night we run the real install command in each agent's CLI in a throwaway sandbox with no credentials, then check that the add-on loads. We only test an add-on in an agent when we have an install path, so sample sizes differ. See how we test.`
    }
  ];
  if (def.sponsorSlug) {
    const bl = items.find(i => i.slug === "browserless");
    const blKey = bl ? bl.keyNames : [];
    const blPass = bl ? bl.passNames : [];
    let blLine = "On the latest nightly run the hosted Browserless MCP is listed with its live install result in each agent we could test.";
    if (blKey.length && !blPass.length) {
      blLine = `On ${dateLabel} our keyless sandbox recorded Browserless as Requires API key / OAuth in ${list(blKey)}, which is the expected result for a hosted server that needs sign-in.`;
    } else if (blPass.length) {
      blLine = `On ${dateLabel} Browserless installed and loaded in ${list(blPass)}${blKey.length ? `, and required an API key or OAuth in ${list(blKey)}` : ""}.`;
    }
    faqs.push({
      q: "Is Browserless a SkillMaxx sponsor?",
      a: `Yes. Browserless is a Founding Sponsor. The placement is labeled, and sponsorship never changes a test result. ${blLine}`
    });
  }
  const takeaways = [
    `On ${dateLabel}, ${passing.length} of ${items.length} ${def.noun} installed and loaded in at least one of Claude Code, Codex, Grok Build, Cursor or Pi.`,
    `${keyedCount} of ${items.length} required an API key or OAuth in at least one agent. Those results show as Requires API key / OAuth, not as Failed.`,
    topPass.length ? `Add-ons that passed in the most agents on this page include ${list(topPass.map(i => i.name))}. Rows stay A–Z; this is not a feature ranking.` : `Open any row for the install command and the dated log excerpt.`,
    `A pass means install and load in a keyless sandbox. We do not run your prompts.`
  ];
  if (def.sponsorSlug) {
    takeaways.push("Browserless is SkillMaxx's Founding Sponsor. The placement is labeled, and sponsorship never changes a test result.");
  }
  const desc = fit(def.commercial
    ? `${def.h1}: ${passing.length} of ${items.length} installed in at least one coding agent on ${dateLabel}.`
    : `${passing.length} of ${items.length} ${def.noun} installed in at least one coding agent on ${dateLabel}. Nightly SkillMaxx comparison.`);
  const compareHref = pickCompare(items, def.comparePrefer);
  return {
    ...def,
    items,
    passing,
    perAgent,
    sponsor,
    sponsorRow,
    title: def.title,
    desc,
    faqs,
    takeaways,
    compareHref,
    others: [],
    ld: [
      faqLd(faqs),
      crumbs([["SkillMaxx", "/"], ["Compare", "/compare/"], [def.h1, u]]),
      itemList(def.h1, items),
      dataset(`${def.h1} (SkillMaxx nightly tests)`, `Nightly install results for ${items.length} ${def.noun} across five coding agents.`, u)
    ]
  };
}).filter(s => s.items.length);

for (const s of stacks) s.others = stacks.filter(o => o.slug !== s.slug).map(o => ({ slug: o.slug, h1: o.h1 }));

const hubFaqs = [
  {
    q: "What can I compare on SkillMaxx?",
    a: `This hub lists agent head-to-head pages for all 10 pairs of Claude Code, Codex, Grok Build, Cursor and Pi, plus stack comparisons for browser automation, databases, design and UI, DevOps, workspace tools, testing and security, developer docs, Git and PR review, web search, cloud, memory and RAG. Numbers come from the nightly install test on ${dateLabel}.`
  },
  {
    q: "Are these comparisons a ranking of which agent is best?",
    a: `No. We only test an add-on in an agent when we have an install path, so Cursor and Pi have smaller samples than Claude Code and Grok Build. A higher pass rate on a smaller sample is not a claim that the agent is more reliable overall.`
  },
  {
    q: "What does Requires API key / OAuth mean?",
    a: "Our sandbox has no accounts or API keys. When the log shows missing credentials, HTTP 401 or an OAuth sign-in, we label the result Requires API key / OAuth. That is not a Failed install."
  }
];

const hub = {
  title: "Compare coding agents, MCP servers and agent skills (tested)",
  desc: fit(`Compare Claude Code, Codex, Cursor, Grok Build and Pi, plus browser, database, design, DevOps, workspace and testing stacks, from SkillMaxx nightly tests on ${dateLabel}.`),
  faqs: hubFaqs,
  ld: [
    faqLd(hubFaqs),
    crumbs([["SkillMaxx", "/"], ["Compare", "/compare/"]])
  ]
};

// Live slices used by the AEO guides so those pages never hard-code nightly counts.
const mcpSkills = skills.filter(s => MCP.has(s.type));
const bucketFor = agent => {
  const by = { pass: [], needs_key: [], broken: [], pending: [], flaky: [] };
  for (const s of mcpSkills) {
    const v = statusOf(s.slug, agent);
    if (v && by[v]) by[v].push(s);
  }
  return by;
};
const mcpGuideStats = agent => {
  const by = bucketFor(agent);
  const tested = Object.values(by).reduce((n, x) => n + x.length, 0);
  return {
    tested,
    pass: by.pass.length,
    needsKey: by.needs_key.length,
    broken: by.broken.length,
    pending: by.pending.length + by.flaky.length,
    rate: rateOf(by.pass.length, tested),
    passItems: by.pass.slice().sort(byName),
    keyItems: by.needs_key.slice().sort(byName),
    brokenItems: by.broken.slice().sort(byName),
    pendingItems: [...by.pending, ...by.flaky].sort(byName)
  };
};
const claudeMcp = bucketFor("claude_code");
const claudeMcpTested = Object.values(claudeMcp).reduce((n, x) => n + x.length, 0);

const codexBy = { plugin: { pass: [], needs_key: [], fail: [] }, skill: { pass: [], needs_key: [], fail: [] }, mcp: { pass: [], needs_key: [], fail: [] } };
for (const s of skills) {
  const v = statusOf(s.slug, "codex");
  if (!v) continue;
  const bucket = s.type === "plugin" ? "plugin" : s.type === "skill" ? "skill" : MCP.has(s.type) ? "mcp" : null;
  if (!bucket) continue;
  if (v === "pass") codexBy[bucket].pass.push(s);
  else if (v === "needs_key") codexBy[bucket].needs_key.push(s);
  else codexBy[bucket].fail.push(s);
}

const rankedMcp = mcpSkills.map(s => {
  const testedAgents = A.filter(a => statusOf(s.slug, a));
  const passedAgents = testedAgents.filter(a => statusOf(s.slug, a) === "pass");
  const keyedAgents = testedAgents.filter(a => statusOf(s.slug, a) === "needs_key");
  return {
    s,
    slug: s.slug,
    name: s.name,
    typeLabel: s.typeLabel,
    catLabel: s.catLabel,
    category: s.category,
    tested: testedAgents.length,
    passed: passedAgents.length,
    keyed: keyedAgents.length,
    rate: rateOf(passedAgents.length, testedAgents.length),
    passNames: passedAgents.map(a => NAME[a]),
    keyNames: keyedAgents.map(a => NAME[a])
  };
}).filter(i => i.tested).sort((x, y) => y.passed - x.passed || y.rate - x.rate || byName(x, y));

const authItems = skills.filter(s => A.some(a => statusOf(s.slug, a) === "needs_key")).sort(byName);
const authMcp = authItems.filter(s => MCP.has(s.type));
let catalogPass = 0, catalogTested = 0, catalogKey = 0, catalogBroken = 0;
for (const r of LR.rows || []) {
  catalogTested++;
  if (r.st === "pass") catalogPass++;
  else if (r.st === "needs_key") catalogKey++;
  else if (r.st === "broken") catalogBroken++;
}

const guides = {
  claudeMcp: {
    tested: claudeMcpTested,
    pass: claudeMcp.pass.length,
    needsKey: claudeMcp.needs_key.length,
    broken: claudeMcp.broken.length,
    pending: claudeMcp.pending.length + claudeMcp.flaky.length,
    rate: rateOf(claudeMcp.pass.length, claudeMcpTested),
    passItems: claudeMcp.pass.slice().sort(byName),
    keyItems: claudeMcp.needs_key.slice().sort(byName),
    brokenItems: claudeMcp.broken.slice().sort(byName),
    pendingItems: [...claudeMcp.pending, ...claudeMcp.flaky].sort(byName)
  },
  cursorMcp: mcpGuideStats("cursor"),
  cursorAgent: agentByKey.cursor,
  bestMcp: {
    items: rankedMcp,
    passing: rankedMcp.filter(i => i.passed),
    top: rankedMcp.filter(i => i.passed).slice(0, 12),
    mcpCount: mcpSkills.length,
    testedCount: rankedMcp.length
  },
  auth: {
    items: authItems,
    mcpItems: authMcp,
    catalogKey,
    catalogTested,
    catalogPass,
    catalogBroken
  },
  submit: {
    catalog: skills.length,
    tested: catalogTested,
    pass: catalogPass,
    needsKey: catalogKey,
    broken: catalogBroken,
    mcpCount: mcpSkills.length
  },
  codex: {
    plugins: { pass: codexBy.plugin.pass.length, needsKey: codexBy.plugin.needs_key.length, fail: codexBy.plugin.fail.length, tested: codexBy.plugin.pass.length + codexBy.plugin.needs_key.length + codexBy.plugin.fail.length },
    skills: { pass: codexBy.skill.pass.length, needsKey: codexBy.skill.needs_key.length, fail: codexBy.skill.fail.length, tested: codexBy.skill.pass.length + codexBy.skill.needs_key.length + codexBy.skill.fail.length, items: [...codexBy.skill.pass, ...codexBy.skill.needs_key, ...codexBy.skill.fail].sort(byName) },
    mcp: { pass: codexBy.mcp.pass.length, needsKey: codexBy.mcp.needs_key.length, fail: codexBy.mcp.fail.length, tested: codexBy.mcp.pass.length + codexBy.mcp.needs_key.length + codexBy.mcp.fail.length },
    agent: agentByKey.codex
  }
};

export default { date, dateLabel, agents: agentStats, pairs, stacks, hub, guides, fit };
