/* ================= УРОВЕНЬ 1: ЛИНИЯ РОЗЛИВА =================
   Карта — dev/parts/l1_map.json (собирает и проверяет l1_gen.py), структура и такты — pipeline/l1/plan.md.
   КПП → грузовой двор → склад сырья → лаборатория вкуса → мойка бутылок → тамбур пресса → пресс-цех → цех этикеток → приёмная и витрина → карусель (арена Директора).
   Механики: баллоны CO₂ (пуля или взрыв рядом — взрыв на месте, цепочкой, возвращаются через 20 с), гейзеры мойки по часам, лента на галерее.
   Прессы, ленты, гейзеры, двери и карусель — общие функции STORY (addPress, addBelt, addPad, addDoor, buildCarousel). */
const L1M=/*L1_MAP*/;
var L1X=null,L1MT=null;
Object.assign(LEVELS[lvIdx('l1')],L1M.level);
function l1M2(){if(L1MT)return L1MT;const m=storyMats(),Q=l1Mats(),E={envMap:ENV},X=(n,h,o)=>M(0xffffff,Object.assign({map:ugtTex(n,h),roughness:.7,metalness:.05},o||{})),T=(n,h,c,o)=>{const q=X(n,h,o);q.color.setHex(c);return q};
 const corr=c=>T('corr','#8a909c',c,{metalness:.35,roughness:.45,...E,envMapIntensity:.4}),rw=m.ribs.clone();rw.color.setHex(0xd8dcf0);
 return L1MT={conc:m.conc,ribs:m.ribs,ribsW:rw,dado:m.dado,cei:m.ceilL,grt:m.grate,frm:m.frame,hz:m.hz,tile:m.tile,mach:Q.mach,machy:Q.machy,case:Q.cas,cab:Q.cab,crate:mats.crate,neon:mats.neon,
  stl:X('stl','#757069',{metalness:.3,roughness:.5,...E,envMapIntensity:.3}),stp:X('stp','#827a70',{roughness:.65}),brk:X('brk','#3a1e18',{roughness:.9}),
  asph:X('asph','#262c3c',{roughness:.92}),epox:X('epox','#145034',{roughness:.3,...E,envMapIntensity:.25}),epoxB:X('epoxB','#1c3460',{roughness:.3,...E,envMapIntensity:.25}),
  labt:X('labt','#e8ecf0',{roughness:.25,...E,envMapIntensity:.3}),tileW:T('labt','#e8e0cc',0xf2e8d4,{roughness:.3,...E,envMapIntensity:.25}),carp:X('carp1','#601020',{roughness:.95}),
  oak:X('oakp','#7c3c20',{roughness:.5}),oakD:T('oakp','#3c1418',0x6c4434,{roughness:.5}),white:X('stucco','#f0ece4',{roughness:.6}),salceil:X('salceil','#e8dcc0'),
  lock:T('exsafe','#485468',0x9cb4d0,{metalness:.4,roughness:.4,...E}),jersey:T('conc','#a8a49c',0xe8e2d8),
  corrF:corr(0x8ca098),corrR:corr(0xd83434),contR:corr(0xd0502c),contB:corr(0x3c70c8),contG:corr(0x4ca060),
  glass:M(0xbfe8f8,{roughness:.04,metalness:.2,...E,transparent:true,opacity:.2,side:THREE.DoubleSide,depthWrite:false}),
  water:M(0x5cc8e8,{roughness:.05,metalness:.2,...E,transparent:true,opacity:.72,emissive:0x0c3c58}),
  paint:M(0xf2f0ea,{roughness:.5}),dark:m.dark,steel:m.steel,red:m.red,yel:m.yel,black:M(0x1c1c22,{roughness:.6}),rubber:M(0x141418,{roughness:.9}),
  chrome:M(0xd8dce4,{metalness:.9,roughness:.18,...E}),gold:M(0xf2b84b,{metalness:.8,roughness:.25,...E}),leaf:M(0x2c8c3c,{roughness:.7}),leath:M(0x7c1c20,{roughness:.4,...E,envMapIntensity:.3}),
  lampE:new THREE.MeshBasicMaterial({color:0xffe0a0}),blue:M(0x2850a8,{roughness:.5,metalness:.3}),orange:M(0xe86c10,{roughness:.5,metalness:.3}),sack:M(0xe8dcc0,{roughness:.95}),kraft:M(0xb08850,{roughness:.9})}}
