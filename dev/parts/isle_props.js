/* ================= ОСТРОВ: постройки, реквизит, живность ================= */
function isleMats(){if(L4&&L4.M)return L4.M;const M=o=>new THREE.MeshStandardMaterial(Object.assign({roughness:.7},o)),X=(n,h,o)=>M(Object.assign({map:ugtTex(n,h),roughness:.8},o));
 return {plank:X('plank','#b08050'),dwood:X('dwood','#6c4834',{roughness:.75}),stone:X('stone','#c8a880'),stucco:X('stucco','#ece6dc',{roughness:.65}),thatch:X('thatch','#c89c48',{roughness:.95,side:THREE.DoubleSide}),
  gold:M({color:0xf2c14b,metalness:1,roughness:.2,envMap:ENV}),glass:M({color:0x9fd8f0,roughness:.03,metalness:.4,transparent:true,opacity:.38,envMap:ENV,envMapIntensity:1.2}),dglass:M({color:0x1a2a34,roughness:.05,metalness:.6,envMap:ENV,envMapIntensity:1.1}),
  wood:M({color:0x7a5236}),rope:M({color:0xcfae78,roughness:.95}),dark:M({color:0x23262c,roughness:.5,metalness:.4}),chrome:M({color:0xdfe6ee,metalness:1,roughness:.18,envMap:ENV}),cushion:[M({color:0x2f8fa8,roughness:.92})],lamp:new THREE.MeshBasicMaterial({color:0xfff0c8})}}
/* ---------- помощники ---------- */
const tY=(x,z)=>TERR?TERR.h(x,z):0;
function grp(x,y,z,ry=0){const g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=ry;mapGroup.add(g);return g}
function gm(g,geo,mat,x=0,y=0,z=0,rx=0,ry=0,rz=0,cast=true){const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.castShadow=cast;m.receiveShadow=true;g.add(m);return m}
const BX=(w,h,d)=>new THREE.BoxGeometry(w,h,d),CY=(r0,r1,h,s=10)=>new THREE.CylinderGeometry(r0,r1,h,s);
// твёрдый ящик в мировых координатах с учётом поворота группы на 0/90°
function solidR(x,y,z,w,h,d){solid(x,y,z,w,h,d)}
// соломенная крыша: конус + несколько «юбок» бахромы
function thatchRoof(g,y,rad,h,sides=8,rot=0){const M=L4.M,t=new THREE.Group();t.position.y=y;g.add(t);gm(t,new THREE.ConeGeometry(rad,h,sides,1,true),M.thatch,0,h/2,0,0,rot);
 gm(t,new THREE.CylinderGeometry(rad+.02,rad+.1,.3,sides,1,true),M.thatch,0,-.14,0,0,rot);return t}
/* ворота-шлюз острова: пилоны и перемычка (с коллизией), створка с рамой и полосами, огни-индикаторы —
   вертикальные планки на гранях пилонов (а не висящие в воздухе), фундамент-порог под «утопающей» створкой */
