// Precomputed shields-style badge fields for every catalog skill.
// Status comes from skills.js (latest nightly + history), never typed by hand.
import skills from "./skills.js";

const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];

function textWidth(text) {
  let w = 0;
  for (const ch of String(text)) {
    if ("iIl.,'!|:; ".includes(ch)) w += 3.7;
    else if ("fjrt()[]{}".includes(ch)) w += 4.9;
    else if ("mwMW@".includes(ch)) w += 10.1;
    else if (ch.charCodeAt(0) > 127) w += 8;
    else w += 7.15;
  }
  return w;
}

function badgeOf(s) {
  const pass = A.filter((a) => s.eff[a] === "tested").length;
  const key = A.filter((a) => s.eff[a] === "needs_key").length;
  const fail = A.filter((a) => s.eff[a] === "failed").length;
  // Denominator is agents we actually tested for this skill, not a hardcoded 5.
  // Agents that do not apply (no install path / no nightly row) stay out of the count.
  const ran = A.filter((a) => s.test[a]).length;
  let message, color, tone;
  if (pass > 0) {
    message = `${pass}/${ran} passing`;
    color = "#3FB950";
    tone = "pass";
  } else if (key > 0) {
    // Auth-gated results stay amber. needs_key is never labeled Failed.
    message = "Requires API key";
    color = "#D29922";
    tone = "key";
  } else {
    message = ran ? `0/${ran} passing` : "not tested";
    color = ran ? "#DA3633" : "#6E7681";
    tone = ran ? "fail" : "muted";
  }
  const left = "SkillMaxx";
  const lw = Math.max(78, Math.round(textWidth(left) + 18));
  const rw = Math.max(72, Math.round(textWidth(message) + 18));
  return {
    slug: s.slug,
    name: s.name,
    message,
    color,
    tone,
    pass,
    key,
    fail,
    ran,
    left,
    lw,
    rw,
    w: lw + rw,
    label: `${left}: ${message}`,
  };
}

export default skills.map(badgeOf);
