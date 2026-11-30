/* ================= УРОВЕНЬ 3: ЯХТА «ПЕННАЯ ЛЕДИ» =================
   Карта — dev/parts/l3_map.json (собирает и проверяет l3_gen.py), детали — models/l3_kit.json (blender/l3_kit.py), море — sea.js.
   Корпус, палуба, фальшборт, люк шахты и тачка на цепи остаются в buildL3 (beer_world.js); отсюда — надстройки, залы, реквизит, тайники. */
const L3M=/*L3_MAP*/;
var L3K=null,L3MT=null;
Object.assign(LEVELS[lvIdx('l3')],L3M.level);
/* ---------- набор деталей */
function l3Load(){if(L3K||!THREE.GLTFLoader)return;L3K='load';ugModel('models/l3_kit.json',gl=>{const K={};let pal=null;
  gl.scene.children.slice().forEach(nd=>{const n=(nd.userData&&nd.userData.name)||nd.name,L=[];nd.traverse(o=>{if(!o.isMesh)return;let m=o.material;if(/^glowv/.test(m.name))m=bmGlv();else{if(!pal){pal=m;for(const t of[m.map,m.roughnessMap])if(t){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}pal.vertexColors=true;pal.side=THREE.FrontSide;pal.envMap=ENV;pal.envMapIntensity=.5}m=pal}L.push({geo:o.geometry,m})});K[n]=L});
  L3K=K;if(L3)l3Props()},undefined,()=>{L3K=null})}
setTimeout(l3Load,2500);
function l3Mats(){if(L3MT)return L3MT;const b=beerMats(),t=l2Mats(),gl=b.glass.clone();gl.side=THREE.DoubleSide;gl.userData={mergeOK:1};
 return L3MT={sup:b.sup,teakB:b.teakB,stw:b.teakB,salceil:b.cream,parq:b.parq,parqB:b.parq,navy1:b.navy,stl:t.stl,cei:t.cei,grt:t.grt,tile:t.tile,pooltile:M(0xffffff,{map:ugtTex('pooltile','#58b0a8'),roughness:.4,envMap:ENV,envMapIntensity:.25}),mahog:b.panel,wint:b.tint,GLASS:gl,
  door:M(0x9fd0e8,{roughness:.05,metalness:.3,envMap:ENV,transparent:true,opacity:.55})}}
function l3Plane(t,x,y,z,w,h,ry,u,v){const g=new THREE.PlaneGeometry(w,h),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*u,uv.getY(i)*v);const m=deco(g,l3Mats()[t],x,y,z,ry);m.castShadow=false;if(t==='GLASS')level.push(m);return m}
/* ---------- сборка */
function l3Build(){const b=beerMats(),T=l3Mats();l3Load();
 for(const [x,y,z,w,h,d,k,s] of L3M.boxes){if(!k)solid(x,y,z,w,h,d);else addBoxW(x,y,z,w,h,d,T[k]||b.sup,s)}
 for(const [x,y,z,w,h,d,k,s] of L3M.deco)decoW(x,y,z,w,h,d,T[k]||b.sup,s);
 for(const p of L3M.planes)l3Plane(...p);for(const [t,x,y,z,ry,w,h,fg,bg] of L3M.signs)wsign(t,x,y,z,ry,w,h,fg,bg);for(const l of L3M.lights)plight(...l);
 for(const [n,x,z,w,h] of L3M.marks)if(n==='RUG'){const r=deco(new THREE.PlaneGeometry(w,h).rotateX(-Math.PI/2),b.rug,x,.045,z);r.receiveShadow=true}else l1Mark(n,x,z,w);
 for(const [x,y,z,w,h,o,k] of L3M.doors){const d=k==='glass'?addDoor(x,y,z,w,h,!!o,T.door,'slide'):addDoor(x,y,z,w,h,!!o);d.g.children.forEach(c=>{if(c.material===d.lm)c.position.z=Math.sign(c.position.z)*.6})}
 doors.forEach((d,i)=>addBeacon(i));for(const q of L3M.belts)addBelt(...q);for(const p of L3M.pads)addPad(...p);
 for(const [x,z] of L3M.kegs)addKeg(x,z);for(const [x,z,s] of L3M.chairs)addChair(x,z,s);for(const [z,s] of L3M.rings)addRingStation(s*12.85,1.15,z,s);
 {const pt=ugtTex('d_port','#f0a030'),pm=M(0xffffff,{map:pt,alphaTest:.5,emissive:0xffffff,emissiveMap:pt,emissiveIntensity:.45,roughness:.4}),pg=new THREE.PlaneGeometry(.9,.9);for(const [x,y,z,ry] of L3M.ports)deco(pg,pm,x,y,z,ry).castShadow=false}
 // бассейн с пивом
 {const [x0,x1,z0,z1,y]=L3M.beerpool,zc=(z0+z1)/2,m=deco(new THREE.PlaneGeometry(x1-x0,z1-z0).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:L3.seaM.uniforms,vertexShader:POOL_VS,fragmentShader:POOL_FS}),(x0+x1)/2,y,zc);m.userData.dyn=1;m.castShadow=false;
  mapAnims.push(dt=>{if(Math.abs(P.pos.z-zc)>40)return;if(Math.random()<dt*10)puff(new V3(rnd(x0+.3,x1-.3),y+.1,rnd(z0+.3,z1-.3)),1,0xfff6e2,1,.7,-3);if(Math.random()<dt*16)puff(new V3(rnd(-.5,.5),1.7,zc+rnd(-.5,.5)),1,0xffc040,2.6,.8,7)})}
 // тайники
 L3.got=0;L3.sec=L3M.secrets.map(([x,y,z])=>{const g=new THREE.Group();g.position.set(x,y+1.1,z);mapGroup.add(g);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:softTex('rgba(255,220,110,1)','rgba(255,160,20,0)'),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:.55}));sp.scale.setScalar(2.2);g.add(sp);return{g,sp,x,y,z,got:false}});
 // пар над котлами
 const ket=L3M.props.filter(p=>p[0]==='kettle');mapAnims.push(dt=>{if(camera.position.z<-20&&camera.position.z>-62&&Math.random()<dt*9){const k=ket[Math.floor(Math.random()*ket.length)];puff(new V3(k[1]+rnd(-.9,.9),rnd(3.4,4.2),k[3]+rnd(-.9,.9)),1,0xfff0dc,.8,1.6,-2)}});
 mapAnims.push(l3Frame)}
