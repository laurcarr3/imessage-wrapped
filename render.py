"""Render wrapped_2026.json into a single self-contained, story-style HTML page.

Open the HTML and tap through it like an Instagram story (←/→ keys or tap left/right).
`?export=N` renders slide N alone, edge to edge, for exporting 1080×1920 PNGs (see export.py).
"""
import base64, json, os, sys
from html import escape as html_escape

HERE = os.path.dirname(os.path.abspath(__file__))

def _font(name):
    p = os.path.join(HERE, "fonts", name)
    return base64.b64encode(open(p, "rb").read()).decode() if os.path.exists(p) else ""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#141127">
<title>__TITLE__</title>
<style>
@font-face{font-family:"Bricolage";font-weight:300 800;font-display:block;
 src:url(data:font/woff2;base64,__FONT_LATIN__) format("woff2");
 unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Bricolage";font-weight:300 800;font-display:block;
 src:url(data:font/woff2;base64,__FONT_EXT__) format("woff2");
 unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}

:root{--sat:env(safe-area-inset-top,0px);--sab:env(safe-area-inset-bottom,0px);--sal:env(safe-area-inset-left,0px);--sar:env(safe-area-inset-right,0px);--you:#6aaa10;--them:#e64f98;--ink:#f6f3ec;--ink2:rgba(246,243,236,.62);--ink3:rgba(246,243,236,.16)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#050505;overflow:hidden;-webkit-tap-highlight-color:transparent}
body{font-family:"Bricolage","Apple Color Emoji","Segoe UI Emoji",system-ui,sans-serif;color:var(--ink);
 font-variation-settings:"opsz" 14;-webkit-font-smoothing:antialiased}
.stage{position:fixed;inset:0;display:grid;place-items:center;background:var(--stage,#050505);transition:background .5s}
.story{position:relative;width:min(calc((100dvh - 32px)*9/16), 100vw);aspect-ratio:9/16;border-radius:22px;overflow:hidden;
 container-type:size;user-select:none;-webkit-user-select:none;cursor:pointer;box-shadow:0 30px 80px rgba(0,0,0,.5)}
@media (max-aspect-ratio:10/16){.story{width:100vw;height:100dvh;aspect-ratio:auto;border-radius:0;box-shadow:none}}

/* ---- slides ---- */
.slide{position:absolute;inset:0;display:none;flex-direction:column;padding:calc(var(--sat) + 17cqw) calc(var(--sar) + 10cqw) calc(var(--sab) + 10cqw) calc(var(--sal) + 10cqw);background:var(--bg);color:var(--fg,var(--ink));overflow:hidden}
.slide.active{display:flex}
.slide::before{content:"";position:absolute;width:130cqw;height:130cqw;border-radius:50%;left:var(--gx,30%);top:var(--gy,-30cqw);
 transform:translateX(-50%);background:radial-gradient(closest-side,var(--glow),transparent);opacity:.5;pointer-events:none}
.slide::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.10;mix-blend-mode:overlay;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.85' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.slide > *{position:relative;z-index:1}
.body{flex:1;display:flex;flex-direction:column;justify-content:center;gap:4cqw;min-height:0}
.kicker{font-size:3.3cqw;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--acc)}
.h{font-weight:800;font-variation-settings:"opsz" 96;line-height:.95;letter-spacing:-.035em;font-size:11cqw;text-wrap:balance}
.h em{font-style:normal;color:var(--acc)}
.mega{font-weight:800;font-variation-settings:"opsz" 96;line-height:.85;letter-spacing:-.05em;font-size:26cqw;color:var(--acc);font-variant-numeric:tabular-nums}
.p{font-size:4.6cqw;line-height:1.3;color:var(--ink2);font-weight:400;text-wrap:pretty}
.p b{color:var(--fg,var(--ink));font-weight:700}
.foot{display:flex;justify-content:space-between;gap:4cqw;white-space:nowrap;align-items:center;font-size:2.8cqw;letter-spacing:.12em;text-transform:uppercase;color:var(--ink2);font-weight:600}
.foot .dot{display:inline-block;width:2.2cqw;height:2.2cqw;border-radius:50%;background:var(--acc);margin-right:1.6cqw;vertical-align:-.2cqw}
.fit{white-space:nowrap}

/* legend */
.legend{display:flex;gap:5cqw;font-size:3.3cqw;color:var(--ink2);font-weight:500}
.legend i{display:inline-block;width:3cqw;height:3cqw;border-radius:1cqw;margin-right:1.6cqw;vertical-align:-.3cqw}

/* horizontal bars */
.hb{display:flex;flex-direction:column;gap:1.8cqw}
.hb-row{display:grid;grid-template-columns:6cqw 1fr;column-gap:2cqw;row-gap:1cqw;align-items:center}
.hb-pos{font-size:3.4cqw;color:var(--ink2);font-variant-numeric:tabular-nums;grid-row:1/3}
.hb-name{font-size:4cqw;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hb-bar{display:flex;align-items:center;height:3.2cqw}
.hb-track{display:flex;gap:.5cqw;height:100%;min-width:1cqw;transform-origin:left}
.hb-track span{display:block;height:100%;border-radius:1cqw;min-width:.8cqw}
.hb-bar b{margin-left:2cqw;font-size:3.4cqw;font-weight:500;color:var(--ink2);font-variant-numeric:tabular-nums;white-space:nowrap}

.hb.big{gap:3.6cqw}
.hb.big .hb-name{font-size:5.4cqw}
.hb.big .hb-pos{font-size:4.2cqw}
.hb.big .hb-bar{height:5cqw}
.hb.big .hb-track span{border-radius:1.4cqw}
.hb.big .hb-bar b{font-size:4.2cqw}

/* ranked list */
.rank{list-style:none;display:flex;flex-direction:column}
.rank li{display:grid;grid-template-columns:7cqw 1fr auto;align-items:baseline;padding:2.6cqw 0;border-bottom:1px solid var(--ink3);font-size:4.4cqw}
.rank li:last-child{border:0}
.rank .pos{color:var(--ink2);font-size:3.4cqw;font-variant-numeric:tabular-nums}
.rank .nm{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding-right:3cqw}
.rank .mt{color:var(--ink2);font-size:3.5cqw;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.rank .mt b{color:var(--fg,var(--ink));font-weight:700;font-size:4.2cqw}

/* tiles */
.duo{display:grid;grid-template-columns:1fr 1fr;gap:3cqw}
.tile{background:rgba(255,255,255,.07);border:1px solid var(--ink3);border-radius:4cqw;padding:4.5cqw}
.tile .n{font-size:10cqw;font-weight:800;font-variation-settings:"opsz" 96;letter-spacing:-.04em;line-height:1;font-variant-numeric:tabular-nums}
.tile .l{font-size:3.3cqw;color:var(--ink2);margin-top:1.4cqw;line-height:1.25}
.tile .sw{display:inline-block;width:2.6cqw;height:2.6cqw;border-radius:.8cqw;margin-right:1.4cqw;vertical-align:-.1cqw}

/* emoji */
.emo-hero{font-size:40cqw;line-height:1;text-align:center}
.emo-row{display:grid;grid-template-columns:repeat(5,1fr);gap:2.4cqw}
.emo-row div{background:rgba(255,255,255,.07);border-radius:3.5cqw;padding:2.4cqw 0;text-align:center}
.emo-row span{display:block;font-size:8cqw;line-height:1.15}
.emo-row small{font-size:3cqw;color:var(--ink2);font-variant-numeric:tabular-nums}

/* stickers */
.stk-row{display:grid;grid-template-columns:repeat(3,1fr);gap:3cqw}
.stk-row div{background:rgba(255,255,255,.07);border-radius:4cqw;padding:3cqw 2cqw 2.4cqw;text-align:center;display:flex;flex-direction:column;align-items:center;gap:1.4cqw}
.stk-row img{width:17cqw;height:17cqw;object-fit:contain;filter:drop-shadow(0 .8cqw 1.2cqw rgba(0,0,0,.35))}
.stk-row .ph{width:17cqw;height:17cqw;display:grid;place-items:center;font-size:12cqw}
.stk-row b{font-size:4.6cqw;font-weight:800}
.stk-row small{font-size:2.8cqw;color:var(--ink2);line-height:1.2;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}

/* chat bubbles */
.bub{display:flex;flex-direction:column;gap:4cqw}
.bub .who{font-size:3.4cqw;color:var(--ink2);margin-left:3.5cqw}
.bub .who b{color:var(--acc);font-weight:700}
.bub .msg{align-self:flex-start;max-width:84%;background:#3a3a3c;color:#fff;font-size:4.4cqw;line-height:1.3;padding:2.6cqw 4cqw;border-radius:5cqw;
 position:relative;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",system-ui,sans-serif;letter-spacing:-.01em;margin-left:1.5cqw}
.bub .msg .ha{position:absolute;top:-4.2cqw;right:-3cqw;width:8cqw;height:8cqw;border-radius:50%;background:#3a3a3c;display:grid;place-items:center;
 font-size:4.2cqw;border:.8cqw solid var(--bg)}

/* charts */
svg{display:block;width:100%;height:auto;overflow:visible}
svg text{fill:var(--ink2);font-family:"Bricolage",system-ui,sans-serif}
[data-tip]:hover .mk,[data-tip].mk:hover{filter:brightness(1.15)}

/* summary card */
.sum{--ink2:rgba(20,17,13,.6);--ink3:rgba(20,17,13,.16)}
.sum .grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:6cqw 3cqw}
.sum .lab{font-size:3cqw;letter-spacing:.1em;text-transform:uppercase;font-weight:700;color:var(--ink2);margin-bottom:1.6cqw}
.sum ol{list-style:none;font-size:3.5cqw;font-weight:600;line-height:1.5}
.sum ol li{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sum ol span{color:var(--ink2);font-weight:500;margin-right:1.2cqw;font-variant-numeric:tabular-nums}
.sum .big{font-size:9cqw;font-weight:800;font-variation-settings:"opsz" 96;letter-spacing:-.04em;line-height:1;font-variant-numeric:tabular-nums}
.sum .sm{font-size:3.3cqw;color:var(--ink2);margin-top:1cqw}
.sum .title{font-size:15cqw}

/* chrome: progress, top bar, hint, data panel */
.progress{position:absolute;top:calc(var(--sat) + 4cqw);left:calc(var(--sal) + 5cqw);right:calc(var(--sar) + 5cqw);display:flex;gap:1cqw;z-index:5}
.progress i{flex:1;height:.7cqw;border-radius:1cqw;background:rgba(255,255,255,.3)}
.progress i.done{background:rgba(255,255,255,.95)}
.light .progress i{background:rgba(0,0,0,.18)} .light .progress i.done{background:rgba(0,0,0,.8)}
.topbar{position:absolute;top:calc(var(--sat) + 7.4cqw);left:calc(var(--sal) + 5cqw);right:calc(var(--sar) + 5cqw);display:flex;justify-content:flex-end;z-index:5}
.topbar button{all:unset;cursor:pointer;font:600 3cqw "Bricolage",system-ui;padding:1.2cqw 3cqw;border-radius:5cqw;background:rgba(255,255,255,.14);color:#fff;letter-spacing:.04em}
.light .topbar button{background:rgba(0,0,0,.1);color:#14110d}
.hint{position:absolute;bottom:calc(var(--sab) + 3.4cqw);left:0;right:0;text-align:center;font-size:2.6cqw;color:rgba(255,255,255,.5);z-index:5;pointer-events:none;transition:opacity .4s}
#tip{position:fixed;pointer-events:none;background:#f6f3ec;color:#14110d;font:500 12px/1.35 "Bricolage",system-ui;padding:7px 10px;border-radius:9px;opacity:0;z-index:20;white-space:pre;font-variant-numeric:tabular-nums;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#data{position:fixed;inset:0;background:rgba(5,5,5,.97);z-index:30;overflow:auto;display:none;padding:28px 20px 60px;color:#eee;font-size:14px}
#data.open{display:block}
#data .in{max-width:760px;margin:0 auto}
#data h3{font-size:18px;margin:26px 0 8px;font-weight:700}
#data table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
#data td,#data th{padding:5px 10px 5px 0;border-bottom:1px solid #2a2a2a;text-align:left}
#data td.n,#data th.n{text-align:right}
#data .x{all:unset;position:sticky;top:0;float:right;cursor:pointer;background:#f6f3ec;color:#111;border-radius:20px;padding:6px 14px;font-weight:600}

/* motion */
@keyframes rise{from{opacity:0;transform:translateY(4cqw)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes growy{from{transform:scaleY(0)}to{transform:scaleY(1)}}
.slide.active .r{animation:rise .7s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--d,0)*90ms + 80ms)}
.slide.active .hb-track{animation:grow .9s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--d,0)*60ms + 250ms)}
.slide.active .col{transform-box:fill-box;transform-origin:bottom;animation:growy .8s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--d,0)*40ms + 200ms)}
@media (prefers-reduced-motion:reduce){.slide.active .r,.slide.active .hb-track,.slide.active .col{animation:none}}

/* export: one slide, edge to edge, no chrome, no motion */
.export .story{width:100vw;height:100vh;aspect-ratio:auto;border-radius:0;box-shadow:none}
.export .progress,.export .topbar,.export .hint{display:none}
.export .slide{padding:23cqw 10cqw 17cqw}
.export .slide.active .r,.export .slide.active .hb-track,.export .slide.active .col{animation:none}
</style></head>
<body>
<div class="stage" id="stage"><div class="story" id="story"><div id="slides"></div>
 <div class="progress" id="prog"></div>
 <div class="topbar"><button id="dataBtn" aria-label="View all data as tables">Data</button></div>
 <div class="hint" id="hint">Tap or use ← → to continue</div>
</div></div>
<div id="tip"></div>
<div id="data"><div class="in"><button class="x" id="dataX">Close</button><div id="dataBody"></div></div></div>
<script>
const D = __DATA__;
const $ = s => document.querySelector(s);
const fmt = n => n == null ? "–" : Number(n).toLocaleString("en-US");
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function nm(s){ if(!s) return "Unknown"; const d=s.replace(/\D/g,"");
  if(/^\d{10}$/.test(s)) return `(${d.slice(0,3)}) ${d.slice(3,6)}-${d.slice(6)}`;
  if(/^\+?\d+$/.test(s)) return "+"+d; return s; }
const first = s => { const n=nm(s); return /^[(+\d]/.test(n)||n.includes("@") ? n : n.split(" ")[0]; };
function dur(s){ if(s==null) return ["–",""]; if(s<60) return [Math.round(s),"sec"]; if(s<3600) return [(s/60).toFixed(1),"min"]; return [(s/3600).toFixed(1),"hr"]; }
const MONTHS=["January","February","March","April","May","June","July","August","September","October","November","December"];
const WD=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
const HR=h=>h===0?"12am":h<12?h+"am":h===12?"12pm":(h-12)+"pm";
const dateFmt=s=>new Date(s+"T12:00").toLocaleDateString("en-US",{month:"short",day:"numeric"});
const emo=e=>[...e].length===1&&e.codePointAt(0)<0x1F000?e+"️":e;
const argmax=a=>a.reduce((b,v,i)=>v>a[b]?i:b,0);
const tot=a=>a.map(d=>d.n??(d.sent+d.received));
const pct=(a,b)=>Math.round(100*a/b);

const T=D.totals, G=D.group, GROUP=D.mode==="group";
const THEM="Them", THEY="They";
const mb=tot(D.by_month), wb=tot(D.by_weekday), hb=tot(D.by_hour);
const bm=argmax(mb), bw=argmax(wb), bh=argmax(hb);
// the single busiest weekday-hour square on the heat map (not busiest day + busiest hour, which can disagree)
const peakCell=D.heat.flat().indexOf(Math.max(...D.heat.flat())), pr=Math.floor(peakCell/24), ph=peakCell%24;
const primeLine=lead=>`${lead} The busiest hour of the week: <b>${fmt(D.heat[pr][ph])}</b> messages between ${HR(ph)} and ${HR((ph+1)%24)} on ${WD[pr]}s. `
  +(bw===pr?`${WD[bw]}s were the busiest day overall too, with <b>${fmt(wb[bw])}</b>.`:`The busiest day overall was ${WD[bw]}, with <b>${fmt(wb[bw])}</b>.`);
const days=Math.round((new Date(D.range_end+"T12:00")-new Date(D.year+"-01-01T12:00"))/864e5)+1;

const THEMES={
  violet:{bg:"#141127",glow:"#5b2fff",acc:"#d4ff3f"},
  navy:  {bg:"#0d1b33",glow:"#1f6bff",acc:"#8fe3ff"},
  plum:  {bg:"#2a0d20",glow:"#ff2d7e",acc:"#ffb3d6"},
  forest:{bg:"#0e2620",glow:"#10b981",acc:"#c8ff9e"},
  night: {bg:"#07070f",glow:"#3b2cff",acc:"#b9b2ff"},
  ember: {bg:"#2b1206",glow:"#ff5a0a",acc:"#ffc27a"},
  lime:  {bg:"#d4ff3f",glow:"#f4ffc4",acc:"#14110d",fg:"#14110d",light:1},
};

// ---------- building blocks ----------
const legend=`<div class="legend r" style="--d:2"><span><i style="background:var(--you)"></i>You</span><span><i style="background:var(--them)"></i>${THEM}</span></div>`;
const foot=(r="")=>`<div class="foot"><span><i class="dot"></i>iMessage Wrapped ${D.year}</span><span>${r}</span></div>`;
function hbars(items,{single=null,start=1,d0=2,big=false}={}){
  const max=Math.max(...items.map(d=>single?d.n:d.sent+d.received));
  return `<div class="hb${big?" big":""}">${items.map((d,i)=>{const t=single?d.n:d.sent+d.received;
    const tip=single?`${d.label}\n${fmt(t)}`:`${d.label}\nYou sent: ${fmt(d.sent)}\n${THEY} sent: ${fmt(d.received)}\nTotal: ${fmt(t)}`;
    const segs=single?`<span class="mk" style="flex:1;background:var(--${d.color||single})"></span>`
      :`<span class="mk" style="flex:${d.sent} 1 0;background:var(--you)"></span><span class="mk" style="flex:${d.received} 1 0;background:var(--them)"></span>`;
    return `<div class="hb-row r" style="--d:${i+d0}" data-tip="${esc(tip)}"><span class="hb-pos">${i+start}</span><span class="hb-name">${esc(d.label)}</span>
      <div class="hb-bar"><div class="hb-track" style="--d:${i};width:calc((100% - 16cqw) * ${(t/max).toFixed(4)})">${segs}</div><b>${fmt(t)}</b></div></div>`;}).join("")}</div>`;
}
function rank(rows,meta,{start=1,d0=2}={}){
  return `<ol class="rank">${rows.map((r,i)=>`<li class="r" style="--d:${i+d0}"><span class="pos">${i+start}</span><span class="nm">${esc(r.label??nm(r.name))}</span><span class="mt">${meta(r)}</span></li>`).join("")}</ol>`;
}
function months(){
  const W=1000,H=560,pad=70,bw=(W-pad)/12,max=Math.max(...mb),sy=v=>v/max*(H-80);
  let s=`<svg viewBox="0 0 ${W} ${H+56}" role="img" aria-label="Messages by month">`;
  [.5,1].forEach(f=>{const y=H-sy(max*f);s+=`<line x1="${pad}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--ink3)" stroke-width="2"/><text x="${pad-14}" y="${y+11}" font-size="30" text-anchor="end">${max>=2000?Math.round(max*f/1000)+"k":Math.round(max*f)}</text>`;});
  D.by_month.forEach((d,i)=>{const x=pad+i*bw+bw*.14,w=bw*.72,one=d.n!=null,hs=sy(one?0:d.sent),hr=sy(one?d.n:d.received),t=mb[i];
    const tip=one?`${MONTHS[i]}\n${fmt(t)} messages`:`${MONTHS[i]}\nYou sent: ${fmt(d.sent)}\n${THEY} sent: ${fmt(d.received)}\nTotal: ${fmt(t)}`;
    s+=`<g data-tip="${tip}"><rect x="${pad+i*bw}" y="0" width="${bw}" height="${H}" fill="transparent"/>
     <g class="col" style="--d:${i}">${one?"":`<rect class="mk" x="${x}" y="${H-hs}" width="${w}" height="${hs}" rx="9" fill="var(--you)"/>`}
     <rect class="mk" x="${x}" y="${H-hs-hr}" width="${w}" height="${Math.max(hr-(one?0:5),0)}" rx="9" fill="var(--${one?"acc":"them"})"/></g>
     ${i===bm?`<text x="${x+w/2}" y="${H-hs-hr-16}" font-size="32" font-weight="700" text-anchor="middle" style="fill:var(--ink)">${fmt(t)}</text>`:""}
     <text x="${x+w/2}" y="${H+44}" font-size="30" text-anchor="middle" ${i===bm?'style="fill:var(--ink)" font-weight="700"':""}>${MONTHS[i][0]}</text></g>`;});
  return s+"</svg>";
}
function heat(){
  const W=1000,lab=70,cw=(W-lab)/24,ch=cw*1.9,m=D.heat,max=Math.max(...m.flat());
  let s=`<svg viewBox="0 0 ${W} ${7*ch+50}" role="img" aria-label="Messages by weekday and hour">`;
  m.forEach((row,r)=>{s+=`<text x="${lab-14}" y="${r*ch+ch/2+10}" font-size="28" text-anchor="end">${WD[r].slice(0,2)}</text>`;
    row.forEach((v,h)=>{const k=v/max;
      s+=`<rect class="mk" data-tip="${WD[r]} ${HR(h)}–${HR((h+1)%24)}\n${fmt(v)} messages" x="${lab+h*cw+2}" y="${r*ch+2}" width="${cw-4}" height="${ch-4}" rx="8" fill="var(--acc)" fill-opacity="${(0.06+0.94*Math.pow(k,1.15)).toFixed(3)}"/>`;});});
  [0,6,12,18].forEach(h=>s+=`<text x="${lab+h*cw+cw/2}" y="${7*ch+40}" font-size="28" text-anchor="middle">${HR(h)}</text>`);
  return s+"</svg>";
}

// ---------- slides ----------
const S=[];
const add=(theme,html,extra="")=>S.push({theme,html,extra});
let TABLES="";

// ===== personal deck: your whole year, you vs. each person =====
function personalDeck(){
const H=D.haha, R=D.reply;
const people=D.top_people.map(d=>({...d,label:nm(d.name)}));
const groups=D.top_groups.map(d=>({...d,label:d.name.split(", ").map(nm).join(", ")}));
const p1=people[0], g0=groups[0], st=D.streaks[0], ng=D.night[0], lor=D.left_on_read[0];
const fc=H.funny_count, fa=H.fans_count;
const [myN,myU]=dur(R.mine_median_s), [thN,thU]=dur(R.theirs_median_s);
const tapGiven=D.tap_me.map(([k,n])=>({label:k,n})), tapGot=D.tap_them.map(([k,n])=>({label:k,n}));
const hahaGiven=(D.tap_me.find(([k])=>k.includes("Haha"))||[0,0])[1];

add("violet",`<div class="body">
  <div class="h r" style="font-size:20cqw;line-height:.86;letter-spacing:-.045em">iMessage<br>Wrapped</div>
  <div class="mega r" style="--d:1;font-size:15cqw;line-height:1">${D.year}</div>
  <div class="h r" style="--d:2;font-size:8.5cqw;margin-top:4cqw">Your year in <em>texts</em>.</div>
  <p class="p r" style="--d:3">${fmt(T.messages)} messages, ${fmt(T.people)} people and ${fmt(T.groups)} group chats. Let's get into it.</p>
 </div>${foot("Jan 1 – "+dateFmt(D.range_end))}`,"--gx:85%;--gy:-25cqw");

add("navy",`<div class="body">
  <div class="kicker r">The grand total</div>
  <div class="mega r fit" style="--d:1">${fmt(T.messages)}</div>
  <div class="h r" style="--d:2">messages, or about <em>${fmt(Math.round(T.messages/days))}</em> a day.</div>
  <div class="duo r" style="--d:3;margin-top:3cqw">
   <div class="tile"><div class="n">${fmt(T.sent)}</div><div class="l"><i class="sw" style="background:var(--you)"></i>sent by you · ${pct(T.sent,T.messages)}%</div></div>
   <div class="tile"><div class="n">${fmt(T.received)}</div><div class="l"><i class="sw" style="background:var(--them)"></i>sent to you · ${pct(T.received,T.messages)}%</div></div>
  </div>
  <p class="p r" style="--d:4">${T.received>T.sent?`You're more of a <b>listener</b>. For every text you sent, ${(T.received/T.sent).toFixed(1)} came back.`:`You carry the conversation: you sent more than you got.`}</p>
 </div>${foot("Sent vs. received")}`);

add("plum",`<div class="body" style="gap:3.2cqw">
  <div class="kicker r">Your #1 person</div>
  <div class="h r fit" style="--d:1;font-size:13cqw">${esc(p1.label)}</div>
  <p class="p r" style="--d:1"><b>${fmt(p1.sent+p1.received)}</b> one-on-one messages this year.</p>
  ${legend}
  ${hbars(people.slice(0,5),{big:true})}
 </div>${foot("Top 5 people")}`,"--gx:10%;--gy:-45cqw");

add("forest",`<div class="body" style="gap:3.2cqw">
  <div class="kicker r">Group chat of the year</div>
  <div class="h r fit" style="--d:1;font-size:13cqw">${esc(g0.label)}</div>
  <p class="p r" style="--d:1"><b>${fmt(g0.sent+g0.received)}</b> messages from ${g0.members} people, and <b>${fmt(g0.sent)}</b> of them were yours.</p>
  ${legend}
  ${hbars(groups.slice(0,5),{big:true})}
 </div>${foot("Top group chats")}`,"--gx:90%");

add("violet",`<div class="body">
  <div class="kicker r">Peak season</div>
  <div class="h r" style="--d:1;font-size:14cqw"><em>${MONTHS[bm]}</em><br>was your month.</div>
  <p class="p r" style="--d:2"><b>${fmt(mb[bm])}</b> messages. Your busiest single day was <b>${dateFmt(T.busiest_day[0])}</b>, with <b>${fmt(T.busiest_day[1])}</b>.</p>
  ${legend}
  <div class="r" style="--d:3;margin-top:2cqw">${months()}</div>
 </div>${foot("By month")}`,"--gx:15%");

add("navy",`<div class="body">
  <div class="kicker r">Prime time</div>
  <div class="h r" style="--d:1"><em>${WD[pr]}s</em> around <em>${HR(ph)}</em>.</div>
  <p class="p r" style="--d:2">${primeLine("That's when your phone never stops.")}</p>
  <div class="r" style="--d:3;margin-top:2cqw">${heat()}</div>
  <div class="legend r" style="--d:4;align-items:center;gap:1.6cqw">Quiet ${[.06,.25,.5,.75,1].map(o=>`<i style="background:var(--acc);opacity:${o};margin:0"></i>`).join("")} Busy</div>
 </div>${foot("When you text")}`,"--gx:75%;--gy:95cqh");

add("night",`<div class="body">
  <div class="kicker r">Latest-night texter 🌙</div>
  <div class="h r fit" style="--d:1;font-size:13cqw">${esc(nm(ng.name))}</div>
  <p class="p r" style="--d:2">sent you <b>${fmt(ng.n)}</b> messages between midnight and 5am. That's ${ng.share}% of everything they sent you.</p>
  <div class="r" style="--d:3;margin-top:1cqw">${rank(D.night.slice(1),r=>`<b>${fmt(r.n)}</b>`,{start:2,d0:3})}</div>
  <p class="p r" style="--d:8">You're guilty too: <b>${fmt(T.my_night_msgs)}</b> of your own texts went out after midnight.</p>
 </div>${foot("After midnight")}`,"--gx:85%;--gy:-55cqw");

add("ember",`<div class="body">
  <div class="kicker r">Longest streak 🔥</div>
  <div class="mega r" style="--d:1;font-size:44cqw">${st.days}</div>
  <div class="h r" style="--d:2">days in a row with <em>${esc(nm(st.name))}</em>.</div>
  <p class="p r" style="--d:3">${dateFmt(st.from)} through ${dateFmt(st.to)}, without missing a day.</p>
  <div class="r" style="--d:4;margin-top:1cqw">${rank(D.streaks.slice(1),r=>`<b>${r.days}</b> days`,{start:2,d0:4})}</div>
 </div>${foot("Daily streaks")}`,"--gx:50%;--gy:-65cqw");

add("forest",`<div class="body">
  <div class="kicker r">Reply speed ⏱</div>
  <div class="h r" style="--d:1;font-size:13cqw">${R.mine_median_s>R.theirs_median_s?`They're <em>faster</em> than you.`:`You're the <em>fast</em> one.`}</div>
  <div class="duo r" style="--d:2">
   <div class="tile"><div class="n">${myN}<span style="font-size:5cqw;font-weight:600;letter-spacing:0;margin-left:1.2cqw">${myU}</span></div><div class="l"><i class="sw" style="background:var(--you)"></i>your typical reply</div></div>
   <div class="tile"><div class="n">${thN}<span style="font-size:5cqw;font-weight:600;letter-spacing:0;margin-left:1.2cqw">${thU}</span></div><div class="l"><i class="sw" style="background:var(--them)"></i>their typical reply</div></div>
  </div>
  <p class="p r" style="--d:3">Median reply time in one-on-one chats, across <b>${fmt(R.n_mine+R.n_theirs)}</b> back-and-forths. Gaps longer than 12 hours don't count as replies.</p>
 </div>${foot("Reply time")}`,"--gx:15%;--gy:75cqh");

add("plum",`<div class="body">
  <div class="kicker r">Your emoji of the year</div>
  <div class="emo-hero r" style="--d:1">${emo(D.emoji_me[0][0])}</div>
  <p class="p r" style="--d:2;text-align:center">You sent it <b>${fmt(D.emoji_me[0][1])}</b> times.</p>
  <div class="emo-row r" style="--d:3">${D.emoji_me.slice(1,6).map(([e,n])=>`<div><span>${emo(e)}</span><small>${fmt(n)}</small></div>`).join("")}</div>
  <div class="kicker r" style="--d:4;margin-top:3cqw;color:var(--ink2)">What they sent you</div>
  <div class="emo-row r" style="--d:5">${D.emoji_them.slice(0,5).map(([e,n])=>`<div><span>${emo(e)}</span><small>${fmt(n)}</small></div>`).join("")}</div>
 </div>${foot("Top emoji")}`,"--gx:50%;--gy:5cqh");

add("violet",`<div class="body" style="gap:3.4cqw">
  <div class="kicker r">Tapbacks</div>
  <div class="h r" style="--d:1">You laughed <em>${fmt(hahaGiven)}</em> times.</div>
  <p class="p r" style="--d:2">That's out of <b>${fmt(T.tapbacks_sent)}</b> tapbacks you gave, and you got <b>${fmt(T.tapbacks_received)}</b> back.</p>
  <div class="kicker r" style="--d:3;color:var(--ink2);margin-top:2cqw">You gave</div>
  ${hbars(tapGiven.slice(0,3),{single:"you",d0:3})}
  <div class="kicker r" style="--d:6;color:var(--ink2);margin-top:2cqw">You got</div>
  ${hbars(tapGot.slice(0,3),{single:"them",d0:7})}
 </div>${foot("Reactions")}`,"--gx:80%;--gy:-40cqw");

add("navy",`<div class="body">
  <div class="kicker r">Left on read 👀</div>
  <div class="h r" style="--d:1;font-size:14cqw">Sorry, <em>${esc(first(lor.name))}</em>.</div>
  <p class="p r" style="--d:2">You read their last message and didn't reply, not even with a tapback, for at least a day. It happened <b>${lor.n}</b> times.</p>
  <div class="r" style="--d:3;margin-top:1cqw">${rank(D.left_on_read.slice(0,5),r=>`<b>${r.n}</b>×`,{d0:3})}</div>
 </div>${foot("Left on read")}`,"--gx:85%");

add("ember",`<div class="body" style="gap:4.2cqw">
  <div class="kicker r">The Haha Awards 😂</div>
  <div class="h r" style="--d:1">The <em>funniest</em> people you know.</div>
  ${fc.slice(0,3).map((r,i)=>`<div class="bub r" style="--d:${i+2}"><div class="who"><span>#${i+1} &nbsp;${esc(nm(r.name))} · <b>${fmt(r.n)}</b> hahas</span></div>
    ${r.line?`<div class="msg">${esc(r.line)}<span class="ha">😂</span></div>`:""}</div>`).join("")}
  <p class="p r" style="--d:6">Counted from your haha and 😂 reactions. ${H.funny_rate[0]?`Best hit rate: <b>${esc(nm(H.funny_rate[0].name))}</b>, with ${H.funny_rate[0].rate.toFixed(1)} hahas per 100 messages.`:""}</p>
 </div>${foot("Funniest people")}`,"--gx:15%;--gy:-50cqw");

add("plum",`<div class="body">
  <div class="kicker r">The Haha Awards 😂</div>
  <div class="h r" style="--d:1;font-size:13cqw">Your biggest <em>fans</em>.</div>
  <p class="p r" style="--d:2">These people laughed at your texts the most.</p>
  <div class="r" style="--d:3">${rank(fa,r=>`<b>${fmt(r.n)}</b> hahas`,{d0:3})}</div>
  <p class="p r" style="--d:8">${H.fans_rate[0]?`Easiest crowd: <b>${esc(nm(H.fans_rate[0].name))}</b>, who laughed at ${H.fans_rate[0].rate.toFixed(1)}% of your messages they saw.`:""}</p>
 </div>${foot("Biggest fans")}`,"--gx:85%;--gy:80cqh");

add("lime",`<div class="body" style="gap:7cqw">
  <div class="h title r" style="font-size:15cqw">My ${D.year}<br>in texts.</div>
  <div class="grid r" style="--d:1">
   <div><div class="lab">Top people</div><ol>${people.slice(0,5).map((p,i)=>`<li><span>${i+1}</span>${esc(p.label)}</li>`).join("")}</ol></div>
   <div><div class="lab">Top group chats</div><ol>${groups.slice(0,5).map((p,i)=>`<li><span>${i+1}</span>${esc(p.label)}</li>`).join("")}</ol></div>
  </div>
  <div class="grid r" style="--d:2">
   <div><div class="lab">Messages</div><div class="big">${fmt(T.messages)}</div></div>
   <div><div class="lab">Top emoji</div><div class="big" style="letter-spacing:.05em">${D.emoji_me.slice(0,3).map(([e])=>emo(e)).join("")}</div></div>
   <div><div class="lab">Longest streak</div><div class="big">${st.days} days</div><div class="sm">with ${esc(first(st.name))}</div></div>
   <div><div class="lab">Funniest</div><div class="big fit">${esc(first(fc[0].name))}</div><div class="sm">${fmt(fc[0].n)} hahas</div></div>
  </div>
 </div>${foot("Jan 1 – "+dateFmt(D.range_end))}`,"--gx:90%;--gy:-50cqw");

TABLES=[
  table("Top people",["Person","You sent","They sent","Total"],people.map(d=>[d.label,d.sent,d.received,d.sent+d.received])),
  table("Top group chats",["Group","Members","You sent","Others sent","Total"],groups.map(d=>[d.label,d.members,d.sent,d.received,d.sent+d.received])),
  table("By month",["Month","You sent","They sent"],D.by_month.map((d,i)=>[MONTHS[i],d.sent,d.received])),
  table("By weekday",["Day","You sent","They sent"],D.by_weekday.map((d,i)=>[WD[i],d.sent,d.received])),
  table("By hour",["Hour","You sent","They sent"],D.by_hour.map((d,h)=>[HR(h),d.sent,d.received])),
  table("Latest-night texters (midnight–5am)",["Person","Messages","% of theirs"],D.night.map(r=>[nm(r.name),r.n,r.share+"%"])),
  table("Streaks",["Person","Days","From","To"],D.streaks.map(r=>[nm(r.name),r.days,r.from,r.to])),
  table("Reply time (1:1, gaps ≤ 12h)",["","Median","Mean","Replies"],[["You",dur(R.mine_median_s).join(" "),dur(R.mine_mean_s).join(" "),R.n_mine],["Them",dur(R.theirs_median_s).join(" "),dur(R.theirs_mean_s).join(" "),R.n_theirs]]),
  table("Emoji you sent",["Emoji","Count"],D.emoji_me.map(([e,n])=>[emo(e),n])),
  table("Emoji sent to you",["Emoji","Count"],D.emoji_them.map(([e,n])=>[emo(e),n])),
  table("Tapbacks given",["Tapback","Count"],D.tap_me),
  table("Tapbacks received",["Tapback","Count"],D.tap_them),
  table("Left on read",["Person","Times","% of their messages"],D.left_on_read.map(r=>[nm(r.name),r.n,r.rate+"%"])),
  table("Funniest people (by count)",["Person","Hahas","Per 100 of their msgs"],H.funny_count.map(r=>[nm(r.name),r.n,r.rate])),
  table("Funniest people (by rate, ≥50 msgs)",["Person","Hahas","Per 100 of their msgs"],H.funny_rate.map(r=>[nm(r.name),r.n,r.rate])),
  table("Biggest fans (by count)",["Person","Hahas","Per 100 of your msgs they saw"],H.fans_count.map(r=>[nm(r.name),r.n,r.rate])),
  table("Biggest fans (by rate, ≥50 msgs)",["Person","Hahas","Per 100 of your msgs they saw"],H.fans_rate.map(r=>[nm(r.name),r.n,r.rate])),
].join("")+`<p style="margin-top:24px;color:#888;font-size:12px">Generated ${esc(D.generated)}. Tapbacks are not counted as messages. ${fmt(H.edges)} haha reactions were linked to messages (${fmt(H.unlinked)} couldn't be).</p>`;
}

// ===== group deck: one group chat, every member (including you) =====
function groupDeck(){
const M=G.members.map(d=>({...d,label:nm(d.name)}));
const posters=M.filter(d=>d.n>0), top=posters[0];
const GH=G.haha, gfc=GH.funny_count, gfa=GH.fans_count, gst=G.streak, gng=G.night[0], RP=G.reply.people;
const gName=G.name.split(", ").map(nm).join(", ");  // unnamed groups are labeled by members
const nameSize=gName.length<=12?17:gName.length<=22?12:9;
const durTxt=s=>dur(s).join(" ");
const tapTotal=G.tapbacks_total;
const who=p=>esc(first(p));
const mins=m=>m<1?"under a minute":m<90?`${m} minute${m===1?"":"s"}`:`${(m/60).toFixed(1)} hours`;
const mono=G.monologues[0], MT=G.multi_texters, LEN=G.lengths, LM=G.longest_msg, FIL=G.filler, HY=G.hype;
const SE=G.sig_emoji, SW=G.sig_words, swTop=[...SW].sort((a,b)=>b.n-a.n)[0];
const regs=`Only counts people with ${fmt(G.min_participation)}+ messages.`;

add("violet",`<div class="body">
  <div class="kicker r">iMessage Wrapped ${D.year}</div>
  <div class="h r" style="--d:1;font-size:${nameSize}cqw;line-height:.9;overflow-wrap:anywhere">${esc(gName)}</div>
  <div class="h r" style="--d:2;font-size:8.5cqw;margin-top:4cqw">The group chat's year in <em>texts</em>.</div>
  <p class="p r" style="--d:3">${fmt(T.messages)} messages from ${fmt(G.posters)} people. Let's get into it.</p>
 </div>${foot("Jan 1 – "+dateFmt(D.range_end))}`,"--gx:85%;--gy:-25cqw");

add("navy",`<div class="body">
  <div class="kicker r">The grand total</div>
  <div class="mega r fit" style="--d:1">${fmt(T.messages)}</div>
  <div class="h r" style="--d:2">messages, or about <em>${fmt(Math.round(T.messages/days))}</em> a day.</div>
  <div class="duo r" style="--d:3;margin-top:3cqw">
   <div class="tile"><div class="n">${fmt(G.posters)}</div><div class="l">people talking</div></div>
   <div class="tile"><div class="n">${fmt(G.active_days)}</div><div class="l">of ${fmt(days)} days with at least one message</div></div>
  </div>
 </div>${foot("The whole chat")}`);

add("plum",`<div class="body" style="gap:3.2cqw">
  <div class="kicker r">Most talkative</div>
  <div class="h r fit" style="--d:1;font-size:13cqw">${esc(top.label)}</div>
  <p class="p r" style="--d:1"><b>${fmt(top.n)}</b> messages, ${top.share}% of the whole chat.</p>
  ${hbars(posters.slice(0,6),{single:"acc",big:true})}
 </div>${foot("Who talks the most")}`,"--gx:10%;--gy:-45cqw");

if(mono&&mono.n>=3) add("forest",`<div class="body">
  <div class="kicker r">The Monologue Award 🎤</div>
  <div class="mega r" style="--d:1;font-size:40cqw">${mono.n}</div>
  <div class="h r" style="--d:2">texts in a row from <em>${who(mono.name)}</em>, and nobody said a word.</div>
  <p class="p r" style="--d:3">${dateFmt(mono.date)}, over ${mins(mono.minutes)}.</p>
  ${MT.length?`<div class="kicker r" style="--d:4;margin-top:2cqw;color:var(--ink2)">Most likely to send 3+ in a row</div>
  <div class="r" style="--d:5">${rank(MT.slice(0,3),r=>`<b>${fmt(r.n)}</b> times`,{d0:5})}</div>`:""}
 </div>${foot("Monologues")}`,"--gx:80%;--gy:-50cqw");

if(LEN.length>=2) add("navy",`<div class="body" style="gap:3.4cqw">
  <div class="kicker r">Essayist vs. one-worder ✍️</div>
  <div class="duo r" style="--d:1">
   <div class="tile"><div class="n fit" style="font-size:8cqw">${who(LEN[0].name)}</div><div class="l">the essayist: <b>${LEN[0].avg_words}</b> words a text</div></div>
   <div class="tile"><div class="n fit" style="font-size:8cqw">${who(LEN.at(-1).name)}</div><div class="l">the one-worder: <b>${LEN.at(-1).avg_words}</b> words a text</div></div>
  </div>
  ${LM?`<div class="kicker r" style="--d:2;margin-top:3cqw">Longest text of the year</div>
  <div class="bub r" style="--d:3"><div class="who"><span>${esc(nm(LM.name))} · <b>${fmt(LM.words)}</b> words · ${dateFmt(LM.date)}</span></div><div class="msg">${esc(LM.text)}</div></div>`:""}
  <p class="p r" style="--d:4;font-size:3.6cqw">Average words per text. ${regs}</p>
 </div>${foot("Message length")}`,"--gx:20%;--gy:-40cqw");

// only worth a slide when someone really leans on bare k/ok/lol; the Data table always has it
if(FIL.length&&FIL[0].n>=25) add("violet",`<div class="body">
  <div class="kicker r">k. lol. ok.</div>
  <div class="h r" style="--d:1;font-size:12cqw"><em>${who(FIL[0].name)}</em> sent <em>${fmt(FIL[0].n)}</em> texts that said nothing else.</div>
  <p class="p r" style="--d:2">The mix: ${["lol","ok","k"].filter(k=>FIL[0][k]).map(k=>`<b>${fmt(FIL[0][k])}</b> ${k}`).join(", ")}. That's ${FIL[0].rate}% of their texts.</p>
  <div class="r" style="--d:3;margin-top:1cqw">${rank(FIL.slice(1,5),r=>`<b>${fmt(r.n)}</b>`,{start:2,d0:3})}</div>
 </div>${foot("Minimal effort")}`,"--gx:60%;--gy:85cqh");

add("violet",`<div class="body">
  <div class="kicker r">Peak season</div>
  <div class="h r" style="--d:1;font-size:14cqw"><em>${MONTHS[bm]}</em><br>was the chat's month.</div>
  <p class="p r" style="--d:2"><b>${fmt(mb[bm])}</b> messages. The busiest single day was <b>${dateFmt(T.busiest_day[0])}</b>, with <b>${fmt(T.busiest_day[1])}</b>.</p>
  <div class="r" style="--d:3;margin-top:2cqw">${months()}</div>
 </div>${foot("By month")}`,"--gx:15%");

add("navy",`<div class="body">
  <div class="kicker r">Prime time</div>
  <div class="h r" style="--d:1"><em>${WD[pr]}s</em> around <em>${HR(ph)}</em>.</div>
  <p class="p r" style="--d:2">${primeLine("That's when the chat never stops.")}</p>
  <div class="r" style="--d:3;margin-top:2cqw">${heat()}</div>
  <div class="legend r" style="--d:4;align-items:center;gap:1.6cqw">Quiet ${[.06,.25,.5,.75,1].map(o=>`<i style="background:var(--acc);opacity:${o};margin:0"></i>`).join("")} Busy</div>
 </div>${foot("When it's busy")}`,"--gx:75%;--gy:95cqh");

if(gng) add("night",`<div class="body">
  <div class="kicker r">Latest-night texter 🌙</div>
  <div class="h r fit" style="--d:1;font-size:13cqw">${esc(nm(gng.name))}</div>
  <p class="p r" style="--d:2">sent <b>${fmt(gng.n)}</b> messages to the chat between midnight and 5am. That's ${gng.share}% of their messages.</p>
  <div class="r" style="--d:3;margin-top:1cqw">${rank(G.night.slice(1),r=>`<b>${fmt(r.n)}</b>`,{start:2,d0:3})}</div>
 </div>${foot("After midnight")}`,"--gx:85%;--gy:-55cqw");

add("ember",`<div class="body">
  <div class="kicker r">Longest streak 🔥</div>
  <div class="mega r" style="--d:1;font-size:44cqw">${gst.days}</div>
  <div class="h r" style="--d:2">days in a row without the chat going <em>quiet</em>.</div>
  <p class="p r" style="--d:3">${dateFmt(gst.from)} through ${dateFmt(gst.to)}: somebody said something every single day.</p>
 </div>${foot("Daily streak")}`,"--gx:50%;--gy:-65cqw");

if(RP.length) add("forest",`<div class="body">
  <div class="kicker r">Reply speed ⏱</div>
  <div class="h r" style="--d:1;font-size:13cqw"><em>${esc(first(RP[0].name))}</em> is always on.</div>
  <div class="r" style="--d:2;margin-top:1cqw">${rank(RP.slice(0,5),r=>`<b>${durTxt(r.median_s)}</b>`,{d0:2})}</div>
  <p class="p r" style="--d:7">Typical time from someone else's message to their next one. Gaps longer than 12 hours don't count. ${regs}${RP.length>5?` Taking their time: <b>${esc(nm(RP[RP.length-1].name))}</b>, at ${durTxt(RP[RP.length-1].median_s)}.`:""}</p>
 </div>${foot("Reply time")}`,"--gx:15%;--gy:75cqh");

if(G.emoji.length) add("plum",`<div class="body" style="gap:3cqw">
  <div class="kicker r">The chat's emoji of the year</div>
  <div class="emo-hero r" style="--d:1;font-size:30cqw">${emo(G.emoji[0][0])}</div>
  <p class="p r" style="--d:2;text-align:center">Sent <b>${fmt(G.emoji[0][1])}</b> times.</p>
  <div class="emo-row r" style="--d:3">${G.emoji.slice(1,6).map(([e,n])=>`<div><span>${emo(e)}</span><small>${fmt(n)}</small></div>`).join("")}</div>
  ${SE.length?`<div class="kicker r" style="--d:4;margin-top:2cqw;color:var(--ink2)">Signature emoji, vs. everyone else</div>
  <div class="r" style="--d:5">${rank(SE.slice(0,4),r=>`<b>${emo(r.token)}</b> ${fmt(r.n)}×`,{d0:5})}</div>`:""}
 </div>${foot("Top emoji")}`,"--gx:50%;--gy:5cqh");

if(SW.length) add("night",`<div class="body">
  <div class="kicker r">Signature words 🗣</div>
  <div class="h r" style="--d:1;font-size:12cqw">Nobody says <em>“${esc(swTop.token)}”</em> like ${who(swTop.name)}.</div>
  <div class="r" style="--d:2;margin-top:1cqw">${rank(SW.slice(0,6),r=>`<b>“${esc(r.token)}”</b> ${fmt(r.n)}×`,{d0:2})}</div>
  <p class="p r" style="--d:8">The word each person uses far more often than the rest of the chat does.</p>
 </div>${foot("Signature words")}`,"--gx:20%;--gy:-50cqw");

if(tapTotal) add("violet",`<div class="body" style="gap:3.4cqw">
  <div class="kicker r">Tapbacks</div>
  <div class="h r" style="--d:1"><em>${fmt(tapTotal)}</em> tapbacks, all year.</div>
  ${hbars(G.tapbacks.slice(0,4).map(([k,n])=>({label:k,n})),{single:"acc",d0:2})}
  <div class="kicker r" style="--d:6;color:var(--ink2);margin-top:2cqw">Most reactive</div>
  <div class="r" style="--d:7">${rank(G.tap_givers.slice(0,3),r=>`<b>${fmt(r.n)}</b>`,{d0:7})}</div>
 </div>${foot("Reactions")}`,"--gx:80%;--gy:-40cqw");

const STK=G.stickers, SQ=STK?STK.queen[0]:null;
const kinds=r=>[[r.genmoji,"Genmoji"],[r.photo,"cut from photos"],[r.other,"from sticker packs"]].filter(([n])=>n).map(([n,l])=>`<b>${fmt(n)}</b> ${l}`);
if(SQ&&SQ.n>=5) add("plum",`<div class="body" style="gap:2.8cqw">
  <div class="kicker r">Sticker queen 👑</div>
  <div class="h r" style="--d:1;font-size:13cqw"><em>${who(SQ.name)}</em> rules the stickers.</div>
  <p class="p r" style="--d:2"><b>${fmt(SQ.n)}</b> stickers this year${kinds(SQ).length>1?`: ${kinds(SQ).join(" and ")}`:""}. That's ${pct(SQ.n,STK.total)}% of every sticker in the chat.</p>
  ${STK.queen.length>1?`<div class="r" style="--d:3">${rank(STK.queen.slice(1,4),r=>`<b>${fmt(r.n)}</b>`,{start:2,d0:3})}</div>`:""}
  ${STK.reused.length?`<div class="kicker r" style="--d:6;margin-top:1cqw;color:var(--ink2)">Most reused stickers</div>
  <div class="stk-row r" style="--d:7">${STK.reused.map(r=>`<div>${r.image?`<img src="${r.image}" alt="${esc(r.name||"Sticker")}">`:`<span class="ph">✨</span>`}<b>${fmt(r.n)}×</b>${r.name?`<small>${esc(r.name)}</small>`:""}</div>`).join("")}</div>`:""}
 </div>${foot("Stickers")}`,"--gx:70%;--gy:-45cqw");

if(HY.length) add("ember",`<div class="body" style="gap:3.4cqw">
  <div class="kicker r">Hype person 📢</div>
  <div class="h r" style="--d:1;font-size:12cqw;text-transform:uppercase"><em>${who(HY[0].name)}</em> is always hyped!!!</div>
  <div class="duo r" style="--d:2">
   <div class="tile"><div class="n">${fmt(HY[0].bang3)}</div><div class="l">texts with !!!</div></div>
   <div class="tile"><div class="n">${fmt(HY[0].caps)}</div><div class="l">texts in ALL CAPS</div></div>
  </div>
  <p class="p r" style="--d:3">That's ${HY[0].rate}% of their texts, plus <b>${fmt(HY[0].bangs)}</b> exclamation points all year. ${regs}</p>
  ${HY.length>1?`<div class="r" style="--d:4">${rank(HY.slice(1,4),r=>`<b>${r.rate}%</b>`,{start:2,d0:4})}</div>`:""}
 </div>${foot("Hype")}`,"--gx:30%;--gy:-55cqw");

if(gfc.length) add("ember",`<div class="body" style="gap:4.2cqw">
  <div class="kicker r">The Haha Awards 😂</div>
  <div class="h r" style="--d:1">The <em>funniest</em> people in the chat.</div>
  ${gfc.slice(0,3).map((r,i)=>`<div class="bub r" style="--d:${i+2}"><div class="who"><span>#${i+1} &nbsp;${esc(nm(r.name))} · <b>${fmt(r.n)}</b> hahas</span></div>
    ${r.line?`<div class="msg">${esc(r.line)}<span class="ha">😂</span></div>`:""}</div>`).join("")}
  <p class="p r" style="--d:6">Counted from everyone's haha and 😂 reactions. ${GH.funny_rate[0]?`Best hit rate: <b>${esc(nm(GH.funny_rate[0].name))}</b>, with ${GH.funny_rate[0].rate.toFixed(1)} hahas per 100 messages.`:""}</p>
 </div>${foot("Funniest people")}`,"--gx:15%;--gy:-50cqw");

if(gfa.length) add("plum",`<div class="body">
  <div class="kicker r">The Haha Awards 😂</div>
  <div class="h r" style="--d:1;font-size:13cqw">The easiest <em>crowd</em>.</div>
  <p class="p r" style="--d:2">Who handed out the most hahas.</p>
  <div class="r" style="--d:3">${rank(gfa,r=>`<b>${fmt(r.n)}</b> hahas`,{d0:3})}</div>
  <p class="p r" style="--d:8">${GH.fans_rate[0]?`Laughs the most per message: <b>${esc(nm(GH.fans_rate[0].name))}</b>, at ${GH.fans_rate[0].rate.toFixed(1)}% of everyone else's texts.`:""}</p>
 </div>${foot("Biggest laughers")}`,"--gx:85%;--gy:80cqh");

add("lime",`<div class="body" style="gap:7cqw">
  <div class="h title r" style="font-size:${Math.min(nameSize,15)}cqw;overflow-wrap:anywhere">${esc(gName)}<br>in ${D.year}.</div>
  <div class="grid r" style="--d:1">
   <div><div class="lab">Top talkers</div><ol>${posters.slice(0,5).map((p,i)=>`<li><span>${i+1}</span>${esc(p.label)}</li>`).join("")}</ol></div>
   <div><div class="lab">Funniest</div><ol>${gfc.length?gfc.slice(0,5).map((p,i)=>`<li><span>${i+1}</span>${esc(nm(p.name))}</li>`).join(""):"<li>–</li>"}</ol></div>
  </div>
  <div class="grid r" style="--d:2">
   <div><div class="lab">Messages</div><div class="big">${fmt(T.messages)}</div></div>
   <div><div class="lab">Top emoji</div><div class="big" style="letter-spacing:.05em">${G.emoji.length?G.emoji.slice(0,3).map(([e])=>emo(e)).join(""):"–"}</div></div>
   <div><div class="lab">Longest streak</div><div class="big">${gst.days} days</div></div>
   <div><div class="lab">Fastest replier</div><div class="big fit">${RP.length?esc(first(RP[0].name)):"–"}</div>${RP.length?`<div class="sm">${durTxt(RP[0].median_s)}</div>`:""}</div>
  </div>
 </div>${foot("Jan 1 – "+dateFmt(D.range_end))}`,"--gx:90%;--gy:-50cqw");

TABLES=[
  table("Members",["Person","Messages","Share","First message"],M.map(d=>[d.label,d.n,d.share+"%",d.first??"–"])),
  table("By month",["Month","Messages"],D.by_month.map((d,i)=>[MONTHS[i],d.n])),
  table("By weekday",["Day","Messages"],D.by_weekday.map((d,i)=>[WD[i],d.n])),
  table("By hour",["Hour","Messages"],D.by_hour.map((d,h)=>[HR(h),d.n])),
  table("Latest-night texters (midnight–5am)",["Person","Messages","% of theirs"],G.night.map(r=>[nm(r.name),r.n,r.share+"%"])),
  table("Longest streak",["Days","From","To"],[[gst.days,gst.from,gst.to]]),
  table(`Reply time (gaps ≤ 12h, ${fmt(G.min_participation)}+ messages)`,["Person","Median","Replies"],[["Whole chat",durTxt(G.reply.median_s),""],...RP.map(r=>[nm(r.name),durTxt(r.median_s),r.n])]),
  table("Emoji",["Emoji","Count"],G.emoji.map(([e,n])=>[emo(e),n])),
  table("Most-used emoji per person",["Person","Emoji","Count"],G.emoji_by.map(r=>[nm(r.name),emo(r.emoji),r.n])),
  table("Signature emoji (vs. the rest of the chat)",["Person","Emoji","Their uses","Everyone else's"],SE.map(r=>[nm(r.name),emo(r.token),r.n,r.others])),
  table("Signature words (vs. the rest of the chat)",["Person","Word","Their uses","Everyone else's"],SW.map(r=>[nm(r.name),r.token,r.n,r.others])),
  table("Longest monologues (no reply, pauses ≤ 2h)",["Person","Texts in a row","Date","Minutes"],G.monologues.map(r=>[nm(r.name),r.n,r.date,r.minutes])),
  table("Most 3+ in a row",["Person","Times","Per 100 of their msgs"],MT.map(r=>[nm(r.name),r.n,r.rate])),
  table(`Message length (${fmt(G.min_participation)}+ messages)`,["Person","Avg words","Texts"],LEN.map(r=>[nm(r.name),r.avg_words,r.n])),
  table("Longest text",["Person","Words","Date"],LM?[[nm(LM.name),LM.words,LM.date]]:[]),
  table("k / ok / lol (the whole text)",["Person","Total","lol","ok","k","% of texts"],FIL.map(r=>[nm(r.name),r.n,r.lol,r.ok,r.k,r.rate+"%"])),
  ...(STK?[table("Stickers sent",["Person","Total","Genmoji","From photos","Other"],STK.queen.map(r=>[nm(r.name),r.n,r.genmoji,r.photo,r.other])),
           table("Most reused stickers",["Sticker","Uses"],STK.reused.map(r=>[r.name||"(photo sticker)",r.n]))]:[]),
  table(`Hype (texts with !!! or ALL CAPS, ${fmt(G.min_participation)}+ messages)`,["Person","% of texts","!!!","ALL CAPS","Total !"],HY.map(r=>[nm(r.name),r.rate+"%",r.bang3,r.caps,r.bangs])),
  table("Tapbacks",["Tapback","Count"],G.tapbacks),
  table("Most reactive",["Person","Tapbacks given"],G.tap_givers.map(r=>[nm(r.name),r.n])),
  table("Funniest (by count)",["Person","Hahas","Per 100 of their msgs"],gfc.map(r=>[nm(r.name),r.n,r.rate])),
  table(`Funniest (by rate, ${fmt(G.min_participation)}+ messages)`,["Person","Hahas","Per 100 of their msgs"],GH.funny_rate.map(r=>[nm(r.name),r.n,r.rate])),
  table("Biggest laughers (by count)",["Person","Hahas given","Per 100 of others' msgs"],gfa.map(r=>[nm(r.name),r.n,r.rate])),
  table(`Biggest laughers (by rate, ${fmt(G.min_participation)}+ messages)`,["Person","Hahas given","Per 100 of others' msgs"],GH.fans_rate.map(r=>[nm(r.name),r.n,r.rate])),
].join("")+`<p style="margin-top:24px;color:#888;font-size:12px">${esc(gName)} · generated ${esc(D.generated)}. Tapbacks are not counted as messages. ${fmt(GH.edges-GH.unlinked)} haha reactions were linked to messages (${fmt(GH.unlinked)} couldn't be).</p>`;
}

if(GROUP) groupDeck(); else personalDeck();

// ---------- mount ----------
const params=new URLSearchParams(location.search);
["sat","sab","sal","sar"].forEach(k=>params.has(k)&&document.documentElement.style.setProperty("--"+k,params.get(k)+"px"));
const exportN=params.has("export")?Math.max(0,Math.min(S.length-1,parseInt(params.get("export"))-1)):null;
if(exportN!==null) document.documentElement.classList.add("export");
$("#slides").innerHTML=S.map((s,i)=>{const t=THEMES[s.theme];
  return `<section class="slide${t.light?" sum":""}" aria-label="Slide ${i+1} of ${S.length}" style="--bg:${t.bg};--glow:${t.glow};--acc:${t.acc};${t.fg?`--fg:${t.fg};`:""}${s.extra}">${s.html}</section>`;}).join("");
$("#prog").innerHTML=S.map(()=>"<i></i>").join("");
const slides=[...document.querySelectorAll(".slide")], bars=[...document.querySelectorAll("#prog i")];

function fitBody(slide){ // scale a slide's content down if it is taller than the space between the paddings
  const b=slide.querySelector(".body"); if(!b) return;
  b.style.zoom=1; b.style.justifyContent="flex-start";
  let z=1; while(b.scrollHeight>b.clientHeight+1&&z>.6){z-=.02;b.style.zoom=z;}
  b.style.justifyContent="";
}
function fit(root){ // shrink single-line headlines until they fit the column
  root.querySelectorAll(".fit").forEach(el=>{
    if(!el.dataset.fs) el.dataset.fs=parseFloat(el.style.fontSize)||(parseFloat(getComputedStyle(el).fontSize)/$("#story").clientWidth*100);
    let s=+el.dataset.fs; const w=el.parentElement.clientWidth; el.style.fontSize=s+"cqw";
    while(el.scrollWidth>w+1&&s>4){s-=.25;el.style.fontSize=s+"cqw";}});
  fitBody(root);
}
let cur=-1;
function show(i){i=Math.max(0,Math.min(S.length-1,i)); if(i===cur) return; cur=i;
  slides.forEach((s,k)=>s.classList.toggle("active",k===i));
  bars.forEach((b,k)=>b.className=k<=i?"done":"");
  const t=THEMES[S[i].theme];
  $("#stage").style.setProperty("--stage",t.bg); $("#story").classList.toggle("light",!!t.light);
  document.querySelector('meta[name=theme-color]').content=t.bg;
  $("#hint").style.opacity=i===0?1:0;
  fit(slides[i]);
  if(exportN===null) history.replaceState(null,"","#"+(i+1));
}
show(exportN ?? (parseInt(location.hash.slice(1))-1||0));
document.fonts.ready.then(()=>{fit(slides[cur]);document.documentElement.dataset.ready=1;});
addEventListener("resize",()=>fit(slides[cur]));

$("#story").addEventListener("click",e=>{if(e.target.closest("button"))return;
  const r=e.currentTarget.getBoundingClientRect(); show(cur+((e.clientX-r.left)<r.width*.3?-1:1));});
addEventListener("keydown",e=>{if($("#data").classList.contains("open")){if(e.key==="Escape")$("#data").classList.remove("open");return}
  if(["ArrowRight"," ","PageDown"].includes(e.key)){e.preventDefault();show(cur+1)} if(["ArrowLeft","PageUp"].includes(e.key))show(cur-1);
  if(e.key==="Home")show(0); if(e.key==="End")show(S.length-1);});

// hover tooltips (mouse only, since taps navigate)
const tip=$("#tip");
document.addEventListener("pointermove",e=>{if(e.pointerType!=="mouse")return;const t=e.target.closest("[data-tip]");
  if(!t){tip.style.opacity=0;return}tip.textContent=t.dataset.tip;tip.style.opacity=1;
  const w=tip.offsetWidth;tip.style.left=Math.min(e.clientX+14,innerWidth-w-8)+"px";tip.style.top=(e.clientY+16)+"px";});

// data tables
function table(title,head,rows){return `<h3>${title}</h3><table><tr>${head.map((h,i)=>`<th class="${i?"n":""}">${h}</th>`).join("")}</tr>${rows.map(r=>`<tr>${r.map((c,i)=>`<td class="${i?"n":""}">${typeof c==="number"?fmt(c):esc(c)}</td>`).join("")}</tr>`).join("")}</table>`;}
$("#dataBody").innerHTML=TABLES;
$("#dataBtn").onclick=e=>{e.stopPropagation();$("#data").classList.add("open")};
$("#dataX").onclick=()=>$("#data").classList.remove("open");
window.__slideCount=S.length;
</script></body></html>"""

def render(json_path, html_path):
    data = json.load(open(json_path))
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = f"{data['year']} iMessage Wrapped"
    if data.get("mode") == "group":
        title += f" - {data['group']['name']}"
    html = (TEMPLATE.replace("__TITLE__", html_escape(title))
            .replace("__DATA__", payload).replace("__YEAR__", str(data["year"]))
            .replace("__FONT_LATIN__", _font("BricolageGrotesque-latin.woff2"))
            .replace("__FONT_EXT__", _font("BricolageGrotesque-latin-ext.woff2")))
    with open(html_path, "w") as f:
        f.write(html)
    print(f"wrote {html_path}", file=sys.stderr)

if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "wrapped_2026.json",
           sys.argv[2] if len(sys.argv) > 2 else "wrapped_2026.html")
