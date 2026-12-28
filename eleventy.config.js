import { EleventyHtmlBasePlugin } from "@11ty/eleventy";
export default function(c){
 c.addPlugin(EleventyHtmlBasePlugin);
 c.ignores.add("src/newsletter/*.draft.md"); // unsent newsletter drafts from growth/prep/prep.py recap: never built
 c.ignores.add("src/assets/**/*.md"); // draft notes (e.g. sponsor placement README) are never built into pages
 c.addPassthroughCopy({"src/assets":"assets"});c.addPassthroughCopy({"src/root":"/"});
 c.addFilter("host",u=>{try{return new URL(u).hostname.replace(/^www\./,"")}catch(e){return "Listing"}});
 c.addFilter("listingLabel",u=>/anthropics\//.test(u)?"Claude marketplace":/xai-org\//.test(u)?"Grok marketplace":/openai\//.test(u)?"Codex marketplace":/npmjs/.test(u)?"npm":(()=>{try{return new URL(u).hostname.replace(/^www\./,"")}catch(e){return "Listing"}})());
 c.addFilter("json",v=>JSON.stringify(v));
 c.addFilter("agentName",k=>({claude_code:"Claude Code",codex:"Codex",grok_build:"Grok Build",cursor:"Cursor",pi:"Pi"})[k]);
 c.addFilter("statusLabel",s=>({documented:"Verified from docs",tested:"Tested ✓",failed:"Failed",needs_key:"Requires API key / OAuth",unknown:"Not yet tested"})[s]||"Not yet tested");
 c.addFilter("ago",d=>{if(!d)return "";const s=(Date.now()-new Date(d))/864e5;return s<1?"today":s<2?"yesterday":s<60?Math.round(s)+" days ago":s<730?Math.round(s/30)+" months ago":Math.round(s/365)+" years ago"});
 c.addFilter("kfmt",n=>n==null?"":n>=1000?(n/1000).toFixed(n>=10000?0:1)+"k":String(n));
 c.addFilter("day",d=>d?String(d).slice(0,10):"");
 c.addFilter("uniq",a=>[...new Set(a)]);
 c.addFilter("pluck",(a,k)=>a.map(x=>x[k]));
 c.addFilter("where",(a,k,v)=>a.filter(x=>x[k]===v));
 c.addFilter("related",(all,s)=>{const tok=t=>new Set((t||"").toLowerCase().match(/[a-z]{4,}/g)||[]);const st=tok(s.name+" "+s.description);const sc=x=>{const xt=tok(x.name+" "+x.description);let i=0;for(const w of xt)if(st.has(w))i++;return i/(st.size+xt.size-i||1)+(x.category===s.category?.15:0)+x.testedCount*.02};return all.filter(x=>x.slug!==s.slug).map(x=>[sc(x),x]).sort((a,b)=>b[0]-a[0]).slice(0,4).map(a=>a[1])});
 c.addFilter("fitDesc",t=>{const clip=(x,max)=>{let s=String(x||"").replace(/\s+/g," ").trim();if(s.length<=max)return s;let cut=s.slice(0,max);const sp=cut.lastIndexOf(" ");if(sp>=Math.max(24,Math.floor(max*0.55)))cut=cut.slice(0,sp);return cut.replace(/[.,;:!?-]+$/,"").trim()};let s=String(t||"").replace(/\s+/g," ").trim();if(!s)s="SkillMaxx install-tests agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi.";s=s.replace(/\u2026/g,"").replace(/\.{3,}/g,"").replace(/\s+/g," ").trim();if(s.length>155)s=clip(s,155);if(s.length>155)s=s.slice(0,155).replace(/\s+\S*$/,"").trim();const pads=[" Nightly results on SkillMaxx."," See how we test."," Updated after each nightly run."];let i=0;while(s.length<120&&i<12){const p=pads[i%pads.length];if(s.length+p.length<=155)s+=p;else break;i++}if(s.length<120){const extra=" SkillMaxx nightly install tests.";if(s.length+extra.length<=155)s+=extra}if(s&&!/[.!?]$/.test(s)&&s.length<155)s+=".";if(s.length>155)s=clip(s,155);return s});
 c.addFilter("dupName",(all,s)=>all.filter(x=>x.name===s.name).length>1);
 c.addFilter("dupDesc",(all,s)=>all.filter(x=>x.description===s.description).length>1);
 c.addFilter("sumDocs",a=>a.reduce((n,x)=>n+x.docCount,0));
 return {pathPrefix:process.env.PATH_PREFIX??"/skillmaxx/",dir:{input:"src",output:"_site"},htmlTemplateEngine:"njk",markdownTemplateEngine:"njk"};
}
