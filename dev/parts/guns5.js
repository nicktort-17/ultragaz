/* ================= ОРУЖИЕ 2–4: модели в стиле Шипучки (blender/guns_v6.py) =================
   Общая анимация вьюмодели — vmUpdate; здесь материалы, узлы и собственные движения деталей. Узлы модели — по userData.name, размеры в метрах. */
const G5={fo:0,dr:0,drT:0,pis:0,lev:0,bi:0,vent:0,open:0,nd:1,lq:1,mt:0},_g5=new V3(),G5_U={value:1};
function gun5Setup(i,m,g){if(!i||!m.getObjectByName('muz'))return false;const u=g.userData,P_=u.parts,N=P_.v5={};
 m.traverse(o=>{const n=o.userData.name;if(n&&!N[n]){N[n]=o;o.userData.base=o.position.clone();if(o.userData.path)N[n].userData.pth=o.userData.path}
  if(o.isMesh&&/Стекло сифона/.test(o.material.name||'')){o.material.opacity=.2;o.material.depthWrite=false}if(o.isMesh&&/ПЭТ/.test(o.material.name||''))o.material.opacity=.3});
 const at=n=>g.worldToLocal(N[n].getWorldPosition(new V3()));u.mz=at('muz');u.mz.z-=.02;u.flash.position.copy(u.mz);if(N.ej)u.eject=at('ej');
 for(const n of['cola','bub'])if(N[n])N[n].traverse(o=>{if(o.isMesh)(N.liq=N.liq||[]).push({o,c:n==='cola',m:null})});
 if(N.cola)N.cola.traverse(o=>{if(o.isMesh)o.userData.ro=1});
 return true}
/* жидкость: всё выше уровня отбрасывается, изнанка дна и стенок красится как поверхность — выглядит налитым объёмом, на нуле пусто */
function gun5Liquid(L){const m=L.o.material,g=L.o.geometry;if(!g.boundingBox)g.computeBoundingBox();L.m=m;const b=g.boundingBox;L.y0=b.min.y;L.y1=b.max.y;m.side=THREE.DoubleSide;L.u=L.u||{value:0};
 m.onBeforeCompile=s=>{s.uniforms.uL=L.u;s.vertexShader='varying float vLy;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvLy=position.y;');
  s.fragmentShader='varying float vLy;uniform float uL;\n'+s.fragmentShader.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(vLy>uL)discard;')
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(L.c?'if(!gl_FrontFacing)diffuseColor.rgb=diffuseColor.rgb*1.7+vec3(.06);if(vLy>uL-.0022)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.85,.72),.75);':''))};
 m.customProgramCacheKey=()=>'gun5liq'+(L.c?1:0);m.needsUpdate=true}