function isleGate(d,o){const M=L4.M,g=d.g,w=d.w,h=d.h,pw=o.pw||.9,pd=o.pd||1,lt=o.lt||.7,pm=o.pm||M.stone,tm=o.tm||M.gold,fr=o.fr||M.dark;
 if(o.posts!==false)for(const s of[-1,1]){const px=s*(w/2+pw/2);gm(g,BX(pw,h+lt,pd),pm,px,(h+lt)/2,0);if(o.cap){gm(g,BX(pw+.22,.24,pd+.22),tm,px,h+lt+.12,0);gm(g,BX(pw*.6,.3,pd*.6),pm,px,h+lt+.39,0)}
  gm(g,BX(pw+.12,.2,pd+.12),pm,px,.1,0);solid(d.x+px,d.y,d.z,pw,h+lt,pd)}
 if(lt>0){const lw=w+(o.posts!==false?pw*2:.4);gm(g,BX(lw,lt,pd),o.lm||pm,0,h+lt/2,0);gm(g,BX(lw+.06,.1,pd+.06),tm,0,h+lt-.05,0);gm(g,BX(w,.08,pd+.04),fr,0,h+.04,0);solid(d.x,d.y+h,d.z,w,lt,pd)}
 if(o.sign)for(const sz of o.signBack?[-1,1]:[1]){const sg=wsign(o.sign,d.x,d.y+h+lt/2,d.z+sz*(pd/2+.02),sz>0?0:Math.PI,Math.min(w,o.sw||w*.8),Math.min(lt*.72,.62),'#f6f4ee',o.sbg||'#2f6ad8')}
 // огни: прячем старые планки над проёмом, ставим вертикальные полосы по краям проёма с обеих сторон
 for(const m of g.children)if(m.material===d.lm)m.visible=false;
 const lx=o.lx!=null?o.lx:w/2+.13,lz=o.lz!=null?o.lz:pd/2+.035,lh=Math.min(h*.6,2.2);
 for(const s of[-1,1])for(const sz of[-1,1]){const l=new THREE.Mesh(BX(.1,lh,.06),d.lm);l.position.set(s*lx,h*.5,sz*lz);g.add(l)}
 // створка: рама, две полосы, заклёпки — едут вместе со створкой
 const dress=sl=>{const sw=d.slabs?w/2:w,dd=d.slabs?.18:.56;for(const s of[-1,1]){const a=new THREE.Mesh(BX(.14,h,dd),fr);a.position.x=s*(sw/2-.07);sl.add(a);const b=new THREE.Mesh(BX(sw,.14,dd),fr);b.position.y=s*(h/2-.07);sl.add(b)}
  for(const yy of[-.22,.22]){const b=new THREE.Mesh(BX(sw-.28,.1,dd+.02),o.bm||tm);b.position.y=yy*h;sl.add(b)}
  if(!d.slabs){const e=new THREE.Mesh(new THREE.CylinderGeometry(.42,.42,dd+.04,16).rotateX(Math.PI/2),o.bm||tm);sl.add(e)}else{const e=new THREE.Mesh(BX(.1,h*.5,dd+.03),o.bm||tm);e.position.x=(sl===d.slabs[0]?1:-1)*(sw/2-.2);sl.add(e)}};
 if(d.slabs)d.slabs.forEach(dress);else dress(d.slab);
 // фундамент: под утопающей створкой — короб до земли, чтобы она пряталась
 if(o.sill){const sh=o.sill===true?h+.4:o.sill;gm(g,BX(w+.3,sh,Math.max(.8,(d.slabs?.18:.5)+.3)),o.sm||M.dwood,0,-sh/2-.002,0)}
 return d}
