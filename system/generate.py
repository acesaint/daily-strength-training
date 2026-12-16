# -*- coding: utf-8 -*-
"""
训练打卡页生成器（配置驱动 · 可复用）
用法：python3 generate.py [plan.json 路径] [输出html文件名，默认 index.html]
输出：与配置同目录的 HTML（默认 index.html）+ 训练计划_<阶段>.md
第二阶段复用：复制 plan.json → 改 meta.start/end/stageName、phases 处方、retestDates、baseline、
prevStageKey 指向上一阶段 checkinKey，然后 python3 generate.py plan2.json phase2.html。
"""
import json, sys, os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "plan.json")
OUTNAME = sys.argv[2] if len(sys.argv) > 2 else "index.html"
cfg = json.load(open(CFG, encoding="utf-8"))

meta = cfg["meta"]
START, END = date.fromisoformat(meta["start"]), date.fromisoformat(meta["end"])
RETEST = set(cfg["retestDates"])
TPL = {int(k): v for k, v in cfg["weeklyTemplate"].items()}

def phase_for(d):
    for p in cfg["phases"]:
        if date.fromisoformat(p["range"][0]) <= d <= date.fromisoformat(p["range"][1]):
            return p
    raise ValueError("日期 %s 不在任何阶段区间内" % d)

days = []
d = START
while d <= END:
    p = phase_for(d)
    wd = d.weekday()
    typ = "retest" if d.isoformat() in RETEST else TPL[wd]
    if typ == "strength":
        target = " / ".join(p["strength"])
        tag = "期末评估" if d == END else ""
    elif typ == "walkrun":
        target = p["walkrun"]
        tag = ""
    elif typ == "bike":
        target = p["bike"]
        tag = ""
    elif typ == "retest":
        target = "按基线相同测法复测 %d 项" % len(cfg["baseline"]["items"])
        tag = "复测"
    elif typ == "recovery":
        target = "散步 20–30′ + 拉伸 8–10′"
        tag = ""
    else:
        target = "不训练；可轻松散步 10–15′"
        tag = ""
    days.append({
        "date": d.isoformat(), "m": d.month, "day": d.day, "wd": wd,
        "type": typ, "title": cfg["typeTitles"][typ], "target": target,
        "phase": p["name"], "week": p["id"], "sets": p["strength"], "tag": tag
    })
    d += timedelta(days=1)

