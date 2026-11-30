/* ================= УРОВЕНЬ 2: СИРОПНЫЕ ЦИСТЕРНЫ =================
   Карта — dev/parts/l2_map.json (собирает и проверяет l2_gen.py), детали и текстуры — models/l2_kit.json (blender/l2_kit.py).
   Механики: прилив сиропа и вентили, плоты всплывают вместе с сиропом, паровые клапаны по часам, три тайника. */
const L2M=/*L2_MAP*/;
var L2=null,L2K=null,L2MT=null,L2_U={value:0};
Object.assign(LEVELS[lvIdx('l2')],L2M.level);
/* ---------- набор деталей */
function l2Load(){if(L2K||!THREE.GLTFLoader)return;L2K='load';ugModel('models/l2_kit.json',gl=>{const K={it:{},tx:{}},sn=gl.scene;let pal=null;
  sn.children.slice().forEach(nd=>{const n=(nd.userData&&nd.userData.name)||nd.name;if(/^T_/.test(n)){nd.traverse(o=>{if(o.isMesh&&o.material.map){const t=o.material.map;t.encoding=THREE.LinearEncoding;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1,-1);t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=MAXA;t.needsUpdate=true;K.tx[n.slice(2)]=t}});return}
   const L=[];nd.traverse(o=>{if(!o.isMesh)return;let m=o.material;if(/^glowv/.test(m.name))m=bmGlv();else{if(!pal){pal=m;for(const t of[m.map,m.roughnessMap])if(t){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}pal.vertexColors=true;pal.side=THREE.FrontSide;pal.envMap=ENV;pal.envMapIntensity=.5}m=pal}L.push({geo:o.geometry,m})});K.it[n]=L});
  L2K=K;l2Dress();if(L2)l2Props()},undefined,()=>{L2K=null})}
setTimeout(l2Load,2500);
const l2Kit=n=>L2K&&L2K!=='load'&&L2K.it[n]||null;
function l2Mats(){if(L2MT)return L2MT;const m=storyMats(),E={envMap:ENV},k=(map,r,me,ei=.35)=>M(0xffffff,{map,roughness:r,metalness:me,...E,envMapIntensity:ei});
 return L2MT={cop:k(m.tank.map,.5,.4),tnk:k(m.tank.map,.42,.5,.5),tile:k(m.tile.map,.42,.05,.3),stl:k(m.plat.map,.5,.35,.35),grt:k(m.grate.map,.5,.5,.45),brk:k(m.pit.map,.85,0,.1),cei:k(m.ceilL.map,.85,.1,.1),pit:k(m.pit.map,.7,.05,.25),crt:k(m.crust.map||m.pit.map,.35,.05,.5),stp:k(m.plat.map,.55,.3,.35)}}
