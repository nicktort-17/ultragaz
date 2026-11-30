/* ================= УРОВЕНЬ 4: ОСТРОВ ПЕПСШТЕЙНА =================
   Карта — dev/parts/l4_map.json (собирает и проверяет l4_gen.py), детали — models/l4_kit.json (blender/l4_kit.py), вода и небо — isle_water.js.
   Рельеф, причал, двери, живность и заставка — isle_terrain.js, isle_props.js, island.js. Отсюда: постройки, зелень, огонь, тайники,
   канатки (зацеп в прыжке, прыжок — соскок со скоростью) и кокосы (пуля или взрыв сбивает гроздь, внизу — взрыв газировки и лужа). */
const L4M=/*L4_MAP*/;
var L4K=null,L4MT=null;
Object.assign(LEVELS[lvIdx('l4')],L4M.level);
/* ---------- набор деталей */
function l4Load(){if(L4K||!THREE.GLTFLoader)return;L4K='load';ugModel('models/l4_kit.json',gl=>{const K={};let pal=null;
  gl.scene.children.slice().forEach(nd=>{const n=(nd.userData&&nd.userData.name)||nd.name,L=[];nd.traverse(o=>{if(!o.isMesh)return;let m=o.material;if(/^glowv/.test(m.name))m=bmGlv();else{if(!pal){pal=m;for(const t of[m.map,m.roughnessMap])if(t){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}pal.vertexColors=true;pal.side=THREE.FrontSide;pal.envMap=ENV;pal.envMapIntensity=.4}m=pal}L.push({geo:o.geometry,m})});K[n]=L});
  L4K=K;L4K.$pal=pal;if(L4)l4Props()},undefined,()=>{L4K=null})}
setTimeout(l4Load,3200);
/* ветер: качается тем сильнее, чем выше точка детали; огонь — язык колышется и тянется */
function l4Sway(m,key,code){const c=m.clone();c.onBeforeCompile=sh=>{sh.uniforms.uWT=WIND.uWT;sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nuniform float uWT;').replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvec3 ip=instanceMatrix[3].xyz;\n#else\nvec3 ip=modelMatrix[3].xyz;\n#endif\nfloat ph=dot(ip.xz,vec2(.21,.17));'+code)};c.customProgramCacheKey=()=>'l4'+key;return c}
const L4_WT='{float w=.30*pow(clamp(position.y/10.,0.,1.3),2.);transformed.x+=(sin(uWT*1.4+ph)*.55+sin(uWT*3.9+ph*2.+position.y+position.x)*.18)*w;transformed.z+=(cos(uWT*1.1+ph*1.3)*.45+cos(uWT*4.3+ph+position.z*1.7)*.15)*w;}',
 L4_WL='{float w=.075*clamp(position.y-.05,0.,1.8);transformed.x+=(sin(uWT*1.6+ph*3.)*.6+sin(uWT*4.4+ph*5.+position.z*2.)*.35)*w;transformed.z+=(cos(uWT*1.3+ph*3.7)*.5+cos(uWT*4.9+position.x*2.)*.3)*w;}',
 L4_FL='{float y=position.y;transformed.y*=1.+.16*sin(uWT*15.+ph*9.)+.09*sin(uWT*9.3+ph*4.);transformed.x+=(sin(uWT*12.+ph*7.-y*5.)*.12+sin(uWT*23.+ph)*.05)*y;transformed.z+=cos(uWT*10.+ph*5.-y*4.)*.11*y;transformed.xz*=1.-.07*sin(uWT*15.+ph*9.);}';
