import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Вклейка parts/debug_room.js (/*DBR-BEGIN*/../*DBR-END*/, перед хуком ?debug в конце скрипта) — дебаг-комната аркады
   и панель отладки (доступ — dbgOn из gz.js) — и разовые хуки:
   /*DBR1*/  кадр: dbrFrame (HUD FPS/draw calls, коллизии);
   /*DBR2*/  updWaves: в дебаг-комнате волн нет;
   /*DBR3*/  reset: старт дебаг-комнаты вместо волны 1;
   /*DBR4*/  begin: карту комнаты выбирает dbrMap (скрытый вход);
   /*DBR6*/  кадр: время мира (стоп/замедление) — игрок живёт в реальном dt;
   /*DBR7*/  updFx в времени мира;
   /*DBR8*/  pointerlockchange: открытая панель не ставит игру на паузу;
   /*DBR9*/  updPlayer: ноуклип;
   /*DBR11*/ loadMap: сборка карты 'dbg'.
   Повторный запуск — пересклейка модуля, хуки не дублируются."""
s=open(INDEX).read();mod=open(os.path.join(PARTS,'debug_room.js')).read().strip()
def rep(a,b,cnt=1):
    global s
    if b in s: return
    if s.count(a)!=cnt: print('ANCHOR FAIL',s.count(a),repr(a[:90]));sys.exit(1)
    s=s.replace(a,b)
if '/*DBR-BEGIN*/' in s:
    a=s.index('/*DBR-BEGIN*/');b=s.index('/*DBR-END*/')+len('/*DBR-END*/');s=s[:a]+mod+s[b:]
else:
    anc=r"if(/[?&]debug\b/.test(location.search))window.__ugEval=s=>eval(s);"
    if s.count(anc)!=1: print('ANCHOR FAIL ?debug');sys.exit(1)
    s=s.replace(anc,mod+'\n'+anc,1)
rep("/*DBG1*/dt*=dbgSpeed();","/*DBG1*/dt*=dbgSpeed();/*DBR1*/dbrFrame(dt);")
rep("function updWaves(dt){spawnTick(dt);","function updWaves(dt){/*DBR2*/if(curMap==='dbg'){dbrWaves(dt);return}spawnTick(dt);")
rep("$('left').textContent=''}else startWave(1)}","$('left').textContent=''}else if(curMap==='dbg')/*DBR3*/dbrStart();else startWave(1)}")
# прежние версии хуков (карточка в списке карт, проверка в setMap) — убрать, если остались
import re
s=re.sub(r'\n\s*<!--DBR10--><button.*?</button>','',s,flags=re.S)
s=re.sub(r"/\*DBR5\*/if\(id==='dbg'.*?dbrMapSel\(id\);",'',s)
s=s.replace("/*DBR4*/if(!storyId&&mapId==='dbg'){if(dbgOn())mode='solo';else setMap('zavod')}loadMap(storyId||mapId);","loadMap(storyId||mapId);")
# скорость крышек — одна функция (capRegenT в patch_capdial.py)
s=re.sub(r"coinRegen>\(nick\.trim\(\)\.toLowerCase\(\)==='\w+'\?\.5:1\.6\)",'coinRegen>capRegenT()',s)
rep("if(storyId&&mode==='pvp')mode='coop';loadMap(storyId||mapId);",
    "if(storyId&&mode==='pvp')mode='coop';/*DBR4*/const dbrR=dbrMap(m);if(dbrR)mode='solo';loadMap(dbrR?'dbg':storyId||mapId);")
rep("  if(story)updLevel(dt);\n  if(mode==='solo'||(mode==='coop'&&isHost)){updEnemies(dt);",
    "  /*DBR6*/const dtR=dt;dt*=dbrK();if(story)updLevel(dt);\n  if(mode==='solo'||(mode==='coop'&&isHost)){updEnemies(dt);")
rep("netFrame(dt);\n  styleV=","netFrame(dt);dt=dtR;\n  styleV=")
rep("updFx(dt);if(typeof updSoda==='function')updSoda(dt);","/*DBR7*/updFx(dt*dbrK());if(typeof updSoda==='function')updSoda(dt);")
rep("if(!locked&&state==='play'&&!noLock)pause()","if(!locked&&state==='play'&&!noLock&&/*DBR8*/!dbrOpen())pause()")
rep("const r=moveBody(P.pos,P.vel,.4,P.slide?.9:1.75,dt,true);P.grounded=r.ground;",
    "const r=/*DBR9*/dbrNoclip()?dbrNoclipMove(dt,wish):moveBody(P.pos,P.vel,.4,P.slide?.9:1.75,dt,true);P.grounded=r.ground;")
if '/*DBR11*/' not in s: rep("else if(id==='l4')buildL4();else buildFactory();","else if(id==='l4')buildL4();else if(id==='dbg')/*DBR11*/dbrBuild();else buildFactory();")
open(INDEX,'w').write(s);print('debug ok')
