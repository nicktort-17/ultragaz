/* ================= ПЕРСОНАЖИ: Банкобот, рука от первого лица, Карамельная Царица (blender/mob_hero, mob_fist, mob_queen) =================
   Модели грузит bmLoad (mobs.js), узлы — по userData.n. Пока модель не пришла, работает прежняя процедурная. */
var HA_C={};
const CAST_J=['hips','legL','shinL','footL','toeL','legR','shinR','footR','toeR','spine','chest','lid','wing','neck','head','crest','armL','foreL','handL','armR','foreR','handR'];
function castOn(k){try{if(k==='hero'){if(selfHero&&!selfHero.human)rebuildSelf();for(const r of remotes.values())r.cos='?';lastPeers=null}else if(k==='fist')castFist()}catch(e){console.warn('cast',k,e)}}
/* ---------- Банкобот: броня — материал syr, красится цветом игрока и узором */
function heroSrc(n){let r=null;BM_M.hero.traverse(o=>{if(!r&&o.isMesh&&o.material.name===n)r=o.material});return r}
function heroArm(col,pat){const key=col+'|'+pat;if(HA_C[key])return HA_C[key];const m=heroSrc('syr').clone(),t=patTex(pat);m.name='heroarm';m.transparent=false;m.depthWrite=true;m.opacity=1;m.color.set(col);m.envMap=ENV;m.envMapIntensity=.8;
 if(t){m.onBeforeCompile=s=>{s.uniforms.pT={value:t};s.vertexShader='varying vec3 vPp,vPn;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPp=position;vPn=normal;');
  s.fragmentShader='varying vec3 vPp,vPn;uniform sampler2D pT;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n{vec3 pn=abs(vPn);vec2 pq=pn.y>.7?vPp.xz:pn.x>.7?vPp.zy:vPp.xy;diffuseColor.rgb*=texture2D(pT,pq*1.1).rgb;}')};m.customProgramCacheKey=()=>'heroarm'+pat}
 return HA_C[key]=m}