function l4Mats(){if(L4MT)return L4MT;const X=(n,h,o)=>M(0xffffff,Object.assign({map:ugtTex(n,h),roughness:.8,metalness:0},o||{})),b=L4.M;
 return L4MT={plank:b.plank,dwood:b.dwood,stone:b.stone,stucco:b.stucco,pave:X('pave','#c8b494'),plaza:X('plaza','#d0b890'),pooltile:X('pooltile','#58c8c8',{roughness:.35,envMap:ENV,envMapIntensity:.3}),parq:X('parq','#a87048',{roughness:.5}),salceil:X('salceil','#e8dcc0'),slat:X('slat','#a07850'),hedge:X('hedge','#3c8438',{roughness:.95}),strp:X('strp','#8c9cd0',{roughness:.5}),conc2:X('conc','#8c8c90'),
  winb:X('winb','#4c98c8',{roughness:.12,metalness:.1,envMap:ENV,envMapIntensity:.4,emissive:0x182c40}),art:X('art','#604080',{roughness:.5}),GLASS:M(0xbfe8f8,{roughness:.04,metalness:.2,envMap:ENV,transparent:true,opacity:.22,side:THREE.DoubleSide,depthWrite:false})}}
function l4Plane(t,x,y,z,w,h,ry,u,v){const g=new THREE.PlaneGeometry(w,h),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*u,uv.getY(i)*v);const m=deco(g,l4Mats()[t],x,y,z,ry);m.castShadow=false;m.userData.noCast=true;if(t==='GLASS'){level.push(m);m.userData.dyn=1;m.renderOrder=3}return m}
/* ---------- сборка (зовёт buildL4 после причала и ворот) */
function l4Build(){const T=l4Mats(),UB=new THREE.BoxGeometry(1,1,1),HM=new THREE.MeshBasicMaterial();l4Load();
 for(const [x,y,z,w,h,d,k,s] of L4M.boxes){if(k){addBoxW(x,y,z,w,h,d,T[k]||T.plank,s);continue}
  solid(x,y,z,w,h,d);if(y+h>20){boxes[boxes.length-1].ugNo=1;continue}                       // высокие стены — только для ног: свет и пули их не видят
  if(w*d>.4&&h>.6){const q=new THREE.Mesh(UB,HM);q.visible=false;q.matrixAutoUpdate=false;q.matrix.compose(new V3(x,y+h/2,z),new THREE.Quaternion(),new V3(w,h,d));q.matrixWorld.copy(q.matrix);level.push(q)}}   // укрытия из набора держат пули
 for(const [x,y,z,w,h,d,k,s] of L4M.deco)decoW(x,y,z,w,h,d,T[k]||T.plank,s);
 for(const p of L4M.planes)l4Plane(...p);for(const [t,x,y,z,ry,w,h,fg,bg] of L4M.signs)wsign(t,x,y,z,ry,w,h,fg,bg);for(const l of L4M.lights)plight(...l);
 for(const [n,x,z,w,y] of L4M.marks){const m=deco(new THREE.PlaneGeometry(w,w).rotateX(-Math.PI/2),M(0xffffff,{map:ugtTex(n,'#000'),roughness:.8,alphaTest:.5,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),x,y+.014,z);m.castShadow=false;m.userData.noCast=true}
 L4.floats=[];for(const [x,y,z,vx,vy,vz,k] of L4M.pads){if(k==='pad')addPad(x,y,z,vx,vy,vz);else{pads.push({x,y,z,vx,vy,vz,r:1.7});const g=new THREE.Group();g.position.set(x,y,z);mapGroup.add(g);L4.floats.push({g,k,x,y,z,vx,vz,q:0})}}
 iwBuild(L4M);
 for(const [n,x,y,z] of L4M.props){if(n==='firepit')L4.smokes.push({p:new V3(x,y+1.3,z),r:.4,c:0xa8a098});else if(n==='grill')L4.smokes.push({p:new V3(x,y+1.1,z),r:.4,c:0xe8e4e0});else if(n==='bowl')L4.smokes.push({p:new V3(x,y+4.7,z),r:.5,c:0x9a9088})}
 // канатки: трос, вымпелы вдоль него и мерцающий ролик у верхнего края
 const cab=M(0x3a3028,{roughness:.6,metalness:.4}),pen=new THREE.MeshBasicMaterial({color:0x5fe0e0,side:THREE.DoubleSide}),pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.Float32BufferAttribute([-.16,0,0,.16,0,0,0,-.34,0],3));
 L4.zips=L4M.zips.map(([a,b])=>{const A=new V3(...a),B=new V3(...b),d=B.clone().sub(A),L=d.length();d.divideScalar(L);const m=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,L,6),cab);m.position.copy(A).lerp(B,.5);m.quaternion.setFromUnitVectors(new V3(0,1,0),d);m.userData.dyn=1;mapGroup.add(m);
  const n=Math.floor(L/1.7),im=new THREE.InstancedMesh(pg,pen,n),o=new THREE.Object3D();for(let i=0;i<n;i++){o.position.copy(A).addScaledVector(d,(i+.5)*L/n);o.rotation.y=Math.atan2(-d.z,d.x);o.updateMatrix();im.setMatrixAt(i,o.matrix)}im.userData.dyn=1;im.frustumCulled=false;mapGroup.add(im);
  const r=new THREE.Mesh(new THREE.SphereGeometry(.2,8,6),pen);r.position.copy(A).addScaledVector(d,1);r.userData.dyn=1;mapGroup.add(r);return{A,B,d,L,r,t:0,v:0}});L4.zip=null;L4.zipCd=0;
 // кокосы: высота падения считается один раз
 L4.coco=L4M.coco.map(([x,y,z])=>{let f=TERR.h(x,z);for(const b of boxes)if(x>b.min.x&&x<b.max.x&&z>b.min.z&&z<b.max.z&&b.max.y<y-.6&&b.max.y>f)f=b.max.y;return{x,y,z,f,yy:y,v:0,st:0,t:0,k:1,d:1}});
 L4.got=0;L4.sec=L4M.secrets.map(([x,y,z])=>{const g=new THREE.Group();g.position.set(x,y+1.1,z);mapGroup.add(g);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:softTex('rgba(255,220,110,1)','rgba(255,160,20,0)'),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:.55}));sp.scale.setScalar(2.2);g.add(sp);return{g,sp,x,y,z,got:false}});
 mapAnims.push(l4Frame)}
