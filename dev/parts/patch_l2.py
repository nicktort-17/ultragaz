import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Уровень 2 «Сиропные цистерны»: parts/l2.js + syr.js (сироп) + l2_map.json (собирает l2_gen.py) → регион /*L2-BEGIN*/../*L2-END*/ после CAST и хуки в ядре.
   Хуки внутри STORY (боссовый зал, прилив, итоги) живут в story.js. Запускать после cast."""
s=open(INDEX).read()
mod='/*L2-BEGIN*/\n'+open(os.path.join(PARTS,'l2.js')).read().strip().replace('/*L2_MAP*/',open(os.path.join(PARTS,'l2_map.json')).read().strip())+'\n'+open(os.path.join(PARTS,'syr.js')).read().strip()+'\n/*L2-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*L2-BEGIN*/' in s:
    a=s.index('/*L2-BEGIN*/');b=s.index('/*L2-END*/')+len('/*L2-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*CAST-END*/')==1;s=s.replace('/*CAST-END*/','/*CAST-END*/\n'+mod,1)
# круглая стена резервуара
rep("if(story&&P.grounded)P.yaw+=carryBody(P.pos,.4,P.slide?.9:1.75,dt);","if(story&&P.grounded)P.yaw+=carryBody(P.pos,.4,P.slide?.9:1.75,dt);if(L2)l2Clamp();")
rep("if(src==='mentos')addStyle('МЕНТОС + КОЛА',90);","if(src==='mentos')addStyle('МЕНТОС + КОЛА',90);if(src==='steam')addStyle('СВАРЕН ПАРОМ',80);")
# катсцена финала: камера от третьего лица
rep("  if(tpView){tpOn=true;eyeSave=camera.position.clone();camera.layers.enable(1);const cp=","  if(gzCamOn()){tpOn=true;eyeSave=camera.position.clone();camera.layers.enable(1);gzCamApply()}\n  else if(tpView){tpOn=true;eyeSave=camera.position.clone();camera.layers.enable(1);const cp=")
open(INDEX,'w').write(s);print('l2 ok')
