import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Уровень 4 «Остров Пепсштейна»: parts/isle_water.js (море, бассейн, ручей, водопад, небо) + l4.js + l4_map.json (собирает l4_gen.py) → регион /*L4-BEGIN*/../*L4-END*/ после L3
   и крючки в ядре: прыжок (соскок с канатки), выстрел и взрыв (кокосы), сеть. Рельеф, причал и заставка — patch_isle. Запускать после l3, перед retro."""
s=open(INDEX).read();rd=lambda n:open(os.path.join(PARTS,n)).read().strip()
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
mod='/*L4-BEGIN*/\n'+rd('isle_water.js')+'\n'+rd('l4.js').replace('/*L4_MAP*/',rd('l4_map.json'))+'\n/*L4-END*/'
if '/*L4-BEGIN*/' in s:
    a=s.index('/*L4-BEGIN*/');b=s.index('/*L4-END*/')+len('/*L4-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*L3-END*/')==1;s=s.replace('/*L3-END*/','/*L3-END*/\n'+mod,1)
rep("function jump(){if(!P.alive)return;if(P.grounded","function jump(){if(!P.alive)return;/*L4J*/if(L4&&l4ZipOff(true))return;if(P.grounded")
rep("kegBoom(bk,true);addStyle('КЕГА',25)}}\n","kegBoom(bk,true);addStyle('КЕГА',25)}}/*L4C*/if(L4)wallD=l4CocoHit(o,dir,wallD);\n")
rep("if(L3)setTimeout(()=>kegsNear(pos,r*.8,true),70);const wets","if(L3)setTimeout(()=>kegsNear(pos,r*.8,true),70);/*L4X*/if(L4)l4CocoNear(pos,r*.8);const wets")
rep("else if(k==='K'){if(L3)kegBoom(n[0],false)}","else if(k==='K'){if(L3)kegBoom(n[0],false);else if(L4)l4Coco(n[0],false)}")
open(INDEX,'w').write(s);print('l4 ok')
