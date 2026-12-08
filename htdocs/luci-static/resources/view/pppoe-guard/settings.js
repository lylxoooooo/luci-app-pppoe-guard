'use strict';
'require view';
'require form';
'require uci';
'require pppoe-guard.ui as pg';
const zh = /^zh(?:-|_|$)/i.test(document.documentElement.lang || '');
const t = (en, cn) => zh ? cn : en;
return view.extend({
 load(){return uci.load('pppoe-guard');},
 render(){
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
  return Promise.resolve(m.render()).then(node=>E('div',{'class':'pg-root'},[pg.style(),pg.hero(t('Settings','守护设置'),t('Tune monitoring without changing the native network configuration.','仅调整守护策略，不修改原生网络配置。')),pg.note(t('Keep monitor mode during hardware acceptance. Save & Apply only reloads the guard.','真机验收前保持仅监控。保存并应用仅重载守护服务，不主动重拨。')),E('section',{'class':'pg-card pg-settings'},[node])]));
 }
});
