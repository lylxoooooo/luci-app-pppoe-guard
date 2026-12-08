#!/usr/bin/env python3
"""RPC shell implementation with relocated paths; JSON helpers mocked with jq.
Checks bounded snapshot bytes, clear/pause guards and input rejection. No router access."""
import base64, json, pathlib, subprocess, tempfile, os, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='pppoe-rpc-') as d:
 f=pathlib.Path(d); r=f/'run'; p=f/'persist'; b=f/'bin'; r.mkdir();p.mkdir();b.mkdir()
 src=(ROOT/'root/usr/libexec/rpcd/pppoe.guard').read_text().replace('PATH=/usr/sbin:/usr/bin:/sbin:/bin',f'PATH={b}:/usr/bin:/bin').replace('R=/tmp/pppoe-guard',f'R={r}').replace('P=/etc/pppoe-guard-events',f'P={p}').replace('/usr/share/libubox/jshn.sh',str(f/'jshn.sh')).replace('/etc/openwrt_release',str(f/'release')).replace('/etc/sbe-build-epoch',str(f/'epoch')).replace('/etc/init.d/pppoe-guard restart',str(b/'restart'))
 (f/'rpc').write_text(src);(f/'release').write_text("DISTRIB_RELEASE='R26.12.06'\n");(f/'epoch').write_text('1796569757\n')
 (f/'jshn.sh').write_text('''json_init() { J='{}'; }
json_add_string() { J=$(printf '%s' "$J" | jq -c --arg k "$1" --arg v "$2" '.+{($k):$v}'); }
json_add_int() { J=$(printf '%s' "$J" | jq -c --arg k "$1" --argjson v "$2" '.+{($k):$v}'); }
json_dump() { printf '%s\\n' "$J"; }
''')
 for n,code in {'uci':'case "$3" in *.target4) echo 223.5.5.5;; *.mode) echo monitor;; *.enabled|*.autostart) echo 1;; esac; exit 0','ubus':'''echo '{"pppoe-guard":{"instances":{"instance1":{"running":true}}}}' ''','jsonfilter':'''expr=${4#@}; expr=$(printf '%s' "$expr" | sed 's/\\[\\*\\]/[]?/g'); printf '%s' "$2" | jq -r "$expr | select(. != null)"''','restart':'exit 0'}.items():
  x=b/n;x.write_text('#!/bin/sh\n'+code+'\n');x.chmod(0o755)
 def call(method,args=None):
  o=subprocess.run(['busybox','ash',str(f/'rpc'),'call',method],input=json.dumps(args or {}),text=True,capture_output=True,check=True);return json.loads(o.stdout)
 def check(label,cond):
  if not cond: raise AssertionError(label)
  print('PASS',label)
 check('RPC registration', 'export_chunk' in json.loads(subprocess.check_output(['busybox','ash',str(f/'rpc'),'list'])))
 (r/'status').write_text('state=HEALTHY\nup=true\nupdated=123\nreason=watching\nsecret=must-not-expose\n')
 st=call('status');check('status allowlist',st['state']=='HEALTHY' and 'secret' not in st)
 # Export raw status file is normally daemon-generated, but avoid artificial unknown fields in fixture.
 (r/'status').write_text('state=HEALTHY\nup=true\nupdated=123\nreason=watching\n')
 (r/'summary4').write_text('223.5.5.5=icmp:ok\n');(r/'summary6').write_text('2400:3200::1=icmp:ok\n');(r/'p-4-1.detail').write_text('110.242.70.57:ok/0 ')
 (r/'run.log.1').write_bytes(b'old\n'*130000);(r/'run.log').write_bytes(b'new\n'*130000);(p/'events.log.1').write_bytes(b'old event\n'*26000);(p/'events.log').write_bytes(b'new event\n'*26000)
 m=call('export_begin');check('large snapshot metadata',m['result']=='ok' and 1000000<m['size']<1600000)
 original=(r/'export').read_bytes();(r/'run.log').write_text('later event\n');buf=bytearray()
 for i in range((m['size']+m['chunk']-1)//m['chunk']):
  res=call('export_chunk',{'token':m['token'],'index':i});assert res['result']=='ok',res;buf.extend(base64.b64decode(res['data']))
 check('full immutable export byte equality',bytes(buf)==original and len(buf)==m['size'] and b'later event' not in buf and b'110.242.70.57:ok/0' in buf)
 check('reject bad token',call('export_chunk',{'token':'../etc/shadow','index':0})['result']=='bad_request')
 check('reject wrong token',call('export_chunk',{'token':'aaaa','index':0})['result']=='expired')
 check('reject command-like index',call('export_chunk',{'token':m['token'],'index':'0;touch /tmp/bad'})['result']=='bad_request')
 check('reject out of range index',call('export_chunk',{'token':m['token'],'index':99999})['result']=='bad_request')
 check('pause',call('pause')['result']=='ok' and (r/'pause').is_file());check('resume',call('resume')['result']=='ok' and not (r/'pause').exists())
 (r/'guard.state').write_text('1 1234 1\n');(r/'inflight').touch();check('clear blocked during recovery',call('clear')['result']=='busy');(r/'inflight').unlink()
 check('clear leaves guard intact',call('clear')['result']=='ok' and (r/'guard.state').read_text()=='1 1234 1\n' and not (p/'events.log').exists())
 check('unknown RPC refused',call('exec',{'command':'reboot'})['result']=='bad_request')
 check('service reload fixed command',call('reload')['result']=='ok')
 print('14/14 passed')
