import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Уровень 3 «Пивное море»: parts/sea.js (море, вал, бассейн) + l3.js + l3_map.json (собирает l3_gen.py) → регион /*L3-BEGIN*/../*L3-END*/ после L2.
   Корпус яхты, бой с Альтушкой и пенный вал живут в beer_world.js / beer_chars.js. Запускать после l2, перед retro."""
s=open(INDEX).read();rd=lambda n:open(os.path.join(PARTS,n)).read().strip()
mod='/*L3-BEGIN*/\n'+rd('sea.js')+'\n'+rd('l3.js').replace('/*L3_MAP*/',rd('l3_map.json'))+'\n/*L3-END*/'
if '/*L3-BEGIN*/' in s:
    a=s.index('/*L3-BEGIN*/');b=s.index('/*L3-END*/')+len('/*L3-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*L2-END*/')==1;s=s.replace('/*L2-END*/','/*L2-END*/\n'+mod,1)
open(INDEX,'w').write(s);print('l3 ok')
