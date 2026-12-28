// Build-time data for the programmatic answer pages (/works-in/<agent>/, /best/<category>/) and the
// "Does X work in <agent>?" answer on every skill page. Every number comes from the latest real nightly
// run (src/_data/latestRows.json + testing/history.json, via skills.js). Nothing here is invented.
import fs from "fs";import skills from "./skills.js";
const rd=p=>{try{return JSON.parse(fs.readFileSync(new URL(p,import.meta.url)))}catch{return null}};
const LR=rd("./latestRows.json")||{date:null,rows:[]};
const A=["claude_code","codex","grok_build","cursor","pi"];
const NAME={claude_code:"Claude Code",codex:"Codex",grok_build:"Grok Build",cursor:"Cursor",pi:"Pi"};
const SLUG={claude_code:"claude-code",codex:"codex",grok_build:"grok-build",cursor:"cursor",pi:"pi"};
const TYPES={"plugin":"plugins","skill":"Agent Skills","mcp-server":"reference MCP servers","npm-mcp-package":"npm MCP servers"};
const MIN_CAT=10;      // a category page needs at least this many add-ons that passed somewhere
const SKIP_CAT=new Set(["other"]);
const fmt=d=>{if(!d)return "";const [y,m,dd]=d.split("-").map(Number);return new Date(Date.UTC(y,m-1,dd)).toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric",timeZone:"UTC"})};
const st={};for(const r of LR.rows)st[`${r.s}|${r.a}`]=r.st; // same statuses as /reports/latest/
const date=LR.date;const dateLabel=fmt(date);
const ANS={pass:"Yes",needs_key:"Requires API key / OAuth",broken:"No",pending:"Unclear (re-checking)",flaky:"Flaky"};
const why={pass:a=>`it installed and loaded in ${NAME[a]} in a clean sandbox with no credentials`,needs_key:a=>`the keyless sandbox stopped at authentication in ${NAME[a]}; add your API key or complete OAuth sign-in and it should connect`,broken:a=>`the install or load check failed in ${NAME[a]} two nights running`,pending:a=>`it failed in ${NAME[a]} once and is re-checked on the next nightly run`,flaky:a=>`it has flip-flopped between pass and fail in ${NAME[a]} across recent nights`};
const list=a=>a.length<=1?a.join(""):a.slice(0,-1).join(", ")+" and "+a[a.length-1];
// per-skill answer + FAQ (only for agents we actually tested last night)
const answers={};
for(const s of skills){const rows=A.filter(a=>st[`${s.slug}|${a}`]).map(a=>({a,name:NAME[a],slug:SLUG[a],st:st[`${s.slug}|${a}`]}));
 if(!rows.length)continue;
 const yes=rows.filter(r=>r.st==="pass").map(r=>r.name),key=rows.filter(r=>r.st==="needs_key").map(r=>r.name),no=rows.filter(r=>!["pass","needs_key"].includes(r.st)).map(r=>r.name),untested=A.filter(a=>!rows.find(r=>r.a===a)).map(a=>NAME[a]);
 const parts=[];if(yes.length)parts.push(`yes in ${list(yes)}`);if(key.length)parts.push(`in ${list(key)} it requires an API key or OAuth sign-in`);if(no.length)parts.push(`not reliably in ${list(no)}`);
 let lead=`As of ${dateLabel}: ${parts.join("; ")}.`;if(untested.length)lead+=` Not tested in ${list(untested)} (no install path we can test there yet).`;
 answers[s.slug]={lead,rows:rows.map(r=>({...r,label:ANS[r.st],q:`Does ${s.name} work in ${r.name}?`,a:`${ANS[r.st]}. In SkillMaxx's nightly install test on ${dateLabel}, ${why[r.st](r.a)}.`}))};}
// per-agent pages
const agents=A.map(a=>{const by={pass:[],needs_key:[],broken:[],pending:[],flaky:[]};
 for(const s of skills){const v=st[`${s.slug}|${a}`];if(v)by[v].push(s)}
 const tested=Object.values(by).reduce((n,x)=>n+x.length,0);
 const groups=Object.entries(TYPES).map(([t,label])=>({type:t,label,items:by.pass.filter(s=>s.type===t)})).filter(g=>g.items.length);
 return {key:a,name:NAME[a],slug:SLUG[a],tested,pass:by.pass.length,needsKey:by.needs_key,broken:by.broken,pending:[...by.pending,...by.flaky],groups,rate:tested?Math.round(by.pass.length*1000/tested)/10:0}}).filter(x=>x.tested>=10);
// per-category "best" pages: ranked by agents passed, then GitHub stars
const cats={};for(const s of skills){if(SKIP_CAT.has(s.category))continue;const ok=A.filter(a=>st[`${s.slug}|${a}`]==="pass");if(!A.some(a=>st[`${s.slug}|${a}`]))continue;
 (cats[s.category]??={key:s.category,label:s.catLabel,slug:s.category.replace(/&/g,"and").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,""),items:[]}).items.push({s,ok,okNames:ok.map(a=>NAME[a]),stars:s.meta.stars||0})}