function gun5Shot(i,alt){if(i===1){if(!alt)G5.fo=1;else G5.bi=(G5.bi+1)%3}else if(i===2){if(!alt){G5.drT+=Math.PI*2/3;G5.pis=.001;G5.mt=.001}else{G5.lev=1;G5.pis=Math.max(G5.pis,.2)}}else if(i===3&&alt)G5.vent=1}
function gun5Path(P,x,o){const n=P.length/3,k=Math.max(0,Math.min(n-1.001,x)),i=Math.floor(k),f=k-i;o.position.set(P[i*3]+(P[i*3+3]-P[i*3])*f,P[i*3+1]+(P[i*3+4]-P[i*3+1])*f,P[i*3+2]+(P[i*3+5]-P[i*3+2])*f)}
function gun5Frame(dt,g,u){const P_=u.parts,N=P_&&P_.v5;if(!N)return;const e=r=>1-Math.exp(-r*dt),ins=VM.insp>0?Math.sin(Math.min(1,VM.insp)*Math.PI):0,B=o=>o.userData.base,dw=VM.draw;
 if(N.trigger)N.trigger.rotation.x=(cur===3?Math.max(VP.trig,VP.lever):VP.trig)*.42;
 if(N.ndl)N.ndl.rotation.x=Math.sin(T*23)*.03+(VP.pump>0?.8*Math.sin(Math.min(1,VP.pump/.7)*Math.PI):0);
 if(cur===1){// помпа, пена в окне, бутылка-граната
  let pp=0;const t=(VP.pump-.2)/.38;if(VP.pump>0&&t>0&&t<1)pp=Math.sin(t*Math.PI);if(VM.insp>.25&&VM.insp<.75)pp=Math.max(pp,Math.abs(Math.sin((VM.insp-.25)*Math.PI*4))*.9);if(dw<1&&dw>.45)pp=Math.max(pp,Math.sin((dw-.45)/.55*Math.PI));
  if(N.pump)N.pump.position.z=B(N.pump).z-pp*.052;
  G5.fo=Math.max(0,G5.fo-dt*1.1);const sl=Math.sin(T*11)*(pp>.02?.22:.05*VM.bobA);if(N.foam)N.foam.scale.y=1+G5.fo*2.1+pp*.6;if(N.syrup)N.syrup.scale.y=Math.max(.3,1+sl-G5.fo*.3);if(N.foam&&N.syrup)N.foam.position.y=B(N.foam).y+(sl-G5.fo*.3)*.015;
  for(let j=0;j<3;j++){const b=N['bot'+j];if(!b)continue;const mine=j===G5.bi,out=mine&&WP[1].at>.4,s=mine&&WP[1].at>0?1-Math.min(1,WP[1].at/.4):1;b.visible=!out;b.position.y=B(b).y-(1-s)*.06+Math.abs(Math.sin(T*8+j))*.0012*VM.bobA;b.rotation.x=(1-s)*.6+Math.sin(T*9+j*2)*.03*VM.bobA+VM.rc[0]*.3}}
 else if(cur===2){// боёк уходит назад, сжимая пружину, и возвращается с отскоком
  let q=0;if(G5.pis>0){G5.pis+=dt/.62;const x=G5.pis;q=x<.12?x/.12:x<.34?1:x<.62?1-Math.pow((x-.34)/.28,2):x<1?Math.abs(Math.sin((x-.62)/.38*Math.PI*2))*.16*(1-(x-.62)/.38):0;if(x>=1)G5.pis=0}
  if(dw<1&&dw>.4)q=Math.max(q,Math.sin((dw-.4)/.6*Math.PI)*.8);if(VM.insp>.25&&VM.insp<.75)q=Math.max(q,Math.abs(Math.sin((VM.insp-.25)*Math.PI*4))*.9);
  if(N.piston){N.piston.position.z=B(N.piston).z-q*.066;N.piston.rotation.z=q*.5}if(N.spring)N.spring.scale.z=(.088-q*.066)/.088;
  G5.dr+=(G5.drT-G5.dr)*e(G5.pis>0&&G5.pis<.34?0:9);if(N.drum)N.drum.rotation.z=G5.dr+ins*Math.PI*2/3;
  G5.lev=Math.max(0,G5.lev-dt*3);if(N.lever)N.lever.rotation.x=-Math.sin(G5.lev*Math.PI)*1.1;
  // драже: после выстрела колонна подаётся к приёмнику, первое уходит в ствол, из колбы выкатывается новое
  if(G5.mt>0){G5.mt+=dt/.8;if(G5.mt>=1)G5.mt=0}const P=N.mpath&&N.mpath.userData.pth;if(P)for(let j=0;j<10;j++){const o=N['mint'+j];if(!o)continue;const d=G5.mt>0?Math.max(0,Math.min(1,(G5.mt-.12-(9-j)*.05)/.34)):0,k=d*d*(3-2*d),x=-1+3*j+3*k;gun5Path(P,Math.max(0,x),o);
   const s=j===0?k:j===9?1-k*(k>.4?1:0)*Math.min(1,(k-.4)/.6):1;o.scale.setScalar(Math.max(.001,s));o.rotation.x=-x*1.1;o.position.y+=Math.sin(T*9+j*1.7)*.0006*VM.bobA}}
 else if(cur===3){const f=VP.spray>0,v=gas<2?0:Math.min(1,gas/100);
  // уровень и стрелка: 100 — полный максимум, 0 — полный минимум
  G5.lq+=(v-G5.lq)*e(14);G5.nd+=(v-G5.nd)*e(f?16:9);if(v===0&&G5.lq<.01)G5.lq=0;if(v===0&&G5.nd<.01)G5.nd=0;if(v===1&&G5.nd>.99)G5.nd=1;
  if(N.liq)for(const L of N.liq){if(L.o.material!==L.m)gun5Liquid(L);L.u.value=G5.lq<=0?-9:L.c?L.y0+(L.y1-L.y0)*Math.min(1,G5.lq*.97+.005*Math.sin(T*(f?30:5))):L.y0+(L.y1-L.y0)*G5.lq;if(L.c){L.o.material.transparent=true;L.o.material.depthWrite=false;L.o.material.opacity=GZ.mode===1&&!GZ.cut?.55:.82}}
  let nd=G5.nd;if(GZ.mode===1&&!GZ.cut)nd=0;else if(GZ.cut&&GZ.cut.st>=4)nd=gzSm((GZ.cut.t-GZ_F-6.95)/1.15);if(N.needle)N.needle.rotation.z=(-135+270*nd)*Math.PI/180+(f&&nd>.02&&nd<.98?(Math.random()-.5)*.07:0);
  if(N.lever)N.lever.rotation.x=VP.lever*.30;
  G5.open+=((VP.jet>.15?1:f?.36:ins*.5)-G5.open)*e(VP.jet>.15?26:12);for(let j=0;j<3;j++){const o=N['lip'+j];if(!o)continue;const a=j/3*Math.PI*2+Math.PI/2;o.quaternion.setFromAxisAngle(_g5.set(-Math.sin(a),Math.cos(a),0),G5.open*.85-.05+(f?(Math.random()-.5)*.06:0))}
  G5.vent=Math.max(0,G5.vent-dt*1.3);for(const[n,s]of[['ventL',1],['ventR',-1]]){const o=N[n];if(o){o.position.x=B(o).x+s*G5.vent*.007;o.rotation.z=-s*G5.vent*.7}}
  if(N.heart){N.heart.rotation.y+=dt*(f?5:1.1);N.heart.rotation.x=Math.sin(T*.9)*.4;N.heart.position.y=B(N.heart).y+Math.sin(T*1.6)*.003-(1-G5.lq)*.022;N.heart.scale.setScalar(1+.07*Math.sin(T*(f?22:4)))}
  if(N.bub)N.bub.rotation.z=Math.sin(T*(f?6:.8))*.25}}
