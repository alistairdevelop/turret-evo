#!/usr/bin/env python3
"""由简体源文件 index.html 生成 tc.html（繁體）和 en.html（English）。用法：python3 tools/build.py"""
import re,json,os,sys
import opencc
here=os.path.dirname(os.path.abspath(__file__));root=os.path.dirname(here)
sys.path.insert(0,here)
from en import EN,EXTRA
src=open(os.path.join(root,'index.html'),encoding='utf-8').read()
keys=json.load(open(os.path.join(here,'keys.json'),encoding='utf-8'))
C=r'\u4e00-\u9fff\u3000-\u303f\uff00-\uffef「」、…①②③④·×％'
PH=r'\$\{[^{}`]*?(?:\{[^{}]*\}[^{}`]*?)*\}'
pat=re.compile('['+C+'](?:(?:'+PH+r'|[^\'"`<>\n$\\;]|\$(?!\{)){0,90}?['+C+'])*')
def q(t):
    t=t.replace("'","’");t=re.sub(r'(^|[\s(])"',r'\1“',t);return t.replace('"','”')
table={k:q(EN[i]) for i,k in enumerate(keys) if i in EN and EN[i] is not None}
table.update({k:q(v) for k,v in EXTRA.items()})
table[keys[0].replace('共 29 种型号','共 34 种型号，另有 5 种隐藏型号').replace('双管','弹珠')]=q(EN[0].replace('29 forms in all','34 forms in all plus 5 hidden ones').replace('twin, long','marble, long'))
i2=next(i for i,k in enumerate(keys) if '点已有的炮台可以进化。' in k)
table[keys[i2].replace('可以进化。','可以进化（要金币和经验，经验靠击倒敌人获得）。')]=q(EN[i2].replace('to evolve it.','to evolve it (costs coins and XP, earned by defeating enemies).'))
missing={}
def tr(text):
    def rep(m):
        seg=m.group(0);phs=[]
        def f(x):phs.append(x.group(0));return '⟦%d⟧'%(len(phs)-1)
        key=re.sub(PH,f,seg)
        inner=['${'+tr(p[2:-1])+'}' for p in phs]
        if key in table:
            return re.sub(r'⟦(\d+)⟧',lambda x:inner[int(x.group(1))],table[key])
        missing[key]=missing.get(key,0)+1
        it=iter(inner);return re.sub(PH,lambda x:next(it),seg)
    return pat.sub(rep,text)
en=tr(src).replace('lang="zh-Hans"','lang="en"').replace('Noto+Sans+SC','Noto+Sans').replace('Noto Sans SC','Noto Sans')
open(os.path.join(root,'en.html'),'w',encoding='utf-8').write(en)
tc=opencc.OpenCC('s2twp').convert(src)
for a,b in [('臺','台'),('軟體','軟件'),('檔案','檔案'),('Noto Sans SC','Noto Sans TC'),('Noto+Sans+SC','Noto+Sans+TC'),('lang="zh-Hans"','lang="zh-Hant"'),('PingFang SC','PingFang HK'),('Microsoft YaHei','Microsoft JhengHei')]:tc=tc.replace(a,b)
open(os.path.join(root,'tc.html'),'w',encoding='utf-8').write(tc)
print('en.html, tc.html 已生成；未翻译片段',len(missing))
if '-v' in sys.argv:
    for k,v in sorted(missing.items(),key=lambda x:-len(x[0])):print(' ',k)

# B 站 Toy 发布包：只引入官方 SDK，没有其他外部请求，打包成 toy/turret-evo-toy.zip
import zipfile
os.makedirs(os.path.join(root,'toy'),exist_ok=True)
with zipfile.ZipFile(os.path.join(root,'toy','turret-evo-toy.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for n in ('index.html','tc.html','en.html'):
        t=open(os.path.join(root,n),encoding='utf-8').read()
        t=re.sub(r'<link href="https://fonts[^>]*>\n?','',t);assert 'https://' not in t,n
        t=t.replace('<style>','<script src="//s1.hdslb.com/bfs/seed/toy/app/sdk/toy-sdk.js"></script>\n<style>',1)
        z.writestr(n,t)
