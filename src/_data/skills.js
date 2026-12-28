import fs from "fs";import MarkdownIt from "markdown-it";
const rd=p=>{try{return JSON.parse(fs.readFileSync(new URL(p,import.meta.url)))}catch{return {}}};
const META=rd("../../data/meta/meta.json"),HIST=rd("../../testing/history.json"),LR=rd("./latestRows.json")||{rows:[]},SPONSORS=rd("./sponsors.json")||{};
const LATEST={};for(const r of LR.rows||[])LATEST[`${r.s}|${r.a}`]=r.st;
const SPOT={};for(const x of SPONSORS.spotlights||[])if(x&&x.slug)SPOT[x.slug]=x;
// Same auth-required phrases as testing/auth_status.py. Existing history rows still store fail + log.
const AUTH=/(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token)/i;
const authLog=t=>AUTH.test(t||"");
const LOGO_DIR=new URL("../assets/logos/",import.meta.url);
const logoFile=slug=>{for(const ext of ["svg","webp","png"]){try{if(fs.existsSync(new URL(slug+"."+ext,LOGO_DIR)))return slug+"."+ext}catch{}}return null};
// Weekly "tools respond" smoke test (testing/weekly_smoke.py): newest testing/smoke/DATE.json. A separate signal from "Tested ✓" (install + load).
const SMK=(()=>{try{const d=new URL("../../testing/smoke/",import.meta.url);const f=fs.readdirSync(d).filter(x=>/^\d{4}-\d\d-\d\d\.json$/.test(x)).sort();if(!f.length)return {by:{},date:null};const j=JSON.parse(fs.readFileSync(new URL(f[f.length-1],d)));return {by:j.results||{},date:j.date||f[f.length-1].slice(0,10)}}catch{return {by:{},date:null}}})();
const md=new MarkdownIt({html:false,linkify:true});
const readme=(slug,repo)=>{try{let t=fs.readFileSync(new URL(`../../data/meta/readme/${slug}.md`,import.meta.url),"utf8");
 t=t.replace(/<!--[\s\S]*?-->/g,"");const lines=t.split("\n");let out=[],n=0;for(const l of lines){out.push(l);n+=l.length;if(n>2200&&l.trim()==="")break}
 const raw=repo&&repo.match(/github\.com\/([^/]+)\/([^/]+)(?:\/tree\/HEAD\/(.+))?/);
 let h=md.render(out.join("\n"));
 // drop images (remote, untrusted) and make relative links absolute to the repo
 h=h.replace(/<(\/?)h([1-6])/g,(m,c,n)=>`<${c}h${Math.min(6,+n+2)}`).replace(/<img[^>]*>/g,"").replace(/href="(?!https?:|#|mailto:)([^"]+)"/g,(m,u)=>raw?`href="https://github.com/${raw[1]}/${raw[2]}/blob/HEAD/${raw[3]?raw[3]+"/":""}${u}"`:'href="#"').replace(/<a /g,'<a rel="nofollow noopener" ');
 return {html:h,truncated:n<t.length}}catch{return null}};
const raw=JSON.parse(fs.readFileSync(new URL("../../data/skills.json",import.meta.url)));
const A=["claude_code","codex","grok_build","cursor","pi"];
const merge={"developer tools":"development","observability":"monitoring","mcp (npm)":"mcp servers","learning":"education & research","scientific research":"education & research","data & analytics":"database","files":"utilities","memory":"utilities","reasoning":"utilities","web":"utilities","creativity":"design","migration":"development","location":"other","math":"other","finance":"other","business & operations":"productivity","testing":"development"};
const T={"plugin":"Plugin","mcp-server":"MCP server","npm-mcp-package":"MCP (npm)","skill":"Agent Skill"};
export default raw.items.map(x=>{const c=(x.category||"other").toLowerCase();const docs=A.filter(a=>x.compatibility[a]==="documented");
 const w=x.name.replace(/^@[^/]+\//,"").split(/[\s\-_/]+/).filter(Boolean);
 const m={...(META[x.slug]||{})};if(m.repo&&/github\.com\/(anthropics\/claude-plugins-(official|public)|openai\/plugins|xai-org\/plugin-marketplace)\b/.test(m.repo))m.stars=null;const test={},eff={};
 const keyed=A.some(a=>{const st=LATEST[`${x.slug}|${a}`];if(st==="needs_key")return true;const h=HIST[`${x.slug}|${a}`];if(!h||!h.length)return false;const l=h[h.length-1];return l.status==="needs_key"||(l.status!=="pass"&&authLog(l.log))});
 for(const a of A){const h=HIST[`${x.slug}|${a}`];if(h&&h.length){const l=h[h.length-1];const hist=h.slice(-10).map(e=>({...e,ui:e.status==="pass"?"pass":(e.status==="needs_key"||authLog(e.log)||keyed&&e.status!=="pass"?"needs_key":"fail")}));test[a]={status:l.status,at:l.at,log:l.log,history:hist,ui:l.status==="pass"?"pass":(keyed||l.status==="needs_key"||authLog(l.log)?"needs_key":"fail")}}
  const latest=LATEST[`${x.slug}|${a}`];
  if(test[a])eff[a]=test[a].status==="pass"?"tested":(latest==="needs_key"||test[a].ui==="needs_key"?"needs_key":"failed");
  else eff[a]=x.compatibility[a]}
 const tested=A.filter(a=>eff[a]==="tested");const install={...x.install};if(test.pi&&test.pi.status==="pass"&&!install.pi){const g=(x.source_url||"").match(/github\.com\/([^/]+)\/([^/#?]+)/);if(g)install.pi=`pi install git:github.com/${g[1]}/${g[2].replace(/\.git$/,"")}`}
 const lastTested=Object.values(test).map(t=>t.at).sort().pop()||null;
 // lastmod must not follow the nightly re-test date: a same-status re-run is not a content change.
 let contentChanged=null;
 for(const a of A){const h=HIST[`${x.slug}|${a}`]||[];let prev=null;for(const row of h){const d=String(row.at||"").slice(0,10);if(!d)continue;if(prev===null||row.status!==prev){if(!contentChanged||d>contentChanged)contentChanged=d}prev=row.status}}
 const metaUpdated=m.updated?String(m.updated).slice(0,10):null;if(metaUpdated&&(!contentChanged||metaUpdated>contentChanged))contentChanged=metaUpdated;
 const logoName=m.logo||logoFile(x.slug);
 return {...x,install,lastTested,contentChanged,smoke:SMK.by[x.slug]||null,smokeDate:SMK.date,meta:m,logo:logoName?("/assets/logos/"+logoName):null,test,eff,tested,testedCount:tested.length,readme:m.readme?readme(x.slug,m.repo):null,notesHtml:x.notes?md.render(x.notes):null,spotlight:SPOT[x.slug]||null,category:merge[c]||c,catLabel:(merge[c]||c).replace(/\b\w/g,m=>m.toUpperCase()).replace(/\bMcp\b/,"MCP").replace(/\bAi\b/,"AI").replace(/\bApi\b/,"API"),typeLabel:T[x.type]||x.type,docs,docCount:docs.length,mono:(w.length>1?w[0][0]+w[1][0]:w[0].slice(0,2)).toUpperCase(),
  featured:x.listings.length>=3};}).sort((a,b)=>a.name.replace(/^@/,"").localeCompare(b.name.replace(/^@/,""),"en",{sensitivity:"base"}));