function l2Dress(){if(!L2MT||!L2K||L2K==='load')return;for(const n in L2MT)if(L2K.tx[n]&&L2MT[n].map!==L2K.tx[n]){L2MT[n].map=L2K.tx[n];L2MT[n].needsUpdate=true}}
/* ---------- сироп: течение и светлые жилы */
function l2Syr(){const m=SM.syr.clone();m.map=SM.syr.map;m.emissiveMap=SM.syr.emissiveMap;m.color.setHex(0xc88a50);m.onBeforeCompile=s=>{s.uniforms.uT=L2_U;s.vertexShader='varying vec3 vW;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader='uniform float uT;varying vec3 vW;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n{vec2 p=vW.xz;p+=vec2(sin(p.y*.55+uT*.45),cos(p.x*.5-uT*.38))*.9;float n=sin(p.x*.8+sin(p.y*1.1+uT*.5))*sin(p.y*.75+sin(p.x*.9-uT*.35)),v=1.-smoothstep(.0,.07,abs(n)),q=1.-smoothstep(.0,.05,abs(sin(p.x*1.9+n*3.)*sin(p.y*1.7-n*2.)));totalEmissiveRadiance+=vec3(1.,.50,.10)*(v*.42+q*.10)+vec3(.42,.16,.02)*(.5+.5*n)*.55;}')};m.customProgramCacheKey=()=>'l2syr';return m}
const L2_FL_V='varying vec2 vU;varying float vF;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vec3 n=normalize(mat3(modelMatrix)*normal);vF=abs(dot(n,normalize(cameraPosition-w.xyz)));gl_Position=projectionMatrix*viewMatrix*w;}';
const L2_FL_F='uniform float uT,uH;varying vec2 vU;varying float vF;void main(){float x=vU.x*18.,y=vU.y*uH;float a=sin(x*1.3+sin(y*1.1+uT*5.)*.8)+sin(x*2.7-uT*1.2+y*.4),s=.5+.5*sin(y*2.2+uT*11.+a*1.6);vec3 c=mix(vec3(.42,.15,.02),vec3(1.,.55,.10),.5+.28*a);c+=vec3(.5,.34,.12)*pow(s,6.)*(.4+.6*vF);gl_FragColor=vec4(c*(.55+.45*vF),.93);}';
/* ---------- сборка */
function buildL2(){const m=storyMats(),T=l2Mats();l2Load();scene.background=new THREE.Color(0x120806);scene.fog=new THREE.Fog(0x2c1408,30,118);
 const hemi=new THREE.HemisphereLight(0xffdcb4,0x3a1a08,.62),sun=shadowLight(new THREE.DirectionalLight(0xffd6a8,.42),38,90);addLights([hemi,sun]);followSun(sun,8,40,6);
 mapB={x0:L2M.mapB[0],x1:L2M.mapB[1],z0:L2M.mapB[2],z1:L2M.mapB[3]};mapAnims.push(dt=>{m.syrT.offset.x+=dt*.012;m.syrT.offset.y+=dt*.008;L2_U.value+=dt});
 L2={rafts:[],vents:[],sec:[],wheels:[],chunks:[],got:0,t:0};
 for(const [x,y,z,w,h,d,k,f] of L2M.boxes){if(!k){solid(x,y,z,w,h,d);continue}const b=addBoxW(x,y,z,w,h,d,T[k]||m.plat);if(f==='c')b.userData.noCast=true}
 for(const [x,y,z,w,h,d,k] of L2M.deco)decoW(x,y,z,w,h,d,k==='hz'?m.hz:T[k]||m.plat,k==='hz'?1:4);
 l2Tank();L2M.doors.forEach(([x,y,z,w,h,o])=>{const d=addDoor(x,y,z,w,h,!!o);d.g.children.forEach(c=>{if(c.material===d.lm){c.position.z=Math.sign(c.position.z)*.8;c.position.y=h+.22}})});for(const i of[0,1,3,5,7])addBeacon(i);
 const sy=l2Syr();for(const p of L2M.pools){addPool(p.r[0],p.r[1],p.r[2],p.r[3],p.lo,p.hi);const q=pools[pools.length-1];q.m.material=sy;q.m.userData.dyn=1;if(p.rt)q.rt=p.rt;if(p.dry!=null)q.dry=p.dry;if(p.deep)q.deep=1;if(p.q)q.q=1}
 for(const v of L2M.valves)addValve(...v);for(const p of L2M.pads)l2Pad(...p);for(const [t,x,y,z,ry,w,h,fg,bg] of L2M.signs)wsign(t,x,y,z,ry,w,h,fg,bg);for(const l of L2M.lights)plight(...l);
 const D_=dressMats();for(const [x,H,z,L,c] of L2M.hang){plight(x,H-3.6,z,c,.45,L*2+8);const k=deco(new THREE.CylinderGeometry(.4,L*.26,L,18,1,true),D_.cone,x,H-3.4-L/2,z);k.renderOrder=4;k.castShadow=false}
 for(const [x,y,z,w,h] of L2M.falls){const f=deco(new THREE.CylinderGeometry(w*.42,w*.5,h,14,6,true),new THREE.ShaderMaterial({uniforms:{uT:L2_U,uH:{value:h}},vertexShader:L2_FL_V,fragmentShader:L2_FL_F,transparent:true,side:THREE.DoubleSide}),x,y-h/2,z);f.scale.z=.42;f.userData.dyn=1;f.castShadow=false;f.lookAt(0,y-h/2,z);L2.falls=(L2.falls||[]).concat([{x,y:y-h,z}])}
 for(const [x,z,w,d] of L2M.rafts){const b={min:new V3(x-w/2,.0,z-d/2),max:new V3(x+w/2,.62,z+d/2)};boxes.push(b);const g=new THREE.Group();g.position.set(x,.62,z);mapGroup.add(g);const ph=new THREE.Mesh(new THREE.BoxGeometry(w,.6,d),T.stl);ph.position.y=-.3;ph.userData.dyn=1;g.add(ph);level.push(ph);L2.rafts.push({x,z,w,d,b,g,ph,y:.62,s:Math.random()*6})}
 for(const [x,y,z,o] of L2M.vents){const c=new THREE.Mesh(new THREE.CylinderGeometry(.55,1.25,9,16,1,true).translate(0,4.5,0),new THREE.MeshBasicMaterial({map:cylTex().fade,color:0xe8f4ff,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));c.position.set(x,y+.1,z);c.userData.dyn=1;mapGroup.add(c);L2.vents.push({x,y,z,o,c,hit:new Set(),st:0})}
 L2M.secrets.forEach(([x,y,z])=>{const g=new THREE.Group();g.position.set(x,y+1.1,z);mapGroup.add(g);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:softTex('rgba(255,220,110,1)','rgba(255,160,20,0)'),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:.55}));sp.scale.setScalar(2.2);g.add(sp);L2.sec.push({g,sp,x,y,z,got:false})});
 dust([[-18,18,-12,28,1,16],[-17,17,-64,-32,3,28],[-22,22,-148,-100,1,20],[-28,28,-220,-164,1,22]],900,0xffd090);mapAnims.push(l2Frame);if(L2K&&L2K!=='load'){l2Dress();l2Props()}}