/* ---------- предмет: детали в мировых координатах (статика сливается в optimizeMap) */
function l1Prop(n,x,y,z,ry,s){const T=l1M2(),c=Math.cos(ry),sn=Math.sin(ry),W=(lx,lz)=>[x+lx*c+lz*sn,z-lx*sn+lz*c];
 const b=(lx,ly,lz,w,h,d,mt,rx=0,rz=0)=>{const [px,pz]=W(lx,lz),q=deco(wbox(w,h,d,2),mt,px,y+ly+h/2,pz);q.rotation.order='YXZ';q.rotation.set(rx,ry,rz);return q};
 const cy=(lx,ly,lz,r0,r1,h,mt,seg=14,rx=0,rz=0)=>{const [px,pz]=W(lx,lz),q=deco(new THREE.CylinderGeometry(r0,r1,h,seg),mt,px,y+ly,pz);q.rotation.order='YXZ';q.rotation.set(rx,ry,rz);return q};
 const R=k=>{const v=Math.sin(x*12.9898+z*78.233+k*37.719)*43758.5453;return v-Math.floor(v)};
 if(n==='truck'){b(0,.9,0,2.6,2.7,12,T.paint);for(const sx of[-1,1]){b(sx*1.31,1.5,0,.03,.5,11.4,T.red);b(sx*1.31,2.05,0,.03,.12,11.4,T.machy)}b(0,.45,0,2.2,.45,12.4,T.black);b(0,.9,-6.02,2.5,2.6,.05,T.chrome);
  for(const lz of[-4.8,-3.6,4.2,7.2,8.6])for(const sx of[-1,1])cy(sx*1.05,.5,lz,.5,.5,.42,T.rubber,14,0,Math.PI/2);
  b(0,.75,7.9,2.6,2.2,3,T.red);b(0,2.95,7.6,2.5,.3,2.4,T.red);b(0,1.9,9.41,2.3,.85,.04,T.dark);b(0,.55,9.45,2.6,.3,.15,T.chrome);for(const sx of[-1,1]){b(sx*.95,1.1,9.42,.4,.18,.04,T.lampE);b(sx*1.32,2.1,8.6,.04,.6,.8,T.dark)}
  for(const sx of[-1,1]){const [px,pz]=W(sx*1.34,0),p=wsign('ГАЗ-АД · ЛОГИСТИКА',px,y+2.5,pz,ry+sx*Math.PI/2,8,.9,'#f6eee2','#c8102e');p.castShadow=false}}
 else if(n==='rollup'){b(0,0,0,6.4,4.8,.08,T.corrF);for(let k=0;k<8;k++)b(0,.3+k*.6,.05,6.3,.06,.04,T.dark);b(0,4.8,.1,6.8,.4,.25,T.frm);for(const sx of[-1,1])b(sx*3.3,0,.1,.25,4.8,.25,T.frm)}
 else if(n==='turn'){cy(0,.15,0,.16,.2,.3,T.chrome);for(let k=0;k<3;k++)b(0,.35,0,.06,.06,1.1,T.chrome,0,0).rotation.set(0,ry+k*2.09,0);b(0,.31,0,.5,.08,.5,T.dark)}
 else if(n==='lamp'){b(.6,-.06,0,1.4,.12,.22,T.dark);b(1.25,-.2,0,.7,.14,.42,T.dark);b(1.25,-.24,0,.6,.04,.34,T.lampE)}
 else if(n==='rack'){const [w,h,d]=s,bays=Math.max(1,Math.round(d/2.7)),bd=d/bays,lv=[0,2.35,4.7];
  for(let i=0;i<=bays;i++){const lz=-d/2+i*bd;for(const sx of[-1,1])b(sx*(w/2-.07),0,lz,.12,h,.12,T.blue)}
  for(const ly of lv.slice(1).concat([h-.18]))for(const sx of[-1,1])b(sx*(w/2-.06),ly,0,.1,.16,d,T.orange);
  for(const ly of lv.slice(1))b(0,ly-.04,0,w-.2,.04,d-.1,T.grt);
  for(let i=0;i<bays;i++)for(let k=0;k<3;k++){const lz=-d/2+(i+.5)*bd,ly=lv[k]+.02,r=R(i*7+k);if(r<.12)continue;b(0,ly,lz,w-.4,.14,bd-.5,T.kraft);
   if(r<.45){b(0,ly+.14,lz,w-.6,1.4+R(i+k*3)*.4,bd-.8,T.crate)}else if(r<.75){for(const a of[-1,1])for(const q of[-1,1])b(a*.5,ly+.14,lz+q*.55,.9,.45,.95,T.sack);b(0,ly+.6,lz,.9,.45,1.6,T.sack)}
   else for(const a of[-1,1])for(const q of[-1,1])cy(a*.55,ly+.14+.6,lz+q*.55,.42,.42,1.2,q>0?T.blue:T.red,12)}}
 else if(n==='ladder'){const L=Math.hypot(5.6,7);for(const sx of[-1,1]){b(sx*1.05,3.5+.6,0,.07,.07,L,T.yel,-Math.atan2(7,5.6));for(let k=0;k<5;k++)b(sx*1.05,.6+k*1.6,-2.4+k*1.2,.05,1.1,.05,T.yel)}}
 else if(n==='sacks'){for(let r=0;r<2;r++)for(let i=0;i<4;i++)for(let j=0;j<2;j++)if(!(r&&(i===0||i===3)))b(-1.5+i,r*.52,-.6+j*1.2,.95,.5,1.1,R(i+j*4+r*9)<.5?T.sack:T.kraft);b(0,-.0,0,4,.12,2.5,T.kraft)}
 else if(n==='fork'){b(0,.3,-.2,1.5,1.0,1.8,T.machy);b(0,.3,-1.0,1.5,1.2,.5,T.dark);b(0,1.3,-.5,1.3,.08,1.2,T.dark);for(const sx of[-1,1]){b(sx*.62,1.3,-.5,.08,1.0,.08,T.dark);b(sx*.62,1.3,.1,.08,1.0,.08,T.dark)}
  b(0,0,.85,1.2,2.2,.12,T.dark);for(const sx of[-1,1]){b(sx*.4,.06,1.4,.14,.06,1.1,T.dark);b(sx*.52,0,.85,.08,2.2,.14,T.steel)}b(0,.9,-.3,.55,.1,.55,T.black);
  for(const lz of[-.8,.5])for(const sx of[-1,1])cy(sx*.7,.32,lz,.32,.32,.28,T.rubber,12,0,Math.PI/2)}
 else if(n==='flask'){const C=[0x58f0a0,0xff60c0,0xffb020,0x62e3ff,0xff4040][s|0],lq=M(C,{roughness:.1,emissive:C,emissiveIntensity:.35,transparent:true,opacity:.85});lq.userData.mergeOK=1;
  const g=cy(0,.28,0,.2,.26,.56,T.glass,14);g.userData.dyn=1;cy(0,.18,0,.18,.24,.34,lq,14);cy(0,.62,0,.06,.06,.18,T.glass,8).userData.dyn=1;cy(.42,.12,.1,.07,.07,.22,lq,8)}
 else if(n==='vat'){const lq=M(0x48e080,{roughness:.1,emissive:0x1c8040,emissiveIntensity:.6,transparent:true,opacity:.8});lq.userData.mergeOK=1;cy(0,2.3,0,1.38,1.38,3.6,T.glass,28).userData.dyn=1;cy(0,2.0,0,1.3,1.3,3.0,lq,28);
  for(const ly of[.25,4.2])cy(0,ly,0,1.45,1.45,.5,T.steel,28);cy(0,4.7,0,.9,1.45,.5,T.steel,28);const [px,pz]=W(0,1.47),p=wsign('№ 7',px,y+2.4,pz,ry,1.4,.7,'#2b0a0e','#f2b84b');p.castShadow=false}
 else if(n==='vent'){b(0,0,0,1.0,.6,1.6,T.steel);b(0,.1,.81,.8,.4,.02,T.dark);for(let k=0;k<4;k++)b(0,.15+k*.1,.83,.8,.03,.02,T.steel)}
 else if(n==='washer'){for(let lz=-12;lz<=12.01;lz+=1.5)cy(0,3.52,lz,.14,.14,5.6,T.chrome,10,0,Math.PI/2);for(const sx of[-1,1]){for(let lz=-10;lz<=10;lz+=5){b(sx*3.02,1.0,lz,.04,1.2,3.6,T.glass).userData.dyn=1;b(sx*3.03,.9,lz,.03,.1,3.8,T.machy)}b(sx*3.03,2.7,0,.03,.18,26,T.machy)}
  for(const lz of[-13.2,13.2])b(0,3.4,lz,6.2,.9,.4,T.machy)}
 else if(n==='arch'){for(const sx of[-1,1])for(const xx of[4.6,11.2])b(sx*xx,0,0,.16,4.6,.16,T.steel);b(0,4.6,0,22.6,.2,.3,T.steel);for(let k=-5;k<=5;k++)if(Math.abs(k)>1)cy(k*2,4.4,0,.08,.14,.3,T.chrome,8)}
 else if(n==='drum'){cy(0,2,0,1.85,1.85,5.2,T.steel,24,0,Math.PI/2);cy(0,2,0,1.9,1.9,1.2,M(0xd02080,{roughness:.35,metalness:.3}),24,0,Math.PI/2);for(const sx of[-1,1]){b(sx*2.8,0,0,.4,4,4,T.machy);cy(sx*3.05,2,0,.5,.5,.2,T.dark,16,0,Math.PI/2)}b(0,0,0,6,.3,4,T.dark)}
 else if(n==='rolls'){for(let k=0;k<2;k++)for(const a of[-1,1])for(const q of[-1,1]){cy(a*.6,.55+k*1.1,q*.6,.55,.55,1.08,T.paint,16);cy(a*.6,.55+k*1.1,q*.6,.56,.56,.2,k?M(0xd02080,{roughness:.4}):T.red,16);cy(a*.6,.55+k*1.1,q*.6,.16,.16,1.1,T.kraft,8)}}
 else if(n==='desk'){b(0,0,0,6,.92,1.2,T.oakD);b(0,.92,0,6.2,.08,1.35,T.oak);b(1.4,1.0,-.2,.9,.55,.06,T.dark);b(1.4,1.03,-.15,.8,.45,.02,M(0x3c80c0,{emissive:0x1c4080}));b(1.4,1.0,-.26,.12,.06,.2,T.dark);b(-1.8,1.0,0,.25,.5,.25,T.gold)}
 else if(n==='sofa'){b(0,0,.05,5,.45,1.6,T.leath);b(0,.45,-.6,5,.65,.4,T.leath);for(const sx of[-1,1])b(sx*2.35,.45,0,.3,.35,1.6,T.leath);for(let k=-1;k<=1;k++)b(k*1.6,.45,.12,1.5,.12,1.2,T.leath)}
 else if(n==='trophy'){for(let k=-2;k<=2;k++){cy(0,.12,k*.9,.18,.22,.24,T.dark,10);cy(0,.5,k*.9,.24,.1,.5,T.gold,12);cy(0,.82,k*.9,.28,.24,.14,T.gold,12)}}
 else if(n==='plant'){cy(0,.3,0,.42,.32,.6,T.paint,14);for(let k=0;k<6;k++){const a=k*1.05,q=new THREE.Mesh(new THREE.ConeGeometry(.22,1.3,5),T.leaf);const [px,pz]=W(Math.cos(a)*.18,Math.sin(a)*.18);q.position.set(px,y+1.2,pz);q.rotation.set(Math.cos(a)*.5,0,Math.sin(a)*.5);mapGroup.add(q)}}
 else if(n==='cooler'){b(0,0,0,.55,1.05,.55,T.paint);cy(0,1.3,0,.24,.24,.5,M(0x5cb8e8,{roughness:.05,transparent:true,opacity:.7})).userData.dyn=1;b(0,.75,.28,.12,.1,.06,T.blue)}
 else if(n==='portrait'){const t=tex(256,320,(g,w,h)=>{g.fillStyle='#2b0a0e';g.fillRect(0,0,w,h);const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#5c1a12');gr.addColorStop(1,'#1c0606');g.fillStyle=gr;g.fillRect(14,14,w-28,h-28);
   g.fillStyle='#f2b84b';g.font='bold 22px "Russo One",Arial';g.textAlign='center';g.fillText('ОСНОВАТЕЛЬ',w/2,h-30);g.fillStyle='#3a1206';g.beginPath();g.moveTo(w/2-34,h-70);g.lineTo(w/2-34,130);g.quadraticCurveTo(w/2-34,96,w/2-14,86);g.lineTo(w/2-12,40);g.lineTo(w/2+12,40);g.lineTo(w/2+14,86);g.quadraticCurveTo(w/2+34,96,w/2+34,130);g.lineTo(w/2+34,h-70);g.closePath();g.fill();
   g.fillStyle='#d4142a';g.fillRect(w/2-34,150,68,50);g.fillStyle='#f6eee2';g.font='bold 18px Arial';g.fillText('ГАЗ-АД',w/2,182);g.fillStyle='#d8a21e';g.fillRect(w/2-14,30,28,12)},1,1,true);
  const p=deco(new THREE.PlaneGeometry(1.6,2),new THREE.MeshStandardMaterial({map:t,roughness:.6}),x,y,z);p.rotation.y=ry;p.castShadow=false;b(0,-1.1,-.02,1.84,2.24,.06,T.gold)}
 else if(n==='rail')rails(x,y,z,s,Math.abs(ry)<.1);
 else if(n==='poster0'||n==='poster2')poster(+n.slice(-1),x,y,z,ry)}