/* ---------- причал ---------- */
function buildPier(){const M=L4.M,Y=.2,Z0=27,Z1=100,W=5.2;
 // настил одним полотном: рисунок досок — в текстуре
 {const d=decoW(0,Y-.08,(Z0+Z1)/2,W,.08,Z1-Z0,M.plank,2);d.receiveShadow=true}
 for(const s of[-1,1]){decoW(s*(W/2-.15),Y-.42,(Z0+Z1)/2,.22,.34,Z1-Z0,M.dwood,2)}solid(0,Y-1.2,(Z0+Z1)/2,W,1.2,Z1-Z0);
 // сваи до дна, канатные перила на столбах
 for(let z=Z0+2;z<=Z1;z+=4)for(const s of[-1,1]){const bot=Math.min(-1,tY(s*2.4,z))-.6,h=Y-bot+.9;deco(CY(.15,.18,h,8),M.dwood,s*2.45,bot+h/2,z).castShadow=true}
 for(const s of[-1,1]){const posts=[];for(let z=Z0+1;z<=Z1-1;z+=3){if(z>35.5&&z<40.5)continue;posts.push(z);deco(CY(.07,.08,1.15,8),M.wood,s*2.45,Y+.55,z)}
  for(let i=1;i<posts.length;i++){if(posts[i]-posts[i-1]>3.5)continue;const a=new V3(s*2.45,Y+1.02,posts[i-1]),b=new V3(s*2.45,Y+1.02,posts[i]),m=a.clone().lerp(b,.5);m.y-=.18;deco(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a,m,b),8,.025,5,false),M.rope,0,0,0)}
  solid(s*2.5,Y,(Z0+Z1)/2+5,.25,1.1,Z1-Z0-10)}
 solid(0,Y,Z1+.2,W,1.1,.3);
 // фонари
 for(const z of[48,66,84]){solid(-2.45,Y,z,.2,2.8,.2);const g=grp(-2.45,Y,z);gm(g,CY(.05,.06,2.4,8),M.dark,0,1.2,0);gm(g,BX(.3,.05,.3),M.dark,0,2.3,0);gm(g,BX(.22,.34,.22),M.lamp,0,2.5,0,0,0,0,false);for(const [dx,dz] of[[-1,-1],[1,-1],[-1,1],[1,1]])gm(g,BX(.03,.36,.03),M.dark,dx*.12,2.5,dz*.12);gm(g,new THREE.ConeGeometry(.24,.18,4),M.dark,0,2.76,0,0,Math.PI/4);plight(-2.45,Y+2.5,z,0xffe0a0,.3,9)}
 // швартовые тумбы, ящики, спасательный круг
 for(const z of[56,90])for(const s of[-1,1]){solid(s*2.05,Y,z,.45,.5,.45);deco(CY(.16,.2,.45,10),M.dark,s*2.05,Y+.22,z);deco(CY(.22,.22,.06,10),M.dark,s*2.05,Y+.47,z)}
 addBoxW(1.6,Y,60,1,.8,.8,M.wood,1);addBoxW(1.75,Y+.8,60.1,.7,.5,.6,M.wood,1);
 // арка-ворота острова с вывеской и дверью-шлюзом
 {const g=grp(0,Y,38);for(const s of[-1,1]){gm(g,CY(.28,.32,4.6,10),M.dwood,s*3.35,2.3,0);gm(g,CY(.4,.4,.2,10),M.gold,s*3.35,4.6,0)}gm(g,BX(7.8,.45,.55),M.dwood,0,4.4,0);gm(g,BX(8.2,.18,.7),M.gold,0,4.7,0);
  thatchRoof(g,4.8,5.2,1.4,4,Math.PI/4).scale.z=.35;
  wsign('ОСТРОВ ПЕПСШТЕЙНА · ЧАСТНАЯ ТЕРРИТОРИЯ',0,Y+3.75,38.3,0,7.2,.7,'#f6f4ee','#2f6ad8');for(const s of[-1,1])solid(s*3.6,Y,38,1.2,4.6,.8)}
 isleGate(addDoor(0,Y,38,6,3.3,true,M.plank,'sink'),{posts:false,lt:0,lx:3.35,lz:.33,sill:3.6,sm:M.dwood});
 // лодки у причала
 L4.boats=[];{const b=boatModel(0xffffff,0x2f6ad8);b.position.set(6.2,SEA4_Y,76);b.rotation.y=.05;mapGroup.add(b);L4.boats.push({g:b,x:6.2,z:76,ry:.05});const j=jetski();j.position.set(-5.4,SEA4_Y,70);j.rotation.y=-.4;mapGroup.add(j);L4.boats.push({g:j,x:-5.4,z:70,ry:-.4})}}
function boatModel(c1,c2){const M=L4.M,g=new THREE.Group(),hull=new THREE.Mesh(latheG([[0,-.2],[.9,-.1],[1.1,.4],[1.15,.8],[0,.8]],16),new THREE.MeshStandardMaterial({color:c1,roughness:.3,envMap:ENV}));hull.scale.set(1,1,3.2);g.add(hull);
 const st=new THREE.Mesh(BX(2.3,.18,6.2),new THREE.MeshStandardMaterial({color:c2,roughness:.4}));st.position.y=.55;g.add(st);const dk=new THREE.Mesh(BX(1.9,.06,5.6),M.plank);dk.position.y=.8;g.add(dk);
 const ws=new THREE.Mesh(BX(1.8,.5,.06),M.glass);ws.position.set(0,1.1,.6);ws.rotation.x=-.5;g.add(ws);const seat=new THREE.Mesh(BX(1.6,.35,.8),M.cushion[0]);seat.position.set(0,.98,-1);g.add(seat);
 const mot=new THREE.Mesh(BX(.5,.8,.5),M.dark);mot.position.set(0,.6,-3.3);g.add(mot);g.traverse(o=>{if(o.isMesh){o.castShadow=true}});g.userData.dyn=1;return g}