function l2Pad(x,y,z,vx,vy,vz){pads.push({x,y,z,vx,vy,vz,r:1.35});let t=Math.random();mapAnims.push(dt=>{t+=dt;if(t>.08){t=0;if(Math.abs(P.pos.z-z)<46)puff(new V3(x+rnd(-.6,.6),y+.3,z+rnd(-.6,.6)),2,Math.random()<.5?0xf6eee2:0x5fe0c8,2.5,.6,-3)}})}
/* резервуар: видимый цилиндр с проёмами под шлюзы, обручи, откосы */
function l2Tank(){const t=L2M.tank,R=t.r,mt=l2Mats().tnk.clone();mt.side=THREE.BackSide;L2MT.tnkB=mt;if(L2K&&L2K!=='load')mt.map=L2K.tx.tnk;const DW=6.2,hw=Math.asin(DW/2/R),cop=SM.rust;
 const seg=(a0,a1,y0,y1)=>{if(y1-y0<.05||a1-a0<.01)return;const g=new THREE.CylinderGeometry(R,R,y1-y0,Math.max(3,Math.ceil((a1-a0)*14)),1,true,a0,a1-a0),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*(a1-a0)*R/4,y0/4+uv.getY(i)*(y1-y0)/4);const m=new THREE.Mesh(g,mt);m.position.set(t.x,(y0+y1)/2,t.z);mapGroup.add(m);level.push(m)};
 const G=t.gaps.map(([c,y0,y1])=>({c,y0,y1})).sort((a,b)=>a.c-b.c);let a=G[0].c+hw;for(const g of G.slice(1).concat([{c:G[0].c+Math.PI*2}])){seg(a,g.c-hw,0,t.h);a=g.c+hw}
 for(const g of G){seg(g.c-hw,g.c+hw,0,g.y0);seg(g.c-hw,g.c+hw,g.y1,t.h);const sx=Math.round(Math.sin(g.c)),sz=Math.round(Math.cos(g.c)),zi=t.z+sz*(R-.35),zo=t.z+sz*20,zc=(zi+zo)/2,dd=Math.abs(zo-zi)+.02;for(const s of[-1,1])addBoxW(s*3.3,g.y0-.4,zc,.6,g.y1-g.y0+.8,dd,SM.rust,2);addBoxW(0,g.y1,zc,7.2,.5,dd,SM.rust,2);addBoxW(0,g.y0-.42,zc,6.4,.4,dd,SM.steel,2)}
 for(const y of[1.4,8.6,12.2,20.6,26.6,31.2]){const cut=G.filter(g=>y>g.y0-.6&&y<g.y1+.6).map(g=>((Math.PI/2-g.c)%(Math.PI*2)+Math.PI*2)%(Math.PI*2)).sort((p,q)=>p-q),w=hw+.05,arcs=[];if(!cut.length)arcs.push([0,Math.PI*2]);else cut.forEach((c,i)=>arcs.push([c+w,(i+1<cut.length?cut[i+1]:cut[0]+Math.PI*2)-w]));
  for(const [p,q] of arcs){const g=new THREE.TorusGeometry(R-.06,.2,6,Math.max(8,Math.ceil((q-p)*16)),q-p);g.rotateZ(p);g.rotateX(Math.PI/2);const r=new THREE.Mesh(g,cop);r.position.set(t.x,y,t.z);mapGroup.add(r)}}}
