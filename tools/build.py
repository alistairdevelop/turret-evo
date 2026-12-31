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
old='共 29 种型号';table[keys[0].replace(old,old+'，另有 3 种隐藏型号')]=q(EN[0].replace('29 forms in all','29 forms in all plus 3 hidden ones'))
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
    for k,v in sorted(missing.items(),key=lambda x:-len(x[0])):print(' ',k[:80])