function buildHeroM(color,opt,cos){const root=new THREE.Group(),J={},layer=opt.layer||0,pat=COS.pattern[cos.pattern][0],glowC=new THREE.Color(color).lerp(WHITE,.5),glow=new THREE.MeshBasicMaterial({color:glowC.clone()});
 const wingM=new THREE.MeshBasicMaterial({map:WING_T,color:new THREE.Color(color).lerp(WHITE,.18),transparent:true,opacity:.9,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});
 const grp=(par,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);par.add(g);return g},add=(par,geo,mat,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.castShadow=mat!==glow&&mat!==wingM;par.add(m);return m};
 const nodes={};BM_M.hero.traverse(o=>{const n=o.userData.n;if(n&&!nodes[n])nodes[n]=o});const arm=heroArm(color,pat),glv=bmGlv();
 const put=(n,par)=>{const nd=nodes[n];if(!nd)return null;const w=new THREE.Group();w.rotation.y=Math.PI;w.scale.setScalar(.5);par.add(w);
  const mk=o=>{const k=o.material.name||'',m=new THREE.Mesh(o.geometry,/^syr/.test(k)?arm:/^glowv/.test(k)?glv:/^glow1/.test(k)?glow:o.material);if(m.material===arm)m.userData.mk='m';m.castShadow=m.material!==glow&&m.material!==glv;w.add(m)};
  if(nd.isMesh)mk(nd);for(const c of nd.children)if(c.isMesh&&!CAST_J.includes(c.userData.n))mk(c);return w};
 J.body=grp(root);J.hips=grp(J.body,0,.98,0);put('hips',J.hips);
 for(const s of[-1,1]){const k=s<0?'L':'R',L={};L.hip=grp(J.hips,s*.135,-.04,0);put('leg'+k,L.hip);L.knee=grp(L.hip,0,-HL.th,0);put('shin'+k,L.knee);L.ankle=grp(L.knee,0,-HL.sh,0);put('foot'+k,L.ankle);L.toe=grp(L.ankle,0,-HL.mt,0);put('toe'+k,L.toe);J[k]=L}
 J.spine=grp(J.hips,0,.05,0);put('spine',J.spine);J.chest=grp(J.spine,0,.15,0);const C=J.chest;put('chest',C);J.lid=grp(C,0,.272,-.196);put('lid',J.lid);
 J.wingG=grp(C,0,.27,.2);J.wingG.rotation.x=.42;J.blades=[];{const w=put('wing',C);if(w)w.position.set(0,.27,.2)}
 const wv=COS.wings[cos.wings][0];for(const s of[-1,1])WINGS[wv].forEach(([geo,a],i)=>{const p=grp(J.wingG,s*.07,.05,i*.012);if(geo)add(p,geo,wingM);else for(const [y,sc] of [[.14,.07],[.3,.092],[.46,.075],[.6,.055]])add(p,CG.bub,wingM,0,y*(1-i*.08),0).scale.setScalar(sc*(1-i*.1));p.userData.base=-s*a;p.rotation.z=-s*a;J.blades.push(p)});
 if(wv==='bubbles')wingM.map=BUB_T;
 J.neck=grp(C,0,.42,.01);put('neck',J.neck);J.head=grp(J.neck,0,.075,0);put('head',J.head);const cr=COS.crest[cos.crest][0];
 {const cg=grp(J.head,0,.055,0);buildCrest({glow,J},cg,add,cr);for(const m of cg.children.slice())if(m.isMesh&&m.geometry===HG.crown&&cr!=='straws')cg.remove(m);if(cr!=='straws'&&cr!=='crown'){const w=put('crest',J.head);if(w)w.position.set(0,.27,0)}}
 for(const s of[-1,1]){const k=s<0?'L':'R',A={};A.sh=grp(C,s*.315,.33,0);A.sh.rotation.order='YXZ';put('arm'+k,A.sh);A.el=grp(A.sh,0,-.28,0);put('fore'+k,A.el);A.hand=grp(A.el,0,-.28,0);put('hand'+k,A.hand);J['a'+k]=A}
 J.tpG=grp(J.aR.hand,0,-.085,0);J.tpG.rotation.x=-Math.PI/2;J.tp=[];J.flash=flashSprite();J.flash.scale.setScalar(.45);J.tpG.add(J.flash);
 if(layer)root.traverse(o=>o.layers.set(layer));
 const h={cos:cosStr(cos),pat,mdl:1,root,J,layer,color,glow,glowC,wingM,t:Math.random()*9,ph:0,wRun:0,wAir:0,wSlide:0,wDash:0,wSlam:0,hipYaw:0,fireT:0,punchT:0,landT:0,dead:false,deadT:0,wasAir:false,vyPrev:0,lastW:-1,flashT:0,lidT:0,hpP:100};
 for(let i=0;i<4;i++)attachTPGun(h,i);heroes.add(h);return h}
