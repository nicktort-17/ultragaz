import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
# Проверка рига в three.js r128 (как в игре): GLB со скелетом Mixamo грузится GLTFLoader'ом в отдельной сцене,
# кости двигаются вручную — поза покоя, рука вверх с локтем, шаг. Кадры — PNG с canvas.
#   python dev/tools/altrig.py <rigged.glb> [out.png]     (по умолчанию dev/out/altrig.png)
import shutil,base64,json
from base import *
from PIL import Image,ImageDraw,ImageFont
src=os.path.abspath(sys.argv[1]);out=sys.argv[2] if len(sys.argv)>2 else os.path.join(OUT,'altrig.png')
shutil.copy(src,os.path.join(SRV,'_rigtest.glb'))
JS="""async()=>{
 const W=480,H=640,r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.setClearColor(0x6b6b6b);
 const sc=new THREE.Scene();sc.add(new THREE.HemisphereLight(0xffffff,0x444444,1.1));const dl=new THREE.DirectionalLight(0xffffff,.9);dl.position.set(1,2,3);sc.add(dl);
 const gl=await new Promise((res,rej)=>new THREE.GLTFLoader().load('_rigtest.glb',res,undefined,rej));const m=gl.scene;sc.add(m);
 let sk=null,meshes=0;m.traverse(o=>{if(o.isSkinnedMesh){sk=o.skeleton;meshes++;o.frustumCulled=false}});
 const B=n=>sk.bones.find(b=>b.name===n);const names=sk.bones.map(b=>b.name);
 const box=new THREE.Box3().setFromObject(m),c=box.getCenter(new THREE.Vector3()),h=box.max.y-box.min.y;
 const cam=new THREE.PerspectiveCamera(30,W/H,.01,100);
 const shots=[];const snap=(yaw)=>{cam.position.set(c.x+Math.sin(yaw)*h*2.2,c.y,c.z+Math.cos(yaw)*h*2.2);cam.lookAt(c);m.updateMatrixWorld(true);r.render(sc,cam);shots.push(r.domElement.toDataURL('image/png'))};
 const rest=sk.bones.map(b=>b.quaternion.clone());const reset=()=>sk.bones.forEach((b,i)=>b.quaternion.copy(rest[i]));
 // поворот кости вокруг МИРОВОЙ оси через её начало: ось переводим в пространство родителя
 // (rotateOnWorldAxis в three.js считает, что родитель не повёрнут, — у цепочек скелета это не так)
 const rot=(n,ax,deg)=>{const b=B(n);if(!b)return false;m.updateMatrixWorld(true);const pq=b.parent.getWorldQuaternion(new THREE.Quaternion()).invert();
  b.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...ax).normalize().applyQuaternion(pq),deg*Math.PI/180));return true};
 snap(0);snap(Math.PI/2);
 reset();rot('mixamorigRightArm',[0,0,1],-75);m.updateMatrixWorld(true);rot('mixamorigRightForeArm',[1,0,0],-80);rot('mixamorigLeftArm',[0,0,1],40);snap(0.5);
 reset();rot('mixamorigLeftUpLeg',[1,0,0],-45);rot('mixamorigLeftLeg',[1,0,0],60);rot('mixamorigRightUpLeg',[1,0,0],25);rot('mixamorigSpine1',[0,1,0],20);rot('mixamorigHead',[1,0,0],-20);snap(Math.PI/2.4);
 return {meshes,bones:names.length,names:names.slice(0,6),h,shots}}"""
with sync_playwright() as p:
    b,pg,errs=open_page(p,640,480)
    R=pg.evaluate(JS)
    b.close()
os.remove(os.path.join(SRV,'_rigtest.glb'))
print(json.dumps({k:R[k] for k in('meshes','bones','names','h')},ensure_ascii=False))
ims=[Image.open(__import__('io').BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB') for s in R['shots']]
o=Image.new('RGB',(480*len(ims),660),(30,30,30));d=ImageDraw.Draw(o);f=ImageFont.truetype('arial.ttf',16)
for i,(im,n) in enumerate(zip(ims,['покой, спереди','покой, сбоку','рука вверх + локоть','шаг + наклон головы'])):o.paste(im,(i*480,20));d.text((i*480+6,2),n,fill=(230,40,50),font=f)
os.makedirs(os.path.dirname(out) or '.',exist_ok=True);o.save(out);print(out)
print([e for e in errs if 'ReadPixels' not in e][:5])
