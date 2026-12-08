#!/usr/bin/env python3
"""Runs actual ash daemon in relocated fixtures. All WAN/network commands mocked.
No hardware, live WAN, ARM binary or opkg execution is implied."""
import concurrent.futures, os, pathlib, re, shutil, subprocess, tempfile, signal
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=(ROOT/'root/usr/sbin/pppoe-guard').read_text()
DEC=ROOT/'root/usr/share/pppoe-guard/decision.sh'
MOCK=r'''#!/bin/sh
name=${0##*/}; n=$(cat "$F/step"); scenario=$CASE
printf '%s %s %s\n' "$n" "$name" "$*" >> "$F/probecalls"
case "$name" in
 id) [ "$*" = "-u" ] || exit 7; echo 0;;
 sleep) echo $((n+1)) > "$F/step"; exit 0;;
 sync) [ "$scenario" != logfail ]; exit $?;;
 nslookup)
  case "$1" in -type=A|-type=AAAA) ;; *) [ "$scenario" != dns ]; exit $?;; esac
  if [ "$n" -ge 5 ]; then case "$scenario" in dns_outage|dns_only|dns_expired) exit 1;; dns_partial) [ "$2" != www.qq.com ] || exit 1;; esac; fi
  case "$2" in www.baidu.com) i=1;; www.taobao.com) i=2;; www.jd.com) i=3;; www.qq.com) i=4;; custom1.example) i=1;; custom2.example) i=2;; *) exit 1;; esac
  if [ "$scenario" = duplicate_dns ]; then i=1; fi
  if [ "$scenario" = cdnchange ] && [ "$n" -ge 5 ]; then i=$((i+10)); fi
  if [ "$scenario" = dnsfake ]; then ip=198.18.0.1
  elif [ "$1" = -type=A ]; then ip=110.242.70.$i
  else ip=2408:871a::${i}; fi
  printf 'Server: 127.0.0.1\nAddress: 127.0.0.1:53\n\nNon-authoritative answer:\nName: test.example\nAddress: %s\n' "$ip"
  if [ "$scenario" = alternate ]; then if [ "$1" = -type=A ]; then echo "Name: test.example"; echo "Address: 120.95.157.$i"; else echo "Name: test.example"; echo "Address: 2409:871a::$i"; fi; fi
  exit 0;;
 logger) exit 0;;
 uci)
  case "$*" in *'changes '*) [ "$scenario" = uncommitted ] && [ "$n" -ge 5 ] && echo 'modified'; exit 0;; esac
  key=${3##*.}; case "$3" in
  network.wan.proto) echo pppoe;; network.wan.device|network.wan.ifname) echo eth4;; network.wan.ipv6) [ "$scenario" = ipv4only ] && echo 0 || echo auto;;
  pppoe-guard.main.*) case "$key" in enabled) echo 1;; native) [ "$scenario" = native_disabled ] && echo 0 || echo 1;; stale) [ "$scenario" = stale_disabled ] && echo 0 || echo 1;; qualified) [ "$scenario" = unqualified ] && echo 0 || echo 1;; mode) [ "$scenario" = monitor ] && echo monitor || echo auto;; startup|grace) echo 60;; settle) echo 30;; interval) echo 15;; timeout) echo 1;; failures) echo 2;; cooldown) echo 120;; retries) echo 1;; target4) echo 'www.baidu.com www.taobao.com www.jd.com www.qq.com';; target6) if [ "$scenario" = same_provider ]; then echo 'custom1.example custom2.example'; else echo 'www.baidu.com www.taobao.com www.jd.com www.qq.com'; fi;; *) exit 1;; esac;; *) exit 1;; esac;;
 ubus)
  case "$5" in
   down|up) echo "$5" >> "$F/actions"; echo "$n $5" >> "$F/actionsteps"; if [ "$scenario" = upfail ] && [ "$5" = up ]; then exit 1; fi; exit 0;;
   status)
    if [ "$scenario" = invalidstatus ] && [ "$n" -ge 5 ]; then echo '{"up":true}'; exit 0; fi
    up=true; pending=false; auto=true; avail=true; err='[]'; age=$((n*60+3600));
    if [ "$scenario" = manual_race ] && [ "$n" -ge 6 ]; then
     c=$(cat "$F/statuscount" 2>/dev/null); c=${c:-0}; echo $((c+1)) > "$F/statuscount"
     [ "$c" -eq 0 ] || auto=false
    fi
    if [ "$n" -ge 5 ]; then
     case "$scenario" in native|native_disabled|auth|manual|pending|native_active|noevidence|boot_offline) up=false; age=0;; esac
     case "$scenario" in native|native_disabled|native_active|manual|pending) err='[{"code":"HANGUP"}]';; auth) err='[{"code":"PEER_AUTH_FAILED"}]';; esac
     [ "$scenario" != manual ] || auto=false
     [ "$scenario" != pending ] || pending=true
    fi
    if [ "$scenario" = boot_offline ]; then up=false; age=0; err='[{"code":"HANGUP"}]'; fi
    if [ "$scenario" = native_normal ] && [ "$n" = 5 ]; then up=false; pending=true; age=0; fi
    if [ "$scenario" = native ] && grep -q '^up$' "$F/actions"; then up=true; age=$((n*60)); err='[]'; fi
    printf '{"up":%s,"pending":%s,"available":%s,"autostart":%s,"proto":"pppoe","l3_device":"pppoe-wan","device":"eth4","uptime":%s,"errors":%s}\n' "$up" "$pending" "$avail" "$auto" "$age" "$err";;
   *) exit 1;; esac;;
 jsonfilter)
  expr=$4; expr=${expr#@}; expr=$(printf '%s' "$expr" | sed 's/\[\*\]/[]?/g')
  printf '%s' "$2" | jq -r "$expr | select(. != null)" 2>/dev/null;;
 ip)
  printf '%s\n' "$*" >> "$F/ipcalls"
  if [ "$1" = -6 ] && [ "$2" = -o ]; then
   [ "$scenario" != v6unavailable ] || exit 2
   src=2408:1234:5678::2
   if [ "$scenario" = sourcechange ] && [ "$n" -ge 5 ]; then src=2408:1234:5679::2; fi
   if [ "$scenario" = sourcelost ] && [ "$n" -ge 5 ]; then exit 0; fi
   if [ "$scenario" = sourcedeprecated ] && [ "$n" -ge 5 ]; then echo "19: pppoe-wan inet6 $src/64 scope global deprecated"; exit 0; fi
   echo "19: pppoe-wan inet6 $src/64 scope global dynamic noprefixroute"
   if [ "$scenario" = sourceambiguous ] && [ "$n" -ge 5 ]; then echo '19: pppoe-wan inet6 2408:1234:567a::2/64 scope global dynamic'; fi
   exit 0
  fi
  if [ "$1" = -6 ]; then
   case "$*" in *' from 2408:1234:567'*) ;; *) exit 2;; esac
   if [ "$scenario" = wrongv6route ] && [ "$n" -ge 5 ]; then echo '2400:3200::1 dev br-lan'; exit 0; fi
  fi
  if [ "$scenario" = routeunknown ] && [ "$n" -ge 5 ]; then exit 2; fi
  if [ "$scenario" = v6unavailable ] && [ "$1" = -6 ]; then exit 2; fi
  echo '203.0.113.1 dev pppoe-wan src 192.0.2.1';;
 pidof)
  if [ "$scenario" = native_active ] && [ "$n" -ge 5 ]; then echo 123; exit 0; fi; exit 1;;
 ping|ping6|ucode)
  fail=0; [ "$n" -lt 5 ] || case "$scenario" in stale|stale_disabled|manual_race|monitor|unqualified|upfail|retries|logfail|uncommitted|bindunknown|icmp_only|ipv4only|partial|same_provider|routeunknown|v6unavailable|sourcelost|sourceambiguous|sourcedeprecated|wrongv6route|sourcechange|dns_outage|dns_partial|cdnchange|alternate) fail=1;; esac
  if [ "$scenario" = dns_expired ] && [ "$n" -ge 8 ]; then fail=1; fi
  if [ "$scenario" = transient ] && [ "$n" = 5 ]; then fail=1; fi
  if [ "$scenario" = single_site ] && [ "$n" -ge 5 ]; then case " $* " in *" 110.242.70.1 "*|*" 2408:871a::1 "*) fail=1;; esac; fi
  [ "$scenario" != stale ] || ! grep -q '^up$' "$F/actions" || fail=0
  if [ "$scenario" = partial ]; then [ "$name" != ping6 ] || fail=0; [ "$name" != ucode ] || [ "$2" != 6 ] || fail=0; fi
  [ "$scenario" != icmp_only ] || [ "$name" != ucode ] || fail=0
  if [ "$scenario" = alternate ]; then case "$*" in *120.95.157.*|*2409:871a::*) fail=0;; esac; fi
  if [ "$name" = ucode ]; then
   [ "$4" = 443 ] || { echo 'unknown args'; exit 0; }
   if [ "$2" = 6 ]; then
    printf '%s\n' "$*" >> "$F/tcpcalls"
    case "$7" in 2408:1234:5678::2|2408:1234:5679::2) ;; *) echo 'unknown source'; exit 0;; esac
   fi
   if [ "$scenario" = bindunknown ] && [ "$n" -ge 5 ]; then echo 'unknown bind'; exit 0; fi
   if [ "$fail" = 1 ]; then echo 'fail 110'; exit 0; fi
   echo 'ok 0'; exit 0
  fi
  if [ "$fail" = 1 ]; then echo '1 packets transmitted, 0 packets received, 100% packet loss'; exit 1; fi
  echo '1 packets transmitted, 1 packets received'; exit 0;;
 *) exit 7;;
esac
'''
def run_case(name,expected):
 with tempfile.TemporaryDirectory(prefix='pppoe-guard-test-') as d:
  f=pathlib.Path(d); b=f/'bin';b.mkdir(); (f/'step').write_text('0\n');(f/'actions').touch();(f/'ipcalls').touch();(f/'tcpcalls').touch();(f/'probecalls').touch();(f/'actionsteps').touch()
  for n in ['id','sleep','sync','nslookup','logger','uci','ubus','jsonfilter','ip','pidof','ping','ping6','ucode']:
   q=b/n;q.write_text(MOCK);q.chmod(0o755)
  for q in ['etc/config','sys/class/net/eth4','sys/class/net/pppoe-wan']:(f/q).mkdir(parents=True,exist_ok=True)
  (f/'sys/class/net/eth4/carrier').write_text('1\n');(f/'sys/class/net/pppoe-wan/ifindex').write_text('17\n');(f/'etc/config/network').write_text('fixture network\n');shutil.copy(ROOT/'root/etc/config/pppoe-guard',f/'etc/config/pppoe-guard')
  s=SRC.replace('PATH=/usr/sbin:/usr/bin:/sbin:/bin',f'PATH={b}:/usr/bin:/bin').replace('R=/tmp/pppoe-guard',f'R={f}/runtime').replace('P=/etc/pppoe-guard-events',f'P={f}/persist').replace('/usr/share/pppoe-guard/decision.sh',str(DEC)).replace('/etc/config/',str(f/'etc/config')+'/').replace('/sys/class/net/',str(f/'sys/class/net')+'/').replace('/tmp/sysupgrade',str(f/'sysupgrade')).replace('/tmp/.failsafe',str(f/'failsafe'))
  # BusyBox ash builds may execute applets internally rather than search PATH.
  # Force relocated test commands through explicit shell functions/paths.
  commands=['id','sleep','sync','nslookup','logger','uci','ubus','jsonfilter','ip','pidof','ping','ping6','ucode']
  wrappers='\n'.join(n+'() { "'+str(b/n)+'" "$@"; }' for n in commands)
  s=s.replace('export PATH LC_ALL=C','export PATH LC_ALL=C\n'+wrappers,1)
  s=s.replace('timeout -k 1 4 nslookup','/usr/bin/timeout -k 1 4 "'+str(b/'nslookup')+'"')
  s=s.replace('timeout -k 1 3 nslookup','/usr/bin/timeout -k 1 3 "'+str(b/'nslookup')+'"')
  s=s.replace('timeout -k 1 "$((tout+2))" "$p"','/usr/bin/timeout -k 1 "$((tout+2))" "'+str(b)+'/$p"')
  s=s.replace('timeout -k 1 "$((tout+2))" ucode','/usr/bin/timeout -k 1 "$((tout+2))" "'+str(b/'ucode')+'"')
  s=re.sub(r'compat\(\) \{\n.*?\n\}', 'compat() { '+('return 1' if name=='mismatch' else 'return 0')+'; }',s,flags=re.S)
  s=re.sub(r'monotime\(\) \{[^\n]*\}',f'monotime() {{ echo $((1000+$(cat {f}/step)*60)); }}',s)
  s=s.replace('while :; do','while [ "$(cat '+str(f/'step')+')" -lt 11 ]; do')
  envcase='stale' if name=='mismatch' else name
  if name=='carrier':
   (f/'sys/class/net/eth4/carrier').write_text('0\n');envcase='stale'
  if name=='pause':
   (f/'runtime').mkdir();(f/'runtime/pause').touch();envcase='stale'
  script=f/'daemon';script.write_text(s)
  with subprocess.Popen(['busybox','ash',str(script)],env={**os.environ,'F':d,'CASE':envcase},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True) as proc:
   try:
    stdout,stderr=proc.communicate(timeout=300)
   except subprocess.TimeoutExpired:
    os.killpg(proc.pid,signal.SIGKILL)
    stdout,stderr=proc.communicate()
    log=(f/'runtime/run.log').read_text() if (f/'runtime/run.log').exists() else ''
    return name,False,f'fixture timeout (300s)\\n{stderr[-1000:]}\\n{log[-2500:]}'
   out=subprocess.CompletedProcess(proc.args,proc.returncode,stdout,stderr)
  actions=(f/'actions').read_text().splitlines();log=(f/'runtime/run.log').read_text() if (f/'runtime/run.log').exists() else ''
  status=(f/'runtime/status').read_text() if (f/'runtime/status').exists() else ''
  passed=out.returncode==0 and actions==expected and ('state=HEALTHY' in log or name in {'carrier','pause','boot_offline'} or (name in {'v6unavailable','dnsfake'} and 'state=DEGRADED' in log))
  if expected and 'ACTION intent=' not in log: passed=False
  if expected:
   # Every recovery intent must carry a valid fault/offline incident ID.
   intents=[line for line in log.splitlines() if ' ACTION intent=' in line]
   prefix='offline' if name=='native' else 'fault'
   passed=passed and bool(intents) and all(re.search(r'\bevent='+prefix+r'-[0-9a-f]+-\d+-\d+\s',line) for line in intents)
  if name=='stale' and 'healthy verified' not in log: passed=False
  if name=='cdnchange': passed=passed and log.count('DNS primary endpoint changed')>=3
  if name=='dns_outage': passed=passed and 'DNS resolution=cached' in log and 'dns4=cached' in log
  if name in {'dns_partial','dns_expired'}: passed=passed and 'DNS resolution=unknown' in log
  if name=='duplicate_dns': passed=passed and 'baseline_qualified' not in log
  if name=='dns_only': passed=passed and 'state=SUSPECT' not in log
  if name=='alternate': passed=passed and 'alternate_reachable' in (f/'runtime/summary4').read_text()
  if name=='healthy':
   summary=(f/'runtime/summary4').read_text() if (f/'runtime/summary4').exists() else ''
   calls=(f/'probecalls').read_text().splitlines()
   passed=passed and 'history:' not in summary and 'tcp:skip/skip' in summary and not any(int(x.split()[0])>=3 and x.split()[1]=='ucode' for x in calls)
   passed=passed and not any('example.com' in x and 'nslookup' in x for x in calls)
  if name=='stale':
   # Second failed round is the final confirmation; exactly one WAN action
   # pair, with no third probe round before it.
   calls=(f/'probecalls').read_text().splitlines()
   step=int((f/'actionsteps').read_text().split()[0]) if actions else -1
   passed=passed and step==6 and sum(x.startswith('6 ucode ') for x in calls)==8
  if name=='transient': passed=passed and 'state=SUSPECT' in log and 'ACTION intent=' not in log
  if name=='manual_race': passed=passed and 'final gate denied' in log
  if name=='single_site': passed=passed and 'state=SUSPECT' not in log
  if name=='dnsfake': passed=passed and 'DNS resolution=unknown' in log
  if name=='healthy':
   calls=(f/'ipcalls').read_text(); tcp=(f/'tcpcalls').read_text(); passed=passed and 'from 2408:1234:5678::2 oif pppoe-wan' in calls and '2408:1234:5678::2' in tcp
  if name=='sourcechange':
   calls=(f/'ipcalls').read_text(); passed=passed and 'from 2408:1234:5679::2 oif pppoe-wan' in calls and log.count('IPv6 source context changed')>=2
  if '2408:1234:' in log: passed=False
  if name=='logfail'  and 'intent=stale' in log: passed=False
  if not passed: return name,False,f'expected {expected} got {actions}; rc={out.returncode}\n{out.stderr[-1000:]}\n{log[-2500:]}\n{status}'
  return name,True,f'actions={actions}'