function heroRecolor(h,col){h.color=col;h.glowC.set(col).lerp(WHITE,.5);h.glow.color.copy(h.glowC);h.wingM.color.set(col).lerp(WHITE,.18);const m=heroArm(col,h.pat);h.root.traverse(o=>{if(o.userData.mk==='m')o.material=m})}
/* лечение: крышка ядра откидывается — машина пьёт */
function heroExtra(h,s,dt){if(s.alive&&s.hp>h.hpP+.5)h.lidT=.7;h.hpP=s.hp;h.lidT=Math.max(0,h.lidT-dt);h.J.lid.rotation.x+=((h.lidT>0||h.lidOpen?-1.9:0)-h.J.lid.rotation.x)*Math.min(1,dt*(h.lidT>0?16:9));if(h.J.halo)h.J.halo.position.y=.34+Math.sin(h.t*2)*.012}
/* ---------- рука от первого лица */
function castFist(){const N={};BM_M.fist.traverse(o=>{const n=o.userData.n;if(n&&!N[n])N[n]=o});if(!N.arm||fist.userData.f2)return;fist.userData.f2=1;fist.traverse(o=>{if(o.isMesh){o.userData.f1=1;if(!o.userData.om){o.userData.om=o.material;o.userData.ov=o.visible}}});
 const put=(n,par)=>{const nd=N[n];if(!nd)return;const w=new THREE.Group();w.scale.setScalar(1/20);par.add(w);const mk=o=>{const m=new THREE.Mesh(o.geometry,/^glowv/.test(o.material.name||'')?bmGlv():o.material);m.userData.f2=1;m.renderOrder=1;m.frustumCulled=false;w.add(m)};if(nd.isMesh)mk(nd);for(const c of nd.children)if(c.isMesh)mk(c)};
 put('arm',fist);const hand=fist.children.find(o=>o.isGroup&&o.children.length>4&&o.scale.x>1.5);if(hand)put('hand',hand);fingerJoints.forEach(js=>js.forEach((j,k)=>put('s'+k,j)));thumbJoints.forEach((j,k)=>put('t'+k,j));fpSkinOn=null}