/* детали набора: инстансы по залам, зал вдали не рисуется */
const L2_CH=[[50,-27.5],[-27.5,-82.5],[-82.5,-150.6],[-150.6,-240]];
function l2Props(){if(!L2||L2.dressed||!L2K||L2K==='load')return;L2.dressed=1;const o=new THREE.Object3D(),by=new Map(),put=(n,x,y,z,ry,s)=>{const c=L2_CH.findIndex(r=>z<=r[0]&&z>r[1]),k=n+'|'+Math.max(0,c);if(!by.has(k))by.set(k,[]);by.get(k).push([x,y,z,ry||0,s])};
 for(const [n,x,y,z,ry,s] of L2M.props)put(n,x,y,z,ry,s);for(const [x,y,z] of L2M.pads)put('pad',x,y,z,0,1);for(const [x,y,z] of L2M.vents)put('vent',x,y,z,0,1);for(const [x,H,z] of L2M.hang)put('hlamp',x,H,z,0,1);
 const grp=L2_CH.map(()=>{const g=new THREE.Group();mapGroup.add(g);return g});L2.chunks=grp;
 for(const [k,list] of by){const [n,c]=k.split('|'),parts=l2Kit(n);if(!parts)continue;for(const {geo,m} of parts){const g=new THREE.BufferGeometry();for(const a in geo.attributes)g.setAttribute(a,geo.attributes[a]);g.setIndex(geo.index);if(!geo.boundingSphere)geo.computeBoundingSphere();const im=new THREE.InstancedMesh(g,m,list.length),bx=new THREE.Box3(),sp=new THREE.Sphere();
   list.forEach(([x,y,z,ry,s],i)=>{o.position.set(x,y,z);o.rotation.set(0,ry,0);Array.isArray(s)?o.scale.set(s[0],s[1],s[2]):o.scale.setScalar(s);o.updateMatrix();im.setMatrixAt(i,o.matrix);sp.copy(geo.boundingSphere).applyMatrix4(o.matrix);bx.expandByPoint(sp.center.clone().addScalar(sp.radius)).expandByPoint(sp.center.clone().addScalar(-sp.radius))});
   g.boundingSphere=bx.getBoundingSphere(new THREE.Sphere());im.instanceMatrix.needsUpdate=true;im.castShadow=m!==bmGlv()&&!/^(window|rose|skyglass|rib|chain)$/.test(n);im.receiveShadow=m!==bmGlv();grp[+c].add(im)}}
 const add=(n,par)=>{const L=l2Kit(n);if(!L)return null;const g=new THREE.Group();for(const {geo,m} of L){const q=new THREE.Mesh(geo,m);q.castShadow=m!==bmGlv();q.userData.dyn=1;g.add(q)}par.add(g);return g};
 for(const r of L2.rafts){const g=add('raft',r.g);if(g){r.ph.visible=false;g.scale.set(r.w/4,1,r.d/4)}}
 for(const s of L2.sec){s.m=add('cap',s.g);if(s.m)s.m.position.y=-.1}
 for(const [n,x,y,z,ry] of L2M.props)if(n==='pump'){const w=new THREE.Group();w.position.set(x,y,z);w.rotation.y=ry;mapGroup.add(w);const g=add('pumpw',w);if(g){g.position.set(0,1.75,1.4);L2.wheels.push(g)}}
 if(L2MT&&L2MT.tnkB&&L2K.tx.tnk){L2MT.tnkB.map=L2K.tx.tnk;L2MT.tnkB.needsUpdate=true}}