function jetski(){const g=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(.6,14,10),new THREE.MeshStandardMaterial({color:0xe23a3a,roughness:.3,envMap:ENV}));b.scale.set(.9,.55,2.2);b.position.y=.25;g.add(b);
 const s=new THREE.Mesh(BX(.45,.25,.9),L4.M.dark);s.position.set(0,.6,-.3);g.add(s);const h=new THREE.Mesh(CY(.04,.04,.9,6),L4.M.chrome);h.rotation.z=Math.PI/2;h.position.set(0,.85,.45);g.add(h);g.traverse(o=>{if(o.isMesh)o.castShadow=true});g.userData.dyn=1;return g}
// Сан-дек: дощатое возвышение (запрыгнуть / подняться по ступени со стороны моря), пара шезлонгов у задней кромки.
function flamingo(){const g=new THREE.Group(),m=new THREE.MeshStandardMaterial({color:0xff7ab8,roughness:.35});const b=new THREE.Mesh(new THREE.TorusGeometry(.6,.28,12,24),m);b.rotation.x=Math.PI/2;g.add(b);
 const n=new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new V3(0,0,.6),new V3(0,1,.9),new V3(0,1.3,.5)),10,.11,8,false),m);g.add(n);const h=new THREE.Mesh(new THREE.SphereGeometry(.18,10,8),m);h.position.set(0,1.3,.5);g.add(h);
 const bk=new THREE.Mesh(new THREE.ConeGeometry(.06,.25,6),new THREE.MeshStandardMaterial({color:0x222222}));bk.rotation.x=Math.PI/2;bk.position.set(0,1.27,.72);g.add(bk);g.traverse(o=>{if(o.isMesh)o.castShadow=true});g.userData.dyn=1;return g}
/* ---------- море вокруг: суперъяхта, катер, острова ---------- */
function buildSeaLife(){const M=L4.M;
 // суперъяхта Пепсштейна на рейде
 {const g=new THREE.Group();g.position.set(-95,SEA4_Y,72);g.rotation.y=.9;mapGroup.add(g);const wm=new THREE.MeshStandardMaterial({color:0xf8f8f6,roughness:.3,envMap:ENV}),dm=M.dglass;
  const hull=new THREE.Mesh(latheG([[0,-1],[3.6,-.6],[4.2,1.5],[4.3,3],[0,3]],24),new THREE.MeshStandardMaterial({color:0x1d2f5a,roughness:.3,envMap:ENV}));hull.scale.set(1,1,7.5);g.add(hull);
  for(let k=0;k<3;k++){const s=new THREE.Mesh(BX(7.4-k*1.6,2,40-k*9),wm);s.position.set(0,4+k*2,-2-k*2);g.add(s);const w=new THREE.Mesh(BX(7.5-k*1.6,.8,38-k*9),dm);w.position.set(0,4.2+k*2,-2-k*2);g.add(w)}
  const r=new THREE.Mesh(CY(.3,.3,5,8),wm);r.position.set(0,12,-10);g.add(r);const dish=new THREE.Mesh(new THREE.SphereGeometry(1,12,8),wm);dish.position.set(0,14.5,-10);g.add(dish);g.userData.dyn=1;L4.yacht=g}
 // катер, нарезающий круги вдали
 {const b=boatModel(0xf4f4f4,0xe23a3a);mapGroup.add(b);L4.speed={g:b,t:0}}
 // дальние острова
 const hill=new THREE.MeshStandardMaterial({color:0x5f8f3c,roughness:.9}),sandM=new THREE.MeshStandardMaterial({color:0xe8d6a0,roughness:1});
 hill.color.setHex(0x3c6e32);hill.flatShading=false;
 for(const [x,z,r,sd] of[[-230,-80,40,3],[250,20,46,5],[-190,210,28,7],[180,-260,34,9],[90,230,22,11]]){const g=new THREE.SphereGeometry(1,40,16,0,Math.PI*2,0,Math.PI/2),p=g.attributes.position,v=new V3();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const n=ifbm(v.x*2+sd,v.z*2-sd,4);v.y*=.25+.55*n*n*1.6;v.x*=1+.15*(n-.5);p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();
  const h=deco(g,hill,x,SEA4_Y-.3,z);h.scale.set(r,r*.9,r*.8);deco(CY(r*1.05,r*1.12,1.2,40),sandM,x,SEA4_Y-.45,z).scale.z=.82}}