DATA = {
    "days": days, "baseline": cfg["baseline"]["items"],
    "exNames": cfg["exercises"]["names"], "cues": cfg["exercises"]["cues"],
    "start": meta["start"], "end": meta["end"],
    "typeLabels": cfg["typeLabels"], "options": cfg["options"],
    "meta": {
        "title": meta["title"], "subtitle": meta["subtitle"],
        "principle": meta["principle"], "stageName": meta["stageName"],
        "checkinKey": meta["checkinKey"], "prevStageKey": meta["prevStageKey"],
        "baselineSourceKey": cfg["baseline"]["sourceKey"],
        "fieldMap": cfg["baseline"]["fieldMap"],
        "total": len(days)
    }
}

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<style>
:root{
 --bg:#f5f6f8; --card:#fff; --fg:#1f2430; --muted:#697386; --line:#e6e9ef;
 --accent:#4f5bd5; --accent-soft:#eef0ff; --ok:#0f9d76; --ok-soft:#e7f7f1;
 --warn:#c2791b; --warn-soft:#fdf3e4; --danger:#c0392b; --danger-soft:#fdeceb;
 --skip:#8b93a1; --skip-soft:#eef0f3;
 --shadow:0 1px 3px rgba(20,28,45,.06),0 6px 20px rgba(20,28,45,.04);
 --radius:14px;
}
:root[data-theme="dark"]{
 --bg:#14171d; --card:#1d212a; --fg:#eef1f6; --muted:#99a3b3; --line:#2e3440;
 --accent:#8b95ff; --accent-soft:#282d4a; --ok:#4fd6ad; --ok-soft:#1d3a33;
 --warn:#e0a558; --warn-soft:#3b3020; --danger:#ff8a7a; --danger-soft:#3d2422;
 --skip:#727d8d; --skip-soft:#262c36;
 --shadow:0 1px 3px rgba(0,0,0,.3),0 8px 24px rgba(0,0,0,.2);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",Segoe UI,sans-serif;line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:820px;margin:0 auto;padding:22px 16px 64px}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:16px}
h1{font-size:21px;font-weight:650;margin:0 0 4px;letter-spacing:-.2px}
.sub{color:var(--muted);font-size:13px;margin:0}
.icon-btn{border:1px solid var(--line);background:var(--card);color:var(--muted);width:38px;height:38px;border-radius:10px;cursor:pointer;font-size:16px;flex:none}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:15px 16px;box-shadow:var(--shadow)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:11px 12px;box-shadow:var(--shadow)}
.stat .lb{font-size:11px;color:var(--muted)}
.stat .vl{font-size:19px;font-weight:650;line-height:1.3}
.bar{height:8px;background:var(--line);border-radius:99px;overflow:hidden;margin-top:8px}
.bar>i{display:block;height:100%;width:0;background:var(--ok);border-radius:99px;transition:width .3s}
.saved{font-size:12px;color:var(--muted);margin-top:8px;min-height:17px}
.notice{background:var(--accent-soft);border:1px solid var(--line);border-radius:var(--radius);padding:12px 14px;font-size:12px;margin-bottom:14px;color:var(--muted)}
.notice b{color:var(--accent)}
.sync{background:var(--ok-soft);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:12px;margin-bottom:14px;color:var(--muted)}
.sync b{color:var(--ok)}
.month{margin-bottom:18px}
.mtitle{display:flex;justify-content:space-between;align-items:baseline;font-size:14px;font-weight:600;margin:0 0 9px}
.mtitle span{font-size:12px;color:var(--muted);font-weight:400}
.grid{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}
.wdh{text-align:center;font-size:11px;color:var(--muted);padding-bottom:2px}
.cell{border:1px solid var(--line);border-radius:10px;background:var(--card);min-height:62px;padding:5px 4px;cursor:pointer;text-align:center;transition:border-color .15s,transform .1s;position:relative}
.cell:hover{border-color:var(--accent);transform:translateY(-1px)}
.cell.empty{border-color:transparent;background:transparent;cursor:default;min-height:0}
.cell .dt{font-size:13px;font-weight:600;line-height:1.2}
.cell .tp{font-size:10px;color:var(--muted);line-height:1.3;margin-top:1px}
.cell .mk{font-size:13px;line-height:1.2;margin-top:2px;height:16px}
.cell.done{background:var(--ok-soft);border-color:var(--ok)}
.cell.done .mk{color:var(--ok)}
.cell.skipped{background:var(--skip-soft);border-color:var(--skip)}
.cell.skipped .mk{color:var(--skip)}
.cell.today{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-soft)}
.cell.retest .tp{color:var(--warn)}
.cell.sel{outline:2px solid var(--accent);outline-offset:1px}
.detail{margin-top:20px;scroll-margin-top:12px}
.dhead{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:10px;flex-wrap:wrap}
.dhead h2{font-size:16px;margin:0 0 2px;font-weight:600}
.dhead .meta{font-size:12px;color:var(--muted)}
.target{background:var(--bg);border-radius:9px;padding:8px 10px;font-size:12px;margin-bottom:12px;color:var(--muted)}
.target b{color:var(--fg)}
.exrow{display:grid;grid-template-columns:1fr 78px 78px;gap:8px;align-items:center;margin-bottom:8px;font-size:13px}
.exrow .nm{display:flex;justify-content:space-between;gap:6px;align-items:center}
.exrow .tg{font-size:11px;color:var(--muted)}
input,select,textarea{font-family:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:7px 8px;font-size:13px;outline:none;width:100%}
input:focus,select:focus,textarea:focus{border-color:var(--accent)}
textarea{min-height:60px;resize:vertical}
.chk{display:flex;align-items:center;gap:7px;font-size:12px;color:var(--muted);margin:4px 0}
.chk input{width:16px;height:16px;accent-color:var(--accent)}
.opts{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 6px}
.btn{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:9px;padding:8px 13px;font-size:12px;cursor:pointer;font-family:inherit}
.btn:hover{border-color:var(--accent)}
.btn.ok{background:var(--ok);border-color:var(--ok);color:#fff}
.btn.skip{background:var(--skip-soft);border-color:var(--skip);color:var(--skip)}
details{margin-top:12px;border-top:1px solid var(--line);padding-top:10px}
summary{cursor:pointer;font-size:12px;color:var(--accent);list-style:none}
summary::-webkit-details-marker{display:none}
summary:before{content:"▸ "}
details[open] summary:before{content:"▾ "}
.cues{margin-top:8px;font-size:12px;color:var(--muted);background:var(--bg);border-radius:9px;padding:9px 11px}
.cues ol{margin:0;padding-left:17px}
.cues li{margin:4px 0}
.cues b{color:var(--fg)}
.downgrade{margin-top:10px;background:var(--danger-soft);border:1px solid var(--danger);border-radius:9px;padding:10px 12px;font-size:12px;color:var(--fg)}
.downgrade b{color:var(--danger)}
.downgrade ul{margin:6px 0 0;padding-left:17px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11px;color:var(--muted);margin-top:-8px;margin-bottom:14px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:20px}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);background:var(--fg);color:var(--bg);padding:10px 18px;border-radius:99px;font-size:13px;opacity:0;pointer-events:none;transition:.25s;z-index:9}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
footer{text-align:center;color:var(--muted);font-size:12px;margin-top:26px}
@media print{.icon-btn,.actions,.opts,.btn{display:none!important}.detail{display:none!important}.cell{break-inside:avoid}}
</style>
</head>
<body>
<div class="wrap">
 <header>
  <div>
   <h1>__TITLE__</h1>
   <p class="sub">__SUBTITLE__ · __STAGE__ · __DATERANGE__ · __TOTAL__ 天</p>
  </div>
  <button class="icon-btn" id="themeBtn" title="切换深浅色" aria-label="切换深浅色">◐</button>
 </header>

 <div class="stats">
  <div class="stat"><div class="lb">已完成</div><div class="vl" id="sDone">0 / __TOTAL__</div><div class="bar"><i id="sBar"></i></div></div>
  <div class="stat"><div class="lb">连续打卡</div><div class="vl" id="sStreak">0 天</div></div>
  <div class="stat"><div class="lb">力量完成</div><div class="vl" id="sStr">0</div></div>
  <div class="stat"><div class="lb">有氧完成</div><div class="vl" id="sCar">0</div></div>
 </div>
 <div class="saved" id="savedText">数据自动保存在这台设备的浏览器里</div>
 <div class="sync" id="syncBox" style="display:none"></div>

 <div class="notice">
  <b>进阶原则</b>：__PRINCIPLE__<br>
  <b>周模板</b>：周一单车 · 周二力量 · 周三走跑（复测日改为只测不练）· 周四力量 · 周五恢复 · 周六力量 · 周日休息。
 </div>

 <div id="cal"></div>
 <div class="legend"><span>● 绿勾 = 已完成</span><span>× 灰 = 已跳过</span><span>蓝框 = 今天</span><span>橙字 = 复测日</span></div>

 <div class="detail card" id="detail" style="display:none"></div>

 <details class="card" style="margin-top:18px">
  <summary>基线数据（__BASEDATE__，用于对照进步）</summary>
  <div class="cues" id="baseBox"></div>
 </details>

 <div class="actions">
  <button class="btn" id="expBtn">导出备份 (.json)</button>
  <button class="btn" id="impBtn">导入备份</button>
  <input type="file" id="impFile" accept="application/json" style="display:none">
  <button class="btn" id="jumpToday">回到今天</button>
  <button class="btn" id="printBtn">打印日历</button>
  <button class="btn" id="resetBtn">清空重填</button>
 </div>
 <footer>配置驱动 · 单文件静态页面 · GitHub Pages 可直接用 · 健康数据不上传</footer>
