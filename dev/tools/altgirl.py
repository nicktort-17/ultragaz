import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
# Новая Альтушка (models/altushka.json + alt_uzi.json) на боссе L3: модель подменилась, суставы/пальцы/узи работают.
# Камера крупно напротив неё в фазах: танк (ride), бросок, ракета, узи.
#   python dev/tools/altgirl.py   -> dev/out/altgirl/sheet.jpg
import json
from base import *
from PIL import Image,ImageDraw,ImageFont
OD=os.path.join(OUT,'altgirl');os.makedirs(OD,exist_ok=True)
E=lambda pg,s:pg.evaluate("(s)=>__eval(s)",s)
def F(pg,n=30):pg.evaluate("()=>new Promise(r=>{let n=0;const f=()=>{if(++n>%d)r();else requestAnimationFrame(f)};f()})"%n)
INFO="(()=>{const e=enemies.find(x=>x.type==='alt');if(!e)return null;const A=e.g.userData.alt,G=A&&A.girl;return {ac:e.ac,model:G&&G.model||0,pose:G&&G.pose,uzi:!!(G&&G.J.uzi),fseg:G&&G.fseg?G.fseg.length:0,hp:Math.round(e.hp)}})()"
# камера: в d метрах от девушки по направлению (её перед + сдвиг), смотрит в грудь
LOOK="""(()=>{const e=enemies.find(x=>x.type==='alt'),G=e.g.userData.alt.girl;G.g.updateMatrixWorld(true);const c=G.J.spine.getWorldPosition(new V3());c.y+=.25;
 const f=new V3(%f,%f,%f).applyQuaternion(G.g.getWorldQuaternion(new THREE.Quaternion())).setY(0).normalize().multiplyScalar(%f);const p=c.clone().add(f);p.y+=%f;
 P.pos.set(p.x,p.y-1.6,p.z);P.vel.set(0,0,0);const v=c.clone().sub(p);P.yaw=Math.atan2(-v.x,-v.z);P.pitch=Math.atan2(v.y,Math.hypot(v.x,v.z));return [G.pose,+c.y.toFixed(2)]})()"""
SHOTS=[('танк, спереди',None,(0,0,1),3.2,.3),('танк, сбоку',None,(1,0,.3),3.0,.4),('бросок',17,(.4,0,1),3.2,.3),
       ('ракета',30,(0,0,1),3.4,.2),('ракета, узи',31,(.5,0,1),3.0,.2),('узи крупно',31,(1,0,.6),1.8,.1)]
with sync_playwright() as p:
    b,pg,errs=open_page(p,960,600)
    J(pg,"()=>__ug.begin('solo','l3')");pg.wait_for_timeout(1500)
    J(pg,"()=>{__ug.P.iT=1e9;const S=__ug.story;S.room=1;S.phase='clear'}")
    J(pg,"()=>{const P=__ug.P;P.pos.set(0,0,-60);P.vel.set(0,0,0)}")
    for i in range(80):
        F(pg,15);s=E(pg,INFO)
        if s and s['model']==2:break
    print('girl:',s)
    E(pg,"(()=>{gunScene.visible=false})()")
    shots=[]
    for k,(name,ac,d,dist,up) in enumerate(SHOTS):
        if ac is not None:
            if ac>=30:E(pg,"(()=>{const e=enemies.find(x=>x.type==='alt');if((e.ac||10)<30){damage(e,e.hp-e.maxHp*.45,99,'x')}})()");F(pg,240 if k==3 else 30)
            E(pg,"(()=>{const e=enemies.find(x=>x.type==='alt');e.st=%r;e.stT=0;e.ac=%d})()"%({17:'throw',30:'fly',31:'uzi'}[ac],ac));F(pg,25)
        else:F(pg,30)
        print(name,E(pg,LOOK%(d[0],d[1],d[2],dist,up)),E(pg,INFO));F(pg,2)
        f=os.path.join(OD,'s%d.png'%k);pg.screenshot(path=f);shots.append((name,f))
    print('errors',[e for e in errs if 'ReadPixels' not in e and 'ERR_FAILED' not in e][:6])
    b.close()
fn=ImageFont.truetype('arial.ttf',15);w,h=480,300;o=Image.new('RGB',(w*3,h*2),(30,30,30));d=ImageDraw.Draw(o)
for i,(n,f) in enumerate(shots):
    x,y=i%3*w,i//3*h;o.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y));d.rectangle([x,y,x+len(n)*9+10,y+20],fill=(0,0,0));d.text((x+5,y+2),n,fill=(255,220,0),font=fn)
out=os.path.join(OD,'sheet.jpg');o.save(out,quality=90);print(out)