/* ---------- Карамельная Царица */
function queenMat(mm,src,U){const k=mm(0xffffff,{});k.copy(src);k.envMap=ENV;k.envMapIntensity=.75;k.onBeforeCompile=s=>{for(const n in U)s.uniforms[n]=U[n];s.uniforms.bmT=BM_U;
  s.vertexShader='uniform float bmT;varying vec3 vQ;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed*=1.+.011*sin(bmT*2.1+position.y*1.7+atan(position.x,position.z+.001)*4.);vQ=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='uniform vec3 qT,qC;uniform float qR,qG,bmT;varying vec3 vQ;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat qd=distance(vQ,qC)+.25*sin(vQ.x*5.+vQ.y*7.)*sin(vQ.z*6.),qk=smoothstep(qR,qR-.35,qd),ql=dot(diffuseColor.rgb,vec3(.4,.5,.1));diffuseColor.rgb=mix(diffuseColor.rgb*qT,vec3(.74,.71,.70)+(ql-.28)*.55,qk);')
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.75,qk);').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*qG*(1.-qk);totalEmissiveRadiance+=vec3(1.,.62,.72)*smoothstep(.45,0.,abs(qd-qR))*step(.05,qR)*1.2;')};k.customProgramCacheKey=()=>'queen2';return k}
function queenBuild2(g,mm){const src=BM_M.queen.clone(true),N={},U={qT:{value:new THREE.Color(1,1,1)},qC:{value:new V3()},qR:{value:0},qG:{value:.2}},cache=new Map();src.traverse(o=>{const n=o.userData.n;if(n&&!N[n]){N[n]=o;o.userData.p0=o.position.clone()}});
 const own=o=>{for(let p=o;p;p=p.parent)if(p.userData.n&&N[p.userData.n]===p)return p.userData.n;return''},eyeM=bmGlv().clone(),heartM=bmGlv().clone(),glv=bmGlv().clone();
 src.traverse(o=>{if(!o.isMesh)return;if(/^glowv/.test(o.material.name||'')){const w=own(o);o.material=/^eye/.test(w)?eyeM:w==='heart'?heartM:glv}else{if(!cache.has(o.material))cache.set(o.material,queenMat(mm,o.material,U));o.material=cache.get(o.material);o.castShadow=true}});
 g.add(src);const glow=new THREE.Sprite(new THREE.SpriteMaterial({map:softTex('rgba(255,210,130,1)','rgba(255,120,30,0)'),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));glow.scale.set(3.4,3.4,1);glow.position.set(0,6.9,1.9);g.add(glow);
 const arms=[];for(const s of[1,-1]){const k=s>0?'L':'R',sh=N['arm'+k],el=N['fore'+k],hand=N['hand'+k];arms.unshift({sh,el,hand,s,f:[0,1,2,3,4].map(i=>N['f'+i+k])})}
 for(const n of['eyeB','mouB'])N[n].visible=false;for(const n of['rage','rcr'])N[n].scale.setScalar(.001);
 const hs=[];for(let i=0;N['hair'+i];i++)hs.push(N['hair'+i]);g.userData.q={arms,head:N.head,hg:N.heart,heart:N.heart,glow,heartM,hairs:[],v2:1,N,U,src,hs,rg:0,mo:0,cu:.2,glv};return eyeM}
/* позы и живость: оборки, пряди, пальцы, лица, кристаллы ярости, цвет по состоянию */
function queenAnim2(e,q,dt,a,t){const N=q.N,e_=r=>1-Math.exp(-r*dt),ph2=e.hp<(e.maxHp||1)*.5,sug=a===10,str=a===7||drainT>0,mouth=(a===1||a===2||a===4||a===6||a===9||a===8||e.scream>0)&&!(e.mute),rage=ph2&&!sug;
 e.scream=Math.max(0,(e.scream||0)-dt);N.eyeA.visible=!(rage||mouth);N.eyeB.visible=rage||mouth;N.mouA.visible=!mouth;N.mouB.visible=mouth;if(mouth){const k=1+.06*Math.sin(t*31);N.mouB.scale.set(k,1+.10*Math.sin(t*23),k)}
 q.rg+=((rage?1:0)-q.rg)*e_(rage?5:9);const rk=Math.max(.001,q.rg*(1+.06*Math.sin(t*7)));N.rage.scale.set(rk,rk,rk);N.rcr.scale.set(rk,rk,rk);
 const sp=a===8?3.4:a===2||a===3?1.4:.16;q.rs=(q.rs||0)+(sp-(q.rs||0))*e_(3);['ruf0','ruf1','ruf2'].forEach((n,i)=>{const o=N[n];o.rotation.y+=dt*q.rs*(i%2?-1:1);const k=1+.022*Math.sin(t*1.9+i*1.7);o.scale.set(k,1+.10*Math.sin(t*2.3+i*2.1),k)});
 N.mantle.rotation.x=.03*Math.sin(t*1.1)+(a===3?-.12:a===2?.10:0);N.mantle.rotation.z=.025*Math.sin(t*.8);N.torso.rotation.y=.05*Math.sin(t*.9);N.torso.scale.y=1+.012*Math.sin(t*1.8);
 q.hs.forEach((o,i)=>{o.rotation.x=.05*Math.sin(t*1.4+i*.9)+(a===2?-.12:0);o.rotation.z=.06*Math.sin(t*1.2+i*1.3)});N.hairB.rotation.x=.05*Math.sin(t*1.3);N.fan.scale.setScalar(1+.02*Math.sin(t*1.6)+q.rg*.12);N.fan.rotation.x=-.06*q.rg;
 for(let i=0;i<4;i++){const j=N['jel'+i];if(!j)continue;const k=1+.07*Math.sin(t*2.6+i*1.9);j.scale.set(k,2-k,k)}
 const cu=a===4?-.05:a===1||a===9?.15:a===2?-.1:a===3?.75:a===7?1.05:sug?.5:.28;q.cu+=(cu-q.cu)*e_(9);for(const A of q.arms)A.f.forEach((f,i)=>{if(!f)return;const w=.07*Math.sin(t*2.2+i*.8+A.s);if(i<4)f.rotation.z=-A.s*(q.cu*.75+w);else f.rotation.x=-(q.cu*.5+w)});
 const bt=Math.pow(Math.abs(Math.sin(t*(str||sug?4.6:ph2?3.4:2.2))),8),k=1+.10*bt;q.heart.scale.set(k,k,k);q.heart.rotation.y=0;q.glow.position.set(0,6.9,1.9);q.glow.material.opacity=(sug?.25:.5)+.45*bt;{const c=.85+.25*bt;q.heartM.color.setRGB(c,c*(ph2?.85:1),c*(ph2?.8:1))}
 const tg=sug?_qt2.setRGB(.82,.74,.68):str?_qt2.setRGB(.62,.56,.5):ph2?_qt2.setRGB(1.15,.86,.72):_qt2.setRGB(1,1,1);q.U.qT.value.lerp(tg,e_(3));if(!sug)q.U.qG.value+=((str?.04:ph2?.42+.1*bt:.2)-q.U.qG.value)*e_(3)}
const _qt2=new THREE.Color();
/* ---------- сахарные осколки */
let QSH=null;
function shards(list,hex){if(!QSH){const im=new THREE.InstancedMesh(new THREE.TetrahedronGeometry(.16),new THREE.MeshStandardMaterial({color:0xffffff,roughness:.55,envMap:ENV,envMapIntensity:.7,emissive:0x2a1c18}),220);im.frustumCulled=false;im.castShadow=true;im.count=0;QSH={im,p:[],o:new THREE.Object3D(),c:new THREE.Color()}}
 for(const s of list){if(QSH.p.length>=220)QSH.p.shift();QSH.p.push(Object.assign({r:new V3(rnd(0,6),rnd(0,6),0),w:new V3(rnd(-9,9),rnd(-9,9),rnd(-9,9)),s:rnd(.5,1.7),t:rnd(1.8,3.4),c:hex},s))}if(QSH.im.parent!==scene)scene.add(QSH.im)}
function castFrame(dt){if(!QSH||!QSH.p.length){if(QSH)QSH.im.count=0;return}const {im,o,c}=QSH;QSH.p=QSH.p.filter(p=>(p.t-=dt)>0);im.count=QSH.p.length;QSH.p.forEach((p,i)=>{p.v.y-=17*dt;p.p.addScaledVector(p.v,dt);p.r.addScaledVector(p.w,dt);if(p.p.y<p.y+.07&&p.v.y<0){p.p.y=p.y+.07;p.v.y*=-.34;p.v.x*=.6;p.v.z*=.6;p.w.multiplyScalar(.4)}o.position.copy(p.p);o.rotation.set(p.r.x,p.r.y,p.r.z);o.scale.setScalar(p.s*Math.min(1,p.t*2));o.updateMatrix();im.setMatrixAt(i,o.matrix);im.setColorAt(i,c.setHex(p.c||0xf4ece0))});im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true}
/* Царица рассыпается в сахар: крупные узлы отлетают, остальное — осколками */
function queenShatter(e){const q=e.g.userData.q;if(!q||!q.v2||q.sh)return false;q.sh=1;e.g.updateMatrixWorld(true);const s=e.g.scale.x,y=groundAt(e.pos.x,e.pos.z,e.pos.y+1);
 for(const n of['crown','head','foreL','foreR','armL','armR','slvL','slvR']){const o=q.N[n];if(!o)continue;const w=o.getWorldPosition(new V3()).sub(e.pos),d=new V3(w.x+rnd(-.3,.3),0,w.z+rnd(-.3,.3)).normalize().multiplyScalar(rnd(2,5)*(.5+s));d.y=rnd(3,7);bmPiece(o,e,d,n==='crown'?3:7,n==='crown'?6:2.2)}
 const L=[];for(let i=0;i<130;i++){const h=Math.random(),a=Math.random()*6.28,r=s*(h<.5?6.2-h*9:1.7)*Math.sqrt(Math.random()),p=new V3(e.pos.x+Math.sin(a)*r,e.pos.y+h*9.5*s,e.pos.z+Math.cos(a)*r);L.push({p,v:new V3(Math.sin(a)*rnd(1,6),rnd(1,8),Math.cos(a)*rnd(1,6)),y})}shards(L,0xf6efe4);
 for(const n of['gown','mantle','torso','rage'])if(q.N[n])q.N[n].visible=false;q.glow.visible=false;return true}