</div>
<div class="toast" id="toast"></div>

<script>
const DATA = __DATA__;
const DAYS = DATA.days;
const M = DATA.meta;
const KEY = M.checkinKey;
const THEME_KEY = "convict_theme";
let selected = null;
let state = {status:{}, values:{}, notes:{}, updatedAt:""};
// 修复：用本地日期，不用 UTC 的 toISOString
function localToday(){const n=new Date();return n.getFullYear()+"-"+String(n.getMonth()+1).padStart(2,"0")+"-"+String(n.getDate()).padStart(2,"0");}
const TODAY = localToday();
const STATUS_ICON = {done:"✓", skipped:"×"};
const TL = DATA.typeLabels;
const OPT = DATA.options;

function load(){
  try{ const raw=localStorage.getItem(KEY); if(raw) state={...state,...JSON.parse(raw)}; }catch(e){}
  if(localStorage.getItem(THEME_KEY)==="dark") document.documentElement.dataset.theme="dark";
}
function save(){
  state.updatedAt=new Date().toLocaleString("zh-CN",{hour12:false});
  localStorage.setItem(KEY,JSON.stringify(state));
  document.getElementById("savedText").textContent="已自动保存 · "+state.updatedAt;
}
function toast(m){const el=document.getElementById("toast");el.textContent=m;el.classList.add("show");clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove("show"),1800);}
function vk(d,k){return d+"|"+k;}
function val(d,k){return state.values[vk(d,k)]??"";}

