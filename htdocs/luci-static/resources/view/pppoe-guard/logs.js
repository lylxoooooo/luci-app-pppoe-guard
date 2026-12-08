'use strict';
'require view';
'require rpc';
'require poll';
'require ui';
'require pppoe-guard.ui as pg';
const zh = /^zh(?:-|_|$)/i.test(document.documentElement.lang || '');
const t=(en,cn)=>zh?cn:en;
const recent=rpc.declare({object:'pppoe.guard',method:'recent'});
const begin=rpc.declare({object:'pppoe.guard',method:'export_begin'});
const chunk=rpc.declare({object:'pppoe.guard',method:'export_chunk',params:['token','index']});
const clear=rpc.declare({object:'pppoe.guard',method:'clear'});
function ok(r){if(!r||r.result!=='ok')throw new Error(r&&r.result||'RPC error');return r;}
function notify(e){ui.addNotification(null,E('p',{},[String(e.message||e)]),'error');}
async function exportAll(){
 const meta=ok(await begin()); const size=Number(meta.size), n=Number(meta.chunk);
 if(!Number.isInteger(size)||size<0||size>1600000||n!==16384||typeof meta.token!=='string')throw new Error('Invalid export metadata');
 const bytes=new Uint8Array(size);let offset=0;
 for(let i=0;i<Math.ceil(size/n);i++){
  const r=ok(await chunk(meta.token,i));const raw=atob(r.data||'');if(raw.length!==Math.min(n,size-offset))throw new Error('Truncated export');
  for(let j=0;j<raw.length;j++)bytes[offset++]=raw.charCodeAt(j);
 }
 if(offset!==size)throw new Error('Incomplete export');
 const blob=new Blob([bytes],{type:'text/plain;charset=utf-8'});const url=URL.createObjectURL(blob);const a=E('a',{href:url,download:/^pppoe-guard-\d{8}-\d{6}\.log$/.test(meta.filename)?meta.filename:'pppoe-guard.log'});document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function parse(line){const m=line.match(/^(\S+) (?:mono=(\d+) ver=(\S+) event=(\S+) )?(DEBUG|INFO|WARN|ERROR) (\S+) (.*)$/);return m?{time:m[1],mono:m[2],event:m[4],level:m[5],category:m[6],message:m[7],raw:line}:{time:'—',level:'',category:'',message:line,raw:line};}
const categories={SERVICE:t('Service','服务'),STATE:t('State','状态'),PROBE:t('Probe','探测'),DECISION:t('Decision','决策'),ACTION:t('Action','执行'),RECOVERY:t('Recovery','恢复'),PROTECTION:t('Protection','保护')};
function copy(text){if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(text);const a=E('textarea',{},[text]);document.body.appendChild(a);a.select();try{if(!document.execCommand('copy'))throw new Error('Copy failed');}finally{a.remove();}}
return view.extend({load(){return recent().catch(()=>({text:'',result:'unavailable'}));},render(r){
 let all=r.text||'', visible='', isError=r.result!=='ok';
 const sel=E('select',{'class':'pg-select','aria-label':t('Log filter','日志筛选')},[['ALL',t('All events','全部事件')],['ACTION',t('Actions','执行日志')],['DECISION',t('Decisions','决策日志')],['WARN',t('Warnings','警告')],['ERROR',t('Errors','错误')],['RECOVERY',t('Recovery','恢复')],['PROTECTION',t('Protection','保护')]].map(x=>E('option',{value:x[0]},[x[1]])));
 const list=E('div',{'class':'pg-log-list'}), metrics=E('div',{'class':'pg-grid'}), status=E('span',{'class':'pg-muted'});
 const redraw=()=>{const rows=all.split('\n').filter(Boolean).map(parse);const shown=rows.filter(x=>sel.value==='ALL'||x.category===sel.value||x.level===sel.value);visible=shown.map(x=>x.raw).join('\n');
 L.dom.content(metrics,[pg.metric(t('Recent entries','最近日志'),String(rows.length),t('Limited preview','限量预览')),pg.metric(t('Warnings / errors','警告 / 错误'),String(rows.filter(x=>['WARN','ERROR'].includes(x.level)).length),t('Recent entries only','仅统计当前预览')),pg.metric(t('Action records','执行记录'),String(rows.filter(x=>x.category==='ACTION').length),t('Records, not recovery count','记录条数，非恢复次数')),pg.metric(t('Visible entries','当前显示'),String(shown.length),t('Filtered view','筛选结果'))]);
 L.dom.content(list,shown.length?shown.slice().reverse().map(x=>E('div',{'class':'pg-log-row'},[E('div',{},[E('strong',{},[x.time==='—'?'—':x.time.slice(11,19)]),E('div',{'class':'pg-muted'},[x.time==='—'?'':x.time.slice(0,10)]),x.mono?E('div',{'class':'pg-muted'},['mono '+x.mono]):E('span',{})]),E('div',{},[pg.pill(x.level||t('Raw','原始'),x.level==='ERROR'?'bad':x.level==='WARN'?'warn':x.category==='ACTION'?'good':'neutral'),E('div',{'class':'pg-muted'},[categories[x.category]||x.category])]),E('div',{'class':'pg-log-message'},[x.message,x.event?E('div',{'class':'pg-muted'},[x.event]):E('span',{})])])):[E('p',{'class':'pg-muted','style':'padding:16px 0'},[t('No matching entries','没有匹配日志')])]);status.textContent=isError?t('Read failed · previous data may be stale','读取失败 · 上次结果可能已过期'):t('Auto refresh · 5 seconds','自动刷新 · 5 秒');};
 sel.addEventListener('change',redraw);const refresh=()=>recent().then(v=>{const next=ok(v).text||'';if(next!==all||isError){all=next;isError=false;redraw();}}).catch(e=>{isError=true;redraw();throw e;});poll.add(()=>refresh().catch(()=>{}),5);
 const button=(label,fn,kind)=>pg.button(label,ui.createHandlerFn(this,()=>Promise.resolve().then(fn).catch(notify)),kind);
 redraw();return E('div',{'class':'pg-root'},[pg.style(),pg.hero(t('Activity & diagnostics','运行日志'),t('Trace every decision and WAN recovery action.','追溯每次故障判断及 WAN 恢复操作。'),button(t('Export all logs','一键导出完整日志'),exportAll,'primary')),pg.note(t('Export includes the complete bounded snapshot, rotated logs and retained critical events, regardless of the filter.','导出包含完整限长快照、轮转日志和跨重启关键事件，不受筛选影响。')),metrics,pg.card([pg.head(t('Event timeline','事件记录'),status),E('div',{'class':'pg-actions','style':'margin-bottom:12px'},[sel,button(t('Refresh','刷新'),refresh),button(t('Copy visible logs','复制当前日志'),()=>copy(visible)),button(t('Clear logs','清空日志'),()=>{if(!window.confirm(t('Delete retained logs? Recovery protection will not be reset.','确定清空全部日志？不会解除恢复保护。')))return;return clear().then(ok).then(refresh);},'danger')]),list])]);
 },handleSave:null,handleSaveApply:null,handleReset:null});