/* ---------- кадр */
const L2_VP=5.4;
function l2Frame(dt){if(!L2||curMap!=='l2')return;L2.t+=dt;const pz=camera.position.z;L2.chunks.forEach((g,i)=>{const r=L2_CH[i];g.visible=pz<r[0]+50&&pz>r[1]-50});for(const w of L2.wheels)w.rotation.x+=dt*1.5;
 // плоты: всплывают вместе с сиропом и везут тех, кто на них стоит
 for(const r of L2.rafts){const p=poolAt({x:r.x,z:r.z}),y0=r.y,tg=Math.max(.62,(p?p.y:0)+.34+Math.sin(L2.t*1.3+r.s)*.05*(p&&p.y>.5?1:0));let dy=Math.max(-4.5*dt,Math.min(4.5*dt,tg-y0));
  const on=q=>Math.abs(q.x-r.x)<r.w/2+.35&&Math.abs(q.z-r.z)<r.d/2+.35;if(dy<0&&P.alive&&on(P.pos)&&P.pos.y<y0-.6&&P.pos.y+1.8>y0-.62+dy)dy=0;r.y=y0+dy;
  if(P.alive&&on(P.pos)&&P.vel.y<=.5&&Math.abs(P.pos.y-y0)<.16){P.pos.y=r.y;P.grounded=true}for(const e of enemies)if(!e.dead&&!e.remote&&on(e.pos)&&Math.abs(e.pos.y-y0)<.2&&!ENEMY[e.type].fly)e.pos.y=r.y;
  r.b.min.y=r.y-.62;r.b.max.y=r.y;r.g.position.y=r.y;const k=p&&p.y>.5?1:0;r.g.rotation.set(Math.sin(L2.t*1.1+r.s)*.012*k,0,Math.cos(L2.t*.9+r.s)*.014*k)}
 // паровые клапаны: шипят → бьют столбом, подбрасывают и игрока, и врагов
 for(const v of L2.vents){const c=((lvT+v.o)%L2_VP+L2_VP)%L2_VP,st=c<3.3?0:c<4.2?1:c<5.1?2:0,near=sndV(v.x,v.y,v.z);if(st===1&&v.st!==1&&near>.15)sfx('hiss',near*.5);if(st===2&&v.st!==2){v.hit.clear();if(near>.1)sfx('jet',near*.7)}v.st=st;
  v.c.material.opacity+=((st===2?.34:st===1?.05:0)-v.c.material.opacity)*Math.min(1,dt*9);v.c.scale.set(1+.06*Math.sin(L2.t*23),st===2?1:.3,1);v.c.rotation.y+=dt*2;if(near>0&&Math.random()<dt*(st===2?46:st===1?14:2))puff(new V3(v.x+rnd(-.5,.5),v.y+.2,v.z+rnd(-.5,.5)),st===2?3:1,0xf2f6fa,st===2?7:1.6,.7,st===2?-12:-4);
  if(st!==2)continue;const inV=(q,r)=>Math.hypot(q.x-v.x,q.z-v.z)<r&&q.y>v.y-.3&&q.y<v.y+3.2;if(P.alive&&!v.hit.has('me')&&P.dashT<=0&&inV(P.pos,1.5)){v.hit.add('me');P.vel.y=22.5;P.grounded=false;P.slam=false;P.slide=false;addStyle('ПАРОМ ВВЕРХ',15);sfx('jet',.6);fovKick=8}
  if(mode==='solo'||isHost)for(const e of enemies)if(!e.dead&&!e.remote&&!v.hit.has(e.id)&&!ENEMY[e.type].boss&&inV(e.pos,1.6+e.r*.4)){v.hit.add(e.id);e.vel.y=ENEMY[e.type].fly?9:14;damage(e,1.4,99,'steam');puff(center(e),10,0xffffff,6,.5)}}
 // тайники
 for(const s of L2.sec){if(s.got){s.g.visible=false;continue}s.g.visible=true;s.g.rotation.y+=dt*1.6;if(s.m)s.m.rotation.x=.9;s.g.position.y=s.y+1.1+Math.sin(L2.t*2+s.x)*.12;s.sp.material.opacity=.42+.16*Math.sin(L2.t*3);if(P.alive&&state==='play'&&Math.hypot(P.pos.x-s.x,P.pos.z-s.z)<1.7&&Math.abs(P.pos.y-s.y)<2.4){s.got=true;L2.got++;addStyle('ТАЙНИК '+L2.got+' / '+L2.sec.length,200);gzAlert('ЗОЛОТАЯ КРЫШКА','ТАЙНИК '+L2.got+' / '+L2.sec.length,'лечение и счёт','gold');heal(50);score+=500;bankAdd(500);sfx('ding');puff(s.g.position,50,0xffd23a,8,.9,4)}}
 if(L2.falls&&Math.random()<dt*9){const f=L2.falls[Math.floor(Math.random()*L2.falls.length)];if(Math.abs(f.z-pz)<44){const y=Math.max(f.y,syrupLvl(f.x,f.z));puff(new V3(f.x+rnd(-.9,.9),Math.max(0,y)+.15,f.z+rnd(-.5,.5)),2,0xffb050,2.4,.6,5)}}}