// 修复：两页数据打通 + 上一阶段复测值结转基线
function importBaseline(){
  let notes=[];
  try{
    const raw=localStorage.getItem(M.baselineSourceKey);
    if(raw){
      const b=JSON.parse(raw);
      let n=0;
      DATA.baseline.forEach(item=>{
        const srcKey=M.fieldMap[item.key];
        const v=b.values && b.values[srcKey];
        if(v!==undefined && v!=="" && v!==null){
          const dk="__base_"+item.key;
          if(state.values[dk]===undefined){state.values[dk]=String(v);n++;}
        }
      });
      if(n>0) notes.push("已从基线打卡页读入 "+n+" 项实测值");
    }
  }catch(e){}
  if(M.prevStageKey){
    try{
      const raw=localStorage.getItem(M.prevStageKey);
      if(raw){
        const p=JSON.parse(raw);
        const retests=DAYS.filter(d=>d.type==="retest");
        let n=0;
        retests.forEach(rd=>{
          DATA.baseline.forEach(item=>{
            const v=p.values && p.values[vk(rd.date,item.key)];
            if(v!==undefined && v!=="" && v!==null){
              const dk="__base_"+item.key;
              state.values[dk]=String(v);n++;
            }
          });
        });
        if(n>0) notes.push("已从上阶段复测结转 "+n+" 项为新基线");
      }
    }catch(e){}
  }
  if(notes.length){
    save();
    const box=document.getElementById("syncBox");
    box.style.display="block";
    box.innerHTML="<b>数据已同步</b> · "+notes.join("；")+"。展开下方「基线数据」可查看。";
  }
}

function renderStats(){
  const done=DAYS.filter(d=>state.status[d.date]==="done").length;
  document.getElementById("sDone").textContent=done+" / "+DAYS.length;
  document.getElementById("sBar").style.width=(done/DAYS.length*100)+"%";
  let streak=0;
  for(let i=DAYS.length-1;i>=0;i--){
    const s=state.status[DAYS[i].date];
    if(s==="done") streak++;
    else if(s==="skipped") continue;
    else break;
  }
  document.getElementById("sStreak").textContent=streak+" 天";
  document.getElementById("sStr").textContent=DAYS.filter(d=>d.type==="strength"&&state.status[d.date]==="done").length;
  document.getElementById("sCar").textContent=DAYS.filter(d=>(d.type==="bike"||d.type==="walkrun")&&state.status[d.date]==="done").length;
}

function renderCal(){
  const box=document.getElementById("cal");
  let h="";
  const months=[...new Set(DAYS.map(d=>d.m))];
  months.forEach(m=>{
    const mons=DAYS.filter(d=>d.m===m);
    const lead=mons[0].wd;
    const y=DAYS.find(d=>d.m===m).date.slice(0,4);
    h+='<div class="month"><div class="mtitle">'+(y+" 年 "+m+" 月")+'<span>'+mons.length+' 天</span></div><div class="grid">';
    ["一","二","三","四","五","六","日"].forEach(w=>h+='<div class="wdh">'+w+'</div>');
    for(let i=0;i<lead;i++) h+='<div class="cell empty"></div>';
    mons.forEach(d=>{
      const st=state.status[d.date]||"";
      const cls=["cell", st==="done"?"done":"", st==="skipped"?"skipped":"", d.date===TODAY?"today":"", d.type==="retest"?"retest":"", selected===d.date?"sel":""].filter(Boolean).join(" ");
      h+='<div class="'+cls+'" data-date="'+d.date+'"><div class="dt">'+d.day+'</div><div class="tp">'+TL[d.type]+'</div><div class="mk">'+(STATUS_ICON[st]||"")+'</div></div>';
    });
    h+='</div></div>';
  });
  box.innerHTML=h;
  box.querySelectorAll(".cell[data-date]").forEach(c=>c.addEventListener("click",()=>{selected=c.dataset.date;renderCal();renderDetail();document.getElementById("detail").scrollIntoView({behavior:"smooth",block:"start"});}));
}