/* ---------- оформление залов: фермы, фонари, трубы, панорама за забором, карусель */
function l1Dress(k,a){const T=l1M2(),Q=l1Mats(),m=SM;
 if(k==='trusses')trusses(...a);else if(k==='skylights')skylights(...a);else if(k==='lamps')for(const [x,z] of a[0])hangLamp(x,z,a[1],0);else if(k==='posters')for(const p of a[0])poster(...p);
 else if(k==='pipes'){const [x0,x1,z0,z1,H]=a,L=z1-z0;for(const [x,hx,r] of[[x0+.7,0xd0202c,.22],[x1-.7,0x3c8cd0,.22],[x0+1.4,0xb8c4cc,.14],[x1-1.4,0xb8c4cc,.14]])deco(new THREE.CylinderGeometry(r,r,L,12),Q.pipeM(hx,L),x,H-1.6-(r<.2?.6:0),(z0+z1)/2).rotation.x=Math.PI/2;
  for(let z=z0+6;z<z1-2;z+=12)deco(new THREE.CylinderGeometry(.16,.16,x1-x0,10),Q.pipeM(0x48b060,x1-x0),(x0+x1)/2,H-2.6,z).rotation.z=Math.PI/2}
 else if(k==='paper'){const pm=M(0xf6f2ea,{roughness:.8,side:THREE.DoubleSide});for(const [x,z] of a[0]){for(const [y0,y1,z0,z1] of[[3.9,12.5,z-1.2,z-3.4],[12.5,12.5,z-3.4,z+5]]){const L=Math.hypot(y1-y0,z1-z0),p=deco(new THREE.PlaneGeometry(4.6,L),pm,x,(y0+y1)/2,(z0+z1)/2);p.rotation.x=Math.atan2(z1-z0,y1-y0)-Math.PI/2;p.castShadow=false}
  for(const zz of[z-3.4,z+5])deco(new THREE.CylinderGeometry(.3,.3,5,12),T.chrome,x,12.5,zz).rotation.z=Math.PI/2}}
 else if(k==='skyline'){const [x0,x1,z0,z1]=a,cz=(z0+z1)/2,t=tex(8,256,(g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#0c1430');gr.addColorStop(.45,'#3a3c78');gr.addColorStop(.72,'#c8587c');gr.addColorStop(.86,'#ffa858');gr.addColorStop(1,'#ffd890');g.fillStyle=gr;g.fillRect(0,0,w,h)},1,1,true);
  const dome=new THREE.Mesh(new THREE.SphereGeometry(180,24,12,0,Math.PI*2,0,Math.PI/2),new THREE.MeshBasicMaterial({map:t,side:THREE.BackSide,fog:false,depthWrite:false}));dome.position.set(0,-6,cz);dome.renderOrder=-2;dome.userData.dyn=1;dome.userData.noCast=true;mapGroup.add(dome);
  const sil=M(0x18141c,{roughness:.9}),win=new THREE.MeshBasicMaterial({color:0xffc070});
  for(const [bx,bz,w,h,d] of[[-52,262,30,20,24],[-46,292,18,30,20],[50,268,26,26,30],[44,296,20,16,16],[-8,330,40,14,12],[30,334,24,22,14],[-70,240,30,34,20],[64,236,24,40,24]]){const q=deco(new THREE.BoxGeometry(w,h,d),sil,bx,h/2,bz);q.castShadow=false;q.userData.noCast=true;
   for(let k=0;k<8;k++){const wx=bx+(R1(bx+k)-.5)*w*.8,wy=3+R1(bz+k*3)*(h-6),side=bx<0?1:-1;const p=deco(new THREE.PlaneGeometry(1.2,.8),win,bx+side*(w/2+.02),wy,bz+(R1(k+bz)-.5)*d*.8,side*Math.PI/2);p.castShadow=false}}
  for(const [cx,cz2,h] of[[-40,236,46],[56,250,38]]){for(let k=0;k<6;k++)deco(new THREE.CylinderGeometry(2.1-k*.08,2.2-k*.08,h/6,16),k%2?m.red:T.paint,cx,h/12+k*h/6,cz2).castShadow=false;deco(new THREE.SphereGeometry(.5,8,6),new THREE.MeshBasicMaterial({color:0xff3030}),cx,h+.6,cz2)}
  const bb=wsign('ГАЗ-АД — ПЕЙ ДО ДНА',38.5,22,281,-Math.PI/2,18,3,'#ffe066','#8a0f1f');bb.castShadow=false}
 else if(k==='carousel'){buildCarousel(0,-112,11);
  for(const [sx,sz] of[[-1,-1],[1,-1],[-1,1],[1,1]]){const x=sx*20.5,z=-112+sz*20.5,t=deco(new THREE.CylinderGeometry(3,3,10,32),Q.cyl(Q.tank,5,2.5),x,5,z);level.push(t);
   for(const y of[2,8])deco(new THREE.CylinderGeometry(3.08,3.08,.4,32),m.red,x,y,z);deco(new THREE.SphereGeometry(3,24,12,0,Math.PI*2,0,Math.PI/2),m.steel,x,10,z)}}}
const L1DM={},R1=v=>{const q=Math.sin(v*12.9898)*43758.5453;return q-Math.floor(q)};
/* ---------- сборка */
function l1Build(){const m=storyMats(),T=l1M2(),UB=new THREE.BoxGeometry(1,1,1),HM=new THREE.MeshBasicMaterial();
 scene.background=new THREE.Color(0x1d1714);scene.fog=new THREE.Fog(0x2c231c,30,120);
 const hemi=new THREE.HemisphereLight(0xffe6cc,0x3a2c22,.66),sun=shadowLight(new THREE.DirectionalLight(0xffe2c4,.5),38,90);addLights([hemi,sun]);followSun(sun,9,40,7);
 mapB={x0:L1M.mapB[0],x1:L1M.mapB[1],z0:L1M.mapB[2],z1:L1M.mapB[3]};
 L1X={co2:[],gey:[],sec:[],line:[],got:0,t:0};
 for(const [x,y,z,w,h,d,k,s] of L1M.boxes){if(k){const b=addBoxW(x,y,z,w,h,d,T[k]||m.plat,s);if(k==='cei'||k==='salceil')b.userData.noCast=true;continue}
  solid(x,y,z,w,h,d);if(y+h>20||h>25){boxes[boxes.length-1].ugNo=1;continue}                       // невидимые стены над забором: свет и пули их не видят
  if(w*d>.3&&h>.6){const q=new THREE.Mesh(UB,HM);q.visible=false;q.matrixAutoUpdate=false;q.matrix.compose(new V3(x,y+h/2,z),new THREE.Quaternion(),new V3(w,h,d));q.matrixWorld.copy(q.matrix);level.push(q)}}   // предметы держат пули
 for(const [x,y,z,w,h,d,k,s] of L1M.deco){const q=decoW(x,y,z,w,h,d,T[k]||m.plat,s);if(k==='neon')q.castShadow=false}
 for(const [t,x,y,z,w,h,ry,u,v,rx] of L1M.planes){let mt=T[t==='glassP'?'glass':t];if(t==='board')mt=new THREE.MeshStandardMaterial({roughness:.5,map:tex(512,192,(g,W_,H_)=>{g.fillStyle='#f4f6f2';g.fillRect(0,0,W_,H_);g.strokeStyle='#1f6b4c';g.lineWidth=5;g.beginPath();g.moveTo(20,170);for(let i=0;i<12;i++)g.lineTo(20+i*40,170-i*11-Math.sin(i)*14);g.stroke();
   g.fillStyle='#c8102e';g.font='bold 26px Arial';g.fillText('САХАР +12%  ГАЗ +30%  СОВЕСТЬ −100%',24,40);g.fillStyle='#1f4c8a';g.font='20px Arial';g.fillText('H2O + C12H22O11 + CO2 + ???',24,80)},1,1,true)});
  const g=new THREE.PlaneGeometry(w,h),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*u,uv.getY(i)*v);const p=deco(g,mt,x,y,z);p.rotation.order='YXZ';p.rotation.set(rx||0,ry,0);p.castShadow=false;p.userData.noCast=true;if(mt.transparent){p.userData.dyn=1;p.renderOrder=3}}
 for(const [t,x,y,z,ry,w,h,fg,bg] of L1M.signs)wsign(t,x,y,z,ry,w,h,fg,bg).castShadow=false;
 for(const l of L1M.lights)plight(...l);
 for(const [n,x,z,w,y,ry] of L1M.marks){const mm=L1DM[n]||(L1DM[n]=M(0xffffff,{map:ugtTex(n,'#000'),roughness:.8,alphaTest:.5,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})),p=deco(new THREE.PlaneGeometry(w,w),mm,x,y+.014,z);p.rotation.set(-Math.PI/2,0,ry);p.castShadow=false;p.userData.noCast=true}
 L1M.doors.forEach(([x,y,z,w,h,o])=>{addDoor(x,y,z,w,h,!!o);for(const sx of[-1,1]){decoW(x+sx*(w/2+.2),y,z,.4,h+.3,1.24,T.machy,2);decoW(x+sx*(w/2+.2),y,z,.42,.5,1.26,T.hz,1)}decoW(x,y+h,z,w+.8,.3,1.24,T.machy,2)});
 for(const i of[0,1,3,5,7,9,11])if(doors[i])addBeacon(i);
 L1M.pads.forEach(([x,y,z,vx,vy,vz],i)=>{const gi=L1M.geys.indexOf(i);if(gi<0){addPad(x,y,z,vx,vy,vz);return}
  const pd={x,y,z,vx,vy,vz,r:0};pads.push(pd);decoW(x,y,z,2.4,.06,2.4,T.grt,1);const ring=deco(new THREE.TorusGeometry(1.15,.12,8,24),new THREE.MeshBasicMaterial({color:0x2a6c80}),x,y+.08,z);ring.rotation.x=Math.PI/2;ring.userData.dyn=1;
  const col=new THREE.Mesh(new THREE.CylinderGeometry(.5,1.1,7,16,1,true).translate(0,3.5,0),new THREE.MeshBasicMaterial({map:cylTex().fade,color:0xc8f4ff,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));col.position.set(x,y+.1,z);col.userData.dyn=1;mapGroup.add(col);
  L1X.gey.push({pd,ring,col,x,y,z,off:gi*1.4})});
 for(const [x,z,w,d,vx,vz,y,bt] of L1M.belts){if(!y){addBelt(x,z,w,d,vx,vz,!!bt);continue}
  const n0=mapGroup.children.length,b0=boxes.length,e0=belts.length;addBelt(x,z,w,d,vx,vz,false);for(let i=n0;i<mapGroup.children.length;i++)mapGroup.children[i].position.y+=y;for(let i=b0;i<boxes.length;i++){boxes[i].min.y+=y;boxes[i].max.y+=y}for(let i=e0;i<belts.length;i++){belts[i].min.y+=y;belts[i].max.y+=y}}
 for(const p of L1M.presses)addPress(...p);
 for(const [n,x,y,z,ry,s] of L1M.props)l1Prop(n,x,y,z,ry,s);
 for(const d of L1M.dress)l1Dress(d[0],d.slice(1));
 // баллоны CO₂: красный корпус, белая шапка, вентиль; держатся на месте, взрываются от пули и взрыва
 const cm=M(0xc8102e,{roughness:.35,metalness:.4,envMap:ENV,envMapIntensity:.5}),ch=M(0xf2f0ea,{roughness:.4}),cv=M(0x30343c,{metalness:.7,roughness:.3});
 L1X.co2=L1M.co2.map(([x,y,z])=>{const g=new THREE.Group();g.position.set(x,y,z);g.userData.dyn=1;mapGroup.add(g);const a=(geo,mt,py)=>{const q=new THREE.Mesh(geo,mt);q.position.y=py;q.castShadow=true;g.add(q);return q};
  a(new THREE.CylinderGeometry(.3,.3,1.3,14),cm,.65);a(new THREE.SphereGeometry(.3,14,8,0,Math.PI*2,0,Math.PI/2),ch,1.3);a(new THREE.CylinderGeometry(.06,.08,.22,8),cv,1.66);a(new THREE.BoxGeometry(.3,.04,.04),cv,1.74);
  const lb=a(new THREE.CylinderGeometry(.305,.305,.32,14,1,true),new THREE.MeshBasicMaterial({color:0xf6eee2}),.75);lb.castShadow=false;return{x,y,z,g,st:0,t:0,k:1,mine:false}});
 L1X.sec=L1M.secrets.map(([x,y,z])=>{const g=new THREE.Group();g.position.set(x,y+1.1,z);mapGroup.add(g);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:softTex('rgba(255,220,110,1)','rgba(255,160,20,0)'),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:.55}));sp.scale.setScalar(2.2);g.add(sp);
  const cap=new THREE.Mesh(new THREE.CylinderGeometry(.34,.34,.12,20),M(0xffd23a,{metalness:.85,roughness:.2,envMap:ENV,emissive:0x5a3800}));cap.rotation.x=.9;g.add(cap);return{g,sp,cap,x,y,z,got:false}});
 // витрина: линия розлива внизу, бутылки едут по лентам
 for(const [x,y,z,w,len,dir] of L1M.line){const n=Math.floor(len/.7),im=new THREE.InstancedMesh(bottleGeo,SM.bottle,n);im.userData.dyn=1;im.frustumCulled=false;mapGroup.add(im);
  const bt=SM.beltZ.clone();bt.needsUpdate=true;const bm=new THREE.MeshStandardMaterial({map:bt,roughness:.75});const bs=deco(new THREE.BoxGeometry(w+.4,.3,len),bm,x,y+.15,z);bs.userData.dyn=1;
  for(let k=-2;k<=2;k++){const fz=z+k*len/5;deco(new THREE.BoxGeometry(w+1.6,1.4,1.2),l1Mats().machy,x,y+3.4,fz);deco(new THREE.CylinderGeometry(.08,.08,2.4,6),SM.steel,x-w/2-.6,y+1.8,fz);deco(new THREE.CylinderGeometry(.08,.08,2.4,6),SM.steel,x+w/2+.6,y+1.8,fz)}
  L1X.line.push({x,y:y+.3,z,len,dir,n,im,bt,ph:0})}
 dust([[-27,27,252,296,1,9],[-9,37,193,243,1,12],[-19,19,117,157,1,10],[-15,15,57,101,1,13],[-21,21,1,47,1,13],[-22,22,-134,-90,1,12]],900);
 mapAnims.push(l1Frame)}
