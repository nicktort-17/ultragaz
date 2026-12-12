import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Уровень 1 «Линия розлива»: parts/l1.js + l1_map.json (собирает l1_gen.py) → регион /*L1-BEGIN*/../*L1-END*/ после L4
   и крючки в ядре: выстрел и взрыв (баллоны CO₂), сеть (код Q). buildL1, сброс и очистка карты — в story.js. Запускать после l4, перед retro."""
s=open(INDEX).read();rd=lambda n:open(os.path.join(PARTS,n)).read().strip()
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
mod='/*L1-BEGIN*/\n'+rd('l1.js').replace('/*L1_MAP*/',rd('l1_map.json'))+'\n/*L1-END*/'
if '/*L1-BEGIN*/' in s:
    a=s.index('/*L1-BEGIN*/');b=s.index('/*L1-END*/')+len('/*L1-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*L4-END*/')==1;s=s.replace('/*L4-END*/','/*L4-END*/\n'+mod,1)
rep(" /*L5C*/if(L5)wallD=exIngotHit"," /*L1C*/if(L1X)wallD=l1CanHit(o,dir,wallD);/*L5C*/if(L5)wallD=exIngotHit")
rep("\n if(src==='rocket'||src==='mentos')puddleBlast(pos.clone(),r);","\n /*L1X*/if(L1X)l1CanNear(pos,r*.8);\n if(src==='rocket'||src==='mentos')puddleBlast(pos.clone(),r);")
rep("else if(L4)l4Coco(n[0],false)}else if(k==='W')","else if(L4)l4Coco(n[0],false)}else if(k==='Q'){if(L1X)l1Can(n[0],false)}else if(k==='W')")
open(INDEX,'w').write(s);print('l1 ok')
