import json
D=json.load(open("data.json",encoding="utf-8"))
FALLBACK=json.dumps(D,ensure_ascii=False)

HTML = r'''<!DOCTYPE html>
<html lang="zh-Hant"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NHR 馬達節能監控平台 · 名間第一加壓站</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root{
 --bg:#08152c;--panel:linear-gradient(180deg,rgba(14,34,68,.55),rgba(8,21,44,.5));--solid:#0e2244;
 --border:#1f5b9c;--bdim:rgba(31,91,156,.5);--accent:#7cd4ff;--line:#41a6ff;
 --label:#cfe6ff;--text:#6fa8dc;--dim:#43689a;
 --ok:#22C55E;--warn:#F59E0B;--crit:#EF4444;--info:#22D3EE;--violet:#a78bfa;
 --mono:ui-monospace,'SF Mono',Menlo,Consolas,monospace;--sans:system-ui,-apple-system,'Segoe UI',sans-serif;
}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--label);font-family:var(--sans);line-height:1.6;
 background-image:linear-gradient(rgba(40,110,190,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(40,110,190,.06) 1px,transparent 1px);background-size:26px 26px}
.wrap{max-width:1200px;margin:0 auto;padding:16px 16px 64px;display:flex;flex-direction:column;gap:14px}
.top{display:flex;align-items:center;gap:12px;padding:12px 16px;background:rgba(8,18,38,.85);border:1px solid var(--border);border-radius:11px}
.logo{font-family:var(--mono);font-weight:800;font-size:22px;color:var(--crit);letter-spacing:1px}
.top .t1{font-size:15px;font-weight:700}.top .t2{font-size:11px;color:var(--text)}
.top .clk{margin-left:auto;text-align:right;font-family:var(--mono);font-size:12px;color:var(--text)}
.top .clk .t{font-size:18px;color:var(--label)}.live{color:var(--ok)}
.card{background:var(--panel);border:1px solid var(--bdim);border-radius:11px}
.ch{display:flex;align-items:baseline;gap:9px;padding:10px 14px;border-bottom:1px solid var(--bdim)}
.ch .n{font-family:var(--mono);font-size:11px;color:var(--accent);border:1px solid var(--border);border-radius:5px;padding:2px 7px}
.ch h2{font-family:var(--mono);font-size:14px;font-weight:700;margin:0;color:var(--label)}
.ch .sub{font-size:11px;color:var(--dim);margin-left:auto;text-align:right;max-width:50%}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
@media(max-width:820px){.kpis{grid-template-columns:repeat(2,1fr)}}
.kpi{padding:12px 14px}.kpi .l{font-size:11px;color:var(--label)}.kpi .e{font-size:8.5px;color:var(--dim);letter-spacing:.5px;text-transform:uppercase}
.kpi .v{font-family:var(--mono);font-size:25px;font-weight:700;margin-top:5px;line-height:1}.kpi .u{font-size:11px;color:var(--text);margin-left:2px}
.kpi .f{font-size:10px;color:var(--dim);margin-top:5px}
/* data tier badges */
.tag{font-family:var(--mono);font-size:9px;padding:1px 6px;border-radius:4px;white-space:nowrap;letter-spacing:.04em}
.tag-live{background:rgba(34,211,238,.16);color:var(--info)}
.tag-model{background:rgba(167,139,250,.16);color:var(--violet)}
.tag-gap{background:rgba(244,115,107,.13);color:var(--crit);border:1px dashed var(--crit)}
.legend{display:flex;gap:10px;flex-wrap:wrap;font-size:10.5px;color:var(--dim);padding:4px 2px}
.legend span{display:inline-flex;align-items:center;gap:5px}
/* solver */
.solver{display:grid;grid-template-columns:1fr 1.2fr;gap:18px;padding:16px}
@media(max-width:860px){.solver{grid-template-columns:1fr}}
.lbl{font-size:12px;font-weight:600;color:var(--label);margin:2px 0 4px}
.seg{display:flex;gap:6px;flex-wrap:wrap}
.seg button{font-family:var(--mono);font-size:11.5px;background:var(--solid);color:var(--text);border:1px solid var(--border);border-radius:7px;padding:6px 11px;cursor:pointer}
.seg button.on{background:var(--line);color:#04203f;border-color:var(--accent);font-weight:700}
.demand{font-family:var(--mono);font-size:38px;font-weight:700;color:var(--accent);line-height:1;margin-top:8px}
.demand .u{font-size:13px;color:var(--dim)}
input[type=range]{-webkit-appearance:none;width:100%;height:6px;border-radius:6px;margin:14px 0 4px;background:linear-gradient(90deg,#0e7c8a,var(--accent))}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:20px;height:20px;border-radius:50%;background:#fff;border:3px solid var(--accent);cursor:pointer}
.rl{display:flex;justify-content:space-between;font-family:var(--mono);font-size:10px;color:var(--dim)}
.tgl{display:flex;align-items:center;gap:8px;margin-top:12px;font-size:12px;color:var(--text);cursor:pointer}
.tgl .sw{width:36px;height:20px;border-radius:20px;background:var(--border);position:relative;transition:.2s}
.tgl .sw::after{content:"";position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff;transition:.2s}
.tgl.on .sw{background:#0e7c8a}.tgl.on .sw::after{left:18px;background:var(--accent)}
.opcmd{background:linear-gradient(150deg,rgba(124,212,255,.10),var(--solid));border:1px solid var(--border);border-radius:10px;padding:13px 15px}
.opcmd .l2{font-family:var(--mono);font-size:10px;color:var(--accent);letter-spacing:.12em;text-transform:uppercase}
.opcmd .big{font-size:15px;color:var(--label);font-weight:600;margin-top:5px;line-height:1.5}.opcmd .big b{color:var(--accent);font-family:var(--mono)}
.rgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:11px}
.rcell{background:var(--solid);border:1px solid var(--bdim);border-radius:9px;padding:10px}
.rcell .l{font-size:10px;color:var(--dim)}.rcell .v{font-family:var(--mono);font-size:20px;font-weight:700;margin-top:2px}
.bars{display:flex;flex-direction:column;gap:7px;margin-top:11px}
.bar{display:grid;grid-template-columns:70px 1fr 96px;align-items:center;gap:9px}
.bar .nm{font-family:var(--mono);font-size:12px;color:var(--text)}
.bar .tr{height:20px;background:#06182f;border:1px solid var(--bdim);border-radius:6px;overflow:hidden}
.bar .fl{height:100%;background:linear-gradient(90deg,#0e7c8a,var(--accent));transition:width .35s}
.bar.off .fl{background:var(--border)}.bar .mt{font-family:var(--mono);font-size:11px;color:var(--dim);text-align:right}
.bar.off .nm,.bar.off .mt{opacity:.45}
.reasons{margin-top:11px;font-size:11.5px;color:var(--text)}.reasons li{margin:3px 0}
.cmpbox{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center;margin-top:11px;background:var(--solid);border:1px dashed var(--border);border-radius:9px;padding:11px}
.cmpbox .h{font-size:10px;color:var(--dim)}.cmpbox .cfg{font-family:var(--mono);font-size:12px;color:var(--label)}.cmpbox .m{font-family:var(--mono);font-size:10.5px;color:var(--text)}
.cmpbox .ar{color:var(--accent);font-size:18px}.cmpbox .rec .cfg{color:var(--accent)}
.savepill{font-size:11.5px;color:var(--ok);background:rgba(34,197,94,.10);border:1px solid #2c6b53;border-radius:8px;padding:9px 11px;margin-top:9px}
.savepill.z{color:var(--warn);border-color:var(--warn);background:rgba(245,158,11,.08)}
.warnpill{font-size:11.5px;color:var(--warn);background:rgba(245,158,11,.08);border:1px solid var(--warn);border-radius:8px;padding:9px 11px;margin-top:9px}
/* pumps */
.pgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:14px}
@media(max-width:860px){.pgrid{grid-template-columns:repeat(2,1fr)}}
.pcard{background:var(--solid);border:1px solid var(--bdim);border-radius:10px;padding:12px;position:relative;overflow:hidden}
.pcard::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--info)}
.pcard.ok::before{background:var(--ok)}.pcard.warn::before{background:var(--warn)}.pcard.bad::before{background:var(--crit)}
.pcard .id{font-family:var(--mono);font-weight:700;font-size:14px;color:var(--label)}
.pcard .role{font-size:11px;color:var(--text);margin-top:2px}
.pcard .hz{font-family:var(--mono);font-size:22px;font-weight:700;color:var(--accent);margin-top:6px}.pcard .hz small{font-size:11px;color:var(--dim)}
.prow{display:flex;justify-content:space-between;font-size:11px;margin-top:4px;color:var(--text)}.prow b{font-family:var(--mono);color:var(--label)}
.pmeter{margin-top:8px;font-size:10.5px;color:var(--crit);display:flex;align-items:center;gap:5px}
/* gap cards */
.gaps{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:14px}
@media(max-width:860px){.gaps{grid-template-columns:repeat(2,1fr)}}
.gap{background:rgba(244,115,107,.06);border:1px dashed var(--crit);border-radius:10px;padding:12px}
.gap .t{font-family:var(--mono);font-size:12.5px;color:var(--crit);font-weight:700}
.gap .e{font-size:11px;color:var(--text);margin-top:5px}.gap .s{font-size:10px;color:var(--crit);margin-top:7px;font-family:var(--mono)}
/* charts/tables */
.chart{position:relative;height:300px;padding:12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:860px){.two{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:12px}th,td{padding:7px 10px;text-align:center;border-bottom:1px solid var(--bdim)}
th{font-family:var(--mono);font-size:10.5px;color:var(--accent);background:rgba(8,21,44,.4)}td{color:var(--text)}td b{color:var(--label);font-family:var(--mono)}th.l,td.l{text-align:left}
.dq{font-family:var(--mono);font-size:9.5px;padding:1px 6px;border-radius:4px}
.dq.actual{background:rgba(34,197,94,.14);color:var(--ok)}.dq.filled{background:rgba(245,158,11,.14);color:var(--warn)}
.dq.reference{background:rgba(34,211,238,.14);color:var(--info)}.dq.missing{background:rgba(244,115,107,.14);color:var(--crit)}.dq.abnormal{background:rgba(244,115,107,.14);color:var(--crit)}
.rule{padding:10px 12px;border-bottom:1px solid var(--bdim)}.rule .t{font-family:var(--mono);font-size:12px;color:var(--accent);font-weight:700}.rule .d{font-size:11.5px;color:var(--text);margin-top:3px}
.cav{display:flex;gap:9px;padding:9px 12px;font-size:11.5px}.cav .lv{font-family:var(--mono);font-size:9px;padding:1px 6px;border-radius:4px;height:fit-content}
.cav.bad .lv{background:rgba(244,115,107,.16);color:var(--crit)}.cav.warn .lv{background:rgba(245,158,11,.16);color:var(--warn)}.cav.info .lv{background:rgba(34,211,238,.16);color:var(--info)}
.cav .t{color:var(--label);font-weight:600}.cav .d{color:var(--text)}
.field{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid var(--bdim);font-size:12px;color:var(--text)}
.field input{font-family:var(--mono);width:96px;background:#06182f;border:1px solid var(--border);color:var(--accent);border-radius:6px;padding:6px 8px;text-align:right}
.foot{text-align:center;font-size:10.5px;color:var(--dim);font-family:var(--mono);padding:8px}
.banner{font-size:11px;color:var(--text);background:rgba(34,211,238,.06);border:1px solid var(--border);border-radius:9px;padding:9px 13px}
</style></head>
<body><div class="wrap">

<div class="top"><span class="logo">NHR</span>
 <div><div class="t1">名間第一加壓站 <span style="font-family:var(--mono);color:var(--accent);font-size:11px">WTP-MJ01</span></div>
 <div class="t2">台水第四區 · 南投營運所 · 4 泵 → 名間二配水池（300mm 主 / 400mm 輔）</div></div>
 <div class="clk"><div class="live" id="conn">● 連線中…</div><div class="t" id="clk">--:--:--</div><div>資料窗口 2025/03/21–07/10</div></div></div>

<div class="banner">📊 資料分層：<span class="tag tag-live">即時SCADA</span> 水位/壓力/各泵頻率·狀態 ·
 <span class="tag tag-model">模型推估</span> 由現場曲線推估之單泵性能 ·
 <span class="tag tag-gap">需取得</span> 單泵流量/電表/感測器(目前無)。本頁僅呈現真實資料格式內之數據。</div>

<div class="kpis" id="kpis"></div>

<!-- 01 SOLVER -->
<div class="card"><div class="ch"><span class="n">01</span><h2>操作員模式：情境 → 操作建議</h2>
 <span class="sub">選時段與需求水量，平台由 4 泵×40–60Hz 現場曲線窮舉最省組合，輸出一句可執行指令。</span></div>
 <div class="solver">
  <div>
   <div class="lbl">目前時段（台電計費）</div><div class="seg" id="touseg"></div>
   <div class="lbl" style="margin-top:12px">目前／預估需求水量</div>
   <div class="demand" id="dval">8,000<span class="u"> CMD/日</span></div>
   <input type="range" id="demand" min="0" max="14000" step="100" value="8000">
   <div class="rl"><span>0</span><span>7,000</span><span>14,000</span></div>
   <div class="seg" id="presets" style="margin-top:12px"></div>
   <div class="tgl" id="p1tgl"><div class="sw"></div><div>允許啟用 150HP P1（備用·已衰退）</div></div>
   <div class="lbl" style="margin-top:14px">目前實際運轉 <span class="tag tag-live">即時SCADA</span></div>
   <div id="curstate" style="display:flex;gap:6px;flex-wrap:wrap;margin-top:4px"></div>
  </div>
  <div>
   <div class="opcmd"><div class="l2">建議操作指令</div><div class="big" id="opcmd">—</div></div>
   <div class="rgrid">
    <div class="rcell"><div class="l">建議供水量</div><div class="v" style="color:var(--accent)" id="rq">0<span style="font-size:11px"> CMD</span></div></div>
    <div class="rcell"><div class="l">總用電功率</div><div class="v" id="rkw">0<span style="font-size:11px"> kW</span></div></div>
    <div class="rcell"><div class="l">單位電耗</div><div class="v" style="color:var(--warn)" id="rse">—</div></div></div>
   <div class="bars" id="bars"></div>
   <div id="warn"></div>
   <div class="cmpbox" id="cmpbox" style="display:none"></div><div id="savep"></div>
   <ul class="reasons" id="reasons"></ul>
  </div>
 </div></div>

<!-- PUMP STATUS -->
<div class="card"><div class="ch"><span class="n">·</span><h2>機組狀態</h2>
 <span class="sub">頻率/狀態為即時SCADA；性能為現場曲線推估；單泵實測需裝錶。</span></div>
 <div class="pgrid" id="pumps"></div></div>

<!-- DATA GAPS -->
<div class="card"><div class="ch"><span class="n">!</span><h2>資料缺口（需取得的數據）</h2>
 <span class="sub">下列數據目前無來源，無法上前端；裝設後平台自動點亮單機實測診斷。</span></div>
 <div class="gaps" id="gaps"></div></div>

<!-- 02 CURVE -->
<div class="card"><div class="ch"><span class="n">02</span><h2>泵浦效能曲線檢視器</h2><span class="sub">出廠 vs 現場：H–Q / BHP / EFF，可切 4 台。</span></div>
 <div style="padding:0 14px"><div class="seg" id="pumpseg" style="margin-top:12px"></div></div>
 <div class="chart" style="height:340px"><canvas id="curveC"></canvas></div></div>

<!-- 03 CROSSOVER -->
<div class="card"><div class="ch"><span class="n">03</span><h2>同馬力效率對比與交叉點</h2><span class="sub">150HP@2,600、100HP@3,400 CMD 出現效率交叉。</span></div>
 <div class="two" style="padding:14px">
  <div class="card"><div class="ch"><h2 style="font-size:12px">150HP · P1 vs P2 現場效率</h2></div><div class="chart"><canvas id="c150"></canvas></div></div>
  <div class="card"><div class="ch"><h2 style="font-size:12px">100HP · P3 vs P4 現場效率</h2></div><div class="chart"><canvas id="c100"></canvas></div></div></div></div>

<!-- 04 TRENDS -->
<div class="card"><div class="ch"><span class="n">04</span><h2>每日趨勢與月度驗證</h2><span class="sub">5/5 15:30 起優化；模型與台電帳單高度吻合。</span></div>
 <div class="chart" style="height:240px"><canvas id="dailyC"></canvas></div>
 <div class="two" style="padding:0 14px 14px">
  <div class="card"><div class="ch"><h2 style="font-size:12px">月度單位電耗：實測 vs 模型</h2></div><div class="chart"><canvas id="monC"></canvas></div></div>
  <div class="card"><div class="ch"><h2 style="font-size:12px">模型驗證</h2></div>
   <table><thead><tr><th class="l">情境</th><th class="l">配置</th><th>kW</th><th>kWh/m³</th></tr></thead><tbody id="valb"></tbody></table></div></div></div>

<!-- 05 TARIFF -->
<div class="card"><div class="ch"><span class="n">05</span><h2>電價與碳排計算器</h2><span class="sub">台電高壓三段式(114/10/1)；碳係數 114年度 0.467（產業 0.466）。</span></div>
 <div class="two" style="padding:14px">
  <div><div class="lbl">參數（夏月，可調）</div>
   <div class="field"><label>尖峰 16:00–22:00</label><input id="tp" type="number" step="0.01"></div>
   <div class="field"><label>半尖峰 09–16 & 22–24</label><input id="th" type="number" step="0.01"></div>
   <div class="field"><label>離峰 00–09</label><input id="to" type="number" step="0.01"></div>
   <div class="field"><label>碳係數 kgCO₂e/度</label><input id="tc" type="number" step="0.001"></div>
   <div class="lbl" style="margin-top:12px">月用電（度，預設 5 月台電帳單拆分示意）</div>
   <div class="field"><label>尖峰</label><input id="up" type="number" step="100"></div>
   <div class="field"><label>半尖峰</label><input id="uh" type="number" step="100"></div>
   <div class="field"><label>離峰</label><input id="uo" type="number" step="100"></div>
   <div class="field"><label>契約容量 瓩 × 223.6</label><input id="uc" type="number" step="10"></div></div>
  <div><div class="card" style="padding:14px"><div id="costout" style="font-family:var(--mono)"></div></div>
   <p style="font-size:10.5px;color:var(--dim);margin-top:8px">本站作業習慣「尖峰」(0730–1400+1700–2230)≠台電計費尖峰(僅16–22)。把日間用電對齊計費半尖峰可再降費。</p></div></div></div>

<!-- 06 RULES -->
<div class="card"><div class="ch"><span class="n">06</span><h2>操作規則與資料限制</h2></div>
 <div class="two" style="padding:0">
  <div><div id="rules"></div></div>
  <div style="border-left:1px solid var(--bdim)"><div id="cavs"></div></div></div></div>

<!-- SOURCES -->
<div class="card"><div class="ch"><span class="n">·</span><h2>資料來源與品質（治理）</h2><span class="sub">三層資料架構；逐段標 actual/filled/reference/missing。</span></div>
 <div style="padding:6px 14px 14px;overflow-x:auto"><table><thead><tr><th class="l">資料段</th><th class="l">來源</th><th>品質</th><th class="l">備註</th></tr></thead><tbody id="srcb"></tbody></table></div></div>

<div class="foot">資料管線：MySQL（量測+曲線+規則）→ <b style="color:var(--text)">api.php</b>（解析·計算·建議）→ 本頁 HTML 串接 ｜ 接上 PHP 後以伺服器資料覆蓋</div>
</div>

<script>
const FALLBACK = /*DATA_JSON*/;
const API='../php/api.php';
const $=s=>document.querySelector(s);
const fmt=(n,d=0)=>Number(n).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const COL={accent:'#7cd4ff',line:'#41a6ff',amber:'#F59E0B',ok:'#22C55E',crit:'#EF4444',violet:'#a78bfa',dim:'#6fa8dc',grid:'rgba(65,166,255,.18)'};
let DATA=FALLBACK, connected=false;

async function getJSON(action,extra=''){ const r=await fetch(`${API}?action=${action}${extra}`); if(!r.ok)throw 0; return r.json(); }

/* clock */
function tick(){const n=new Date(),p=x=>String(x).padStart(2,'0');$('#clk').textContent=`${p(n.getHours())}:${p(n.getMinutes())}:${p(n.getSeconds())}`;}
setInterval(tick,1000);tick();

/* ---- KPI ---- */
function renderKPI(){
 const m=DATA.monthly,apr=m[1],may=m[2],t=DATA.tariff;
 const seDrop=apr.se_tp-may.se_tp, annFlow=(m.reduce((a,b)=>a+b.flow,0)/3)*12, kwhSaved=seDrop*annFlow;
 const blended=t.peak*0.25+t.halfpeak*0.35+t.offpeak*0.40, costSaved=kwhSaved*blended, co2Saved=kwhSaved*t.co2/1000;
 const cards=[
  ['單位電耗 台電','UNIT ENERGY',may.se_tp.toFixed(3),'kWh/m³','var(--ok)','4月0.383→5月0.343'],
  ['模型預測·改善後','MODEL','0.400','kWh/m³','var(--accent)','vs基準0.444(−9.8%)'],
  ['5月台電用電','POWER',fmt(may.kwh_tp),'kWh','var(--label)','出水反增至'+fmt(may.flow)],
  ['節能率','SAVING',((apr.se_tp-may.se_tp)/apr.se_tp*100).toFixed(1),'%','var(--ok)','5月 vs 4月'],
  ['估計年省電費','EST. 估算',('$'+fmt(costSaved/1000)+'k'),'','var(--warn)','≈'+fmt(co2Saved)+' 噸CO₂/年·估算'],
 ];
 $('#kpis').innerHTML=cards.map(c=>`<div class="card kpi"><div class="l">${c[0]}</div><div class="e">${c[1]}</div>
  <div><span class="v" style="color:${c[4]}">${c[2]}</span><span class="u">${c[3]}</span></div><div class="f">${c[5]}</div></div>`).join('');
}

/* ---- SOLVER ---- */
const STATES={}; let allowP1=false, curTOU=2;
const TOU=[{k:'離峰',rk:'offpeak'},{k:'半尖峰',rk:'halfpeak'},{k:'尖峰',rk:'peak'}];
const TIERMAP={'離峰':5000,'半尖峰':10000,'尖峰':13300};
const curState={P1_150HP:null,P2_150HP:55,P3_100HP:57,P4_100HP:51};
function buildStates(){DATA.order.forEach(k=>{STATES[k]=DATA.field[k].map(p=>({hz:p.Hz,Q:p.Q,kW:p.kW,SE:p.SE}));});}
function tierOf(q){return q<=5000?'離峰':q<=10000?'半尖峰':'尖峰';}
function expectAt(k,hz){const a=STATES[k];let o=a[a.length-1];if(hz<=a[0].hz)o=a[0];else for(let i=0;i<a.length-1;i++){if(a[i].hz<=hz&&hz<=a[i+1].hz){const t=(hz-a[i].hz)/(a[i+1].hz-a[i].hz);o={hz,Q:a[i].Q+t*(a[i+1].Q-a[i].Q),kW:a[i].kW+t*(a[i+1].kW-a[i].kW)};break;}}return o;}
function solve(demand){
 if(demand<=0)return{sel:{},Q:0,kW:0,SE:null};
 const ps=DATA.order.filter(k=>allowP1||k!=='P1_150HP');
 const opts=ps.map(k=>[null,...STATES[k]]);let best=null;
 (function rec(i,Q,kW,pick){if(i===ps.length){if(Q>=demand){if(!best||kW<best.kW-1e-6||(Math.abs(kW-best.kW)<1e-6&&Q<best.Q))best={Q,kW,pick:pick.slice()};}return;}
  for(const s of opts[i]){pick.push(s);rec(i+1,Q+(s?s.Q:0),kW+(s?s.kW:0),pick);pick.pop();}})(0,0,0,[]);
 if(!best){let Q=0,kW=0,pick=[];ps.forEach(k=>{const s=STATES[k][STATES[k].length-1];pick.push(s);Q+=s.Q;kW+=s.kW;});best={Q,kW,pick,over:true};}
 const sel={};ps.forEach((k,i)=>{if(best.pick[i])sel[k]=best.pick[i];});
 return{sel,Q:best.Q,kW:best.kW,SE:best.Q>0?best.kW*24/best.Q:null,over:best.over};
}
function curCfg(){let Q=0,kW=0,any=false,sel={};DATA.order.forEach(k=>{const hz=curState[k];if(hz){any=true;const e=expectAt(k,hz);sel[k]={hz,Q:e.Q,kW:e.kW};Q+=e.Q;kW+=e.kW;}});return{Q,kW,SE:Q>0?kW*24/Q:null,sel,any};}
function renderSolve(){
 const demand=+$('#demand').value;$('#dval').innerHTML=fmt(demand)+'<span class="u"> CMD/日</span>';
 const r=solve(demand),on=Object.keys(r.sel).length,rate=DATA.tariff[TOU[curTOU].rk];
 $('#rq').innerHTML=fmt(r.Q)+'<span style="font-size:11px"> CMD</span>';
 $('#rkw').innerHTML=fmt(r.kW,1)+'<span style="font-size:11px"> kW</span>';
 $('#rse').textContent=r.SE?r.SE.toFixed(3):'—';
 $('#bars').innerHTML=DATA.order.map(k=>{const s=r.sel[k],q=s?s.Q:0,w=Math.min(100,q/6000*100);
  return `<div class="bar ${s?'':'off'}"><span class="nm">${DATA.meta[k].label.split(' ')[1]}</span>
   <div class="tr"><div class="fl" style="width:${w}%"></div></div><span class="mt">${s?s.hz+'Hz·'+fmt(q):'停機'}</span></div>`;}).join('');
 const list=DATA.order.filter(k=>r.sel[k]).map(k=>k.split('_')[0]+' <b>'+r.sel[k].hz+'Hz</b>').join(' ＋ ');
 const nf=(r.sel.P3_100HP&&TOU[curTOU].k==='離峰')?' <span class="tag tag-gap">P3夜間頻率待確認</span>':'';
 $('#opcmd').innerHTML = demand<=0?'請設定時段與需求水量。':
  `目前為〔${TOU[curTOU].k}〕時段（台電 <b>${rate.toFixed(2)}</b> 元/度）。建議運轉：${list}，預估 <b>${fmt(r.kW,1)}</b> kW、單位電耗 <b>${r.SE?r.SE.toFixed(3):'—'}</b> kWh/m³。${nf}`;
 const wp=$('#warn');
 if(r.over)wp.innerHTML='<div class="warnpill">⚠ 需求超過機組60Hz總供水能力，已顯示全機上限；實務需評估增設機組。</div>';
 else if(r.sel.P1_150HP)wp.innerHTML='<div class="warnpill">⚠ 此解動用備用且衰退的 P1，建議改以 P2＋100HP 滿足需求。</div>';
 else wp.innerHTML='';
 // compare current
 const c=curCfg();const cb=$('#cmpbox');
 if(c.any){cb.style.display='grid';
  cb.innerHTML=`<div><div class="h">目前操作</div><div class="cfg">${DATA.order.filter(k=>c.sel[k]).map(k=>k.split('_')[0]+'@'+c.sel[k].hz).join(' + ')||'全停'}</div><div class="m">${fmt(c.kW,1)} kW · ${fmt(c.Q)} CMD${c.SE?' · '+c.SE.toFixed(3):''}</div></div>
   <div class="ar">→</div><div class="rec"><div class="h">建議操作</div><div class="cfg">${DATA.order.filter(k=>r.sel[k]).map(k=>k.split('_')[0]+'@'+r.sel[k].hz).join(' + ')}</div><div class="m">${fmt(r.kW,1)} kW · ${fmt(r.Q)} CMD${r.SE?' · '+r.SE.toFixed(3):''}</div></div>`;
  const sp=$('#savep');
  if(c.Q<demand-50)sp.innerHTML=`<div class="savepill z">目前供水約 ${fmt(c.Q)} CMD 低於需求；請先確認足量。</div>`;
  else{const sv=c.kW-r.kW,pct=c.kW>0?sv/c.kW*100:0; sp.innerHTML=sv>0.5?`<div class="savepill">改採建議可省 ${fmt(sv,1)} kW（${pct.toFixed(1)}%）、SEC ${c.SE.toFixed(3)}→${r.SE.toFixed(3)}。</div>`:'<div class="savepill z">目前已接近或優於此建議，維持即可。</div>';}
 }else cb.style.display='none';
 // reasons
 const li=[];li.push(`目前〔${TOU[curTOU].k}〕，台電 ${rate.toFixed(2)} 元/度。`);
 li.push(`需求約 ${fmt(demand)} CMD（${tierOf(demand)}層級），需 ${on} 台。`);
 if(r.sel.P2_150HP&&!r.sel.P1_150HP)li.push('需求>2,600 CMD，150HP 選效率較佳的 P2、不啟用已衰退的 P1。');
 if(r.sel.P3_100HP&&r.sel.P4_100HP)li.push('100HP 雙機分流：P3 偏高流量、P4 偏低流量。');
 li.push('各泵頻率取「滿足供水下總軸功率最低」之點，避免無效做功。');
 $('#reasons').innerHTML=demand<=0?'':'<div style="font-size:10px;color:var(--dim);letter-spacing:.1em">為什麼這樣建議</div>'+li.map(x=>'<li>'+x+'</li>').join('');
}
function buildCur(){$('#curstate').innerHTML=DATA.order.map(k=>{const cur=curState[k];
 let o=`<option value="0"${!cur?' selected':''}>停機</option>`;for(let h=40;h<=60;h++)o+=`<option value="${h}"${cur===h?' selected':''}>${h}Hz</option>`;
 return `<select data-k="${k}" style="font-family:var(--mono);font-size:11px;background:#06182f;color:var(--accent);border:1px solid var(--border);border-radius:6px;padding:4px">${o}</select>`;}).join('');
 document.querySelectorAll('#curstate select').forEach(s=>s.onchange=()=>{curState[s.dataset.k]=+s.value||null;renderSolve();});}

/* ---- PUMP STATUS (live + model-estimate + gap) ---- */
function renderPumps(){
 $('#pumps').innerHTML=DATA.order.map(k=>{const m=DATA.meta[k];const run=k!=='P1_150HP';const hz=run?curState[k]:null;const e=run?expectAt(k,hz):null;
  return `<div class="pcard ${m.statusType}"><div class="id">${m.label}</div><div class="role">${m.role} · ${m.status}</div>
   <div class="hz">${run?hz:'—'}<small>${run?' Hz':' 備用'}</small> <span class="tag tag-live">即時</span></div>
   <div class="prow"><span>出水量 <span class="tag tag-model">推估</span></span><b>${e?fmt(e.Q)+' CMD':'—'}</b></div>
   <div class="prow"><span>用電 <span class="tag tag-model">推估</span></span><b>${e?fmt(e.kW,1)+' kW':'—'}</b></div>
   <div class="prow"><span>單位電耗 <span class="tag tag-model">推估</span></span><b>${e?(e.kW*24/e.Q).toFixed(3):'—'}</b></div>
   <div class="pmeter">🔒 單泵實測(流量/功率/軸溫/振動)：需裝錶</div></div>`;}).join('');
}
function renderGaps(){const g=[['單泵流量計','每台實際出水量、單機水力效率'],['單泵電表(功率)','每台實際用電、單機單位電耗'],['軸承溫度感測器','機械劣化早期預警'],['振動感測器','不平衡/軸承/空蝕偵測']];
 $('#gaps').innerHTML=g.map(x=>`<div class="gap"><div class="t">${x[0]}</div><div class="e">可啟用：${x[1]}</div><div class="s">狀態：需取得此數據</div></div>`).join('');}

/* ---- CHARTS ---- */
Chart.defaults.color=COL.dim;Chart.defaults.font.size=11;Chart.defaults.font.family="ui-monospace,monospace";
let curveC,c150,c100,dailyC,monC;
function drawCurve(k){const f=DATA.field[k],fac=DATA.factory[DATA.meta[k].factory];
 const ds=[{label:'現場H-Q',data:f.map(p=>({x:p.Q,y:p.H})),borderColor:COL.accent,yAxisID:'yH',pointRadius:1.5,tension:.3,borderWidth:2},
  {label:'出廠H-Q',data:fac.map(p=>({x:p.Q,y:p.H})),borderColor:COL.accent,borderDash:[5,4],yAxisID:'yH',pointRadius:0,borderWidth:1.2,tension:.3},
  {label:'現場EFF',data:f.map(p=>({x:p.Q,y:p.EFF})),borderColor:COL.amber,yAxisID:'yE',pointRadius:1.5,tension:.3,borderWidth:2},
  {label:'出廠EFF',data:fac.map(p=>({x:p.Q,y:p.EFF})),borderColor:COL.amber,borderDash:[5,4],yAxisID:'yE',pointRadius:0,borderWidth:1.2,tension:.3},
  {label:'現場BHP',data:f.map(p=>({x:p.Q,y:p.BHP})),borderColor:COL.ok,yAxisID:'yH',pointRadius:0,borderWidth:1.4,tension:.3}];
 const cfg={type:'line',data:{datasets:ds},options:{maintainAspectRatio:false,interaction:{mode:'nearest',intersect:false},
  plugins:{legend:{labels:{boxWidth:12,font:{size:10}}}},
  scales:{x:{type:'linear',title:{display:true,text:'出水量 Q (CMD)'},grid:{color:COL.grid}},
   yH:{position:'left',title:{display:true,text:'揚程m / BHP'},grid:{color:COL.grid},min:0},
   yE:{position:'right',title:{display:true,text:'效率%'},grid:{drawOnChartArea:false},min:0,max:80}}}};
 if(curveC)curveC.destroy();curveC=new Chart($('#curveC'),cfg);}
function effPair(k1,k2,el,old){const f1=DATA.field[k1],f2=DATA.field[k2];
 const cfg={type:'line',data:{datasets:[
  {label:k1.split('_')[0],data:f1.map(p=>({x:p.Q,y:p.EFF})),borderColor:COL.accent,pointRadius:0,borderWidth:2,tension:.3},
  {label:k2.split('_')[0],data:f2.map(p=>({x:p.Q,y:p.EFF})),borderColor:COL.amber,pointRadius:0,borderWidth:2,tension:.3}]},
  options:{maintainAspectRatio:false,plugins:{legend:{labels:{boxWidth:12,font:{size:10}}}},
  scales:{x:{type:'linear',title:{display:true,text:'Q (CMD)'},grid:{color:COL.grid}},y:{title:{display:true,text:'效率%'},grid:{color:COL.grid},min:0,max:80}}}};
 if(old)old.destroy();return new Chart($(el),cfg);}
function drawDaily(){const d=DATA.daily.filter(r=>r[4]!=null).map(r=>({x:r[0],y:+(r[4]/r[3]).toFixed(4)}));
 const cfg={type:'line',data:{datasets:[{label:'單位電耗 kWh/m³',data:d,borderColor:COL.accent,pointRadius:0,borderWidth:1.6,tension:.25}]},
  options:{maintainAspectRatio:false,plugins:{legend:{display:false},annotation:{}},
  scales:{x:{type:'category',ticks:{maxTicksLimit:12,font:{size:9}},grid:{display:false}},y:{grid:{color:COL.grid},suggestedMin:0.33,suggestedMax:0.5}}}};
 if(dailyC)dailyC.destroy();dailyC=new Chart($('#dailyC'),cfg);}
function drawMonthly(){const m=DATA.monthly;
 const cfg={type:'bar',data:{labels:m.map(x=>x.m),datasets:[
  {label:'台電帳單',data:m.map(x=>x.se_tp),backgroundColor:COL.accent},
  {label:'台水監控錶',data:m.map(x=>x.se_tw),backgroundColor:COL.amber},
  {label:'模型',data:[0.444,0.444,0.400],type:'line',borderColor:COL.ok,borderDash:[5,4],pointRadius:3,borderWidth:1.5}]},
  options:{maintainAspectRatio:false,plugins:{legend:{labels:{boxWidth:12,font:{size:10}}}},scales:{y:{grid:{color:COL.grid},min:0,suggestedMax:0.5}}}};
 if(monC)monC.destroy();monC=new Chart($('#monC'),cfg);}

/* ---- tables / rules / sources ---- */
function renderVal(){const v=DATA.validation;$('#valb').innerHTML=v.map(r=>`<tr><td class="l">${r.sc}</td><td class="l" style="font-family:var(--mono);font-size:10.5px">${r.cfg}</td><td><b>${r.kw??'—'}</b></td><td><b>${r.se}</b></td></tr>`).join('');}
function renderRules(){$('#rules').innerHTML=DATA.opRules.map(r=>`<div class="rule"><div class="t">${r.t}</div><div class="d">${r.d}</div></div>`).join('');
 $('#cavs').innerHTML=DATA.caveats.map(c=>`<div class="cav ${c.lv}"><span class="lv">${c.lv}</span><div><span class="t">${c.t}</span><div class="d">${c.d}</div></div></div>`).join('');}
const SOURCES=[['300/400流量 03/21–05/11','原始.xls','actual','有效僅到05/11'],['300/400流量 05/12–05/31','統計檔','filled','由統計檔補值'],['300/400流量 06/01–07/10','6_7月.xls','actual','品質乾淨'],['每日總用電','集合錶/統計','actual','3/21裝錶;04/01假影剔除'],['月度用電(台電/台水)','台電/台水錶','actual','兩錶差約0.09待釐清'],['4泵現場曲線','現場抓取/報告p4','field_test','一次性實測'],['出廠曲線','試車PDF','reference','100HP對應待確認'],['電價/碳排','台電/能源署','actual','114/10/1;碳0.467'],['單泵流量/電力/軸溫/振動','(無)','missing','需裝單泵流量計+電表+感測器']];
function renderSrc(){$('#srcb').innerHTML=SOURCES.map(s=>`<tr><td class="l">${s[0]}</td><td class="l">${s[1]}</td><td><span class="dq ${s[2]}">${s[2]}</span></td><td class="l">${s[3]}</td></tr>`).join('');}

/* ---- tariff calc ---- */
function calcCost(){const t=DATA.tariff;const p=+$('#tp').value,h=+$('#th').value,o=+$('#to').value,co2=+$('#tc').value;
 const up=+$('#up').value,uh=+$('#uh').value,uo=+$('#uo').value,uc=+$('#uc').value;
 const flow=up*p+uh*h+uo*o,basic=uc*t.basic,tot=flow+basic,kwh=up+uh+uo,c=kwh*co2;
 $('#costout').innerHTML=`<div class="field"><span>尖峰 ${fmt(up)}×${p}</span><b style="color:var(--label)">${fmt(up*p)}</b></div>
  <div class="field"><span>半尖峰 ${fmt(uh)}×${h}</span><b style="color:var(--label)">${fmt(uh*h)}</b></div>
  <div class="field"><span>離峰 ${fmt(uo)}×${o}</span><b style="color:var(--label)">${fmt(uo*o)}</b></div>
  <div class="field"><span>基本電費 ${fmt(uc)}×${t.basic}</span><b style="color:var(--label)">${fmt(basic)}</b></div>
  <div class="field" style="border:none"><span style="color:var(--label);font-weight:700">月總電費</span><b style="color:var(--warn);font-size:18px">$${fmt(tot)}</b></div>
  <div class="field" style="border:none"><span>月用電 ${fmt(kwh)} 度 · 碳排</span><b style="color:var(--ok)">${fmt(c)} kg</b></div>`;}
function initTariff(){const t=DATA.tariff;$('#tp').value=t.peak;$('#th').value=t.halfpeak;$('#to').value=t.offpeak;$('#tc').value=t.co2;
 $('#up').value=5000;$('#uh').value=40000;$('#uo').value=46000;$('#uc').value=400;
 ['tp','th','to','tc','up','uh','uo','uc'].forEach(id=>$('#'+id).oninput=calcCost);calcCost();}

/* ---- controls ---- */
function initControls(){
 $('#touseg').innerHTML=TOU.map((t,i)=>`<button data-i="${i}" class="${i===2?'on':''}">${t.k}</button>`).join('');
 document.querySelectorAll('#touseg button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#touseg button').forEach(x=>x.classList.remove('on'));b.classList.add('on');curTOU=+b.dataset.i;if(TIERMAP[TOU[curTOU].k])$('#demand').value=TIERMAP[TOU[curTOU].k];renderSolve();});
 $('#presets').innerHTML=[['離峰',5000],['半尖峰',10000],['尖峰',13300],['日3台',12500],['夜間',8000]].map(p=>`<button data-q="${p[1]}">${p[0]} ${fmt(p[1])}</button>`).join('');
 document.querySelectorAll('#presets button').forEach(b=>b.onclick=()=>{$('#demand').value=b.dataset.q;renderSolve();});
 $('#demand').oninput=renderSolve;
 $('#p1tgl').onclick=function(){allowP1=!allowP1;this.classList.toggle('on',allowP1);renderSolve();};
 $('#pumpseg').innerHTML=DATA.order.map((k,i)=>`<button data-k="${k}" class="${i===0?'on':''}">${DATA.meta[k].label}</button>`).join('');
 document.querySelectorAll('#pumpseg button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#pumpseg button').forEach(x=>x.classList.remove('on'));b.classList.add('on');drawCurve(b.dataset.k);});
}

/* ---- boot: try API, else fallback ---- */
async function boot(){
 try{
  const ov=await getJSON('overview');connected=true;
  $('#conn').textContent='● 已連線 PHP';$('#conn').style.color='var(--ok)';
  // map live pump freq from API into curState
  (ov.pumps||[]).forEach(p=>{const id=p.pump_id;if(p.live&&p.live.status==='run'&&p.live.freq_hz)curState[id]=+p.live.freq_hz;else if(id!=='P1_150HP')curState[id]=null;});
  try{const dd=await getJSON('daily');if(dd.daily&&dd.daily.length){DATA.daily=dd.daily.map(r=>['',0,0,+r.flow_m3,+r.kwh]).map((r,i)=>{r[0]=dd.daily[i].d.slice(5);return r;});}}catch(e){}
 }catch(e){$('#conn').textContent='● 離線示範資料';$('#conn').style.color='var(--warn)';}
 buildStates();renderKPI();buildCur();renderSolve();renderPumps();renderGaps();
 drawCurve(DATA.order[0]);c150=effPair('P1_150HP','P2_150HP','#c150',c150);c100=effPair('P3_100HP','P4_100HP','#c100',c100);
 drawDaily();drawMonthly();renderVal();renderRules();renderSrc();initTariff();initControls();
}
boot();
</script></body></html>'''

HTML = HTML.replace("/*DATA_JSON*/", FALLBACK)
open("web/index.html","w",encoding="utf-8").write(HTML)
print("index.html written:", len(HTML), "bytes")
