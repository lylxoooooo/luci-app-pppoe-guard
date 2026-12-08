#!/usr/bin/env python3
"""Check exact package bytes, explicit parent dirs, and migration script with mock UCI.
No real router or opkg execution."""
from pathlib import Path, PurePosixPath
import tempfile, subprocess, os, json, tarfile, io, hashlib, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_ipk import build,entries
old4='223.5.5.5 119.29.29.29 180.76.76.76 114.114.114.114';old6='2400:3200::1 2402:4e00:: 2400:da00::6666 240c::6666';new='www.baidu.com www.taobao.com www.jd.com www.qq.com'
with tempfile.TemporaryDirectory() as t:
 d=Path(t); b=d/'bin';b.mkdir()
 mock=b/'uci';mock.write_text('''#!/usr/bin/env python3
import os,sys,json
p=os.environ['MOCK_CONFIG'];d=json.load(open(p));op=sys.argv[2];k=sys.argv[3] if len(sys.argv)>3 else ''
if op=='get':
 if k not in d:sys.exit(1)
 print(d[k]);sys.exit(0)
if op=='set':k,v=k.split('=',1);d[k]=v
elif op=='delete':d.pop(k,None)
elif op=='add_list':k,v=k.split('=',1);d[k]=(d.get(k,'')+' '+v).strip()
elif op!='commit':sys.exit(1)
json.dump(d,open(p,'w'))
''');mock.chmod(0o755)
 for n in ['guard','rpcd']:
  x=b/n;x.write_text('#!/bin/sh\nprintf "%s %s\\n" "${0##*/}" "$*" >>"$MOCK_ACTIONS"\n');x.chmod(0o755)
 src=(ROOT/'packaging/postinst').read_text().replace('/etc/init.d/pppoe-guard',str(b/'guard')).replace('/etc/init.d/rpcd',str(b/'rpcd')).replace('/tmp/luci-indexcache',str(d/'index'))
 f=d/'postinst';f.write_text(src)
 def test(label,v4,v6,upgrade,offline=False):
  config=d/'cfg';actions=d/'actions';actions.write_text('');keys=lambda k:'pppoe-guard.main.'+k
  cfg={keys('target4'):v4,keys('target6'):v6,keys('mode'):'monitor' if upgrade else 'auto',keys('qualified'):'0' if upgrade else '1',keys('native'):'0' if upgrade else '1',keys('stale'):'0' if upgrade else '1',keys('retries'):'3' if upgrade else '1',keys('enabled'):'0' if upgrade else '1',keys('autostart'):'0' if upgrade else '1',keys('interval'):'60'};config.write_text(json.dumps(cfg))
  e=dict(os.environ,PATH=str(b)+':'+os.environ['PATH'],MOCK_CONFIG=str(config),MOCK_ACTIONS=str(actions),PKG_UPGRADE=str(int(upgrade)),IPKG_INSTROOT='/image' if offline else '')
  subprocess.run(['busybox','ash',str(f)],env=e,check=True)
  out=json.loads(config.read_text());expected=cfg.copy()
  if upgrade and not offline:
   expected.update({keys('mode'):'auto',keys('qualified'):'1',keys('native'):'1',keys('stale'):'1',keys('retries'):'1'})
   if v4==old4:expected[keys('target4')]=new
   if v6==old6:expected[keys('target6')]=new
  assert out==expected,(label,out,expected)
  assert actions.read_text()==('' if offline else 'guard enable\nguard start\nrpcd reload\n')
  print('PASS',label)
 test('RC2 defaults migrate',old4,old6,True)
 test('mixed customized target retained','www.example.com www.qq.com',old6,True)
 test('already updated config idempotent',new,new,True)
 test('fresh install retains new defaults',new,new,False)
 test('offline root no service or UCI changes',old4,old6,True,True)
 a=build(d/'one');c=build(d/'two');assert a.read_bytes()==c.read_bytes();print('PASS deterministic build')
 with tarfile.open(a,'r:gz') as outer:
  assert set(x.name for x in outer.getmembers())=={'./debian-binary','./data.tar.gz','./control.tar.gz'}
  assert outer.extractfile('./debian-binary').read()==b'2.0\n'
  data=outer.extractfile('./data.tar.gz').read();ctrl=outer.extractfile('./control.tar.gz').read()
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as tf:
  dirs=set();files={}
  for m in tf:
   q=m.name.removeprefix('./');assert m.isdir() or m.isfile()
   for parent in PurePosixPath(q).parents:
    if str(parent)!='.':assert str(parent) in dirs,(q,parent)
   if m.isdir():dirs.add(q.rstrip('/'))
   else:files[q]=(tf.extractfile(m).read(),m.mode)
  expected={k:(v,m) for k,v,m in entries(ROOT/'root')+entries(ROOT/'htdocs','www/')};assert files==expected
  config=files['etc/config/pppoe-guard'][0].decode()
  for key,value in {'enabled':'1','autostart':'1','mode':'auto','qualified':'1','native':'1','stale':'1','retries':'1'}.items():
   assert f" option {key} '{value}'\n" in config
  print('PASS archive directory order / file bytes / modes',len(dirs),'dirs',len(files),'files')
 with tarfile.open(fileobj=io.BytesIO(ctrl),mode='r:gz') as tf:
  control=tf.extractfile('./control').read().decode();assert 'Version: 1.0.0~rc4\n' in control
  deps=next(l[9:] for l in control.splitlines() if l.startswith('Depends: ')).split(', ')
  assert len(deps)==15
  for k in ('postinst','postrm','prerm'):assert tf.getmember('./'+k).mode==0o755
  print('PASS control version / dependency count / script modes')
print('8/8 passed')
