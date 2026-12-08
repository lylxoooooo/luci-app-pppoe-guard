#!/usr/bin/env python3
"""Chromium smoke test with a small LuCI DOM/RPC mock and target theme CSS.
Does not execute the actual router's LuCI runtime or real RPCs."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os, sys
root=Path(__file__).resolve().parents[1]
res=root/'htdocs/luci-static/resources'
ui=(res/'pppoe-guard/ui.js').read_text()
status=(res/'view/pppoe-guard/status.js').read_text()
logs=(res/'view/pppoe-guard/logs.js').read_text()
settings=(res/'view/pppoe-guard/settings.js').read_text()
css=Path(os.environ.get('PG_THEME',str(root/'local/theme.css')))
mock='''
window.E=(tag,attrs={},children=[])=>{let e=document.createElement(tag);for(const [k,v] of Object.entries(attrs||{})){if(k==='click')e.addEventListener('click',v);else e.setAttribute(k,v);}for(const c of [children].flat(Infinity)){if(c==null)continue;e.append(c instanceof Node?c:document.createTextNode(String(c)));}return e;};
window.L={dom:{content:(node,c)=>node.replaceChildren(...[c].flat())}};window.baseclass={extend:x=>x};window.view={extend:x=>x};window.poll={add:()=>{}};window.ui={createHandlerFn:(ctx,fn)=>fn,addNotification:()=>{}};
window.rpc={declare:({method})=>async()=>method==='status'?window.fixture:method==='recent'?{result:'ok',text:window.sample}:method==='export_begin'?{result:'ok',token:'a',size:4,chunk:16384,filename:'pppoe-guard-example.log'}:method==='export_chunk'?{result:'ok',data:'dGVzdA=='}:{result:'ok'}};
window.form={Map:class{section(){return {tab(){},taboption(...x){return {value(){}}}}}render(){return Promise.resolve(E('div',{'class':'cbi-map'},['Mock native LuCI form']));}},Flag:1,ListValue:2,Value:3,DynamicList:4,NamedSection:5};window.uci={load:async()=>{}};
'''
f={'running':'1','now':'1200','updated':'1199','state':'HEALTHY','mode':'monitor','compatible':'1','qualified':'0','paused':'0','carrier':'1','up':'true','pending':'false','age':'93681','ipv4':'healthy','ipv6':'healthy','baseline4':'3/2','baseline6':'2/2','failures':'0','attempts':'0','total':'0','locked':'0','logok':'1','dns':'healthy','reason':'monitor_only', 'baseline_ready':'1','dns4':'ok','dns6':'ok','summary4':'www.baidu.com@110.242.70.57=icmp:ok/0/1199,tcp:skip/skip,history:ok/0/1120,learned:1/1 www.taobao.com@124.95.157.105=icmp:ok/0/1199,tcp:skip/skip,history:ok/0/1100,learned:1/1 www.jd.com@139.209.89.133=icmp:ok/0/1199,tcp:skip/skip,history:fail/110/1100,learned:1/0 www.qq.com@125.36.181.245=icmp:fail/1/1199,tcp:skip/skip,history:skip/skip/0,learned:0/0','summary6':'www.baidu.com@2408:871a::1=icmp:ok/0/1199,tcp:skip/skip,history:ok/0/1120,learned:1/1 www.taobao.com@2408:872f::1=icmp:ok/0/1199,tcp:skip/skip,history:ok/0/1100,learned:1/1 www.jd.com@2408:8736::1=icmp:unknown/route/1199,tcp:unknown/route,history:unknown/route/1199,learned:0/0 www.qq.com@2408:8711::1=icmp:ok/0/1199,tcp:skip/skip,history:ok/0/100,learned:1/1'}
sample='2026-12-08T02:02:45+0800 mono=93551 ver=1.0.0-rc3-1 event=boot-example INFO SERVICE started mode=monitor\n2026-12-08T02:04:49+0800 mono=93676 ver=1.0.0-rc3-1 event=boot-example WARN PROBE route_changed\n2026-12-08T02:05:00+0800 mono=93687 ver=1.0.0-rc3-1 event=fault-example INFO ACTION down_rc=0 up_rc=0'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1050},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html lang="zh-cn"><head><meta charset="utf-8"></head><body style="background:#eef1f3;margin:24px"><main id="view"></main></body></html>')
 if css.exists():page.add_style_tag(content=css.read_text())
 page.evaluate(mock);page.evaluate('(x)=>window.fixture=x',f);page.evaluate('(x)=>window.sample=x',sample);page.evaluate('(x)=>window.pg=new Function(x)()',ui)
 page.evaluate('(x)=>{window.statusView=new Function(x)();document.querySelector("#view").replaceChildren(statusView.render(fixture));}',status)
 assert page.locator('.pg-probe-wrap tbody tr').count()==8
 assert page.locator('.pg-note').inner_text()=='仅监控 · 不执行恢复', (page.locator('.pg-note').inner_text(),page.locator('html').get_attribute('lang'))
 assert page.get_by_text('未检测',exact=False).count()>0 and page.get_by_text('路径未知',exact=False).count()>0 and page.get_by_text('结果过期',exact=False).count()>0
 assert page.locator('.pg-probe-wrap tbody tr').first.inner_text().count('可达')==2
 assert page.locator('.pg-probe-wrap thead th').count()==6
 assert page.locator('.pg-probe-wrap tbody tr').first.inner_text().count('分钟前')==1
 assert page.locator('.pg-root').evaluate('(n)=>n.scrollWidth<=n.clientWidth+2')
 out=os.environ.get('PG_PREVIEW')
 if out:page.screenshot(path=str(Path(out)/'RC3-status-preview.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844});assert page.locator('.pg-root').evaluate('(n)=>n.scrollWidth<=n.clientWidth+2')
 if out:page.screenshot(path=str(Path(out)/'RC3-mobile-preview.png'),full_page=True)
 page.set_viewport_size({'width':1440,'height':1050});page.emulate_media(color_scheme='dark');assert page.locator('.pg-root').evaluate('(n)=>getComputedStyle(n).getPropertyValue("--pg-bg").trim()')=='#20272e';page.emulate_media(color_scheme='light')
 page.evaluate('(x)=>{window.logView=new Function(x)();document.querySelector("#view").replaceChildren(logView.render({result:"ok",text:sample}));}',logs)
 assert page.locator('.pg-log-row').count()==3
 page.locator('select').select_option('ACTION');assert page.locator('.pg-log-row').count()==1
 with page.expect_download() as d:page.get_by_role('button',name='一键导出完整日志').click()
 assert Path(d.value.path()).read_bytes()==b'test'
 page.locator('select').select_option('ALL')
 if out:page.screenshot(path=str(Path(out)/'RC3-logs-preview.png'),full_page=True)
 page.evaluate('async(x)=>{let v=new Function(x)();document.querySelector("#view").replaceChildren(await v.render());}',settings)
 assert page.locator('.pg-settings .cbi-map').count()==1
 assert not errors,errors
 print('PASS status rendering / 8 targets / semantic states / desktop and mobile / dark tokens / log filter / actual browser download / settings wrapper')
 b.close()