/* ---------- детали набора: инстансы по зонам; мелкая зелень видна только вблизи */
const L4_CH=[[400,-4.5],[-4.5,-49.5],[-49.5,-103.6],[-103.6,-400]];
function l4Props(){if(!L4||!L4.sec||L4.dressed||!L4K||L4K==='load')return;L4.dressed=1;const o=new THREE.Object3D(),by=new Map(),pal=L4K.$pal,TALL=/^(palm|bigtree)/,LOW=/^(grass|dune|fern|monst|bush|flower|reed|bougain|banana)/,NOSH=/^(rbridge|rrail|grail|gfence|balus|vine|lantern|bollamp|plamp|rugv|doorfr|gframe|flood)/,chOf=z=>Math.max(0,L4_CH.findIndex(r=>z<=r[0]&&z>r[1]));
 const [mT,mL,mF]=L4K.$sw||(L4K.$sw=[l4Sway(pal,'T',L4_WT),l4Sway(pal,'L',L4_WL),l4Sway(bmGlv(),'F',L4_FL)]);
 for(const [n,x,y,z,ry,s] of L4M.props.concat(L4M.veg)){const k=n+'|'+chOf(z)+'|'+(LOW.test(n)?1:0);if(!by.has(k))by.set(k,[]);by.get(k).push([x,y,z,ry||0,s])}
 const G=L4_CH.map(()=>[0,1].map(()=>{const g=new THREE.Group();mapGroup.add(g);return g}));L4.chunks=G;
 const inst=(n,list,par,mat)=>{const parts=L4K[n];if(!parts)return;for(const {geo,m} of parts){const g=new THREE.BufferGeometry();for(const a in geo.attributes)g.setAttribute(a,geo.attributes[a]);g.setIndex(geo.index);if(!geo.boundingSphere)geo.computeBoundingSphere();const gl=m===bmGlv(),im=new THREE.InstancedMesh(g,mat?mat(m):m,list.length),bx=new THREE.Box3(),sp=new THREE.Sphere();
   list.forEach(([x,y,z,ry,s],i)=>{o.position.set(x,y,z);o.rotation.set(0,ry,0);Array.isArray(s)?o.scale.set(s[0],s[1],s[2]):o.scale.setScalar(s);o.updateMatrix();im.setMatrixAt(i,o.matrix);sp.copy(geo.boundingSphere).applyMatrix4(o.matrix);bx.expandByPoint(sp.center.clone().addScalar(sp.radius)).expandByPoint(sp.center.clone().addScalar(-sp.radius))});
   g.boundingSphere=bx.getBoundingSphere(new THREE.Sphere());im.instanceMatrix.needsUpdate=true;im.castShadow=!gl&&!LOW.test(n)&&!NOSH.test(n);im.receiveShadow=!gl;par.add(im)}};
 for(const [k,list] of by){const [n,c,low]=k.split('|');inst(n,list,G[+c][+low],TALL.test(n)?m=>m===pal?mT:m:LOW.test(n)?m=>m===pal?mL:m:null)}
 inst('flame',L4M.flames.map(([x,y,z,r,h])=>[x,y,z,0,[r*2,h,r*2]]),mapGroup,()=>mF);
 const add=(n,par)=>{const L=L4K[n];if(!L)return null;const g=new THREE.Group();for(const {geo,m} of L){const q=new THREE.Mesh(geo,m);q.castShadow=q.receiveShadow=m!==bmGlv();q.userData.dyn=1;g.add(q)}par.add(g);return g};
 for(const f of L4.floats)f.m=add(f.k,f.g);for(const s of L4.sec){s.m=add('cap',s.g);if(s.m)s.m.position.y=-.1}
 {const h=L4M.props.find(p=>p[0]==='heli');if(h){const w=new THREE.Group();w.position.set(h[1],h[2]+3,h[3]);mapGroup.add(w);L4.rotor=w;add('rotor',w)}}
 L4.cocoIM=(L4K.coco||[]).map(({geo,m})=>{const im=new THREE.InstancedMesh(geo,m,L4.coco.length);im.frustumCulled=false;im.castShadow=m!==bmGlv();im.userData.dyn=1;mapGroup.add(im);return im});for(const c of L4.coco)c.d=1;
 // валуны у арен: верх вливается в рельеф, бок держит пули
 for(const [n,x,y,z,ry,s] of L4M.veg){if(!/^rock/.test(n)||Math.abs(x)>44||z<-48||!L4K[n])continue;o.position.set(x,y,z);o.rotation.set(0,ry,0);o.scale.setScalar(s);o.updateMatrix();const g=L4K[n][0].geo;rockCollide(g,o.matrix,g)}rockTerrain()}