function inputRow(d,k,label,unit,ph,baseVal){
  const v=val(d.date,k);
  const shown = v!=="" ? v : (baseVal||"");
  return '<div class="exrow"><span>'+label+'</span><input type="number" min="0" step="any" inputmode="decimal" data-k="'+k+'" placeholder="'+(ph||"数值")+'" value="'+shown+'"><span style="font-size:11px;color:var(--muted)">'+(unit||"")+'</span></div>';
}
function selRow(d,k,label,opts){
  const v=val(d.date,k);
  return '<div class="exrow"><span>'+label+'</span><select data-k="'+k+'">'+opts.map(o=>'<option value="'+o+'"'+(v===o?" selected":"")+'>'+o+'</option>').join('')+'</select><span></span></div>';
}
function chkRow(d,k,label){
  return '<label class="chk"><input type="checkbox" data-k="'+k+'"'+(val(d.date,k)==="1"?" checked":"")+'>'+label+'</label>';
}

function downgradeHTML(){
  return '<div class="downgrade" id="dgBox"><b>已记录关节疼痛 — 请执行降级</b><ul>'+
    '<li>疼痛动作立即停做，改更简单的变式（上斜俯卧撑→墙壁俯卧撑、折刀深蹲→箱式深蹲、斜身引体→更直立、坐姿屈膝→缩小幅度）</li>'+
    '<li>疼痛持续 &gt; 48 小时：休息并就医</li>'+
    '<li>可继续做无痛的其他动作；今日仍可打卡，但请在备注写明哪个动作降级</li></ul></div>';
}

