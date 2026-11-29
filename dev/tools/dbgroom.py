import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
# Дебаг-комната (ник доступа — в переменной окружения UG_NICK): скрытый вход Ctrl+` → комната → панель → каждый враг и босс по очереди,
# инструменты (стоп-время, ноуклип, телепорт, HP босса, снаряды, коллизии) → без ошибок консоли.
#   python dev/tools/dbgroom.py -> dev/out/dbgroom/*.png
from base import *
import hashlib,re
NICK=os.environ['UG_NICK']
E=lambda pg,s:pg.evaluate("(s)=>__eval(s)",s)
def F(pg,n=30):pg.evaluate("()=>new Promise(r=>{let n=0;const f=()=>{if(++n>%d)r();else requestAnimationFrame(f)};f()})"%n)
OD=os.path.join(OUT,'dbgroom');os.makedirs(OD,exist_ok=True)
fails=[]
def ok(c,msg):
    print(('OK   ' if c else 'FAIL ')+msg)
    if not c:fails.append(msg)
with sync_playwright() as p:
    b,pg,errs=open_page(p,1280,720)
    # меню: в списке карт комнаты нет ни для кого; вход — Ctrl+` на экране аркады, только с ником доступа
    def setnick(n):pg.evaluate("n=>{const i=document.getElementById('nick');i.value=n;i.onchange()}",n)
    cards=lambda:E(pg,"[...document.querySelectorAll('.maps2 .map')].map(b=>b.id).join()")
    for n in ['vasya',NICK+'x','','😀']:
        ok(not pg.evaluate("n=>__eval('dbgWho')(n)",n),'чужой ник (%d симв.): доступа нет'%len(n))
    for t in ['abc','','я'*70,'a'*55,'a'*56,'a'*64]:
        ok(pg.evaluate("t=>__eval('dbgSha')(t)",t)==hashlib.sha256(t.encode()).hexdigest(),'SHA-256 как в эталоне (%d симв.)'%len(t))
    ok(pg.evaluate("n=>__eval('dbgWho')(n)",' '+NICK.upper()+' '),'регистр и пробелы ника не важны, как раньше')
    setnick('vasya');E(pg,"mmView('page','play')");pg.wait_for_timeout(900)
    ok(cards()=='mapZ,mapP','без ника: в списке две карты');pg.screenshot(path=os.path.join(OD,'0_menu_plain.png'))
    ok(E(pg,"lvUnlocked(3)") is False and E(pg,"capRegenT()")==1.6,'без ника: уровни закрыты, крышки 1.6 с')
    pg.keyboard.press('Control+Backquote');pg.wait_for_timeout(1500)
    ok(E(pg,"state==='menu'&&curMap!=='dbg'"),'без ника вход не открывается')
    E(pg,"dbrGoRoom()");pg.wait_for_timeout(500);ok(E(pg,"state==='menu'"),'без ника прямой вызов тоже не пускает')
    setnick(NICK);pg.wait_for_timeout(900)
    ok(cards()=='mapZ,mapP','с ником: в списке тоже две карты');pg.screenshot(path=os.path.join(OD,'0_menu.png'))
    ok(E(pg,"lvUnlocked(3)") and E(pg,"capRegenT()")==.5,'с ником: все уровни, крышки .5 с')
    ok(E(pg,"DBGUI.d.style.display")=='block','с ником: дебаг-меню на месте')
    setnick('vasya');E(pg,"dbgBuild();dbrUI();dbrRender();mmMe()")
    vis=J(pg,"()=>{const o=[document.title];for(const e of document.querySelectorAll('body *')){if(/SCRIPT|STYLE/.test(e.tagName))continue;o.push(e.title||'',e.placeholder||'',e.ariaLabel||'');for(const x of e.childNodes)if(x.nodeType===3)o.push(x.data)}return o.join('|').toLowerCase()}")
    ok(not [w for w in [NICK.lower(),'тестер','админ'] if w in vis],'в надписях меню и обеих панелей нет ника и служебных слов')
    raw=pg.request.get(URL).text().lower();ok(NICK.lower() not in re.sub(NICK.lower()+r'\(','',raw),'в исходнике страницы ника нет (вызовы одноимённой функции факелов не в счёт)')
    setnick(NICK);E(pg,"mmView('page','play')");pg.wait_for_timeout(300)
    pg.keyboard.press('Control+Backquote');pg.wait_for_timeout(2000)
    ok(E(pg,"curMap==='dbg'&&!story&&mode==='solo'"),'дебаг-комната загружена (соло, без сюжета)')
    E(pg,"window.__dt=1/30;gunScene.visible=true;DBG.god=true;P.pitch=-.05");F(pg,20)
    ok(E(pg,"enemies.length===0&&toSpawn.length===0"),'волн нет')
    pg.screenshot(path=os.path.join(OD,'1_room.png'))
    # панель
    pg.keyboard.press('Backquote');F(pg,3)
    ok(E(pg,"DBR.open&&DBR.ui.style.display==='block'&&state==='play'"),'панель открывается на ` и не ставит паузу')
    pg.screenshot(path=os.path.join(OD,'2_panel.png'))
    btn=E(pg,"[...DBR.ui.querySelectorAll('[data-a=spawn]')].map(b=>b.dataset.v).join(',')")
    print('кнопки спавна:',btn)
    pg.keyboard.press('Backquote');F(pg,2)
    ok(E(pg,"!DBR.open"),'панель закрывается')
    E(pg,"DBR.at='front'")
    mobs=E(pg,"dbrTypes().mobs.join(',')").split(',');bosses=E(pg,"dbrTypes().boss.join(',')").split(',')
    for t in mobs:
        E(pg,"P.pos.set(0,.05,10);P.yaw=0;P.pitch=-.12;dbrSpawn('%s')"%t);F(pg,40)
        n=E(pg,"enemies.filter(e=>e.type==='%s'&&!e.dead).length"%t)
        ok(n>=1,'враг %s появился (%d)'%(t,n))
        pg.screenshot(path=os.path.join(OD,'mob_%s.png'%t))
        E(pg,"dbrKillAll(false)");F(pg,20)
        ok(E(pg,"enemies.filter(e=>!e.dead).length")==0,'враг %s убит'%t)
    # пачка ×5 + стоп-время
    E(pg,"DBR.n=5;P.pos.set(0,.05,10);P.yaw=0;dbrSpawn('vend');dbrSpawn('drone');DBR.n=1");F(pg,30)
    ok(E(pg,"enemies.filter(e=>!e.dead).length")==10,'×5: 10 врагов')
    E(pg,"dbrSetStop(true);window.__p0=enemies.map(e=>e.pos.clone());window.__pp=P.pos.clone();keys['KeyW']=true");F(pg,30)
    moved=E(pg,"Math.max(...enemies.map((e,i)=>e.pos.distanceTo(__p0[i])))");pm=E(pg,"P.pos.distanceTo(__pp)")
    E(pg,"keys['KeyW']=false")
    ok(moved<1e-6 and pm>1,'стоп-время: враги стоят (%.4f), игрок идёт (%.1f м)'%(moved,pm))
    pg.screenshot(path=os.path.join(OD,'3_stop.png'))
    E(pg,"dbrSetStop(false);DBR.k=.25");F(pg,15);E(pg,"DBR.k=1")
    E(pg,"for(let i=0;i<6;i++)enemyShot(new V3(rnd(-5,5),3,-20),{pos:P.pos,vel:new V3()},1,5,.4,0xff0000)");F(pg,2)
    np=E(pg,"proj.filter(p=>p.owner==='enemy').length");E(pg,"dbrClearProj()")
    ok(np>=6 and E(pg,"proj.filter(p=>p.owner==='enemy').length")==0,'снаряды очищены (%d)'%np)
    E(pg,"dbrKillAll(true)");F(pg,10)
    # боссы
    for i in range(60):
        if E(pg,"!!(DIR_T&&DIR_T!=='load')"):break
        pg.wait_for_timeout(500)
    for t in bosses:
        E(pg,"P.pos.set(0,.05,10);P.yaw=0;P.pitch=0;dbrSpawn('%s')"%t)
        if t=='pep':
            for i in range(60):
                if E(pg,"!!(PEP_T&&PEP_T!=='load')"):break
                pg.wait_for_timeout(500)
        F(pg,90)
        e=E(pg,"(()=>{const e=enemies.find(e=>e.type==='%s'&&!e.dead);return e?[Math.round(e.hp),Math.round(e.maxHp),+e.pos.x.toFixed(1),+e.pos.y.toFixed(1),+e.pos.z.toFixed(1)]:null})()"%t)
        ok(e is not None,'босс %s появился %s'%(t,e))
        E(pg,"(()=>{const e=enemies.find(e=>e.type==='%s'&&!e.dead);if(!e)return;const dx=e.pos.x-P.pos.x,dz=e.pos.z-P.pos.z,dy=e.pos.y+e.cy-(P.pos.y+1.6);P.yaw=Math.atan2(-dx,-dz);P.pitch=Math.atan2(dy,Math.hypot(dx,dz))})()"%t)
        F(pg,2);pg.screenshot(path=os.path.join(OD,'boss_%s.png'%t))
        E(pg,"dbrBossHp(.5)");F(pg,30)
        hp=E(pg,"(()=>{const e=enemies.find(e=>e.type==='%s'&&!e.dead);return e?e.hp/e.maxHp:null})()"%t)
        ok(hp is not None and hp<=.51,'босс %s: HP 50%% (%s)'%(t,hp))
        E(pg,"dbrNextPhase()");F(pg,60)
        pg.screenshot(path=os.path.join(OD,'boss_%s_ph.png'%t))
        E(pg,"dbrKillAll(true)");F(pg,30)
        ok(E(pg,"enemies.filter(e=>!e.dead).length")==0,'босс %s убран'%t)
    # ноуклип, телепорт, коллизии, HUD
    E(pg,"P.pos.set(48,.05,14);P.yaw=0;P.pitch=0;DBR.noclip=true;keys['KeyW']=true");F(pg,30);E(pg,"keys['KeyW']=false")
    z=E(pg,"P.pos.z");ok(z<-6,'ноуклип: прошёл сквозь ступени (z=%.1f)'%z)
    E(pg,"DBR.noclip=false;P.pos.set(0,.05,10);P.yaw=0;P.pitch=-.35");F(pg,3);E(pg,"dbrTeleport()");F(pg,3)
    z=E(pg,"P.pos.z");ok(z<4,'телепорт к прицелу (z=%.1f)'%z)
    E(pg,"P.pos.set(30,.05,24);P.yaw=.7;P.pitch=-.15;DBR.cols=true;DBR.hud=true;dbrFull();dbrStyle(6)");F(pg,20)
    ok(E(pg,"!!DBR.colM&&scene.children.includes(DBR.colM)"),'коллизии показаны')
    hud=E(pg,"DBR.hd.textContent");print(hud.replace('\n',' | '))
    ok('draw calls' in hud and E(pg,"DBR.calls")>0,'HUD: draw calls %s'%E(pg,"DBR.calls"))
    E(pg,"dbrSpawn('golem');dbrSpawn('can')");F(pg,10)
    pg.keyboard.press('Backquote');F(pg,3)
    pg.screenshot(path=os.path.join(OD,'4_cols_hud.png'))
    pg.keyboard.press('Backquote');E(pg,"DBR.cols=false;dbrKillAll(true)");F(pg,10)
    ok(E(pg,"!DBR.colM"),'коллизии скрыты')
    # кнопка «арена» (сюжетная комната босса) и возврат в комнату
    ar=E(pg,"JSON.stringify(dbrArenaOf('queen'))");print('арена queen',ar)
    E(pg,"dbrAct('arena',dbrArenaOf('queen').id+':'+dbrArenaOf('queen').j)");pg.wait_for_timeout(2500)
    ok(E(pg,"!!story&&story.lv.id==='l2'"),'арена Царицы: L2')
    E(pg,"dbrGoRoom()");pg.wait_for_timeout(2000)
    ok(E(pg,"curMap==='dbg'&&!story"),'назад в дебаг-комнату')
    E(pg,"P.hp=0;state='dead';begin()");pg.wait_for_timeout(1200);ok(E(pg,"curMap==='dbg'&&state==='play'"),'«ещё раз» остаётся в комнате')
    ok(E(pg,"mapId==='zavod'&&localStorage.getItem('ug-map')!=='dbg'"),'выбор карты аркады не тронут')
    E(pg,"toMenu();begin('solo',null)");pg.wait_for_timeout(1500);ok(E(pg,"curMap==='zavod'&&wave===1"),'обычный старт аркады после комнаты — завод с волнами')
    E(pg,"dbrGoRoom()");pg.wait_for_timeout(1500)
    # обычный ник не видит панель
    E(pg,"$('nick').value='vasya';nick='vasya'");F(pg,5);pg.keyboard.press('Backquote');F(pg,3)
    ok(E(pg,"!DBR.open"),'без ника панель не открывается')
    bad=[e for e in errs if 'ReadPixels' not in e and 'ERR_FAILED' not in e and 'CONNECTION_REFUSED' not in e and 'GPU stall' not in e]
    print('errors:',bad[:10])
    ok(not bad,'консоль без ошибок')
    b.close()
print('ИТОГ:', 'всё ок' if not fails else 'провалов %d'%len(fails))
sys.exit(1 if fails else 0)