/* ---------- канатки */
function l4ZipOff(j){const z=L4&&L4.zip;if(!z)return false;L4.zip=null;L4.zipCd=.45;P.vel.copy(z.d).multiplyScalar(z.v);P.vel.y=j?9.5:Math.max(2.5,P.vel.y*.3+4);P.grounded=false;P.swimJ=.3;if(j){sfx('dash');addStyle('СОСКОК С КАНАТКИ',20)}return true}
const _zp=new THREE.Vector3(),_zq=new THREE.Vector3();
function l4ZipUpd(dt){L4.zipCd-=dt;const z=L4.zip;if(z){if(state!=='play')return;if(!P.alive||P.slam||P.dashT>0){L4.zip=null;L4.zipCd=.45;return}
  z.v=Math.min(21,z.v+18*dt);z.t+=z.v*dt;if(z.t>z.L-1.1){l4ZipOff(false);return}_zp.copy(z.A).addScaledVector(z.d,z.t);P.pos.set(_zp.x,_zp.y-2.02,_zp.z);P.vel.copy(z.d).multiplyScalar(z.v);P.grounded=false;P.slide=false;P.wallT=0;
  if(Math.random()<dt*40)puff(_zp,1,Math.random()<.5?0xffe08a:0x5fe0e0,3,.35,6);return}
 if(!P.alive||state!=='play'||P.grounded||L4.zipCd>0||P.dashT>0||P.slam)return;
 for(const q of L4.zips){_zp.set(P.pos.x,P.pos.y+2.02,P.pos.z);const t=_zq.copy(_zp).sub(q.A).dot(q.d);if(t<.2||t>q.L-3)continue;if(_zp.distanceTo(_zq.copy(q.A).addScaledVector(q.d,t))<1.0){L4.zip=q;q.t=t;q.v=Math.max(9,P.vel.dot(q.d));P.vel.set(0,0,0);sfx('jet',.4);addStyle('КАНАТКА',15);puff(_zp,14,0x5fe0e0,5,.4,3);break}}}