function renderDetail(){
  const el=document.getElementById("detail");
  if(!selected){el.style.display="none";return;}
  const d=DAYS.find(x=>x.date===selected);
  if(!d){el.style.display="none";return;}
  el.style.display="block";
  const st=state.status[d.date]||"";
  let body="";

  if(d.type==="strength"){
    body+='<div class="target">今日目标：<b>'+d.target+'</b></div>';
    DATA.exNames.forEach((nm,i)=>{
      body+='<div class="exrow"><div class="nm"><span>'+(i+1)+'. '+nm+'</span><span class="tg">'+d.sets[i]+'</span></div><input type="number" min="0" inputmode="numeric" data-k="ex'+i+'_sets" placeholder="组数" value="'+val(d.date,"ex"+i+"_sets")+'"><input type="number" min="0" inputmode="numeric" data-k="ex'+i+'_reps" placeholder="次数" value="'+val(d.date,"ex"+i+"_reps")+'"></div>';
    });
    body+=chkRow(d,"coord","协调性 5 分钟（单腿站立 + 鸟狗式）已完成");
    body+=selRow(d,"joint","关节感觉",OPT.joint);
    body+=selRow(d,"mood","今日状态",OPT.mood);
    body+='<div id="dgSlot"></div>';
    body+='<details><summary>四艺动作要领（点开查看）</summary>'+DATA.cues.map((cs,i)=>'<div class="cues"><b>'+DATA.exNames[i]+'</b><ol>'+cs.map(c=>'<li>'+c+'</li>').join('')+'</ol></div>').join('')+'</details>';
  } else if(d.type==="retest"){
    body+='<div class="target"><b>复测日：只测不练</b>。按 '+M.baselineDate+' 基线相同测法记录 '+DATA.baseline.length+' 项，测完即可，不叠加力量训练。</div>';
    DATA.baseline.forEach(b=>{ body+=inputRow(d,b.key,b.label,b.unit,b.val); });
  } else if(d.type==="walkrun"||d.type==="bike"){
    body+='<div class="target">今日目标：<b>'+(d.target||"按自身状态中低强度进行")+'</b></div>';
    body+=inputRow(d,"mins",d.type==="bike"?"踩踏时长":"走跑总时长","分钟","例如 30");
    body+=selRow(d,"feel","主观感受",OPT.feel);
    body+=selRow(d,"joint","关节感觉",OPT.joint);
    body+='<div id="dgSlot"></div>';
  } else if(d.type==="recovery"){
    body+='<div class="target">今日目标：<b>'+d.target+'</b>。恢复不是偷懒，是变强的环节。</div>';
    body+=chkRow(d,"walk","轻松散步 20–30 分钟已完成");
    body+=chkRow(d,"stretch","全身拉伸 8–10 分钟已完成");
    body+=chkRow(d,"sleep","昨晚睡眠 ≥ 7 小时");
  } else {
    body+='<div class="target">今日目标：<b>'+d.target+'</b>。休息是训练的一部分，不要加练。</div>';
    body+=chkRow(d,"restok","确认今天休息，没有加练");
  }
  body+='<div style="margin-top:12px"><label style="font-size:12px;color:var(--muted);display:block;margin-bottom:5px">备注</label><textarea data-k="_notes" placeholder="记录今天的身体感受、动作质量、关节情况…">'+(state.notes[d.date]||"")+'</textarea></div>';
  body+='<div class="opts"><button class="btn ok" id="doneBtn">完成打卡</button><button class="btn skip" id="skipBtn">跳过今天</button>'+(st?'<button class="btn" id="clearBtn">清除状态</button>':'')+'</div>';

  el.innerHTML='<div class="dhead"><div><h2>'+d.date+' · '+d.title+'</h2><div class="meta">第 '+d.week+' 周 · '+d.phase+' 阶段'+(d.tag?' · '+d.tag:'')+' · 当前状态：'+(st==="done"?"已完成":st==="skipped"?"已跳过":"未打卡")+'</div></div></div>'+body;

  el.querySelectorAll("[data-k]").forEach(inp=>{
    inp.addEventListener("input",()=>{
      const k=inp.dataset.k;
      if(k==="_notes") state.notes[d.date]=inp.value;
      else if(inp.type==="checkbox") state.values[vk(d.date,k)]=inp.checked?"1":"";
      else state.values[vk(d.date,k)]=inp.value;
      // 修复：关节疼痛联动降级提示
      if(k==="joint"){
        const slot=el.querySelector("#dgSlot");
        if(slot) slot.innerHTML = inp.value.indexOf("2")===0 ? downgradeHTML() : "";
      }
      save();
    });
  });
  // 初次渲染时若已选疼痛也显示
  const jsel=el.querySelector('[data-k="joint"]');
  if(jsel && jsel.value.indexOf("2")===0){
    const slot=el.querySelector("#dgSlot"); if(slot) slot.innerHTML=downgradeHTML();
  }
  document.getElementById("doneBtn").addEventListener("click",()=>setStatus(d.date,"done"));
  document.getElementById("skipBtn").addEventListener("click",()=>setStatus(d.date,"skipped"));
  const cb=document.getElementById("clearBtn");
  if(cb) cb.addEventListener("click",()=>setStatus(d.date,""));
}
function setStatus(date,s){
  if(s) state.status[date]=s; else delete state.status[date];
  save(); renderCal(); renderStats(); renderDetail();
  toast(s==="done"?"已打卡 ✓":s==="skipped"?"已标记为跳过":"状态已清除");
}

function renderBase(){
  document.getElementById("baseBox").innerHTML='<ol>'+DATA.baseline.map(b=>{
    const cur=state.values["__base_"+b.key];
    const v=(cur!==undefined&&cur!=="")?cur:b.val;
    return '<li>'+b.label+'：<b>'+v+' '+b.unit+'</b></li>';
  }).join('')+'</ol><div style="margin-top:8px">对照：俯卧撑/引体已达标，第 3 周升第 2 式；折刀深蹲 25 次直接做主项；坐姿屈膝 15 次留在第 1 式；右腿平衡 160″ 明显弱于左腿 300″，协调性训练重点补右侧。</div>';
}

// 修复：自动定位今天
function goToday(){
  const d=DAYS.find(x=>x.date===TODAY);
  if(!d){toast("今天不在本阶段日期范围内");return;}
  selected=TODAY;renderCal();renderDetail();
  document.getElementById("detail").scrollIntoView({behavior:"smooth",block:"start"});
  toast("已定位到今天 "+TODAY);
}

load();
importBaseline();
renderBase();
renderCal();
renderStats();
// 今天在范围内则自动选中并定位
if(DAYS.some(x=>x.date===TODAY)){
  selected=TODAY;renderCal();renderDetail();
  setTimeout(()=>{const el=document.getElementById("detail");if(el&&el.style.display==="block")el.scrollIntoView({block:"start"});},200);
}

