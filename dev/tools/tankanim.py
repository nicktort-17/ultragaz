import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
# Анимации нового танка Альтушки (L3, адрес …#newtank): проверки чисел и кадры.
#   python dev/tools/prep2.py && python dev/tools/srv.py && python dev/tools/tankanim.py  -> dev/out/tankanim/*.jpg
import json
from base import *
from PIL import Image,ImageDraw,ImageFont
OD=os.path.join(OUT,'tankanim');os.makedirs(OD,exist_ok=True)
E=lambda pg,s:pg.evaluate("(s)=>__eval(s)",s)
def F(pg,n=30):pg.evaluate("()=>new Promise(r=>{let n=0;const f=()=>{if(++n>%d)r();else requestAnimationFrame(f)};f()})"%n)
A="enemies.find(x=>x.type==='alt')"
def run(pg,js):return E(pg,"(()=>{const e=%s,A=e.g.userData.alt,Q=A.tank;%s})()"%(A,js))
def cam(pg,yaw,dist,h,ty=1.6):  # камера вокруг танка: yaw от носа (рад), расстояние, высота глаз, высота точки взгляда
    run(pg,"""const c=Q.g.getWorldPosition(new V3()),a=e.g.rotation.y+(%f);const p=new V3(c.x+Math.sin(a)*%f,%f,c.z+Math.cos(a)*%f);
 P.pos.set(p.x,p.y-1.6,p.z);P.vel.set(0,0,0);const v=new V3(c.x,%f,c.z).sub(p);P.yaw=Math.atan2(-v.x,-v.z);P.pitch=Math.atan2(v.y,Math.hypot(v.x,v.z))"""%(yaw,dist,h,dist,ty))
def freeze(pg,on):pg.evaluate("(v)=>{window.__frz=v}",on)
def hold(pg):   # ИИ не меняет состояния сам
    run(pg,"e.cdG=e.cdM=e.cdR=e.cdT=99")
shots={}
def shot(pg,sheet,name,yaw,dist=8.5,h=3.6,ty=1.7):
    E(pg,"(()=>{if(L3.wave)L3.wave.visible=false;L3.waveT=-1})()");freeze(pg,True);cam(pg,yaw,dist,h,ty);E(pg,"(()=>{window.__fov=48;camera.updateProjectionMatrix()})()");F(pg,3)
    f=os.path.join(OD,'_%d.png'%sum(len(v) for v in shots.values()));pg.screenshot(path=f);shots.setdefault(sheet,[]).append((name,f));E(pg,"(()=>{window.__fov=0;camera.updateProjectionMatrix()})()");freeze(pg,False)
res={};bad=[]
def check(name,ok,info):
    res[name]=info;print(('ok   ' if ok else 'FAIL ')+name,info,flush=True)
    if not ok:bad.append(name)
