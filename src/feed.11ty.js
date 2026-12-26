export const data = { permalink: "/feed.xml", eleventyExcludeFromCollections: true };

const xml = s => String(s ?? "")
  .replace(/&/g, "&amp;")
  .replace(/</g, "&lt;")
  .replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;")
  .replace(/'/g, "&apos;");

const rfc822 = d => {
  const dt = d instanceof Date ? d : new Date(d);
  return Number.isNaN(dt.getTime()) ? new Date().toUTCString() : dt.toUTCString();
};

export function render({ reports, collections, site }) {
  const items = [];
  for (const r of reports || []) {
    const needs = r.needs_key ? `, ${r.needs_key} need an API key` : "";
    items.push({
      title: `Daily install report ${r.date}: ${r.pass}/${r.total} agent add-on installs passed`,
      url: `${site.url}/reports/${r.date}/`,
      date: r.run_at || `${r.date}T07:00:00Z`,
      description: `SkillMaxx nightly run ${r.date}: ${r.addons} skills, plugins and MCP servers installed in Claude Code, Codex, Grok Build, Cursor and Pi. ${r.pass} of ${r.total} installs passed${needs}.`
    });
  }
  for (const p of collections.issues || []) {
    items.push({
      title: p.data.title,
      url: `${site.url}${p.url}`,
      date: p.data.issueDate || p.data.date || p.date,
      description: p.data.desc || p.data.title
    });
  }
  items.sort((a, b) => new Date(b.date) - new Date(a.date) || String(a.url).localeCompare(String(b.url)));
  const top = items.slice(0, 30);
  const latest = top[0] ? rfc822(top[0].date) : new Date().toUTCString();
  const self = `${site.url}/feed.xml`;
  const lines = [
    `<?xml version="1.0" encoding="UTF-8"?>`,
    `<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">`,
    `<channel>`,
    `<title>SkillMaxx Nightly Reports &amp; Newsletter</title>`,
    `<link>${xml(site.url)}/</link>`,
    `<description>Latest SkillMaxx nightly install reports and SkillMaxx Weekly newsletter issues. Real sandbox results for agent skills, plugins and MCP servers.</description>`,
    `<language>en-us</language>`,
    `<atom:link href="${xml(self)}" rel="self" type="application/rss+xml"/>`,
    `<lastBuildDate>${xml(latest)}</lastBuildDate>`,
    `<generator>SkillMaxx Eleventy build</generator>`
  ];
  for (const it of top) {
    lines.push(`<item>`);
    lines.push(`<title>${xml(it.title)}</title>`);
    lines.push(`<link>${xml(it.url)}</link>`);
    lines.push(`<guid isPermaLink="true">${xml(it.url)}</guid>`);
    lines.push(`<pubDate>${xml(rfc822(it.date))}</pubDate>`);
    lines.push(`<description>${xml(it.description)}</description>`);
    lines.push(`</item>`);
  }
  lines.push(`</channel>`, `</rss>`, ``);
  return lines.join("\n");
}