/* ---------- живность ---------- */
function buildLife(){const M=L4.M;L4.life={};
 // крабы на пляже: бегают боком, убегают от игрока
 const cm=new THREE.MeshStandardMaterial({color:0xe2502a,roughness:.5}),crabs=[];
 for(let i=0;i<12;i++){const g=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(.16,10,6),cm);b.scale.set(1.3,.55,1);g.add(b);for(const s of[-1,1]){const cl=new THREE.Mesh(new THREE.SphereGeometry(.07,6,4),cm);cl.position.set(s*.2,.02,.12);g.add(cl);
   for(let k=0;k<3;k++){const l=new THREE.Mesh(BX(.16,.02,.02),cm);l.position.set(s*.2,-.04,-.06+k*.06);l.rotation.z=s*.4;g.add(l)}}for(const s of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.025,6,4),M.dark);e.position.set(s*.05,.09,.12);g.add(e)}
  g.userData.dyn=1;mapGroup.add(g);const x=rnd(-28,28),z=rnd(18,33);crabs.push({g,x,z,tx:x,tz:z,t:rnd(0,3),hide:0})}
 L4.life.crabs=crabs;
 // стайки рыб в лагуне (видны сквозь воду)
 const fg=new THREE.ConeGeometry(.08,.34,5);fg.rotateX(Math.PI/2);const fm=[new THREE.MeshStandardMaterial({color:0xffc83a,roughness:.4}),new THREE.MeshStandardMaterial({color:0x3ad0ff,roughness:.4}),new THREE.MeshStandardMaterial({color:0xff6a3a,roughness:.4})];
 L4.life.fish=[];for(let s=0;s<4;s++){const n=18,im=new THREE.InstancedMesh(fg,fm[s%3],n);im.userData.dyn=1;im.frustumCulled=false;mapGroup.add(im);L4.life.fish.push({im,n,cx:rnd(-14,14),cz:rnd(48,78),r:rnd(3,6),sp:rnd(.25,.5)*(s%2?1:-1),ph:rnd(0,6),y:rnd(-2.6,-1.8)})}
 // морские звёзды и ракушки на дне
 {const sg=new THREE.CircleGeometry(.16,5);sg.rotateX(-Math.PI/2);const list=[];for(let i=0;i<60;i++){const x=rnd(-30,30),z=rnd(36,60),h=tY(x,z);if(h<SEA4_Y-.3&&h>-5)list.push([x,h+.02,z,rnd(0,6),rnd(.6,1.2)])}vegInst(sg,new THREE.MeshStandardMaterial({color:0xff7a4a,roughness:.8}),list,false,true)}
 // дельфины: прыгают дугой вдали
 const dm=new THREE.MeshStandardMaterial({color:0x7a8a9a,roughness:.35,envMap:ENV});L4.life.dol=[];for(let i=0;i<3;i++){const g=new THREE.Group(),b=new THREE.Mesh(new THREE.SphereGeometry(.4,14,10),dm);b.scale.set(.7,.7,2.6);g.add(b);
  const fin=new THREE.Mesh(new THREE.ConeGeometry(.18,.5,4),dm);fin.position.set(0,.38,-.1);fin.rotation.x=-.4;g.add(fin);const tail=new THREE.Mesh(BX(.9,.06,.3),dm);tail.position.z=-1.05;g.add(tail);const nose=new THREE.Mesh(new THREE.ConeGeometry(.12,.4,8),dm);nose.rotation.x=Math.PI/2;nose.position.z=1.15;g.add(nose);
  g.visible=false;g.userData.dyn=1;mapGroup.add(g);L4.life.dol.push({g,t:-rnd(2,9)-i*1.5})}
 // попугаи над джунглями и бабочки у цветов
 const pc=[0xff3030,0x30c040,0x2a8cff,0xffc020];L4.life.par=[];for(let i=0;i<8;i++){const g=new THREE.Group(),c=pc[i%4],m=new THREE.MeshStandardMaterial({color:c,roughness:.6,side:THREE.DoubleSide});const b=new THREE.Mesh(new THREE.SphereGeometry(.14,8,6),m);b.scale.set(.8,.8,1.8);g.add(b);
  const tl=new THREE.Mesh(BX(.08,.02,.5),new THREE.MeshStandardMaterial({color:pc[(i+1)%4],side:THREE.DoubleSide}));tl.position.z=-.4;g.add(tl);const wg=new THREE.BufferGeometry();wg.setAttribute('position',new THREE.Float32BufferAttribute([0,0,-.15,0,0,.15,.6,0,-.05],3));wg.computeVertexNormals();
  const L=new THREE.Mesh(wg,m),R=new THREE.Mesh(wg,m);R.scale.x=-1;g.add(L,R);g.userData={L,R,r:rnd(6,14),h:rnd(9,15),sp:rnd(.4,.7)*(i%2?1:-1),ph:rnd(0,6),cx:rnd(-6,6),cz:rnd(-38,-14)};g.userData.dyn=1;mapGroup.add(g);L4.life.par.push(g)}
 const bfg=new THREE.PlaneGeometry(.14,.1);bfg.translate(.07,0,0);L4.life.bf=[];const bcol=[0xffd040,0xff70c0,0x60d0ff,0xffffff];for(let i=0;i<16;i++){const m=new THREE.MeshBasicMaterial({color:bcol[i%4],side:THREE.DoubleSide}),g=new THREE.Group(),L=new THREE.Mesh(bfg,m),R=new THREE.Mesh(bfg,m);R.scale.x=-1;g.add(L,R);g.userData.dyn=1;mapGroup.add(g);
  const zone=i<8?[rnd(-12,12),rnd(-40,-12),.8]:[rnd(-28,28),rnd(-96,-56),4.6];L4.life.bf.push({g,L,R,cx:zone[0],cz:zone[1],y:zone[2],ph:rnd(0,6)})}
 // чайки
 const gullM=new THREE.MeshStandardMaterial({color:0xfafafa,side:THREE.DoubleSide,roughness:.8});L4.birds=[];for(let i=0;i<12;i++){const g=new THREE.Group(),wg=new THREE.BufferGeometry();wg.setAttribute('position',new THREE.Float32BufferAttribute([0,0,-.25,0,0,.25,1.1,.1,0],3));wg.computeVertexNormals();
  const L=new THREE.Mesh(wg,gullM),R=new THREE.Mesh(wg,gullM);R.scale.x=-1;g.add(L,R);const bd=new THREE.Mesh(new THREE.SphereGeometry(.12,8,6),gullM);bd.scale.z=3;g.add(bd);g.userData={L,R,r:rnd(20,60),h:rnd(16,30),sp:rnd(.1,.22)*(Math.random()<.5?1:-1),ph:Math.random()*6,cz:rnd(-120,40),cx:rnd(-20,20)};g.userData.dyn=1;mapGroup.add(g);L4.birds.push(g)}}
