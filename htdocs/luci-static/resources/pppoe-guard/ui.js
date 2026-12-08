'use strict';
'require baseclass';
const zh=/^zh(?:-|_|$)/i.test(document.documentElement.lang||'');
const t=(en,cn)=>zh?cn:en;
const css=`
.pg-root{--pg-bg:#fff;--pg-fg:#243444;--pg-muted:#627486;--pg-line:#e0e7eb;--pg-accent:#087e80;--pg-good:#16734a;--pg-warn:#92580b;--pg-bad:#b23d3d;--pg-panel:#f5f8fa;color:var(--pg-fg);width:100%;max-width:1280px;margin:0 auto;padding:12px 0 20px;box-sizing:border-box;font-size:14px;line-height:1.5}
@media(prefers-color-scheme:dark){.pg-root{--pg-bg:#20272e;--pg-fg:#e8eef3;--pg-muted:#aab9c5;--pg-line:#3a4854;--pg-accent:#68caca;--pg-good:#8bddab;--pg-warn:#f0c47a;--pg-bad:#ffaaa6;--pg-panel:#29333c}}
[data-darkmode="true"] .pg-root,[data-theme="dark"] .pg-root,.dark .pg-root,html.dark .pg-root{--pg-bg:#20272e;--pg-fg:#e8eef3;--pg-muted:#aab9c5;--pg-line:#3a4854;--pg-accent:#68caca;--pg-good:#8bddab;--pg-warn:#f0c47a;--pg-bad:#ffaaa6;--pg-panel:#29333c}
.pg-root *{box-sizing:border-box}.pg-root h2,.pg-root h3,.pg-root p{margin:0;border:0;padding:0;color:var(--pg-fg)}.pg-root h2{font-size:23px;font-weight:700;line-height:1.3}.pg-root h3{font-size:15px;font-weight:650}.pg-root .pg-muted,.pg-root .pg-footer{font-size:12px;color:var(--pg-muted)}
.pg-hero,.pg-log-action{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}.pg-hero{padding:8px 0 15px}.pg-brand{display:flex;align-items:center;gap:10px}.pg-logo{display:grid;place-items:center;flex:none;width:36px;height:36px;border-radius:9px;background:var(--pg-accent);color:var(--pg-bg);font-weight:700;font-size:14px}
.pg-card{min-width:0;margin-bottom:12px;border:1px solid var(--pg-line);border-radius:10px;background:var(--pg-bg);padding:16px}.pg-card-head{margin-bottom:12px}.pg-overview{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.pg-stat{min-width:0;text-align:center;padding:4px 2px;border-right:1px solid var(--pg-line)}.pg-stat:last-child{border:0}.pg-value{margin-top:5px;font-weight:650;font-size:15px;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.pg-mode{border-top:1px solid var(--pg-line)!important;padding-top:10px!important;margin-top:12px!important;font-size:12px;color:var(--pg-muted)!important;text-align:center}
.pg-pill{font-size:13px;font-weight:650;white-space:normal;overflow-wrap:anywhere}.pg-good{color:var(--pg-good)}.pg-bad{color:var(--pg-bad)}.pg-warn{color:var(--pg-warn)}.pg-neutral{color:var(--pg-muted)}.pg-note{padding:9px 11px;margin-top:10px;border-radius:6px;background:var(--pg-panel);font-size:12px;color:var(--pg-fg)}
.pg-root button.pg-button{border:1px solid var(--pg-line);border-radius:7px;background:var(--pg-bg);color:var(--pg-fg);font-size:13px;padding:7px 12px;min-height:34px;cursor:pointer;box-shadow:none;text-shadow:none}.pg-root button.pg-primary{background:var(--pg-accent);border-color:var(--pg-accent);color:var(--pg-bg);font-weight:600}.pg-root button.pg-button:disabled{opacity:.55;cursor:default}.pg-root .pg-settings .cbi-map{margin:0}.pg-root .pg-settings .cbi-section{margin-bottom:0}.pg-root .pg-settings .cbi-value-description{line-height:1.5}
@media(min-width:768px){.pg-hero{padding:6px 0 12px}.pg-card{padding:13px 16px;margin-bottom:10px}.pg-card-head{margin-bottom:9px}.pg-mode{padding-top:8px!important;margin-top:10px!important}.pg-root .pg-settings .cbi-value{padding-top:6px;padding-bottom:6px}} 
@media(max-width:550px){.pg-card{padding:12px}.pg-root h2{font-size:20px}.pg-value,.pg-pill{font-size:12px}.pg-root{padding-top:4px}}
`;
return baseclass.extend({
 t,style(){return E('style',{},[css]);},
 muted(v){return E('div',{'class':'pg-muted'},[v]);},
 pill(v,kind){return E('span',{'class':'pg-pill pg-'+(kind||'neutral')},[kind==='good'?'● ':kind==='warn'?'! ':kind==='bad'?'× ':'○ ',v]);},
 hero(title,desc,right){return E('div',{'class':'pg-hero'},[E('div',{'class':'pg-brand'},[E('span',{'class':'pg-logo','aria-hidden':'true'},['PG']),E('div',{},[E('h2',{},[title]),this.muted(desc)])]),right]);},
 card(children){return E('section',{'class':'pg-card'},children);},
 head(title){return E('div',{'class':'pg-card-head'},[E('h3',{},[title])]);},
 button(label,handler,kind){return E('button',{'type':'button','class':'pg-button'+(kind?' pg-'+kind:''),'click':handler},[label]);},
 metric(label,value){return E('div',{'class':'pg-stat'},[this.muted(label),E('div',{'class':'pg-value'},[value])]);},
 note(v){return E('div',{'class':'pg-note'},[v]);}
});