CASES={'healthy':[], 'stale':['down','up'], 'native':['up'], 'native_normal':[], 'native_active':[], 'manual':[], 'pending':[], 'auth':[], 'noevidence':[], 'boot_offline':[], 'monitor':[], 'unqualified':[], 'mismatch':[], 'icmp_only':[], 'partial':[], 'ipv4only':['down','up'], 'routeunknown':[], 'v6unavailable':[], 'bindunknown':[], 'same_provider':[], 'logfail':[], 'retries':['down','up'], 'upfail':['down','up'], 'uncommitted':[], 'carrier':[], 'pause':[], 'dns':[], 'invalidstatus':[], 'sourcechange':[], 'sourcelost':[], 'sourceambiguous':[], 'sourcedeprecated':[], 'wrongv6route':[], 'dns_outage':['down','up'], 'dns_only':[], 'dns_expired':[], 'dns_partial':[], 'cdnchange':[], 'duplicate_dns':[], 'dnsfake':[], 'alternate':[], 'transient':[], 'single_site':[], 'manual_race':[], 'native_disabled':[], 'stale_disabled':[]}
if __name__=='__main__':
 import sys
 selected=sys.argv[1:] or list(CASES)
 if len(set(selected))!=len(selected) or any(k not in CASES for k in selected):
  raise SystemExit('Unknown or duplicate test case')
 workers=int(os.environ.get('PG_TEST_WORKERS','2'))
 if not 1<=workers<=6: raise SystemExit('Invalid worker count')
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
  futures={pool.submit(run_case,k,CASES[k]):k for k in selected}
  for future in concurrent.futures.as_completed(futures):
   name=futures[future]
   try: k,ok,msg=future.result()
   except Exception as exc: k,ok,msg=name,False,repr(exc)
   results.append((k,ok,msg))
   print(('PASS' if ok else 'FAIL'),k,msg,flush=True)
 print(f'{sum(ok for _,ok,_ in results)}/{len(selected)} passed',flush=True)
 raise SystemExit(len(results)!=len(selected) or not all(ok for _,ok,_ in results))