/* ---------- баллоны CO₂ */
const _l1v=new THREE.Vector3();
function l1Can(i,mine){const c=L1X&&L1X.co2[i];if(!c||c.st)return;c.st=1;c.mine=mine;if(mine&&mp())pushFx(['Q',0,i]);l1CanBoom(c,i)}
function l1CanHit(o,dir,wallD){if(!L1X)return wallD;let bi=-1,bt=wallD+.35;L1X.co2.forEach((c,i)=>{if(c.st)return;const t=raySphere(o,dir,_l1v.set(c.x,c.y+.8,c.z),.45);if(t!==null&&t<bt){bt=t;bi=i}});if(bi<0)return wallD;l1Can(bi,true);return Math.min(wallD,bt)}
function l1CanNear(p,r){if(!L1X)return;L1X.co2.forEach((c,i)=>{if(!c.st&&Math.hypot(c.x-p.x,c.y+.8-p.y,c.z-p.z)<r+.5)setTimeout(()=>l1Can(i,true),60)})}
function l1CanBoom(c,i){c.st=2;c.t=20;c.k=0;c.g.visible=false;const p=new V3(c.x,c.y+.9,c.z);blast(p,4.5,0xd8f4ff);puff(p,90,0xf4fcff,15,1,5);puff(p,24,0xc8102e,8,.7,10);const v=sndV(c.x,p.y,c.z);sfx('boom',.85*Math.max(.3,v));shake=Math.max(shake,.32*v);
 if(c.mine)addStyle('БАЛЛОН CO₂',25);
 const pc=tmpA.set(P.pos.x,P.pos.y+.9,P.pos.z),d=pc.distanceTo(p);if(P.alive&&d<3.6){const f=1-d/3.6;hurt(Math.round(14*f));if(P.iT<=0)P.vel.add(tmpB.subVectors(pc,p).normalize().multiplyScalar(11*f)).y+=5*f}
 if(mode==='solo'||isHost)for(const e of enemies)if(!e.dead){const q=center(e,tmpC).distanceTo(p)-e.r;if(q<4.8){const f=1-Math.max(0,q)/4.8,B=ENEMY[e.type].boss;damage(e,(B?5:10)*(.5+.5*f),99,'keg');if(!e.remote&&!B){if(!ENEMY[e.type].fly){e.vel.add(tmpB.subVectors(e.pos,p).setY(0).normalize().multiplyScalar(12*f));e.vel.y+=7*f}if(e.type==='vend'||e.type==='golem'){e.stun=Math.max(e.stun||0,1.2);e.leaping=false;e.lw=0}}}}
 L1X.co2.forEach((q,j)=>{if(!q.st&&Math.hypot(q.x-c.x,q.y-c.y,q.z-c.z)<4.2)setTimeout(()=>l1Can(j,c.mine),150)})}