with sync_playwright() as p:
    b,pg,errs=open_page(p,960,600);lost=[];pg.on('requestfailed',lambda r:lost.append((r.url[:90],r.failure)))
    pg.goto(URL+'?t=1#newtank');pg.wait_for_timeout(3000)
    J(pg,"()=>__ug.begin('solo','l3')");pg.wait_for_timeout(1500)
    J(pg,"()=>{__ug.P.iT=1e9;const S=__ug.story;S.room=1;S.phase='clear'}")
    J(pg,"()=>{const P=__ug.P;P.pos.set(0,0,-60);P.vel.set(0,0,0)}")
    ok=False
    for i in range(120):
        F(pg,10)
        if E(pg,"!!(%s&&%s.g.userData.alt.tank.model&&%s.g.userData.alt.girl.model)"%(A,A,A)):ok=True;break
    check('модель танка загружена',ok,E(pg,"NEW_TANK"))
    E(pg,"(()=>{gunScene.visible=false;const s=document.createElement('style');s.textContent='.hud{display:none!important}';document.head.appendChild(s);window.__dt=1/30; let base=camera.fov;Object.defineProperty(camera,'fov',{configurable:true,get:()=>window.__fov||base,set:v=>{base=v}})})()")
    for i in range(40):
        F(pg,10)
        if run(pg,"return e.st!=='intro'"):break
    hold(pg)
    check('габариты коллизии',True,run(pg,"return [A.ob.hw,A.ob.hl,A.ob.top]"))
    # езда: гусеницы бегут, в покое ствол на своём месте
    o0=run(pg,"return Q.tracks.sides.map(t=>t.off)");p0=run(pg,"return e.pos.toArray()")
    P0="const P=__ug.P"
    J(pg,"()=>{__ug.P.pos.set(7,0,-62)}");mv=0
    for i in range(12):
        F(pg,6);hold(pg);mv=max(mv,run(pg,"return Math.abs(Q.sus.v)"))
        if i%4==1:J(pg,"()=>{const P=__ug.P;P.pos.set(P.pos.x>0?-7:7,0,P.pos.z>-76?-88:-62)}")
    o1=run(pg,"return Q.tracks.sides.map(t=>t.off)")
    check('гусеницы крутятся при езде',all(abs(a-b)>.5 for a,b in zip(o0,o1)),dict(off=[round(v,1) for v in o1],vmax=round(mv,2)))
    check('борта крутятся по-разному в повороте',abs((o1[0]-o0[0])-(o1[1]-o0[1]))>.05,round((o1[0]-o0[0])-(o1[1]-o0[1]),2))
    run(pg,"e.st='test';e.spd=0;e.stT=0");F(pg,40)
    check('ствол в покое на месте',run(pg,"return Q.gun.position.distanceTo(Q.gunBase)<1e-6"),run(pg,"return Q.gun.position.toArray().map(v=>+v.toFixed(3))"))
    for k,(n,y) in enumerate((('спереди-сбоку',.8),('борт',1.57),('сзади',2.6))):shot(pg,'a_idle',n,y)
    shot(pg,'a_idle','гусеница крупно',1.45,4.6,1.5,.6);shot(pg,'a_idle','люк спереди',.15,4.6,4.2,2.7);shot(pg,'a_idle','люк сбоку',1.5,4.4,4.4,2.7)
    # стык башни с погоном крупно, с четырёх сторон: не должно быть сквозных щелей
    for n,y in (('спереди',.25),('борт',1.57),('сзади-сбоку',2.5),('другой борт',-1.57)):shot(pg,'h_joint',n,y,3.3,2.35,1.7)
    check('в покое обручи кега скрыты',run(pg,"return Q.kegRings.every(m=>!m.visible)"),'')
    # выстрел: откат и качок корпуса
    cam(pg,.5,11,2,1.2);run(pg,"e.st='aim';e.stT=0;e.cdG=99");mk=0;mp=0;lz=False
    for i in range(30):
        F(pg,2);hold(pg)
        k=run(pg,"return [Q.gunBase.z-Q.gun.position.z,Math.hypot(Q.sus.p,Q.sus.r),e.st,e.stT]")
        mk=max(mk,k[0]);mp=max(mp,k[1])
        if i==8:check('лазер идёт из дула',run(pg,"const z=L3.altFx.laser;if(!z||!z.visible)return 9;Q.g.updateMatrixWorld(true);return z.position.distanceTo(Q.muzzle.getWorldPosition(new V3()))")<.08,'')
        if i==8:shot(pg,'b_fire','прицеливание: ствол калится',.9,9,3.2);cam(pg,.5,11,2,1.2)
        if k[0]>.12 and not lz:lz=True;shot(pg,'b_fire','откат ствола',1.45,8,3.2)
        if k[2]!='aim':run(pg,"e.st='test'")
    check('откат ствола',.15<mk<=.31,round(mk,3));check('корпус качается от выстрела',mp>.006,round(mp,4))
    F(pg,30);check('накат: ствол вернулся',run(pg,"return Q.gun.position.distanceTo(Q.gunBase)<1e-3"),'')
    # пулемёт
    cam(pg,.45,9,2,1.2);run(pg,"e.st='mg';e.stT=0;e.mgT=0");my=[];mz=[]
    for i in range(10):
        F(pg,2);hold(pg);v=run(pg,"return [Q.mgun.rotation.y,Q.mgun.position.distanceTo(Q.mgBase),e.st]");my.append(v[0]);mz.append(v[1])
        if i==5:shot(pg,'c_mg','пулемёт: очередь',.55,5.5,4.2,2.6)
        if v[2]!='mg':run(pg,"e.st='mg';e.stT=.2")
    check('пулемёт дрожит очередью',max(mz)-min(mz)>.015,[round(min(mz),3),round(max(mz),3)])
    run(pg,"e.st='test'");J(pg,"()=>{}")
    cam(pg,-.9,8,2,1.2);F(pg,30);y=run(pg,"return Q.mgun.rotation.y");shot(pg,'c_mg','пулемёт довёрнут',-.2,5.5,4.2,2.6)
    check('пулемёт в пределах',abs(y)<=.701,round(y,2))
    # пределы наклона ствола при любом повороте башни
    over=[];low=[]
    run(pg,"e.st='test';e.ac=10")
    for k in range(24):
        yaw=k*15*3.14159265/180
        run(pg,"e.tyaw=%f;e.gel=-.16;Q.tur.rotation.y=%f"%(yaw,yaw));F(pg,12)
        v=run(pg,"return [Q.gun.rotation.x,tankDownLim(Q,Q.tur.rotation.y)]")
        if v[0]>v[1]+1e-6:over.append((k*15,v))
        low.append(round(v[0],3))
        if k*15 in(0,150,180,270):shot(pg,'d_pitch','башня %d°, наклон %.2f'%(k*15,v[0]),1.57,7.5,2.6,1.6)
    check('ствол не ниже допустимого',not over,over[:4]);check('над кормой ствол приподнят',low[12]<=.041 and low[0]>=.15,dict(front=low[0],back=low[12]))
    run(pg,"e.tyaw=0;e.gel=0");F(pg,20)
    check('дуло смотрит вдоль ствола',run(pg,"Q.g.updateMatrixWorld(true);const a=Q.muzzle.getWorldPosition(new V3()),b=Q.gun.getWorldPosition(new V3());return a.sub(b).normalize().dot(Q.muzzle.getWorldDirection(new V3()))")>.999,'')
    # клиент в кооперативе: башня и ствол сами смотрят на ближайшую цель
    J(pg,"()=>{__ug.P.pos.set(9,0,-70)}");y0=run(pg,"e.remote=true;Q.tur.rotation.y=2.4;return Q.tur.rotation.y")
    for i in range(30):rv=run(pg,"altAnim(e,1/30);return [Q.tur.rotation.y,Q.gun.rotation.x,tankDownLim(Q,Q.tur.rotation.y)]")   # у клиента босса оживляет только altAnim
    run(pg,"e.remote=false")
    check('клиент: башня поворачивается, ствол в пределах',abs(rv[0]-y0)>.3 and rv[1]<=rv[2]+1e-6,[round(y0,2)]+[round(v,2) for v in rv])
    # таран: тряска перед рывком, рывок, застрял
    run(pg,"e.st='ramW';e.stT=0");ys=[]
    for i in range(8):F(pg,1);ys.append(run(pg,"return Q.body.position.y"));run(pg,"e.stT=Math.min(e.stT,.5)")
    check('дрожит перед тараном',max(ys)-min(ys)>.008,round(max(ys)-min(ys),4))
    run(pg,"e.st='stuck';e.stT=0");op=[];pmax=0
    for i in range(18):
        F(pg,2);run(pg,"e.stT=Math.min(e.stT,.8)");v=run(pg,"return [Q.kegGlowM.opacity,Math.abs(Q.sus.p),A.acT,e.ac]");op.append(v[0]);pmax=max(pmax,v[1])
        if i==3:shot(pg,'e_stuck','застрял: удар',1.57,8,3)
        if i==9:shot(pg,'e_stuck','кег мигает',2.75,7,3.6,1.6)
        if i==10:shot(pg,'e_stuck','кег мигает 2',3.14,6.5,3,1.5)
    check('обручи кега видны, когда застрял',run(pg,"return Q.kegRings.every(m=>m.visible)"),'');check('кег мигает',max(op)>.9 and min(op)<.55,[round(min(op),2),round(max(op),2)]);check('удар при застревании',pmax>.012,round(pmax,4))
    # позы Альтушки в люке
    J(pg,"()=>{__ug.P.pos.set(0,0,-60)}")
    for ac,n in((11,'целится'),(13,'смеётся'),(17,'бросок'),(14,'дразнит')):
        run(pg,"e.st='test';e.ac=%d"%ac);F(pg,30);run(pg,"e.ac=%d"%ac);shot(pg,'f_girl',n+', ракурс 1',.35,4.8,4.1,2.8);shot(pg,'f_girl',n+', ракурс 2',1.5,4.6,4.0,2.7)
    # гибель танка
    run(pg,"e.st='test';e.ac=10;damage(e,e.hp-e.maxHp*.5,99,'x')")
    for k,(fr,n) in enumerate(((5,'взрыв'),(14,'оседает'),(40,'подбит'),(90,'дымит'))):
        F(pg,fr);shot(pg,'g_wreck',n,1.0,9,4.2,1.6)
    F(pg,60);F(pg,60);shot(pg,'g_wreck','обломки',2.3,8,4,1.5);shot(pg,'g_wreck','обломки спереди',.3,8,3,1.5)
    check('танк стал обломками',run(pg,"return !!(A.wreck&&Q.dead&&Q.dead.t>1&&!Q.kegGlow.visible)"),run(pg,"return [e.ph,+Q.tur.rotation.z.toFixed(3),+Q.gun.rotation.x.toFixed(3)]"))
    er=[x for x in errs if 'ReadPixels' not in x and 'Failed to load resource' not in x]
    check('все файлы игры загрузились',not [u for u,_ in lost if 'localhost' in u],[x for x in lost if 'localhost' in x[0]][:4]);print('внешние запросы без ответа:',[u for u,_ in lost if 'localhost' not in u][:4])
    check('ошибок в консоли нет',not er,er[:5])
    b.close()
fn=ImageFont.truetype('arial.ttf',15);w,h=480,300
for sh,L in shots.items():
    cols=2 if sh=='f_girl' else 3;o=Image.new('RGB',(w*cols,h*((len(L)+cols-1)//cols)),(30,30,30));d=ImageDraw.Draw(o)
    for i,(n,f) in enumerate(L):
        x,y=i%cols*w,i//cols*h;o.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y));d.rectangle([x,y,x+len(n)*9+10,y+20],fill=(0,0,0));d.text((x+5,y+2),n,fill=(255,220,0),font=fn);os.remove(f)
    o.save(os.path.join(OD,sh+'.jpg'),quality=90)
print('листы:',OD,sorted(shots));print('ПРОВАЛЫ:' if bad else 'всё ок',bad or '')