const categories=Object.values(cats).map(c=>{c.items.sort((x,y)=>y.ok.length-x.ok.length||y.stars-x.stars||x.s.name.localeCompare(y.s.name));c.passing=c.items.filter(i=>i.ok.length);c.perAgent=A.map(a=>({a,name:NAME[a],n:c.items.filter(i=>i.ok.includes(a)).length,t:c.items.filter(i=>st[`${i.s.slug}|${a}`]).length})).filter(x=>x.t);return c}).filter(c=>c.passing.length>=MIN_CAT).sort((a,b)=>b.passing.length-a.passing.length);
// JSON-LD (built here so it is always valid JSON)
const URL0=(process.env.SITE_URL||"https://grandpajackai.github.io/skillmaxx").replace(/\/$/,"");
const ORG={"@type":"Organization","name":"SkillMaxx","url":URL0+"/"};
const crumbs=(items)=>({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":items.map(([n,u],i)=>({"@type":"ListItem","position":i+1,"name":n,"item":URL0+u}))});
const faqLd=qs=>({"@context":"https://schema.org","@type":"FAQPage","mainEntity":qs.map(f=>({"@type":"Question","name":f.q,"acceptedAnswer":{"@type":"Answer","text":f.a}}))});
const itemList=(name,items)=>({"@context":"https://schema.org","@type":"ItemList","name":name,"numberOfItems":items.length,"itemListElement":items.slice(0,100).map((s,i)=>({"@type":"ListItem","position":i+1,"name":s.name,"url":`${URL0}/skills/${s.slug}/`}))});
const dataset=(name,desc,url)=>({"@context":"https://schema.org","@type":"Dataset","name":name,"description":desc,"url":URL0+url,"dateModified":date,"temporalCoverage":date,"creator":ORG,"publisher":ORG,"isAccessibleForFree":true,"measurementTechnique":"Real install of each add-on in the agent's CLI inside a clean sandbox with no credentials, re-run nightly","distribution":{"@type":"DataDownload","encodingFormat":"application/json","contentUrl":URL0+"/index.json"}});
for(const s of skills){const x=answers[s.slug];if(x)x.ld=faqLd(x.rows)}
for(const g of agents){const u=`/works-in/${g.slug}/`,t=`Which skills, plugins and MCP servers work in ${g.name}?`;
 g.title=t;g.faqs=[
  {q:`How many agent add-ons work in ${g.name}?`,a:`In SkillMaxx's nightly install test on ${dateLabel}, ${g.pass} of ${g.tested} add-ons we tested in ${g.name} (${g.rate}%) installed and loaded in a clean sandbox with no credentials.`},
  {q:`Why do some add-ons fail in ${g.name}?`,a:`Of the ${g.tested-g.pass} that didn't pass on ${dateLabel}, ${g.needsKey.length} failed only because our keyless sandbox has no API key or account, ${g.broken.length} failed two nights running, and ${g.pending.length} were a one-night failure or flip-flopping and get re-checked on the next run.`},
  {q:`How does SkillMaxx test add-ons in ${g.name}?`,a:`Every night we run the real install command in ${g.name}'s CLI in a throwaway sandbox, then check that the add-on loads (plugins enabled, MCP servers connected with tools listed). A failure is retried once, and something is called broken only after two failing nights.`}];
 g.ld=[dataset(`${g.name} add-on compatibility (SkillMaxx nightly install tests)`,`Nightly pass/fail install results for ${g.tested} skills, plugins and MCP servers in ${g.name}.`,u),itemList(`Add-ons that installed in ${g.name} on ${dateLabel}`,g.groups.flatMap(x=>x.items)),faqLd(g.faqs),crumbs([["SkillMaxx","/"],["Works in","/works-in/"],[g.name,u]])];}
for(const c of categories){const u=`/best/${c.slug}/`;const mcp=/mcp/i.test(c.label);c.noun=mcp?"MCP servers":`${c.label.toLowerCase()} add-ons`;c.title=mcp?"Best MCP servers that actually install in coding agents (tested)":`Best ${c.label} plugins and MCP servers that actually install (tested)`;
 const top=c.passing.slice(0,3).map(i=>i.s.name);
 c.faqs=[{q:`What are the best ${c.noun} for coding agents?`,a:`Ranked by how many of 5 coding agents they installed in on ${dateLabel}, then GitHub stars, the top ${c.noun} in SkillMaxx's nightly test are ${list(top)}. ${c.passing.length} of ${c.items.length} tested ${c.noun} passed in at least one agent.`},
  ...c.perAgent.filter(p=>p.t>=3).map(p=>({q:`How many ${c.noun} work in ${p.name}?`,a:`${p.n} of ${p.t} ${c.noun} we tested in ${p.name} installed and loaded on ${dateLabel}.`}))];
 c.ld=[itemList(c.title,c.passing.map(i=>i.s)),faqLd(c.faqs),crumbs([["SkillMaxx","/"],["Best by category","/best/"],[c.label,u]])];}
// Type-level pages (/best/which-mcp-servers-install-cleanly/, /best/plugins/) and per-agent type pages
// (/best/mcp-servers-for-cursor/, /best/plugins-for-claude-code/, …). Same nightly
// rows as /works-in/ and /best/<category>/. "Installs cleanly" means status=pass
// (installed and loaded in a keyless sandbox). Skill type is omitted: only 3
// agent skills are in the catalog, below the page minimum.
const MCP_TYPES=new Set(["mcp-server","npm-mcp-package"]);
const KIND_DEFS=[
  {key:"mcp",slug:"which-mcp-servers-install-cleanly",agentSlug:"mcp-servers",noun:"MCP servers",match:s=>MCP_TYPES.has(s.type),min:10,
    title:"Which MCP servers install cleanly in coding agents? (tested)",
    h1:"Which MCP servers install cleanly?"},
  {key:"plugin",slug:"plugins",agentSlug:"plugins",noun:"plugins",match:s=>s.type==="plugin",min:10,
    title:"Best agent plugins that actually install (tested)",
    h1:"Best agent plugins that actually install"}
];
const rankItems=pool=>pool.map(s=>{const ok=A.filter(a=>st[`${s.slug}|${a}`]==="pass");return {s,ok,okNames:ok.map(a=>NAME[a]),stars:s.meta.stars||0}}).sort((x,y)=>y.ok.length-x.ok.length||y.stars-x.stars||x.s.name.localeCompare(y.s.name));
const kinds=KIND_DEFS.map(def=>{
  const pool=skills.filter(s=>def.match(s)&&A.some(a=>st[`${s.slug}|${a}`]));
  const items=rankItems(pool);const passing=items.filter(i=>i.ok.length);
  const clean=passing.filter(i=>i.ok.length===A.filter(a=>st[`${i.s.slug}|${a}`]).length);
  const perAgent=A.map(a=>{const n=items.filter(i=>st[`${i.s.slug}|${a}`]==="pass").length,t=items.filter(i=>st[`${i.s.slug}|${a}`]).length;return {a,name:NAME[a],slug:SLUG[a],n,t,key:items.filter(i=>st[`${i.s.slug}|${a}`]==="needs_key").length,broken:items.filter(i=>st[`${i.s.slug}|${a}`]==="broken").length,rate:t?Math.round(n*1000/t)/10:0}}).filter(x=>x.t);
  return {...def,items,passing,clean,perAgent};
}).filter(k=>k.passing.length>=k.min);
for(const k of kinds){
  const u=`/best/${k.slug}/`;const top=k.passing.slice(0,3).map(i=>i.s.name);
  const allN=k.clean.filter(i=>i.ok.length===A.length).length;k.cleanAll=allN;
  k.faqs=[
    {q:`Which ${k.noun} install cleanly?`,a:`In SkillMaxx's nightly install test on ${dateLabel}, ${k.passing.length} of ${k.items.length} ${k.noun} we tested installed and loaded in at least one of 5 coding agents (Claude Code, Codex, Grok Build, Cursor and Pi) in a clean sandbox with no credentials. Ranked by agents passed, then GitHub stars, the top ${k.noun} are ${list(top)}. ${k.clean.length} passed in every agent they were tested in${allN?`, including ${allN} that passed in all 5 agents`:""}.`},
    ...k.perAgent.filter(p=>p.t>=3).map(p=>({q:`How many ${k.noun} install in ${p.name}?`,a:`${p.n} of ${p.t} ${k.noun} we tested in ${p.name} installed and loaded on ${dateLabel}. ${p.key} failed only because our keyless sandbox has no API key, and ${p.broken} failed two nights running.`}))
  ];
  k.ld=[itemList(k.title,k.passing.map(i=>i.s)),faqLd(k.faqs),crumbs([["SkillMaxx","/"],["Best by category","/best/"],[k.h1,u]]),dataset(`${k.noun} install results (SkillMaxx nightly tests)`,`Nightly pass/fail install results for ${k.items.length} ${k.noun} across five coding agents.`,u)];
}
const MIN_AT=5;
const agentTypes=[];
for(const a of A){
  for(const def of KIND_DEFS){
    const pool=skills.filter(s=>def.match(s)&&st[`${s.slug}|${a}`]);
    if(!pool.length)continue;
    const by={pass:[],needs_key:[],broken:[],pending:[],flaky:[]};
    for(const s of pool){const v=st[`${s.slug}|${a}`];if(by[v])by[v].push(s)}
    const pending=[...by.pending,...by.flaky];const tested=pool.length,pass=by.pass.length;
    if(pass<MIN_AT)continue;
    const passing=by.pass.slice().sort((x,y)=>(y.meta.stars||0)-(x.meta.stars||0)||x.name.localeCompare(y.name)).map(s=>({s,stars:s.meta.stars||0}));
    const title=def.key==="mcp"?`Best MCP servers for ${NAME[a]} that actually install (tested)`:`Best ${NAME[a]} plugins that actually install (tested)`;
    const slug=`${def.agentSlug||def.slug}-for-${SLUG[a]}`;
    const rate=Math.round(pass*1000/tested)/10;
    const row={agent:a,agentName:NAME[a],agentSlug:SLUG[a],kind:def.key,kindSlug:def.slug,noun:def.noun,slug,title,h1:def.key==="mcp"?`Best MCP servers for ${NAME[a]}`:`Best ${NAME[a]} plugins`,passing,needsKey:by.needs_key,broken:by.broken,pending,tested,pass,rate};
    const u=`/best/${slug}/`;
    row.faqs=[
      {q:`What are the best ${def.noun} for ${NAME[a]}?`,a:`In SkillMaxx's nightly install test on ${dateLabel}, ${pass} of ${tested} ${def.noun} we tested in ${NAME[a]} (${rate}%) installed and loaded in a clean sandbox with no credentials. The list below is those that passed, ranked by GitHub stars. This is an install-and-load check, not a feature benchmark.`},
      {q:`Why do some ${def.noun} fail in ${NAME[a]}?`,a:`Of the ${tested-pass} that didn't pass in ${NAME[a]} on ${dateLabel}, ${by.needs_key.length} failed only because our keyless sandbox has no API key or account, ${by.broken.length} failed two nights running, and ${pending.length} were a one-night failure or flip-flopping and get re-checked on the next run.`},
      {q:`How does SkillMaxx test ${def.noun} in ${NAME[a]}?`,a:`Every night we run the real install command in ${NAME[a]}'s CLI in a throwaway sandbox, then check that the add-on loads (plugins enabled, MCP servers connected with tools listed). A failure is retried once, and something is called broken only after two failing nights.`}
    ];
    row.ld=[itemList(title,passing.map(i=>i.s)),faqLd(row.faqs),crumbs([["SkillMaxx","/"],["Best by category","/best/"],[row.h1,u]]),dataset(`${def.noun} that installed in ${NAME[a]} (SkillMaxx nightly tests)`,`Nightly pass/fail install results for ${tested} ${def.noun} in ${NAME[a]}.`,u)];
    agentTypes.push(row);
  }
}
for(const k of kinds){for(const p of k.perAgent){const hit=agentTypes.find(t=>t.kind===k.key&&t.agent===p.a);p.href=hit?`/best/${hit.slug}/`:null;}}
// Agent comparison: same nightly counts, with sample-size caveats (Cursor and Pi have fewer tests).
const mostPass=[...agents].sort((a,b)=>b.pass-a.pass||b.rate-a.rate)[0];
const bestRate=[...agents].sort((a,b)=>b.rate-a.rate||b.pass-a.pass)[0];
const compare={
  title:"Which coding agent installs the most skills, plugins and MCP servers? (tested)",
  faqs:[
    {q:"Which coding agent installed the most add-ons?",a:`On ${dateLabel}, ${mostPass.name} had the most passing install tests: ${mostPass.pass} of ${mostPass.tested} (${mostPass.rate}%). ${bestRate.name} had the highest pass rate: ${bestRate.rate}% (${bestRate.pass} of ${bestRate.tested}). These counts are not a quality ranking of the agents: we only test add-ons that have an install path in that agent, so Cursor (${agents.find(x=>x.key==="cursor")?.tested??0} tests) and Pi (${agents.find(x=>x.key==="pi")?.tested??0} tests) have smaller samples than Claude Code and Grok Build.`},
    {q:"How many add-ons passed in each agent?",a:agents.map(g=>`${g.name}: ${g.pass} of ${g.tested} passed (${g.rate}%), ${g.needsKey.length} need an API key, ${g.broken.length} failed two nights running`).join(". ")+"."},
    {q:"What does a passing install mean?",a:`A pass means the add-on installed and loaded in that agent's CLI in a throwaway sandbox with no credentials on ${dateLabel}. We do not run your prompts, so a pass is not a feature-by-feature review. See how we test.`}
  ]
};
compare.ld=[faqLd(compare.faqs),crumbs([["SkillMaxx","/"],["Compare agents","/compare/agents/"]]),dataset("Coding-agent install comparison (SkillMaxx nightly tests)",`How many of the skills, plugins and MCP servers SkillMaxx tests installed in Claude Code, Codex, Grok Build, Cursor and Pi on ${dateLabel}.`,"/compare/agents/")];


// Category x agent pages ("Best database add-ons for Cursor"): same nightly rows, only when 8+ add-ons passed in that agent.
const MIN_CA=8;
const taken=new Set([...agentTypes.map(t=>t.slug),...categories.map(c=>c.slug),...kinds.map(k=>k.slug)]);
const catAgents=[];
for(const c of categories){for(const a of A){
  const slug=`${c.slug}-for-${SLUG[a]}`;if(taken.has(slug))continue;
  const pool=c.items.map(i=>i.s).filter(x=>st[`${x.slug}|${a}`]);if(!pool.length)continue;
  const by={pass:[],needs_key:[],broken:[],pending:[],flaky:[]};for(const x of pool){const v=st[`${x.slug}|${a}`];if(by[v])by[v].push(x)}
  const pass=by.pass.length,tested=pool.length;if(pass<MIN_CA)continue;
  const pending=[...by.pending,...by.flaky],rate=Math.round(pass*1000/tested)/10;
  const passing=by.pass.slice().sort((x,y)=>(y.meta.stars||0)-(x.meta.stars||0)||x.name.localeCompare(y.name)).map(x=>({s:x,stars:x.meta.stars||0}));
  const h1=`Best ${c.noun} for ${NAME[a]}`,title=`${h1} that actually install (tested)`,u=`/best/${slug}/`;
  const row={agent:a,agentName:NAME[a],agentSlug:SLUG[a],catSlug:c.slug,catLabel:c.label,noun:c.noun,slug,title,h1,passing,needsKey:by.needs_key,broken:by.broken,pending,tested,pass,rate};
  row.faqs=[
   {q:`What are the best ${c.noun} for ${NAME[a]}?`,a:`In SkillMaxx's nightly install test on ${dateLabel}, ${pass} of ${tested} ${c.noun} we tested in ${NAME[a]} (${rate}%) installed and loaded in a clean sandbox with no credentials. The list below is those that passed, ranked by GitHub stars. This is an install-and-load check, not a feature benchmark.`},
   {q:`Why do some ${c.noun} fail in ${NAME[a]}?`,a:`Of the ${tested-pass} that didn't pass in ${NAME[a]} on ${dateLabel}, ${by.needs_key.length} failed only because our keyless sandbox has no API key or account, ${by.broken.length} failed two nights running, and ${pending.length} were a one-night failure or flip-flopping and get re-checked on the next run.`},
   {q:`How does SkillMaxx test ${c.noun} in ${NAME[a]}?`,a:`Every night we run the real install command in ${NAME[a]}'s CLI in a throwaway sandbox, then check that the add-on loads (plugins enabled, MCP servers connected with tools listed). A failure is retried once, and something is called broken only after two failing nights.`}];
  row.ld=[itemList(title,passing.map(i=>i.s)),faqLd(row.faqs),crumbs([["SkillMaxx","/"],["Best by category","/best/"],[c.label,`/best/${c.slug}/`],[NAME[a],u]]),dataset(`${c.noun} that installed in ${NAME[a]} (SkillMaxx nightly tests)`,`Nightly pass/fail install results for ${tested} ${c.noun} in ${NAME[a]}.`,u)];
  catAgents.push(row);
}}
// HowTo markup for every add-on page, only for agents where the install command passed in our sandbox.
for(const s of skills){const x=answers[s.slug];if(!x)continue;
 x.howto=x.rows.map(r=>({...r,k:r.slug.replace(/-/g,"_")})).filter(r=>r.st==="pass"&&s.install&&s.install[r.k]).map(r=>({"@context":"https://schema.org","@type":"HowTo","name":`How to install ${s.name} in ${r.name}`,"description":`The install command for ${s.name} in ${r.name}, confirmed by SkillMaxx's nightly clean-sandbox test on ${dateLabel}.`,"step":[{"@type":"HowToStep","position":1,"name":`Run the install command in ${r.name}`,"text":s.install[r.k]},{"@type":"HowToStep","position":2,"name":"Check the result","text":`SkillMaxx ran this command in a throwaway sandbox on ${dateLabel} and ${s.name} installed and loaded in ${r.name}. The log excerpt is on this page.`}]}));}

// Per-page OG images exist only for the known categories/kinds (growth/seo/make_og_images.py); anything else falls back to the stock image.
const ogFor=n=>fs.existsSync(new URL(`../assets/og/${n}.png`,import.meta.url))?`/assets/og/${n}.png`:"";
for(const c of categories)c.og=ogFor(`best-${c.slug}`);for(const k of kinds)k.og=ogFor(`best-${k.slug}`);compare.og=ogFor("compare-agents");

const clipWords=(t,max)=>{let s=String(t||"").replace(/\s+/g," ").trim();if(s.length<=max)return s;let cut=s.slice(0,max);const sp=cut.lastIndexOf(" ");if(sp>=Math.max(24,Math.floor(max*0.55)))cut=cut.slice(0,sp);return cut.replace(/[.,;:!?-]+$/,"").trim()};
const firstSentence=t=>{const s=String(t||"").replace(/\s+/g," ").trim();const m=s.match(/^(.+?[.!?])(?:\s|$)/);return (m?m[1]:s).replace(/[.!?]+$/,"").trim()};
const fitDesc=t=>{let s=String(t||"").replace(/\s+/g," ").trim();if(!s)s="SkillMaxx install-tests agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi.";s=s.replace(/\u2026/g,"").replace(/\.{3,}/g,"").replace(/\s+/g," ").trim();if(s.length>155)s=clipWords(s,155);if(s.length>155)s=s.slice(0,155).replace(/\s+\S*$/,"").trim();const pads=[" Nightly results on SkillMaxx."," See how we test."," Updated after each nightly run."];let i=0;while(s.length<120&&i<12){const p=pads[i%pads.length];if(s.length+p.length<=155)s+=p;else break;i++}if(s.length<120){const extra=" SkillMaxx nightly install tests.";if(s.length+extra.length<=155)s+=extra}if(s&&!/[.!?]$/.test(s)&&s.length<155)s+=".";if(s.length>155)s=clipWords(s,155);return s};
const KIND={Plugin:"a plugin","MCP server":"an MCP server","MCP (npm)":"an npm MCP server","Agent Skill":"an Agent Skill"};
const skillDesc=(s,ans,passed,needs,failed)=>{
  const kind=KIND[s.typeLabel]||`a ${(s.typeLabel||"add-on").toLowerCase()}`;
  const n=ans?ans.rows.length:0;
  let outcome="Install commands are checked against official docs.";
  if(ans){
    if(passed.length)outcome=`Passed nightly install tests on ${passed.length} of ${n} coding agents.`;
    else if(needs.length)outcome=`Nightly tests require an API key or OAuth on ${needs.length} of ${n} coding agents.`;
    else outcome=`Did not pass nightly install tests on ${failed.length||n} coding agents.`;
  }
  let lead=`${s.name} is ${kind}`;
  if(s.catLabel&&!/mcp/i.test(s.catLabel))lead+=` for ${s.catLabel}`;
  lead+=".";
  let purpose=firstSentence(s.description).replace(/[—–-]+$/,"").trim();
  if(purpose&&purpose.toLowerCase()===String(s.name||"").toLowerCase())purpose="";
  let desc=`${lead} ${outcome}`;
  if(purpose){
    const room=155-lead.length-outcome.length-2;
    if(purpose.length<=room){
      if(!/[.!?]$/.test(purpose))purpose+=".";
      desc=`${lead} ${purpose} ${outcome}`;
    }
  }
  return fitDesc(desc);
};
const catByKey=Object.fromEntries(categories.map(c=>[c.key,c]));
const skillMeta={};
for(const s of skills){
  const ans=answers[s.slug];
  const passed=ans?ans.rows.filter(r=>r.st==="pass").map(r=>r.name):[];
  const needs=ans?ans.rows.filter(r=>r.st==="needs_key").map(r=>r.name):[];
  const failed=ans?ans.rows.filter(r=>!["pass","needs_key"].includes(r.st)).map(r=>r.name):[];
  const desc=skillDesc(s,ans,passed,needs,failed);
  const relatedCat=skills.filter(x=>x.slug!==s.slug&&x.category===s.category).sort((a,b)=>b.testedCount-a.testedCount||a.name.localeCompare(b.name)).slice(0,8);
  const agentKeys=s.tested;
  const sameAgent=skills.filter(x=>x.slug!==s.slug&&agentKeys.some(a=>x.eff[a]==="tested")).sort((a,b)=>b.testedCount-a.testedCount||a.name.localeCompare(b.name)).slice(0,8);
  const cat=catByKey[s.category];
  let summary="";
  if(ans){
    const parts=[];
    if(passed.length)parts.push(`passed in ${list(passed)}`);
    if(needs.length)parts.push(`required an API key or OAuth sign-in in ${list(needs)}`);
    if(failed.length)parts.push(`did not pass in ${list(failed)}`);
    summary=`On ${dateLabel}, SkillMaxx ran the real install of ${s.name} in a clean sandbox. It ${parts.join("; ")}.`;
    if(s.testedCount)summary+=` Hands-on tests currently pass in ${s.testedCount} of 5 agents.`;
    if(s.meta.stars!=null)summary+=` The source listing shows ${s.meta.stars} GitHub stars.`;
  }else{
    summary=`${s.name} is listed as a ${s.typeLabel.toLowerCase()} in ${s.catLabel}. SkillMaxx has not published a nightly install result for it yet; the page shows the documented install commands we could verify.`;
  }
  skillMeta[s.slug]={desc,summary,relatedCat,sameAgent,catHref:cat?`/best/${cat.slug}/`:"/best/",catLabel:s.catLabel};
}
{const seen=new Map();for(const s of skills){const m=skillMeta[s.slug];let d=m.desc;if(seen.has(d)){const tag=` Catalog slug ${s.slug}.`;d=fitDesc((d.replace(/[.]$/,"")+tag).slice(0,155))}seen.set(d,s.slug);m.desc=d}}
for(const g of agents)g.desc=fitDesc(`${g.pass} of ${g.tested} agent add-ons installed and loaded in ${g.name} in our clean-sandbox test on ${dateLabel}. Full list, failures, and why.`);
for(const c of categories)c.desc=fitDesc(`${c.passing.length} ${c.noun} installed in Claude Code, Codex, Grok Build, Cursor or Pi on ${dateLabel}, ranked by agents passed.`);
for(const k of kinds)k.desc=fitDesc(`${k.passing.length} of ${k.items.length} ${k.noun} installed in at least one of Claude Code, Codex, Grok Build, Cursor or Pi on ${dateLabel}. Ranked by agents passed.`);
for(const t of agentTypes)t.desc=fitDesc(`${t.pass} of ${t.tested} ${t.noun} installed and loaded in ${t.agentName} on ${dateLabel} (${t.rate}%). Ranked by GitHub stars from nightly tests.`);
for(const t of catAgents)t.desc=fitDesc(`${t.pass} of ${t.tested} ${t.noun} installed and loaded in ${t.agentName} on ${dateLabel} (${t.rate}%). Ranked by GitHub stars from nightly tests.`);
compare.desc=fitDesc(`Nightly install-test counts for Claude Code, Codex, Grok Build, Cursor and Pi on ${dateLabel}: how many skills, plugins and MCP servers installed in each agent, with sample sizes.`);

// Per-agent SEO/AEO hubs (/agents/ + /agents/<slug>/). Numbers come from the same nightly rows as /works-in/.
const slim=s=>({slug:s.slug,name:s.name,type:s.type,typeLabel:s.typeLabel,catLabel:s.catLabel,stars:s.meta.stars||0,text:(s.name+" "+s.catLabel+" "+(s.typeLabel||"")+" "+(s.description||"")).toLowerCase()});
const byStars=(x,y)=>(y.stars-x.stars)||x.name.localeCompare(y.name);
const pairSlug=(a,b)=>{const i=A.indexOf(a),j=A.indexOf(b);return i<j?`${SLUG[a]}-vs-${SLUG[b]}`:`${SLUG[b]}-vs-${SLUG[a]}`};
const HUB={
  claude_code:{
    cheat:[
      {label:"Marketplace plugin",cmd:"/plugin install name@claude-plugins-official"},
      {label:"CLI plugin install (what our harness runs)",cmd:"claude plugin install name@claude-plugins-official"},
      {label:"Local MCP server",cmd:"claude mcp add git -- uvx mcp-server-git"},
      {label:"Remote HTTP MCP server",cmd:"claude mcp add --transport http browserless https://mcp.browserless.io/mcp"},
      {label:"Standalone Agent Skill",cmd:"npx skills add marmicode/skills --skill angular-testing -g -a claude-code"}
    ],
    tips:[
      "Confirm the CLI with claude --version, then list plugins with claude plugin list. A plugin counts as loaded when it shows as enabled.",
      "For MCP servers, run claude mcp list. Connected is the health check we use.",
      "If the log mentions a key, token, 401 or OAuth, add credentials. That result is Requires API key / OAuth, not Failed.",
      "Standalone skills must appear in the skills list Claude Code reports at startup.",
      "If a command uses npx or uvx, run that command once in a terminal so a missing runtime is obvious."
    ],
    guides:[{href:"/guides/claude-code-mcp/",label:"Install and debug MCP servers in Claude Code"},{href:"/guides/migrate-agent-skills/",label:"Migrate skills and MCP configs"},{href:"/guides/mcp-security-checklist/",label:"MCP security checklist"},{href:"/guides/",label:"All guides"}]
  },
  codex:{
    cheat:[
      {label:"Marketplace plugin",cmd:"codex plugin add sentry@openai-curated"},
      {label:"Standalone Agent Skill",cmd:"npx skills add marmicode/skills --skill angular-testing -g -a codex"},
      {label:"Local MCP server",cmd:"codex mcp add git -- uvx mcp-server-git"},
      {label:"Remote HTTP MCP server",cmd:"codex mcp add browserless --url https://mcp.browserless.io/mcp"}
    ],
    tips:[
      "Marketplace names matter: use name@marketplace, for example sentry@openai-curated. Our sandbox tests a local mirror of openai/plugins because the CLI reserves the official name for signed-in users.",
      "After install, Codex has to list the plugin as installed and enabled.",
      "Standalone skills must appear in the prompt Codex renders with codex debug prompt-input.",
      "Codex MCP: the CLI has no MCP health check without signing in. Codex must list the server as enabled; our harness then does the MCP handshake.",
      "If the log mentions a key, token, 401 or OAuth, that result is Requires API key / OAuth, not Failed."
    ],
    guides:[{href:"/guides/codex-skills/",label:"Install and debug Agent Skills and plugins in Codex"},{href:"/guides/migrate-agent-skills/",label:"Migrate skills and MCP configs"},{href:"/guides/",label:"All guides"}]
  },
  grok_build:{
    cheat:[
      {label:"xAI marketplace plugin",cmd:"grok plugin install axiom --trust"},
      {label:"Pin an ambiguous plugin name",cmd:"grok plugin install name@xai-org/plugin-marketplace --trust"},
      {label:"Claude Code plugin through Grok",cmd:"grok plugin install name@claude-plugins-official --trust"},
      {label:"Local MCP server",cmd:"grok mcp add git -- uvx mcp-server-git"},
      {label:"Standalone Agent Skill",cmd:"npx skills add marmicode/skills --skill angular-testing -g -a grok"}
    ],
    tips:[
      "Grok Build documents support for Claude Code marketplaces. Most Claude Code plugins we tested installed through it. Claude Code LSP plugins did not.",
      "When the same plugin name exists in more than one marketplace, pin it with name@marketplace. We saw this with auth0, grafana-mcp, postman and pr-review-toolkit. Confirmed qualifiers include xai-org/plugin-marketplace and claude-plugins-official.",
      "After install, grok plugin list must show the plugin. For MCP, grok mcp doctor must complete the handshake.",
      "Standalone skills must be listed by grok inspect under Skills.",
      "If the log mentions a key, token, 401 or OAuth, that result is Requires API key / OAuth, not Failed."
    ],
    guides:[{href:"/guides/what-installs-in-grok-build/",label:"What actually installs in Grok Build"},{href:"/guides/mcp-security-checklist/",label:"MCP security checklist"},{href:"/guides/",label:"All guides"}]
  },
  cursor:{
    cheat:[
      {label:"MCP server in user config",cmd:"~/.cursor/mcp.json → {\"mcpServers\":{\"git\":{\"command\":\"uvx\",\"args\":[\"mcp-server-git\"]}}}"},
      {label:"Standalone Agent Skill",cmd:"npx skills add marmicode/skills --skill angular-testing -g -a cursor"}
    ],
    tips:[
      "Cursor's CLI has no plugin installer, so we test MCP servers and standalone skills, not marketplace plugins.",
      "Add MCP servers under mcpServers in ~/.cursor/mcp.json (global) or .cursor/mcp.json in the project, then reload MCP settings.",
      "Our harness writes ~/.cursor/mcp.json, runs cursor-agent mcp enable, then cursor-agent mcp list must say ready.",
      "Cursor cannot list skills without signing in. We check that the SKILL.md landed in ~/.agents/skills, a folder the Cursor CLI reads. That is a weaker check than in the other four agents.",
      "If the log mentions a key, token, 401 or OAuth, that result is Requires API key / OAuth, not Failed."
    ],
    guides:[{href:"/guides/best-mcp-servers-cursor/",label:"Best MCP servers that actually work in Cursor"},{href:"/guides/migrate-agent-skills/",label:"Migrate skills and MCP configs"},{href:"/guides/",label:"All guides"}]
  },
  pi:{
    cheat:[
      {label:"Plugin GitHub repo as a Pi package",cmd:"pi install git:github.com/owner/repo"},
      {label:"Local MCP server",cmd:"pi mcp add git -- uvx mcp-server-git"},
      {label:"Standalone Agent Skill",cmd:"npx skills add marmicode/skills --skill angular-testing -g -a pi"}
    ],
    tips:[
      "Pi has no plugin marketplace installer. Our harness installs the plugin's GitHub repo as a Pi package with pi install git:github.com/owner/repo, then checks that Pi lists it and finds skills.",
      "Hooks don't load in Pi.",
      "MCP servers use Pi's built-in MCP. pi mcp list must say connected.",
      "Standalone skills must be listed by Pi's RPC get_commands as skill:<name>.",
      "If the log mentions a key, token, 401 or OAuth, that result is Requires API key / OAuth, not Failed."
    ],
    guides:[{href:"/guides/flaky-vs-broken/",label:"Flaky vs broken installs"},{href:"/guides/mcp-security-checklist/",label:"MCP security checklist"},{href:"/guides/",label:"All guides"}]
  }
};
const hubs=agents.map(g=>{
  const passItems=skills.filter(s=>st[`${s.slug}|${g.key}`]==="pass").map(slim).sort(byStars);
  const keyItems=(g.needsKey||[]).map(slim).sort(byStars);
  const failItems=[...(g.broken||[]),...(g.pending||[])].map(slim).sort(byStars);
  const failing=g.tested-g.pass-g.needsKey.length;
  const compares=A.filter(x=>x!==g.key).map(x=>({slug:pairSlug(g.key,x),label:`${NAME[g.key]} vs ${NAME[x]}`}));
  const meta=HUB[g.key];
  const u=`/agents/${g.slug}/`;
  const title=`${g.name} add-ons that install: nightly pass rate, commands and fixes`;
  const desc=fitDesc(`${g.name} passed ${g.pass} of ${g.tested} SkillMaxx install tests on ${dateLabel} (${g.rate}%). ${g.needsKey.length} need an API key or OAuth. Commands and fixes.`);
  const faqs=[
    {q:`What is the ${g.name} pass rate on SkillMaxx?`,a:`In SkillMaxx's nightly install test on ${dateLabel}, ${g.pass} of ${g.tested} add-ons we tested in ${g.name} (${g.rate}%) installed and loaded in a clean sandbox with no credentials. ${g.needsKey.length} required an API key or OAuth, and ${failing} did not pass.`},
    {q:`Does Requires API key / OAuth mean an add-on failed in ${g.name}?`,a:`No. Our sandbox has no accounts or keys. When ${g.name} stops at authentication, SkillMaxx labels the result Requires API key / OAuth. Add your key or complete sign-in and it should connect. We never show that result as Failed.`},
    {q:`How do I install an add-on in ${g.name}?`,a:`Use the ${g.name} command on the add-on's SkillMaxx page. This hub lists the install patterns our harness actually runs, then the health check that has to pass.`},
    {q:`How does SkillMaxx test add-ons in ${g.name}?`,a:`Every night we run the real install command in ${g.name}'s CLI in a throwaway sandbox, then check that the add-on loads. A failure is retried once, and something is called broken only after two failing nights.`}
  ];
  return {...g,failing,passItems,keyItems,failItems,compares,cheat:meta.cheat,tips:meta.tips,guides:meta.guides,title,desc,faqs,
    ld:[dataset(`${g.name} add-on hub (SkillMaxx nightly install tests)`,`Nightly pass, auth-gated and fail counts for skills, plugins and MCP servers in ${g.name}.`,u),itemList(`Add-ons that installed in ${g.name} on ${dateLabel}`,passItems),faqLd(faqs),crumbs([["Home","/"],["Agents","/agents/"],[g.name,u]])]};
});
const agentsHub={
  title:"Coding agent hubs: Claude Code, Codex, Grok Build, Cursor and Pi",
  desc:fitDesc(`Nightly install-test hubs for Claude Code, Codex, Grok Build, Cursor and Pi. Last run ${dateLabel}: pass rates, API-key results, commands and fixes.`),
  faqs:[
    {q:"What are the SkillMaxx agent hubs?",a:`Each hub is a live landing page for one coding agent. It shows last night's pass rate, passing add-ons, auth-gated tools, install commands and troubleshooting, using the ${dateLabel} nightly run.`},
    {q:"How many add-ons passed in each agent?",a:agents.map(g=>`${g.name}: ${g.pass} of ${g.tested} passed (${g.rate}%), ${g.needsKey.length} need an API key or OAuth, ${g.tested-g.pass-g.needsKey.length} did not pass`).join(". ")+"."},
    {q:"Does Requires API key / OAuth mean Failed?",a:"No. Requires API key / OAuth means the keyless sandbox stopped at authentication. Add your key or complete sign-in. Failed is reserved for installs that did not pass for another reason."}
  ]
};
agentsHub.ld=[faqLd(agentsHub.faqs),crumbs([["Home","/"],["Agents","/agents/"]]),dataset("Coding-agent install hubs (SkillMaxx nightly tests)",`Per-agent nightly pass rates and install notes for Claude Code, Codex, Grok Build, Cursor and Pi on ${dateLabel}.`,"/agents/")];
export default {date,dateLabel,answers,agents,categories,kinds,agentTypes,catAgents,compare,agentSlug:SLUG,skillMeta,fitDesc,hubs,agentsHub};