/* детали набора: инстансы по частям яхты, дальняя часть не рисуется */
const L3_CH=[[90,28.6],[28.6,1],[1,-26.6],[-26.6,-50.4],[-50.4,-200]];
function l3Props(){if(!L3||!L3.sec||L3.dressed||!L3K||L3K==='load')return;L3.dressed=1;const o=new THREE.Object3D(),by=new Map(),dyn={chandelier:1,disco:1},chOf=z=>Math.max(0,L3_CH.findIndex(r=>z<=r[0]&&z>r[1]));
 for(const [n,x,y,z,ry,s] of L3M.props){if(dyn[n])continue;const k=n+'|'+chOf(z);if(!by.has(k))by.set(k,[]);by.get(k).push([x,y,z,ry||0,s])}
 const grp=L3_CH.map(()=>{const g=new THREE.Group();mapGroup.add(g);return g});L3.chunks=grp;
 for(const [k,list] of by){const [n,c]=k.split('|'),parts=L3K[n];if(!parts)continue;for(const {geo,m} of parts){const g=new THREE.BufferGeometry();for(const a in geo.attributes)g.setAttribute(a,geo.attributes[a]);g.setIndex(geo.index);if(!geo.boundingSphere)geo.computeBoundingSphere();const im=new THREE.InstancedMesh(g,m,list.length),bx=new THREE.Box3(),sp=new THREE.Sphere();
   list.forEach(([x,y,z,ry,s],i)=>{o.position.set(x,y,z);o.rotation.set(0,ry,0);Array.isArray(s)?o.scale.set(s[0],s[1],s[2]):o.scale.setScalar(s);o.updateMatrix();im.setMatrixAt(i,o.matrix);sp.copy(geo.boundingSphere).applyMatrix4(o.matrix);bx.expandByPoint(sp.center.clone().addScalar(sp.radius)).expandByPoint(sp.center.clone().addScalar(-sp.radius))});
   g.boundingSphere=bx.getBoundingSphere(new THREE.Sphere());im.instanceMatrix.needsUpdate=true;im.castShadow=m!==bmGlv()&&!/^(dome|garland|rail|railg)$/.test(n);im.receiveShadow=m!==bmGlv();grp[+c].add(im)}}
 const add=(n,par)=>{const L=L3K[n];if(!L)return null;const g=new THREE.Group();for(const {geo,m} of L){const q=new THREE.Mesh(geo,m);q.castShadow=q.receiveShadow=m!==bmGlv();q.userData.dyn=1;g.add(q)}par.add(g);return g};
 const hang=n=>L3M.props.filter(p=>p[0]===n).map(([,x,y,z])=>{const w=new THREE.Group();w.position.set(x,y,z);grp[chOf(z)].add(w);add(n,w);return w}),ch=hang('chandelier');L3.disco=hang('disco');
 L3.chand={rotation:{set:(x,y,z)=>{for(const w of ch)w.rotation.set(x,y,z)}}};
 for(const s of L3.sec){s.m=add('cap',s.g);if(s.m)s.m.position.y=-.1}
 for(const [list,n] of[[L3.kegs,'keg'],[L3.chairs,'lounger']])for(const k of list){const old=k.g.children.slice();if(add(n,k.g))for(const q of old)q.visible=false}}
/* ---------- кадр */
function l3Frame(dt){if(!L3||curMap!=='l3')return;if(!L3.dressed&&L3K&&L3K!=='load')l3Props();const pz=camera.position.z,t=lvT;if(L3.chunks)L3.chunks.forEach((g,i)=>{const r=L3_CH[i];g.visible=pz<r[0]+75&&pz>r[1]-75});for(const d of L3.disco||[])d.rotation.y+=dt*.9;
 for(const s of L3.sec){if(s.got){s.g.visible=false;continue}s.g.visible=true;s.g.rotation.y+=dt*1.6;if(s.m)s.m.rotation.x=.9;s.g.position.y=s.y+1.1+Math.sin(t*2+s.x)*.12;s.sp.material.opacity=.42+.16*Math.sin(t*3);
  if(P.alive&&state==='play'&&Math.hypot(P.pos.x-s.x,P.pos.z-s.z)<1.7&&Math.abs(P.pos.y-s.y)<2.4){s.got=true;L3.got++;addStyle('ТАЙНИК '+L3.got+' / '+L3.sec.length,200);gzAlert('ЗОЛОТАЯ КРЫШКА','ТАЙНИК '+L3.got+' / '+L3.sec.length,'лечение и счёт','gold');heal(50);score+=500;bankAdd(500);sfx('ding');puff(s.g.position,50,0xffd23a,8,.9,4)}}}
function l3Reset(){if(!L3||!L3.sec)return;L3.got=0;for(const s of L3.sec)s.got=false}
