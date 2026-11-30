import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Уровень 5 «Чёрный понедельник»: parts/exch_world.js + exch_foes.js (регион /*EXCH-BEGIN*/../*EXCH-END*/ после ISLE) и разовые хуки.
   Хуки внутри региона STORY живут в story.js, внутри PEP — в pep.js. Запускать после patch_story, isle, gz, pep, blue, director, debug."""
s=open(INDEX).read()
mod='/*EXCH-BEGIN*/\n'+''.join(open(os.path.join(PARTS,f)).read().strip()+'\n' for f in('exch_world.js','exch_foes.js')).replace('/*L5_MAP*/',open(os.path.join(PARTS,'l5_map.json')).read().strip())+'/*EXCH-END*/'
def rep(a,b,cnt=1):
    global s
    if b in s: return
    if s.count(a)!=cnt: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*EXCH-BEGIN*/' in s:
    a=s.index('/*EXCH-BEGIN*/');b=s.index('/*EXCH-END*/')+len('/*EXCH-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*ISLE-END*/')==1;s=s.replace('/*ISLE-END*/','/*ISLE-END*/\n'+mod,1)
# типы врагов — перед PEP (после ENEMY/TYPES)
rep("/*PEP-BEGIN*/","/*EX1*/exInitTypes();\n/*PEP-BEGIN*/")
rep("else if(id==='l4')buildL4();else if(id==='dbg')","else if(id==='l4')buildL4();else if(id==='l5')buildL5();else if(id==='dbg')")
# враг: модель, ИИ, движение, клиентская анимация
rep("else if(type==='pep')eyes=buildPep(g,mm,mats);","else if(type==='pep')eyes=buildPep(g,mm,mats);else if(EX_T[type])eyes=exBuild(type,g,mm,mats);")
rep("e.type!=='alt'&&e.type!=='pep'&&!(e.shk>0))e.g.rotation.y","e.type!=='alt'&&e.type!=='pep'&&!EX_T[e.type]&&!(e.shk>0))e.g.rotation.y")
rep("else if(e.type==='pep'){pepAI(e,t,to,dist,dt,tg);pepAnim(e,dt)}","else if(e.type==='pep'){pepAI(e,t,to,dist,dt,tg);pepAnim(e,dt)}\n  else if(EX_T[e.type])exAI(e,t,to,dist,dt,tg);")
rep("if(e.type==='queen'||e.type==='alt'||e.type==='pep'){}","if(e.type==='queen'||e.type==='alt'||e.type==='pep'||(EX_T[e.type]&&exMove(e,dt))){}")
rep("if(e.type==='pep')pepAnim(e,dt);","if(e.type==='pep')pepAnim(e,dt);if(EX_T[e.type])exAnim(e,dt);")
rep("if((type==='queen'||type==='alt'||type==='pep')&&mode==='coop')","if((type==='queen'||type==='alt'||type==='pep'||type==='bull'||type==='bear')&&mode==='coop')")
# урон и смерть
rep("if(gzDamageGuard(e,dmg))return;e.hp-=dmg;","if(e.inv5&&L5&&!/^(bubble|margin|pump|crash|clash)$/.test(src))dmg*=.5;if(EX_T[e.type]){dmg=exDmg(e,dmg,src);if(dmg<=0){hitMark();return}}if(gzDamageGuard(e,dmg))return;e.hp-=dmg;")
rep("if(e.type==='pep'){if(pepKillGuard(e,quiet))return;pepGone(e)}","if(EX_T[e.type]&&exKillGuard(e,src,quiet))return;if(e.type==='pep'){if(pepKillGuard(e,quiet))return;pepGone(e)}")
rep("if(quiet)return;kills++;sfx('kill');","if(quiet)return;kills++;sfx('kill');exOnKill(e);")
rep(" addStyle(lbl,pts);if(!P.grounded)"," if(EX_T[e.type]){pts=EX_T[e.type].pts;lbl=EX_T[e.type].lbl;exKilled(e,src)}addStyle(lbl,pts);if(!P.grounded)")
# попадания, гонг, кулак
rep("const t=e.type==='pep'?pepRay(e,o,dir):raySphere(o,dir,center(e,tmpA),e.r);if(t!==null&&t<wallD)tg.push([t,e])","const t=e.type==='pep'?pepRay(e,o,dir):EX_T[e.type]?exRay(e,o,dir):raySphere(o,dir,center(e,tmpA),e.r);if(t!==null&&t<wallD)tg.push([t,e])")
rep("const t=raySphere(o,dir,v.pos,.9);if(t!==null&&t<wallD)valveHit(v)","const t=raySphere(o,dir,v.pos,v.gong?1.7:.9);if(t!==null&&t<wallD+(v.gong?1.8:0))valveHit(v)")
rep("  if(e.type==='can'&&!e.remote&&!e.dead&&L<3.2","  if(EX_T[e.type]&&exPunch(e,L)){did=true;continue}\n  if(e.type==='can'&&!e.remote&&!e.dead&&L<3.2")
rep("addStyle(e.type==='pep'?pepWeakLbl(e):e.type==='alt'","addStyle(EX_T[e.type]?'В ЯДРО':e.type==='pep'?pepWeakLbl(e):e.type==='alt'")
# столбы: удар в пол и парирование
rep("function slamLand(){ring(P.pos","function slamLand(){exSlam();")
rep("function parryOk(){pflashV=.7;","function parryOk(){exParry();pflashV=.7;")
rep("ring(p,6,0xf2b84b);puff(p,30,0xf2b84b,9,.5);sfx('slam',.4)}","ring(p,6,0xf2b84b);puff(p,30,0xf2b84b,9,.5);sfx('slam',.4);if(L5&&isHost)exSlamAt(n[0],n[1],n[2],false)}\n else if(k==='E'){if(L5&&isHost){if(n[0]===1)exPump(n[1],n[2],n[3],false);else if(n[0]===2&&L5.gongs[n[1]])exGong(L5.gongs[n[1]]);else if(n[0]===3)exFinDo()}if(L5&&n[0]===4)exGlassDo(n[1])}")
# слитки: выстрел и взрыв
rep("if(story)for(const v of valves){const t=raySphere(o,dir,v.pos,v.gong?1.7:.9)","/*L5C*/if(L5)wallD=exIngotHit(o,dir,wallD);if(story)for(const v of valves){const t=raySphere(o,dir,v.pos,v.gong?1.7:.9)")
rep("function explode(pos,r,dmg,src){if(story)","function explode(pos,r,dmg,src){/*L5X*/if(L5)exIngotNear(pos,r*.8);if(story)")
# кадр, баннеры, карточка уровня
rep("gzFrame(dt);pepFrame(dt);","gzFrame(dt);pepFrame(dt);exFrame();")
rep("const BANNER_ALWAYS=/*PEP2*//*PEP4*//","const BANNER_ALWAYS=/*PEP2*//*PEP4*//ОБВАЛ РЫНКА|НУЖНА ВЫСОТА|СЛИЯНИЕ|МАРЖИН|ДЕРЖИСЬ|")
rep(".lvc.l4 .art{background:#111 url(art/l4.jpg) center/cover no-repeat}",".lvc.l4 .art{background:#111 url(art/l4.jpg) center/cover no-repeat}\n.lvc.l5 .art{background:#111 url(art/l5.jpg) center/cover no-repeat}.lvs{max-height:60vh;overflow-y:auto}")
if '<!--EX2-->' not in s:
    i=s.index('<!--PEP3-->');j=s.index('</div>',s.index('</p>',i))+6
    s=s[:j]+'\n      <!--EX2--><div class="wcard boss"><h4>БЫК И МЕДВЕДЬ <small>босс 5-го уровня</small></h4><p>Пули почти не берут броню. <b>Столкни их</b>: увернись так, чтобы Бык протаранил Медведя, или отбей таран кулаком — пойдёт туда, куда смотришь. Бык, врезавшийся в поднятый столб, оглушён. Удар в пол поднимает соседние столбы и подбрасывает зверей. После прыжка Медведь застревает когтями — бей. Ядро в груди — слабое место. Кого добьёшь первым, тот вольётся во второго. Финал: удар в пол по печати с высоты.</p></div>'+s[j:]
open(INDEX,'w').write(s);print('exch ok')
