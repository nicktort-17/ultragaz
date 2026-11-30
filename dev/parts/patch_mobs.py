import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Модели базовых врагов и снарядов (позы — mob_anims.json): parts/mobs.js → регион /*MOBS-BEGIN*/../*MOBS-END*/ после EXCH и хуки в ядре. Запускать последним."""
s=open(INDEX).read()
import json
AN={k:{c:d for c,d in v.items() if c!='_'} for k,v in json.load(open(os.path.join(PARTS,'mob_anims.json'))).items() if k!='_'}
for d in AN['shots'].values(): d.pop('mob',None)
mod='/*MOBS-BEGIN*/\n'+open(os.path.join(PARTS,'mobs.js')).read().strip().replace('/*BM_ANIMS*/',json.dumps(AN,ensure_ascii=False,separators=(',',':')))+'\n/*MOBS-END*/'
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
rep("if(corpse)spawnCorpse(e);","if(corpse)spawnCorpse(e);else if((!quiet||src==='self')&&BM_T[e.type])bmDie(e);")
rep("if(e.type==='pep')pepGone(e);scene.remove(e.g);puff(center(e),40,0x5a1f0e,9,1)}","if(e.type==='pep')pepGone(e);scene.remove(e.g);if(BM_T[e.type])bmDie(e);else if(EX_T[e.type])exDie2(e);puff(center(e),40,0x5a1f0e,9,1)}")
rep("gzFrame(dt);pepFrame(dt);exFrame();","gzFrame(dt);pepFrame(dt);exFrame();bmFrame(dt);")
# Бананини: замах перед броском
rep("if(e.cd2<=0&&dist>5&&los(center(e,pc),new V3(t.pos.x,t.pos.y+1,t.pos.z))){enemyShot(pc.set(e.pos.x,e.pos.y+3,e.pos.z),t,19,15,.34,0xffe135);e.cd2=rnd(1.8,2.8)}",
    "if(e.tw>0){e.tw-=dt;if(e.tw<=0){enemyShot(pc.set(e.pos.x,e.pos.y+3,e.pos.z),t,19,15,.34,0xffe135);e.cd2=rnd(1.4,2.4)}}\n   else if(e.cd2<=0&&dist>5&&!(e.spin>0)&&los(center(e,pc),new V3(t.pos.x,t.pos.y+1,t.pos.z)))e.tw=.4;")
# снаряды в кооперативе: цвет и радиус едут клиенту, по ним выбирается модель
rep("p.landY!=null?r1(p.landY):0])}","p.landY!=null?r1(p.landY):0,p.m.material&&p.m.material.color?p.m.material.color.getHex():0,+p.r.toFixed(2)])}")
rep("const sz=kd===3?.55:.38,m=","const sz=+a[11]||(kd===3?.55:.38),m=")
rep("new THREE.SphereGeometry(big?.55:.28,14,10),new THREE.MeshBasicMaterial({color:big?0xf3efe6:0x5fe0c8})","new THREE.SphereGeometry(+a[11]||(big?.55:.28),14,10),new THREE.MeshBasicMaterial({color:+a[10]||(big?0xf3efe6:0x5fe0c8)})")
rep("dmg:big?20:12,r:big?.55:.28,","dmg:big?20:12,r:+a[11]||(big?.55:.28),")
open(INDEX,'w').write(s);print('mobs ok')