function updLife(dt,t){const Lf=L4.life;if(!Lf)return;const P_=P.pos;
 for(const c of Lf.crabs){const d=Math.hypot(c.x-P_.x,c.z-P_.z);c.t-=dt;if(d<4.5&&!c.hide){c.hide=1.6;const a=Math.atan2(c.x-P_.x,c.z-P_.z);c.tx=c.x+Math.sin(a)*6;c.tz=c.z+Math.cos(a)*6}
  if(c.t<0){c.t=rnd(2,6);c.tx=Math.max(-30,Math.min(30,c.x+rnd(-3,3)));c.tz=Math.max(16,Math.min(34,c.z+rnd(-2,2)))}c.hide=Math.max(0,c.hide-dt);
  const dx=c.tx-c.x,dz=c.tz-c.z,L=Math.hypot(dx,dz);if(L>.05){const sp=(c.hide?3.4:.7)*dt;c.x+=dx/L*Math.min(L,sp);c.z+=dz/L*Math.min(L,sp);c.g.rotation.y=Math.atan2(dx,dz)+Math.PI/2}
  c.g.position.set(c.x,tY(c.x,c.z)+.06+Math.abs(Math.sin(t*20+c.x))*.015*(L>.05?1:0),c.z)}
 const o=_lifeO;for(const s of Lf.fish){for(let i=0;i<s.n;i++){const a=t*s.sp+s.ph+i*.32,rr=s.r+Math.sin(i*1.7)*.8;o.position.set(s.cx+Math.cos(a)*rr,s.y+Math.sin(i*2.3+t)*.25,s.cz+Math.sin(a)*rr*.6);o.rotation.set(0,-a+(s.sp>0?0:Math.PI),0);o.scale.setScalar(.8+(i%3)*.15);o.updateMatrix();s.im.setMatrixAt(i,o.matrix)}s.im.instanceMatrix.needsUpdate=true}
 for(const d of Lf.dol){d.t+=dt;if(d.t>0&&!d.g.visible){d.g.visible=true;const a=rnd(0,6.28),R=rnd(55,85);d.sx=Math.cos(a)*R;d.sz=40+Math.sin(a)*R*.6;d.dir=rnd(0,6.28)}
  if(d.g.visible){const k=d.t/1.3;if(k>1){d.g.visible=false;d.t=-rnd(5,12);puff(new V3(d.g.position.x,SEA4_Y,d.g.position.z),12,0xffffff,4,.7,10);continue}
   const fx=Math.sin(d.dir),fz=Math.cos(d.dir);d.g.position.set(d.sx+fx*k*8,SEA4_Y-.4+Math.sin(k*Math.PI)*2.6,d.sz+fz*k*8);d.g.rotation.set(-Math.cos(k*Math.PI)*.9,d.dir,0,'YXZ');if(k<.08)puff(d.g.position,6,0xffffff,3,.6,10)}}
 for(const g of Lf.par){const u=g.userData,a=t*u.sp+u.ph;g.position.set(u.cx+Math.cos(a)*u.r,u.h+Math.sin(t*1.3+u.ph)*1.2,u.cz+Math.sin(a)*u.r*.7);g.rotation.y=-a+(u.sp>0?0:Math.PI);const fl=Math.sin(t*14+u.ph)*.7;u.L.rotation.z=fl;u.R.rotation.z=-fl}
 for(const b of Lf.bf){const a=t*.7+b.ph;b.g.position.set(b.cx+Math.sin(a)*1.6+Math.sin(a*2.7)*.5,b.y+Math.abs(Math.sin(a*3.1))*.6+tY(b.cx,b.cz)*0,b.cz+Math.cos(a*1.3)*1.4);b.g.rotation.y=a;const fl=Math.sin(t*22+b.ph)*1.1;b.L.rotation.y=fl;b.R.rotation.y=-fl}
 for(const g of L4.birds){const u=g.userData,a=t*u.sp+u.ph;g.position.set(u.cx+Math.cos(a)*u.r,u.h+Math.sin(t*.7+u.ph)*1.5,u.cz+Math.sin(a)*u.r*.8);g.rotation.y=-a+(u.sp>0?0:Math.PI);const fl=Math.sin(t*6+u.ph)*.45;u.L.rotation.z=fl;u.R.rotation.z=-fl}}
const _lifeO=new THREE.Object3D();
