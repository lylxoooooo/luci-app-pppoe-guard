'use strict';
'require view';
'require rpc';
'require poll';
'require ui';
'require form';
'require uci';
'require pppoe-guard.ui as pg';

const t=pg.t;
const getStatus=rpc.declare({object:'pppoe.guard',method:'status'});
const begin=rpc.declare({object:'pppoe.guard',method:'export_begin'});
const chunk=rpc.declare({object:'pppoe.guard',method:'export_chunk',params:['token','index']});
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

const states={
 HEALTHY:[t('Online','正常'),'good'],
 STARTING:[t('Starting','正在启动'),'neutral'],
 SETTLING:[t('Connecting','连接确认中'),'neutral'],
 CONNECTING:[t('Native dialing','原生拨号中'),'neutral'],
 WAITING:[t('Waiting','等待'),'neutral'],
 PAUSED:[t('Paused','已暂停'),'neutral'],
 OFFLINE:[t('Offline','离线'),'warn'],
 DEGRADED:[t('Check required','连通性待确认'),'warn'],
 SUSPECT:[t('Suspected outage','疑似断网'),'warn'],
 RECOVERING:[t('Recovering','恢复中'),'warn'],
 INVALID_CONFIG:[t('Invalid configuration','配置错误'),'bad'],
 UNKNOWN:[t('Unknown','未知'),'neutral'],
 STOPPED:[t('Stopped','已停止'),'neutral']
};
const stackStates={
 healthy:[t('Online','正常'),'good'],
 failed:[t('Unreachable','不可达'),'bad'],
 unknown:[t('Unknown','待确认'),'neutral'],
 unqualified:[t('Check required','待确认'),'neutral'],
 disabled:[t('Disabled','未启用'),'neutral']
};
const blocked={
 firmware_unverified:t('Firmware not verified; recovery blocked.','固件未经验证，自动恢复已受限。'),
 trial_not_confirmed:t('Hardware trial not confirmed; recovery blocked.','真机试运行尚未确认，自动恢复已受限。'),
 recovery_locked:t('Recovery protection is locked.','已触发恢复次数保护。'),
 journal_error:t('Log write failed; recovery blocked.','日志写入异常，自动恢复已受限。'),
 cooldown:t('Recovery cooldown.','恢复冷却中。'),
 baseline_not_ready:t('Waiting for healthy connection evidence.','正在确认正常连接。'),
 safety_gate_denied:t('Safety checks prevent intervention.','当前不满足自动恢复条件。')
};
function fresh(s){
 const age=Number(s.now)-Number(s.updated);
 return s.running==='1' && s.now!=null && s.updated!=null && Number.isFinite(age) && age>=0 && age<240;
}
function dashboard(s){
 const live=fresh(s);
 const current=live?(states[s.state]||states.UNKNOWN):
  s.running==='1'?[t('Status stale','状态待更新'),'warn']:
  s.running==='0'?(s.configured_enabled==='0'?[t('Disabled','已停用'),'neutral']:states.STOPPED):states.UNKNOWN;
 const stack=f=>pg.pill(...(live?(stackStates[s['ipv'+f]]||stackStates.unknown):stackStates.unknown));
 const session=live&&s.up==='true'?t('PPPoE connected','PPPoE 会话在线'):
  live&&s.pending==='true'?t('PPPoE dialing','PPPoE 正在拨号'):
  live&&s.up==='false'?t('PPPoE disconnected','PPPoE 会话离线'):t('PPPoE status unknown','PPPoE 状态未知');
 const mode=live&&s.mode==='auto'?t('Automatic recovery trial','自动恢复试运行'):
  live&&s.mode==='monitor'?t('Monitor only · no intervention','仅监控 · 不执行恢复'):t('Service status unavailable','服务状态待确认');
 const notice=live&&s.mode==='auto'?blocked[s.reason]:null;
 return E('div',{'class':'pg-dashboard'},[
  pg.hero('PPPoE Guard',session,pg.pill(...current)),
  E('section',{'class':'pg-card'},[
   E('div',{'class':'pg-overview'},[
    pg.metric('IPv4',stack(4)),pg.metric('IPv6',stack(6)),
    pg.metric(t('Recovery actions','异常恢复'),live&&/^\d+$/.test(s.total||'')?s.total+t(' times',' 次'):'—')
   ]),
   E('p',{'class':'pg-mode'},[mode]),
   notice?pg.note(notice):E('span',{})
  ])
 ]);
}
function makeForm(){
  const m=new form.Map('pppoe-guard',null,null);
  const s=m.section(form.NamedSection,'main','guard'); s.anonymous=true; s.addremove=false;
  s.tab('basic',t('Basic','基本设置')); s.tab('advanced',t('Advanced','高级设置')); s.tab('targets',t('Probe targets','检测目标'));
  let o;
  const flag=(key,label,desc,def)=>{let f=s.taboption('basic',form.Flag,key,label,desc);f.rmempty=false;f.default=def;return f;};
  flag('enabled',t('Enable service','启用守护服务'),t('Stop this service without changing WAN.','仅停止守护服务，不改变 WAN。'),'1');
  flag('autostart',t('Start at boot','随系统开机启动'),t('Boot does not trigger dialing.','开机启动不会主动拨号。'),'1');
  o=s.taboption('basic',form.ListValue,'mode',t('Operating mode','运行模式'));o.value('monitor',t('Monitor only (recommended for first install)','仅监控（首次安装推荐）'));o.value('auto',t('Automatic recovery (trial)','自动恢复（试运行）'));o.default='monitor';o.rmempty=false;
  o=flag('qualified',t('Hardware trial acceptance','确认真机试运行资格'),t('Enable only after verifying interface status, IPv4/IPv6 binding and manual WAN shutdown protection. A down/up pair is not atomic.','仅在验证接口状态、双栈出口绑定和人工断线保护后勾选。down/up 不是原子操作。'),'0');
  flag('native',t('Native redial stall fallback','原生重拨异常兜底'),t('Only previously healthy, non-pending offline PPPoE with explicit link-exit evidence and no pppd.','仅此前健康、非拨号中、明确链路退出且无 pppd 的离线情况。'),'1');
  flag('stale',t('Stale online recovery','PPPoE 假在线恢复'),t('Requires qualified multi-provider ICMP/TCP failure; both stacks if IPv6 is configured.','要求经验证的多服务商 ICMP/TCP 全部失败；配置 IPv6 时须双栈共同失败。'),'1');
  const number=(key,en,cn,min,max,def)=>{const x=s.taboption('advanced',form.Value,key,t(en,cn));x.datatype='range('+min+','+max+')';x.default=String(def);x.rmempty=false;};
  number('startup','Startup guard (s)','开机/服务启动保护（秒）',60,600,120);number('settle','Online settling (s)','WAN 上线保护（秒）',30,300,60);number('grace','Native stall grace (s)','原生重拨等待（秒）',60,900,120);number('interval','Probe interval (s)','检测间隔（秒）',15,120,30);number('timeout','Probe timeout (s)','单次探测超时（秒）',1,5,2);number('failures','Failed rounds','连续失败轮数',2,5,3);number('cooldown','Base cooldown (s)','恢复冷却基数（秒）',120,900,300);number('retries','Maximum attempts per incident','单次故障最大尝试次数',1,3,3);
  o=s.taboption('targets',form.DynamicList,'target4',t('IPv4 website targets','IPv4 网站检测目标'),t('2–4 hostnames (or public IPv4 addresses). A records, ICMP and TCP/443.','2–4 个域名（或公网 IPv4 地址）。分别解析 A 记录，检测 ICMP 与 TCP 443。'));o.datatype='or(hostname,ip4addr("nomask"))';o.rmempty=false;
  o=s.taboption('targets',form.DynamicList,'target6',t('IPv6 website targets','IPv6 网站检测目标'),t('2–4 hostnames (or global IPv6 addresses). AAAA records; unknown providers count as one group.','2–4 个域名（或全球单播 IPv6 地址）。分别解析 AAAA 记录，自定义服务商保守归为一组。'));o.datatype='or(hostname,ip6addr("nomask"))';o.rmempty=false;

 return m;
}
return view.extend({
 load(){return Promise.all([getStatus().catch(()=>({})),uci.load('pppoe-guard')]);},
 render(data){
  const body=E('div',{'aria-live':'polite'},[dashboard(data[0]||{})]);
  const refresh=()=>getStatus().then(s=>L.dom.content(body,dashboard(s))).catch(()=>L.dom.content(body,dashboard({})));
  poll.add(refresh,5);
  const download=pg.button(t('Export logs','导出完整日志'),ui.createHandlerFn(this,()=>exportAll().catch(notify)),'primary');
  const m=makeForm();
  return Promise.resolve(m.render()).then(node=>E('div',{'class':'pg-root'},[
   pg.style(),body,
   pg.card([pg.head(t('Service settings','服务设置')),E('div',{'class':'pg-settings'},[node])]),
   pg.card([E('div',{'class':'pg-log-action'},[
    E('div',{},[E('h3',{},[t('Diagnostics','运行日志')]),pg.muted(t('Full diagnostics are exported on demand.','完整日志按需导出，不在页面展示。'))]),
    download
   ])]),
   E('p',{'class':'pg-footer'},['1.0.0 RC4 · '+t('Development preview','开发预览')])
  ]));
 }
});