function l2Reset(){if(!L2)return;L2.got=0;for(const s of L2.sec)s.got=false}
/* стена резервуара круглая: игрока держит цилиндр, а не ступеньки из коробок */
function l2Clamp(){const t=L2M.tank;if(curMap!=='l2')return;const dx=P.pos.x-t.x,dz=P.pos.z-t.z;if(Math.abs(dz)>t.r+.6||Math.abs(dx)>t.r+.6||P.pos.y>t.h)return;const d=Math.hypot(dx,dz),lim=t.r-.42;if(d<=lim)return;
 if(Math.abs(dx)<3.05)for(const [c,y0,y1] of t.gaps)if((c<1?dz>0:dz<0)&&P.pos.y>y0-.7&&P.pos.y<y1)return;const nx=dx/d,nz=dz/d;P.pos.x=t.x+nx*lim;P.pos.z=t.z+nz*lim;const v=P.vel.x*nx+P.vel.z*nz;if(v>0){P.vel.x-=nx*v;P.vel.z-=nz*v}if(!P.grounded){P.wallN.set(-nx,0,-nz);P.wallT=.18}}
/* ближайший к игроку берег зала босса: точка для Царицы и точка для героя рядом с ней */
function l2Shore(p){const b=L2M.boss,x1=b.x1,r=b.rw,z1=b.z1,z0=b.z0,m=r/2,A=[{n:[1,0],x:-x1+m,z:clamp(p.z,z0+11,z1-11)},{n:[-1,0],x:x1-m,z:clamp(p.z,z0+11,z1-11)},{n:[0,-1],x:clamp(p.x,-19,19),z:z1-m},{n:[0,1],x:clamp(p.x,-19,19),z:z0+m}];let best=A[0],bd=1e9;for(const a of A){const d=Math.hypot(a.x-p.x,a.z-p.z);if(d<bd){bd=d;best=a}}
 const t=[best.n[1],best.n[0]].map(Math.abs),along=t[0]?best.x:best.z-b.z,s=along>0?-1:1,y=b.shore;return{n:best.n,t,s,land:new V3(best.x,y,best.z),stand:new V3(best.x+t[0]*s*2.5,y,best.z+t[1]*s*2.5)}}