document.getElementById("jumpToday").addEventListener("click",goToday);
document.getElementById("themeBtn").addEventListener("click",()=>{
  const dark=document.documentElement.dataset.theme==="dark";
  document.documentElement.dataset.theme=dark?"light":"dark";
  localStorage.setItem(THEME_KEY,dark?"light":"dark");
});
document.getElementById("expBtn").addEventListener("click",()=>{
  const blob=new Blob([JSON.stringify(state,null,2)],{type:"application/json"});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob);
  a.download="checkin-"+M.checkinKey+"-"+TODAY+".json"; a.click(); URL.revokeObjectURL(a.href);
  toast("备份已下载");
});
document.getElementById("impBtn").addEventListener("click",()=>document.getElementById("impFile").click());
document.getElementById("impFile").addEventListener("change",e=>{
  const f=e.target.files[0]; if(!f) return;
  const r=new FileReader();
  r.onload=()=>{try{const p=JSON.parse(r.result);state={...state,...p};save();renderCal();renderStats();renderDetail();renderBase();toast("导入成功");}catch(err){toast("文件格式错误");}};
  r.readAsText(f);
});
document.getElementById("printBtn").addEventListener("click",()=>window.print());
document.getElementById("resetBtn").addEventListener("click",()=>{
  if(!confirm("确定清空所有打卡和填写的数据？此操作不可撤销。"))return;
  state={status:{},values:{},notes:{},updatedAt:""};
  localStorage.removeItem(KEY);renderCal();renderStats();renderDetail();renderBase();toast("已清空");
});
</script>
</body>
</html>
'''

html = (HTML
    .replace("__TITLE__", meta["title"])
    .replace("__SUBTITLE__", meta["subtitle"])
    .replace("__STAGE__", meta["stageName"])
    .replace("__DATERANGE__", meta["start"] + " → " + meta["end"])
    .replace("__TOTAL__", str(len(days)))
    .replace("__PRINCIPLE__", meta["principle"])
    .replace("__BASEDATE__", cfg["baseline"]["takenAt"])
    .replace("__DATA__", json.dumps(DATA, ensure_ascii=False)))

out = os.path.join(os.path.dirname(CFG), OUTNAME)
with open(out, "w", encoding="utf-8") as f:
    f.write(html)

# ============ 从同一配置生成对齐的 Markdown 计划文档 ============
WD = "一二三四五六日"
def build_doc(cfg, days):
    m = cfg["meta"]
    L = []
    A = L.append
    A("# %s 训练计划" % m["stageName"])
    A("")
    A("**周期**：%s ～ %s，共 %d 天（约 %.1f 周）" % (m["start"], m["end"], len(days), len(days)/7))
    A("**基线日**：%s ｜ **对象**：43 岁男性，176 cm / 按实测基线精校" % cfg["baseline"]["takenAt"])
    A("**工具**：《囚徒健身》前四艺（徒手）+ 走跑 / 家用动感单车（有氧）")
    A("")
    A("> **本文件由 plan.json 自动生成，与打卡页同源。** 若要修改计划，改配置后运行 `python3 generate.py`，不要直接编辑本文件。")
    A("")
    A("---")
    A("")
    A("## 〇、核心判断（第一性原理）")
    A("")
    A("- **超量恢复**：力量日隔天安排，保证每个动作间隔约 72 小时；每周 3 力量 + 2 有氧 + 2 恢复/休息。")
    A("- **结缔组织适应慢于肌肉**：升式后一律从低次数重新起步，全程 3 秒离心保护肌腱。")
    A("- **按基线分级，加速但不跳级**：" + m["principle"])
    A("- **达标制进阶**：满足次数标准 + 动作全程标准 + 连续两次无关节不适，才升级；关节刺痛立即停、退回上一式。")
    A("")
    A("---")
    A("")
    A("## 一、基线数据（%s 实测）" % cfg["baseline"]["takenAt"])
    A("")
    A("| 项目 | 基线值 |")
    A("|---|---|")
    for b in cfg["baseline"]["items"]:
        A("| %s | %s %s |" % (b["label"], b["val"], b["unit"]))
    A("")
    A("> 复测日：%s。用相同测法对比，复测值自动成为下一阶段基线。" % "、".join(cfg["retestDates"]))
    A("")
    A("---")
    A("")
    A("## 二、每周固定模板")
    A("")
    A("| 星期 | 内容 |")
    A("|---|---|")
    tp = cfg["weeklyTemplate"]
    order = [("周一","bike"),("周二","strength"),("周三","walkrun"),("周四","strength"),("周五","recovery"),("周六","strength"),("周日","rest")]
    tname = {"bike":"单车","strength":"力量（四艺）","walkrun":"走跑","recovery":"主动恢复","rest":"完全休息"}
    for cn, k in order:
        A("| %s | %s |" % (cn, tname[k]))
    A("")
    A("每次力量日流程：热身 6–8′ → 四艺 15–25′ → 协调性 5′ → 冷却 5′。组间休息 90–120 秒，发力呼气、下放吸气。")
    A("")
    A("---")
    A("")
    A("## 三、四艺动作要领")
    A("")
    for i, nm in enumerate(cfg["exercises"]["names"]):
        A("### %d. %s" % (i+1, nm))
        for c in cfg["exercises"]["cues"][i]:
            A("- " + c.replace("<b>", "").replace("</b>", ""))
        A("")
    A("---")
    A("")
    A("## 四、进阶与降级规则")
    A("")
    A("- **升级**：达到该式次数标准 + 动作全程标准（3 秒离心、无代偿）+ 连续 2 次无关节不适，三者同时满足才升；升式后从低次数起步。")
    A("- **关节刺痛 / 尖锐痛**：立即停该动作 → 退到更简单变式（上斜俯卧撑→墙壁俯卧撑、折刀深蹲→箱式深蹲、斜身引体→更直立、坐姿屈膝→缩小幅度）；持续 >48 小时休息并就医。")
    A("- **肌肉酸痛**：正常，可练，当天减 1 组或降次数。")
    A("- **睡眠 <6 小时 / 连续 2 天疲劳**：改主动恢复，不硬撑。")
    A("- **没时间**：做 1 组四艺也胜过跳过，\"不断链\"优先。")
    A("")
    A("---")
    A("")
    A("## 五、逐日计划（%d 天）" % len(days))
    A("")
    cur = None
    for d in days:
        if d["week"] != cur:
            cur = d["week"]
            ph = next(p for p in cfg["phases"] if p["id"] == cur)
            A("### 第 %d 周｜%s（%s 起）：%s" % (cur, ph["name"], ph["range"][0], ph["note"]))
            A("")
        head = "**%s 周%s｜%s%s**" % (d["date"], WD[d["wd"]], d["title"], ("｜"+d["tag"]) if d["tag"] else "")
        A(head)
        if d["type"] == "strength":
            A("- 四艺顺序：俯卧撑 → 深蹲 → 引体 → 坐姿屈膝。今日处方：" + " / ".join(d["sets"]))
            A("- 热身 6–8′ → 四艺 → 协调性 5′ → 冷却 5′")
        elif d["type"] == "retest":
            A("- 只测不练：按基线相同测法记录 %d 项" % len(cfg["baseline"]["items"]))
        else:
            A("- " + (d["target"] or "按自身状态中低强度进行"))
        A("")
    A("---")
    A("")
    A("## 六、复测与记录")
    A("")
    A("- 复测日（%s）：只测不练，结果在打卡页填写，并自动结转为下一阶段基线。" % "、".join(cfg["retestDates"]))
    A("- 每次训练记录：四艺组数/次数、关节感觉（0/1/2）、状态（1–5）、备注。")
    A("- 页面自动统计：完成天数、连续打卡、力量/有氧次数；支持 JSON 导入导出备份。")
    A("")
    return "\n".join(L)

doc = build_doc(cfg, days)
doc_path = os.path.join(os.path.dirname(CFG), "训练计划_%s.md" % meta["stageName"].split("·")[-1].strip())
with open(doc_path, "w", encoding="utf-8") as f:
    f.write(doc)
print("已生成文档:", doc_path, "|", len(doc), "字符")

from collections import Counter
print("已生成:", out)
print("天数:", len(days), "|", meta["start"], "→", meta["end"])
print("类型分布:", dict(Counter(d["type"] for d in days)))
print("复测日:", [d["date"] for d in days if d["type"] == "retest"])
