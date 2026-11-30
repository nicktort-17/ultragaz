import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Модели базовых врагов (автомат, дрон, голем): parts/mobs.js → регион /*MOBS-BEGIN*/../*MOBS-END*/ после EXCH и хуки в ядре. Запускать последним."""
s=open(INDEX).read()
mod='/*MOBS-BEGIN*/\n'+open(os.path.join(PARTS,'mobs.js')).read().strip()+'\n/*MOBS-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*MOBS-BEGIN*/' in s:
    a=s.index('/*MOBS-BEGIN*/');b=s.index('/*MOBS-END*/')+len('/*MOBS-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*EXCH-END*/')==1;s=s.replace('/*EXCH-END*/','/*EXCH-END*/\n'+mod,1)
# загрузка и сборка
rep("loadGunModels();loadBambun();","loadGunModels();bmLoad();loadBambun();")
rep(" if(type==='vend'){add(new THREE.BoxGeometry(1.5,2.5,1.1)"," if(BM_T[type]&&(eyes=bmBuild(type,g,mats))){}\n else if(type==='vend'){add(new THREE.BoxGeometry(1.5,2.5,1.1)")
# анимация: хост и клиент
rep("   e.g.children[1].rotation.z+=dt*(e.bn>0?14:4);\n  }\n  for(const o of enemies)if(o!==e&&!o.dead){","  }\n  if(BM_T[e.type])bmAnim(e,dt);\n  for(const o of enemies)if(o!==e&&!o.dead){")
rep("if(e.type==='drone')e.g.children[1].rotation.z+=dt*4}}","if(BM_T[e.type])bmAnim(e,dt)}}")
# бросок голема: полсекунды тянется за брикетом
rep("   else if(dist<4.6&&e.cd<=0)e.wind=.85;","   else if(e.tw>0){e.tw-=dt;if(e.tw<=0){enemyShot(pc.set(e.pos.x,e.pos.y+4,e.pos.z),t,17,20,.55,0xf3efe6);e.cd2=rnd(2.6,4)}}\n   else if(dist<4.6&&e.cd<=0)e.wind=.85;")
rep("{enemyShot(pc.set(e.pos.x,e.pos.y+4,e.pos.z),t,17,20,.55,0xf3efe6);e.cd2=rnd(3,4.5)}","e.tw=.5;")
# смерть: обломки, таяние
rep("if(corpse)spawnCorpse(e);","if(corpse)spawnCorpse(e);else if(!quiet&&BM_T[e.type])bmDie(e);")
rep("if(e.type==='pep')pepGone(e);scene.remove(e.g);puff(center(e),40,0x5a1f0e,9,1)}","if(e.type==='pep')pepGone(e);scene.remove(e.g);if(BM_T[e.type])bmDie(e);puff(center(e),40,0x5a1f0e,9,1)}")
rep("gzFrame(dt);pepFrame(dt);exFrame();","gzFrame(dt);pepFrame(dt);exFrame();bmFrame(dt);")
open(INDEX,'w').write(s);print('mobs ok')