/* ---------- кокосы */
function l4Coco(i,mine){const c=L4&&L4.coco&&L4.coco[i];if(!c||c.st)return;c.st=1;c.v=0;c.mine=mine;sfx('crack',.6*Math.max(.3,sndV(c.x,c.y,c.z)));puff(new V3(c.x,c.y+.3,c.z),16,0x4ca83c,4,.6,6);if(mine){addStyle('КОКОС СБИТ',20);if(mp())pushFx(['K',0,i])}}
function l4CocoHit(o,dir,wallD){if(!L4||!L4.coco)return wallD;let bi=-1,bt=wallD+.35;L4.coco.forEach((c,i)=>{if(c.st)return;const t=raySphere(o,dir,_zp.set(c.x,c.yy,c.z),.62);if(t!==null&&t<bt){bt=t;bi=i}});if(bi<0)return wallD;l4Coco(bi,true);return Math.min(wallD,bt)}
function l4CocoNear(p,r){if(!L4||!L4.coco)return;L4.coco.forEach((c,i)=>{if(!c.st&&Math.hypot(c.x-p.x,c.yy-p.y,c.z-p.z)<r+.5)l4Coco(i,true)})}
function l4CocoBoom(c){c.st=2;c.t=20;c.k=0;c.d=1;const p=new V3(c.x,Math.max(c.yy,c.f)+.35,c.z);blast(p,4.5,0x7cf0ff);puff(p,80,0xf4fcff,14,.9,6);puff(p,26,0x7a4a24,9,.9,12);addPuddle(c.x,c.f,c.z,1.9,9);const v=sndV(c.x,p.y,c.z);sfx('boom',.8*Math.max(.3,v));shake=Math.max(shake,.3*v);
 const pc=tmpA.set(P.pos.x,P.pos.y+.9,P.pos.z),d=pc.distanceTo(p);if(P.alive&&d<3.6){const f=1-d/3.6;hurt(Math.round(14*f));if(P.iT<=0)P.vel.add(tmpB.subVectors(pc,p).normalize().multiplyScalar(11*f)).y+=5*f}
 if(mode==='solo'||isHost)for(const e of enemies)if(!e.dead){const q=center(e,tmpC).distanceTo(p)-e.r;if(q<4.8){const f=1-Math.max(0,q)/4.8,B=ENEMY[e.type].boss;damage(e,(B?4:8)*(.5+.5*f),99,'keg');if(!e.remote&&!B){if(!ENEMY[e.type].fly){e.vel.add(tmpB.subVectors(e.pos,p).setY(0).normalize().multiplyScalar(11*f));e.vel.y+=6*f}if(e.type==='vend'||e.type==='golem'){e.stun=Math.max(e.stun||0,1.1);e.leaping=false;e.lw=0}}}}
 L4.coco.forEach((q,j)=>{if(!q.st&&Math.hypot(q.x-p.x,q.yy-p.y,q.z-p.z)<4.2)setTimeout(()=>l4Coco(j,c.mine),120)})}
