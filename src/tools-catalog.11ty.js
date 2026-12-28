export const data = { permalink: "/tools/catalog.json", eleventyExcludeFromCollections: true };

const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };

export function render({ skills, site, latestRows, badgeFiles }) {
  const badges = Object.fromEntries((badgeFiles || []).map((b) => [b.slug, b]));
  return JSON.stringify({
    date: (latestRows && latestRows.date) || null,
    url: site.url,
    agents: site.agents.map((id) => ({
      id,
      slug: SLUG[id],
      name: site.agentNames[id],
      color: site.agentColor[id],
    })),
    skills: skills.map((s) => {
      const b = badges[s.slug] || {};
      return {
        s: s.slug,
        n: s.name,
        c: s.category,
        cl: s.catLabel,
        t: s.type,
        tl: s.typeLabel,
        e: s.eff,
        i: Object.fromEntries(Object.entries(s.install || {}).filter(([, v]) => v)),
        p: s.testedCount,
        r: site.agents.filter((a) => s.test[a]).length,
        k: site.agents.filter((a) => s.eff[a] === "needs_key").length,
        b: b.message || "",
        tone: b.tone || "",
      };
    }),
  });
}