/* ---------- кадр */
function l1Frame(dt){if(!L1X||curMap!=='l1')return;const t=lvT;L1X.t+=dt;
 for(const g of L1X.gey){const ph=((t+g.off)%6+6)%6,warn=ph<1,on=ph>=1&&ph<3;g.pd.r=on?1.35:0;g.ring.material.color.setHex(on?0x9cf4ff:warn&&Math.sin(t*22)>0?0xffd23a:0x2a6c80);
  g.col.material.opacity=on?.5+.15*Math.sin(t*30):warn?.06:0;g.col.scale.set(1,on?1:.3,1);if(on&&Math.abs(P.pos.z-g.z)<40&&Math.random()<dt*24)puff(new V3(g.x+rnd(-.6,.6),g.y+.3,g.z+rnd(-.6,.6)),2,0xe8fbff,6,.6,-2);
  if(on&&!g.on){const v=sndV(g.x,g.y+1,g.z);if(v>.05)sfx('jet',.5*v)}g.on=on}
 for(const c of L1X.co2){if(c.st===2){c.t-=dt;if(c.t<=0){c.st=0;c.k=0;c.g.visible=true}}if(!c.st&&c.k<1){c.k=Math.min(1,c.k+dt*1.6);c.g.scale.setScalar(Math.max(.001,c.k))}}
 for(const L of L1X.line){if(Math.abs(P.pos.z-L.z)>60)continue;L.ph+=dt*2.4;L.bt.offset.y=-L.ph*L.dir*.5;const o=_l1o;for(let i=0;i<L.n;i++){const u=((i*L.len/L.n+L.ph*L.dir)%L.len+L.len)%L.len-L.len/2;o.position.set(L.x,L.y,L.z+u);o.scale.setScalar(1.8);o.rotation.set(0,i*1.3,0);o.updateMatrix();L.im.setMatrixAt(i,o.matrix)}L.im.instanceMatrix.needsUpdate=true}
 for(const s of L1X.sec){if(s.got){s.g.visible=false;continue}s.g.visible=true;s.g.rotation.y+=dt*1.6;s.g.position.y=s.y+1.1+Math.sin(L1X.t*2+s.x)*.12;s.sp.material.opacity=.42+.16*Math.sin(L1X.t*3);
  if(P.alive&&state==='play'&&Math.hypot(P.pos.x-s.x,P.pos.z-s.z)<1.7&&Math.abs(P.pos.y-s.y)<2.4){s.got=true;L1X.got++;addStyle('ТАЙНИК '+L1X.got+' / '+L1X.sec.length,200);gzAlert('ЗОЛОТАЯ КРЫШКА','ТАЙНИК '+L1X.got+' / '+L1X.sec.length,'лечение и счёт','gold');heal(50);score+=500;bankAdd(500);sfx('ding');puff(s.g.position,50,0xffd23a,8,.9,4)}}}
const _l1o=new THREE.Object3D();
function l1Reset(){if(!L1X)return;L1X.got=0;for(const s of L1X.sec)s.got=false;for(const c of L1X.co2){c.st=0;c.t=0;c.k=1;c.g.visible=true;c.g.scale.setScalar(1)}}