const _cm=new THREE.Object3D();
function l4CocoUpd(dt){let dirty=0;for(let i=0;i<L4.coco.length;i++){const c=L4.coco[i];if(c.st===1){c.v+=25*dt;c.yy-=c.v*dt;c.d=1;let hit=c.yy<=c.f+.3;if(!hit)for(const e of enemies)if(!e.dead&&center(e,tmpC).distanceTo(_zp.set(c.x,c.yy,c.z))<e.r+.55){hit=true;break}if(hit)l4CocoBoom(c)}
  else if(c.st===2){c.t-=dt;if(c.t<=0){c.st=0;c.yy=c.y;c.k=0;c.d=1}}else if(c.k<1){c.k=Math.min(1,c.k+dt*1.6);c.d=1}
  if(c.d){c.d=0;dirty=1;_cm.position.set(c.x,c.yy,c.z);_cm.rotation.set(c.st===1?c.v*.06:0,c.x*3+c.z,0);_cm.scale.setScalar(c.st===2?.0001:Math.max(.0001,c.k));_cm.updateMatrix();for(const im of L4.cocoIM||[])im.setMatrixAt(i,_cm.matrix)}}
 if(dirty)for(const im of L4.cocoIM||[])im.instanceMatrix.needsUpdate=true}
/* ---------- кадр */
function l4Frame(dt){if(!L4||curMap!=='l4'||!L4.sec)return;if(!L4.dressed&&L4K&&L4K!=='load')l4Props();const pz=camera.position.z,t=lvT;
 if(L4.chunks)L4.chunks.forEach((g,i)=>{const r=L4_CH[i];g[0].visible=pz<r[0]+110&&pz>r[1]-110;g[1].visible=pz<r[0]+38&&pz>r[1]-38});
 if(L4.rotor)L4.rotor.rotation.y+=dt*.5;for(const z of L4.zips)z.r.scale.setScalar(1+.25*Math.sin(t*5));
 for(const f of L4.floats){f.q=Math.max(0,f.q-dt*2.2);const s=1-.34*Math.sin(f.q*Math.PI*3)*f.q;f.g.position.y=f.y+Math.sin(t*1.5+f.x)*.04;f.g.rotation.y=Math.sin(t*.35+f.x)*.5;f.g.scale.set(2-s,s,2-s);if(f.q<=0&&P.vel.y>14&&Math.hypot(P.pos.x-f.x,P.pos.z-f.z)<2.4&&Math.abs(P.pos.y-f.y)<2)f.q=1}
 l4ZipUpd(dt);l4CocoUpd(dt);
 for(const s of L4.sec){if(s.got){s.g.visible=false;continue}s.g.visible=true;s.g.rotation.y+=dt*1.6;if(s.m)s.m.rotation.x=.9;s.g.position.y=s.y+1.1+Math.sin(t*2+s.x)*.12;s.sp.material.opacity=.42+.16*Math.sin(t*3);
  if(P.alive&&state==='play'&&Math.hypot(P.pos.x-s.x,P.pos.z-s.z)<1.7&&Math.abs(P.pos.y-s.y)<2.4){s.got=true;L4.got++;addStyle('ТАЙНИК '+L4.got+' / '+L4.sec.length,200);gzAlert('ЗОЛОТАЯ КРЫШКА','ТАЙНИК '+L4.got+' / '+L4.sec.length,'лечение и счёт','gold');heal(50);score+=500;bankAdd(500);sfx('ding');puff(s.g.position,50,0xffd23a,8,.9,4)}}}
function l4Reset(){if(!L4||!L4.sec)return;L4.got=0;L4.zip=null;L4.zipCd=0;for(const s of L4.sec)s.got=false;for(const c of L4.coco){c.st=0;c.yy=c.y;c.v=0;c.k=1;c.d=1}}
