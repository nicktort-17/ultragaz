import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
# Суставы Генерального директора крупно: руки вывернуты, голова снята — в местах разреза модели не должно быть сквозных щелей
# (крышки срезов + шары-шарниры из blender/director_prep.py).
#   python dev/tools/dirjoints.py   -> dev/out/director/joints.jpg
from base import *
from PIL import Image,ImageDraw
E=lambda pg,s:pg.evaluate("(s)=>__eval(s)",s)
def F(pg,n=30):pg.evaluate("()=>new Promise(r=>{let n=0;const f=()=>{if(++n>%d)r();else requestAnimationFrame(f)};f()})"%n)
OD=os.path.join(OUT,'director');os.makedirs(OD,exist_ok=True)
SETUP="""(()=>{P.iT=1e9;story.phase='clear';for(const e of enemies.slice())scene.remove(e.g);enemies.length=0;toSpawn=[];
 P.pos.set(0,P.pos.y,0);window.__Y0=P.pos.y;const e=makeEnemy('boss',new V3(0,P.pos.y+2,-8),'tb1');enemies.push(e);e.remote=true;e.cd=99;e.ry=0;e.tgt=e.pos.clone();window.__B=e;
 window.__POSE=null;(function f(){if(window.__B&&__B.remote){__B.flash=0;bossAnim(__B,1/60);__B.pos.set(0,__Y0+2,-8);__B.g.position.copy(__B.pos);
  const b=__B.g.userData.boss,q=window.__POSE;if(q&&b){b.armR.rotation.set(...q.r);b.armL.rotation.set(...q.l);b.head.visible=!q.noHead;if(q.noHead)b.head.rotation.set(0,0,0)}}requestAnimationFrame(f)})();
 return !!(e.g.userData.boss&&e.g.userData.boss.dir)})()"""
# камера смотрит на сустав part с направления dir (мировые оси), с расстояния d
LOOK="""(()=>{const b=__B.g.userData.boss,o=b[%r],t=o.getWorldPosition(new V3()),d=new V3(%f,%f,%f).normalize().multiplyScalar(%f);
 for(const e of enemies.slice())if(e!==__B){scene.remove(e.g);enemies.splice(enemies.indexOf(e),1)}toSpawn=[];proj.length=0;
 const c=t.clone().add(d);P.pos.set(c.x,c.y-1.6,c.z);P.vel.set(0,0,0);const v=t.clone().sub(c);
 P.yaw=Math.atan2(-v.x,-v.z);P.pitch=Math.atan2(v.y,Math.hypot(v.x,v.z));return [t.x,t.y,t.z].map(x=>+x.toFixed(2))})()"""
SHOTS=[('открывашка вверх, спереди','armR',dict(r=[0,0,-1.3],l=[0,0,0]),(-.5,.2,1),3.2),
       ('открывашка вверх, сверху-сбоку','armR',dict(r=[0,0,-1.3],l=[0,0,0]),(-1,.9,.3),3.2),
       ('пушка вверх, сзади','armL',dict(r=[0,0,0],l=[0,0,1.3]),(.6,.4,-1),3.2),
       ('руки вперёд, сбоку','armL',dict(r=[-1.4,0,0],l=[-1.4,0,0]),(1,.3,0),3.5),
       ('руки назад, сбоку','armR',dict(r=[1.2,0,.3],l=[1.2,0,-.3]),(-1,.2,-.2),3.5),
       ('без головы, шея','head',dict(r=[0,0,0],l=[0,0,0],noHead=True),(0,1,.8),3.0)]
with sync_playwright() as p:
    b,pg,errs=open_page(p,960,600)
    J(pg,"()=>__ug.begin('solo','l1')");pg.wait_for_timeout(1500)
    for i in range(60):
        if E(pg,"typeof DIR_T!=='undefined'&&DIR_T&&DIR_T!=='load'"):break
        pg.wait_for_timeout(500)
    E(pg,"(()=>{gunScene.visible=false;window.__dt=1/60})()")
    print('boss uses model:',E(pg,SETUP))
    shots=[]
    for k,(name,part,pose,d,dist) in enumerate(SHOTS):
        E(pg,"window.__POSE=%s"%str({'r':pose['r'],'l':pose['l'],'noHead':pose.get('noHead',False)}).replace('False','false').replace('True','true'));F(pg,20)
        print(name,E(pg,LOOK%(part,d[0],d[1],d[2],dist)));F(pg,3)
        f=os.path.join(OD,'joint_%d.png'%k);pg.screenshot(path=f);shots.append((name,f))
    print([e for e in errs if 'ReadPixels' not in e and 'ERR_FAILED' not in e][:6])
    b.close()
from PIL import ImageFont
try: FNT=ImageFont.truetype('arial.ttf',14)   # шрифт PIL по умолчанию — без кириллицы
except Exception: FNT=None
cols,w,h=3,480,300;o=Image.new('RGB',(cols*w,(len(shots)+cols-1)//cols*h));d=ImageDraw.Draw(o)
for i,(n,f) in enumerate(shots):
    x,y=i%cols*w,i//cols*h;o.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y));d.rectangle([x,y,x+len(n)*8+10,y+19],fill=(0,0,0));d.text((x+5,y+2),n,fill=(255,220,0),font=FNT)
out=os.path.join(OD,'joints.jpg');o.save(out,quality=90);print(out)
