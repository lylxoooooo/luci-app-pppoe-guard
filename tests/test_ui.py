#!/usr/bin/env python3
"""Single-page LuCI mock browser regression. No actual WAN/RPC."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
res=root/'htdocs/luci-static/resources'
ui=(res/'pppoe-guard/ui.js').read_text()
status=(res/'view/pppoe-guard/status.js').read_text()
mock='''
window.E=(tag,attrs={},children=[])=>{let e=document.createElement(tag);for(const [k,v] of Object.entries(attrs||{})){if(k==='click')e.addEventListener('click',v);else e.setAttribute(k,v);}for(const c of [children].flat(Infinity)){if(c==null)continue;e.append(c instanceof Node?c:document.createTextNode(String(c)));}return e;};
window.L={dom:{content:(node,c)=>node.replaceChildren(...[c].flat())}};
window.baseclass={extend:x=>x};window.view={extend:x=>x};window.poll={add:fn=>{window.tick=fn;}};
window.notifications=[];window.ui={createHandlerFn:(ctx,fn)=>fn,addNotification:(...x)=>window.notifications.push(x)};
window.calls=[];window.rpc={declare:({method})=>async()=>{calls.push(method);if(method==='status')return window.fixture;if(method==='export_begin')return {result:'ok',token:'abc',size:4,chunk:16384,filename:'pppoe-guard-20261208-123456.log'};if(method==='export_chunk')return {result:'ok',data:'dGVzdA=='};throw Error('Unexpected RPC '+method);}};
window.keys=[];window.form={Map:class{section(){return {tab(){},taboption(tab,type,key){keys.push(key);return {value(){}};}}}render(){return Promise.resolve(E('div',{'class':'cbi-map'},['Mock native LuCI form']));}},Flag:1,ListValue:2,Value:3,DynamicList:4,NamedSection:5};window.uci={load:async()=>{}};
'''
f={'running':'1','now':'1200','updated':'1199','state':'HEALTHY','mode':'monitor','up':'true','pending':'false','ipv4':'healthy','ipv6':'healthy','total':'0','reason':'monitor_only','summary4':'PRIVATE_RAW_MARKER','summary6':'PRIVATE_RAW_MARKER'}
with sync_playwright() as p:
 opts={'args':['--no-sandbox']}
 if os.environ.get('PG_CHROMIUM'): opts['executable_path']=os.environ['PG_CHROMIUM']
 b=p.chromium.launch(**opts)
 page=b.new_page(viewport={'width':1440,'height':1050},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html lang="zh-cn"><head><meta charset="utf-8"></head><body style="margin:24px"><main id="view"></main></body></html>')
 page.evaluate(mock);page.evaluate('(x)=>window.fixture=x',f);page.evaluate('(x)=>window.pg=new Function(x)()',ui)
 page.evaluate('async(x)=>{window.statusView=new Function(x)();document.querySelector("#view").replaceChildren(await statusView.render(await statusView.load()));}',status)
 assert page.locator('.pg-stat').count()==3
 assert page.locator('.pg-mode').inner_text()=='仅监控 · 不执行恢复'
 assert page.locator('.pg-settings .cbi-map').count()==1
 assert set(page.evaluate('keys'))=={'enabled','autostart','mode','qualified','native','stale','startup','settle','grace','interval','timeout','failures','cooldown','retries','target4','target6'}
 assert page.locator('pre, .pg-probe-wrap, .pg-log-list').count()==0
 assert 'PRIVATE_RAW_MARKER' not in page.locator('#view').inner_text()
 assert page.evaluate('calls')==['status']
 with page.expect_download() as d:page.get_by_role('button',name='导出完整日志').click()
 assert Path(d.value.path()).read_bytes()==b'test'
 assert page.evaluate('calls')==['status','export_begin','export_chunk']
 page.evaluate('async()=>{fixture.updated="1";await tick();}')
 assert page.get_by_text('状态待更新',exact=False).count()==1
 assert page.get_by_text('正常',exact=False).count()==0
 page.evaluate('async()=>{fixture.updated="1199";fixture.mode="auto";fixture.reason="trial_not_confirmed";fixture.ipv6="disabled";await tick();}')
 assert page.get_by_text('真机试运行尚未确认',exact=False).count()==1
 assert page.get_by_text('未启用',exact=False).count()==1
 page.evaluate('async()=>{fixture.running="0";fixture.configured_enabled="0";await tick();}')
 assert page.get_by_text('已停用',exact=False).count()==1
 page.evaluate('async()=>{fixture.running="1";fixture.mode="monitor";fixture.reason="monitor_only";fixture.ipv6="healthy";await tick();}')
 assert page.locator('.pg-root').evaluate('(n)=>n.scrollWidth<=n.clientWidth+2')
 assert 1278<=page.locator('.pg-root').bounding_box()['width']<=1282
 out=os.environ.get('PG_PREVIEW')
 if out:page.screenshot(path=str(Path(out)/'RC4-desktop.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844})
 assert page.locator('.pg-root').evaluate('(n)=>n.scrollWidth<=n.clientWidth+2')
 if out:page.screenshot(path=str(Path(out)/'RC4-mobile.png'),full_page=True)
 page.emulate_media(color_scheme='dark')
 assert page.locator('.pg-root').evaluate('(n)=>getComputedStyle(n).getPropertyValue("--pg-bg").trim()')=='#20272e'
 assert not errors,errors
 assert page.evaluate('notifications.length')==0
 b.close()
 print('PASS compact status / native settings mock / no raw diagnostics / on-demand export / stale state / recovery guard / disabled state / mobile / dark')
