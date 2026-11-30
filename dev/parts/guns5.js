/* ================= ОРУЖИЕ 2–4: кустарные модели (blender/guns_v5.py) =================
   Общая анимация вьюмодели — vmUpdate; здесь материалы, узлы и собственные движения деталей. Узлы модели — по userData.name. */
const G5_MZ=[null,[0,.42,3.1],[0,.3,2.8],[0,.3,2.55]],G5={fo:0,dr:0,drT:0,pis:0,lev:0,bi:0,vent:0,open:0};
function gun5Setup(i,m,g){if(!i||!m.getObjectByName('grip'))return false;const u=g.userData,P_=u.parts,N=P_.v5={};
 m.traverse(o=>{const n=o.userData.name;if(n&&!N[n]){N[n]=o;o.userData.base=o.position.clone()}if(!o.isMesh)return;const mt=o.material,k=mt.name||'';
  if(/^glowv/.test(k)){o.material=bmGlv().clone();return}
  for(const t of[mt.map,mt.roughnessMap])if(t){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}
  mt.vertexColors=true;mt.flatShading=false;mt.side=THREE.FrontSide;mt.envMap=ENV;mt.envMapIntensity=.9;
  if(/^syr/.test(k)){if(!mt.userData.g5){mt.userData.g5=1;gzGlass(mt,.26);mt.depthWrite=false}o.userData.ro=2}});
 u.mz=new V3(...G5_MZ[i]).applyMatrix4(m.matrixWorld);g.worldToLocal(u.mz);u.mz.z-=.02;u.flash.position.copy(u.mz);
 if(i===1){P_.pump=N.pump;u.eject=g.worldToLocal(new V3(-.65,.5,.3).applyMatrix4(m.matrixWorld))}
 else if(i===3){P_.lever=N.lever;P_.needle=N.needle;P_.liquid=N.cola;if(N.cola){N.cola.userData.ro=1;N.cola.material=new THREE.MeshStandardMaterial({color:0x4a1a0a,emissive:0x1a0600,roughness:.06,metalness:.1,envMap:ENV,transparent:true,opacity:.78})}}
 return true}
function gun5Shot(i,alt){if(i===1){if(!alt)G5.fo=1;else G5.bi=(G5.bi+1)%3}else if(i===2){if(!alt){G5.drT+=Math.PI*2/3;G5.pis=1}else G5.lev=1}else if(i===3&&alt)G5.vent=1}
function gun5Frame(dt,g,u){const P_=u.parts,N=P_&&P_.v5;if(!N)return;const e=r=>1-Math.exp(-r*dt),ins=VM.insp>0?Math.sin(Math.min(1,VM.insp)*Math.PI):0,B=o=>o.userData.base;
 if(N.trigger)N.trigger.rotation.x=(cur===3?Math.max(VP.trig,VP.lever):VP.trig)*.42;
 if(cur===1){// сироп пенится после выстрела, при передёргивании болтается; бутылка-граната уходит из стойки и возвращается с перезарядкой
  G5.fo=Math.max(0,G5.fo-dt*1.3);const sl=Math.sin(T*9)*.1*Math.min(1,VP.pump>0?1:VM.bobA*.4);if(N.foam){N.foam.scale.y=1+G5.fo*2.2+sl;N.foam.position.y=B(N.foam).y+G5.fo*.02}if(N.syrup)N.syrup.scale.y=1+sl-G5.fo*.18;
  for(let j=0;j<3;j++){const b=N['bot'+j];if(!b)continue;const out=j===G5.bi&&WP[1].at>.35;b.visible=!out;const s=j===G5.bi&&WP[1].at>0?1-Math.min(1,WP[1].at/.35):1;b.position.y=B(b).y-(1-s)*.5+Math.abs(Math.sin(T*7+j))*.012*VM.bobA}}
 else if(cur===2){// барабан проворачивается на бутылку, поршень бьёт, рычаг подрыва, дребезг
  G5.dr+=(G5.drT-G5.dr)*e(VP.mpump>0&&VP.mpump<.22?0:9);if(N.drum)N.drum.rotation.z=G5.dr+ins*Math.PI*2/3*Math.min(1,VM.insp*2);
  G5.pis=Math.max(0,G5.pis-dt*1.6);const p=G5.pis;if(N.piston)N.piston.position.z=B(N.piston).z+(p>.8?(1-p)/.2:p/.8)*.55;
  G5.lev=Math.max(0,G5.lev-dt*3.2);if(N.lever)N.lever.rotation.x=Math.sin(G5.lev*Math.PI)*.95+ins*.3}
 else if(cur===3){const k=.3+.7*gas/100,f=VP.spray>0;if(N.cola){N.cola.position.y=B(N.cola).y-(1-k)*.46;if(GZ.mode!==1&&!GZ.cut){N.cola.material.transparent=true;N.cola.material.opacity=.78;N.cola.material.depthWrite=false}}
  G5.open+=((VP.jet>.15?1:f?.34:ins*.5)-G5.open)*e(VP.jet>.15?26:12);for(let j=0;j<3;j++){const o=N['lip'+j];if(!o)continue;const a=j/3*Math.PI*2;o.quaternion.setFromAxisAngle(_g5.set(-Math.cos(a),Math.sin(a),0),G5.open*.85-.16+(f?(Math.random()-.5)*.05:0))}
  G5.vent=Math.max(0,G5.vent-dt*1.4);for(const[n,s]of[['ventL',1],['ventR',-1]]){const o=N[n];if(o){o.position.x=B(o).x+s*G5.vent*.12;o.rotation.z=s*G5.vent*.5}}
  if(N.heart){N.heart.rotation.y+=dt*(f?5:1.1);N.heart.rotation.x=Math.sin(T*.9)*.4;N.heart.position.y=B(N.heart).y+Math.sin(T*1.6)*.05-(1-k)*.2;N.heart.scale.setScalar(1+.07*Math.sin(T*(f?22:4)))}
  if(N.bub)N.bub.rotation.z+=dt*(f?2.4:.25)}}
const _g5=new V3();
