/* ================= БАЗОВЫЕ ВРАГИ: модели из Blender (автомат VM-01, мятный дрон FROST-01, сахарный голем PRESS-09) =================
   ИИ прежний (updEnemies), здесь — загрузка, сборка, анимации, обломки. Пока модель не загрузилась, враг собран из примитивов.
   e.ac — код позы, его же получают клиенты кооператива. */
const BM_T={vend:{sc:1,eye:'glow1',e0:0xffcc33,g:{glow2:0xff3a20}},drone:{sc:1,eye:'glow2',e0:0xff2a3a,g:{glow1:0x2ff5dc}},golem:{sc:.93,eye:'glow2',e0:0xff2a3a,g:{glow1:0xff4a1c}},
 can:{sc:1,eye:'glow1',e0:0xffb13b,g:{glow2:0xff6a18}},jelly:{sc:1,eye:'glow1',e0:0xff2a3a,g:{}},keto:{sc:1,eye:'glow1',e0:0xffcc33,g:{glow2:0xb4ff4a}},banan:{sc:1,eye:'glow1',e0:0xff2a8a,g:{}},bambun:{sc:1,eye:'glow1',e0:0xffb020,g:{}}};
const BM_AN=/*BM_ANIMS*/;
const BM_M={};let BM_PCS=[];
function bmLoad(){if(!THREE.GLTFLoader)return;for(const k of[...Object.keys(BM_T),'shots','broker','ticker','collector','hero','queen','fist'])if(!BM_M[k]){BM_M[k]='load';ugModel('models/mob_'+k+'.json',gl=>{const sn=gl.scene,seen=new Set();
  sn.traverse(o=>{o.userData.n=o.userData.name||'';if(!o.isMesh)return;const n=o.material.name||'';if(/^glowv/.test(n)){o.material=bmGlv();return}if(/^glow/.test(n)||seen.has(o.material))return;if(/^syr/.test(n))o.material.depthWrite=true;if(k==='shots')bmSelf(o.material,.3,0);seen.add(o.material);const m=o.material;
   // игра рендерит в линейном цвете — цвет атласа как есть; вблизи чёткие пиксели, вдали мипы
   for(const t of[m.map,m.roughnessMap])if(t){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true;try{if(renderer.initTexture)renderer.initTexture(t)}catch(e){}}
   m.vertexColors=true;m.flatShading=false;m.side=THREE.FrontSide;m.envMap=ENV;m.envMapIntensity=.7});
  sn.updateMatrixWorld(true);BM_M[k]=sn;castOn(k)},undefined,()=>{BM_M[k]=null})}}
/* светящиеся вершины (без освещения); собственное свечение сиропа и колыхание краёв */
let BM_GV=null;const BM_U={value:0};
function bmGlv(){return BM_GV||(BM_GV=new THREE.MeshBasicMaterial({vertexColors:true,name:'glowv'}))}
function bmSelf(m,k,wob){m.onBeforeCompile=s=>{s.uniforms.bmT=BM_U;s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*'+k.toFixed(2)+';');
  if(wob)s.vertexShader='uniform float bmT;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed*=1.+.028*sin(bmT*4.6+position.y*4.+atan(position.x,position.z+.001)*3.);')};m.customProgramCacheKey=()=>'bmSelf'+k+wob}
const bmReady=k=>BM_M[k]&&BM_M[k]!=='load';
/* синие враги острова: красная краска атласа → синяя прямо в шейдере (без копий текстуры) */
function bmBlue(m){m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n{vec3 q=diffuseColor.rgb;float mn=min(q.g,q.b);if(q.r>=max(q.g,q.b)&&q.r>.12&&q.r-mn>.15&&q.g<q.r*.72)diffuseColor.rgb=vec3(q.b,q.g+(q.r-q.g)*.28,q.r);}')};m.customProgramCacheKey=()=>'bmBlue'}
/* собрать модель в группу врага; вернуть материал глаз или null, если модели ещё нет */
function bmBuild(type,g,mats){if(!bmReady(type))return null;const D=BM_T[type],blue=blueOn(type),src=BM_M[type].clone(true),cache=new Map(),gl={},X=g.userData.bm={type,N:{},blue,wk:Math.random()*9,t:Math.random()*9,pre:0,st:0};
 const eyes=gl[D.eye]=new THREE.MeshBasicMaterial({color:blue&&type!=='vend'?0x59b0ff:D.e0});
 src.traverse(o=>{if(!o.isMesh)return;const n=o.material.name||'',k=/^glow(1|2)/.exec(n);if(/^glowv/.test(n)){o.material=X.glv||(X.glv=bmGlv().clone());o.userData.bmNoSh=1}else if(k){const id='glow'+k[1];o.material=gl[id]||(gl[id]=new THREE.MeshBasicMaterial({color:blue?0x59b0ff:D.g[id]||0xffffff}));o.userData.bmNoSh=1}
  else{const wb=type==='jelly'&&/^(shell|lip|core|foam)/.test(o.userData.n||o.parent.userData.n||'')?1:0,ck=o.material.uuid+wb;let c=cache.get(ck);if(!c){c=o.material.clone();if(type==='jelly')bmSelf(c,.34,wb);else if(blue&&type!=='golem')bmBlue(c);cache.set(ck,c);mats.push(c)}if(/^decal/.test(n))o.userData.bmNoSh=1;o.material=c}});
 src.traverse(o=>{const n=o.userData.n;if(n&&!X.N[n]){X.N[n]=o;o.userData.p0=o.position.clone();o.userData.q0=o.quaternion.clone();o.userData.s0=1}});
 const root=new THREE.Group();root.scale.setScalar(D.sc);root.add(src);g.add(root);X.root=root;
 const u=g.userData;u.roll=u.can=u.j=u.keto=null;if(type==='bambun')u.bb={neck:X.N.head};if(type==='banan'){u.body=new THREE.Group();X.bow=1.2;g.add(bmLabel())}return eyes}
let BM_LAB=null;
function bmLabel(){if(!BM_LAB){const c=document.createElement('canvas');c.width=1024;c.height=128;const l=c.getContext('2d');l.font='italic 900 72px Georgia,serif';l.textAlign='center';l.lineWidth=10;l.strokeStyle='#1a1000';l.strokeText('МАКСИМИ БАНАНИНИ',512,88);l.fillStyle='#ffe135';l.fillText('МАКСИМИ БАНАНИНИ',512,88);BM_LAB=new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),depthTest:false,transparent:true})}
 const s=new THREE.Sprite(BM_LAB);s.scale.set(5.2,.65,1);s.position.y=4.3;return s}
/* модель догрузилась, а враг ещё из примитивов */
function bmSwap(e){const g=e.g,old=g.children.slice(),n=e.mats.length,em=bmBuild(e.type,g,e.mats);if(!em)return;for(const o of old)g.remove(o);e.mats.splice(0,n);e.eyes=em;g.userData.bm.bow=0;g.scale.y=1;g.traverse(o=>{if(o.isMesh)o.castShadow=true})}
const BM_EY=new THREE.Quaternion(),BM_UP=new V3(0,1,0);
function bmState(e,X){if(e.remote)return e.ac||0;let s=0;
 if(e.type==='vend')s=e.slip>0?6:e.stun>0?4:e.leaping?3:e.lw>0?2:e.wind>0?1:e.vw>0?5:0;
 else if(e.type==='drone'){if((X.cd||0)<.06&&e.cd>1)X.rec=.22;if((X.bn||0)>(e.bn||0))X.rec=.12;X.cd=e.cd;X.bn=e.bn||0;s=X.rec>0?3:e.bn>0?2:e.cd<.6?1:0}
 else if(e.type==='can')s=e.shk>0?1:e.rw>0?2:e.rush>0?3:0;
 else if(e.type==='jelly'){if((X.cd??9)<.06&&e.cd>1)X.rec=.25;X.cd=e.cd;s=e.dive>.85?1:e.dive>.35?2:e.dive>0?3:X.rec>0?5:e.cd<.5&&e.cd>-.1?4:0}
 else if(e.type==='keto'){const b=e.st==='air'?3:e.st==='crouch'||e.kw>0?2:e.kd>0?4:e.wind>0?1:0;if(X.ps===1&&b===0)X.pun=.28;if(X.ps===3&&b===0)X.land=.34;X.ps=b;s=b||(X.pun>0?5:X.land>0?6:0)}
 else if(e.type==='banan'){if((X.pt??9)<.06&&e.peelT>1)X.peel=.4;X.pt=e.peelT;if(X.ps===2&&!(e.tw>0)&&!(e.slip>0))X.thr=.3;X.ps=e.tw>0?2:0;s=e.spin>0?1:e.tw>0?2:X.thr>0?3:X.bow>0?6:X.peel>0?4:0;if(s===6){e.vel.x=e.vel.z=0}}
 else if(e.type==='bambun'){const t=e.stT||0,b=e.st==='swH'?(t<.55?1:7):e.st==='swV'?(t<.72?2:8):e.st==='spit'?3:e.st==='jump'?4:e.st==='stun'?5:0;if(X.ps===4&&b===0)X.land=.3;X.ps=b;s=b||(X.land>0?9:0)}
 else s=e.slip>0?6:e.wind>0?1:e.dashW>0?2:e.dashT>0?3:e.gw>0?4:e.tw>0?5:0;
 e.ac=s;return s}
function bmAnim(e,dt){let X=e.g.userData.bm;if(!X){if(bmReady(e.type)){bmSwap(e);X=e.g.userData.bm}if(!X){if(e.type==='drone'&&e.g.children[1])e.g.children[1].rotation.z+=dt*4;return}}
 if(!X.sh){X.sh=1;e.g.traverse(o=>{if(o.isMesh&&o.userData.bmNoSh)o.castShadow=false})}
 X.t+=dt;X.rec=Math.max(0,(X.rec||0)-dt);const s=bmState(e,X);if(s!==X.pre){bmEnter(e,X,X.pre,s);X.pre=s;X.st=0}X.st+=dt;
 let vx=e.vel.x,vz=e.vel.z;if(e.remote){const p=X.lp||(X.lp=e.pos.clone());X.vx=(X.vx||0)+((e.pos.x-p.x)/Math.max(dt,1e-3)-(X.vx||0))*Math.min(1,dt*8);X.vz=(X.vz||0)+((e.pos.z-p.z)/Math.max(dt,1e-3)-(X.vz||0))*Math.min(1,dt*8);p.copy(e.pos);vx=X.vx;vz=X.vz}
 const sp=Math.hypot(vx,vz),c=Math.cos(e.g.rotation.y),q=Math.sin(e.g.rotation.y);X.fw=vx*q+vz*c;X.sd=vx*c-vz*q;X.sp=sp;
 const N=X.N,L=(o,k,v,r=11)=>{if(o)o.rotation[k]+=(v-o.rotation[k])*Math.min(1,dt*r)},M=(o,k,v,r=11)=>{if(o){const b=o.userData.p0?o.userData.p0[k]:0;o.position[k]+=(b+v-o.position[k])*Math.min(1,dt*r)}};
 for(const k of['pun','slam','thr','land','bow','peel'])X[k]=Math.max(0,(X[k]||0)-dt);
 if(BM_AN[e.type])bmGen(e,X,N,s,dt);else (e.type==='vend'?bmVend:e.type==='drone'?bmDrone:bmGolem)(e,X,N,s,dt,L,M)}
/* переходы между позами */
function bmEnter(e,X,a,b){if(e.type==='vend'){if(a===1&&b!==4)X.pun=.28;if(b===4&&!X.noPanel&&X.N.panel){X.noPanel=1;bmPiece(X.N.panel,e,new V3(Math.sin(e.g.rotation.y)*4+rnd(-2,2),6,Math.cos(e.g.rotation.y)*4+rnd(-2,2)),9);sfx('ding',.25*sndV(e.pos.x,e.pos.y,e.pos.z))}}
 else if(e.type==='golem'){if((a===1||a===4)&&b!==6)X.slam=.5;if(a===5&&b!==6){X.thr=.4;X.bk=((X.bk||0)+1)%4;X.N['brick'+X.bk]&&(X.N['brick'+X.bk].userData.s0=0)}}}
/* ---------- автомат: ходит на кулаках, как горилла; цоколь подпрыгивает */
function bmVend(e,X,N,s,dt,L,M){const R=X.root,a=Math.min(1,X.sp/5);X.wk+=dt*(s===0?Math.min(11,2+X.sp*1.15):3);const w=Math.sin(X.wk),w2=Math.cos(X.wk),hop=Math.abs(w);
 if(!(e.lw>0)&&!e.remote&&e.g.scale.y!==1)e.g.scale.y=1;
 if(e.remote){const tx=s===3?1.5:s===4?1.3:0;e.g.rotation.x+=(tx-e.g.rotation.x)*Math.min(1,dt*9)}
 const th=e.g.rotation.x,lift=s===4?.74:s===3?.35:0;X.lift=(X.lift||0)+(lift-(X.lift||0))*Math.min(1,dt*10);const lf=X.lift*Math.max(0,Math.sin(th));
 let rx=.04+.17*a,rz=w2*.07*a,ry=0,y=hop*.13*a,al=w*.75*a-.06,ar=-w*.75*a-.06,fl=-.18-Math.max(0,w)*.5*a,fr=-.18-Math.max(0,-w)*.5*a,zl=.04,zr=-.04,hx=-.10*a+Math.sin(X.t*1.7)*.025,hy=Math.sin(X.t*1.1)*.05;
 if(X.pun>0){const k=1-X.pun/.28;rx=.30;ry=.34;ar=-1.75+k*.9;fr=-.05;al=.5;hx=-.15}
 if(s===1){rx=-.16;ry=-.42;ar=.95;fr=-1.25;al=-.35;hx=.16}
 else if(s===2){rx=-.24;al=ar=.85;fl=fr=-.7;zl=.2;zr=-.2;hx=.42;y=-.02}
 else if(s===3){rx=0;rz=Math.sin(X.t*30)*.02;al=ar=1.05;fl=fr=-.2;zl=.16;zr=-.16;hx=-.42}
 else if(s===4){const d=Math.max(0,1-X.st);rx=0;al=-1.15+Math.sin(X.t*13)*.12;ar=-1.0+Math.cos(X.t*11)*.12;fl=-.5;fr=-.35;zl=.55;zr=-.6;hx=-.12+Math.sin(X.t*22)*.05*d;hy=Math.sin(X.t*9)*.12}
 else if(s===5){rx=-.12;al=ar=-.3;zl=.45;zr=-.45;fl=fr=-.3;hx=-.12;y=Math.sin(X.t*50)*.015}
 else if(s===6){al=-1.6+Math.sin(X.t*16)*.6;ar=-1.6+Math.cos(X.t*15)*.6;zl=.7;zr=-.7;hy=Math.sin(X.t*14)*.3;rx=0}
 const k=s===1||s===3||X.pun>0?20:12;L(R,'x',rx,k);L(R,'y',ry,k);L(R,'z',rz,12);L(N.armL,'x',al,k);L(N.armR,'x',ar,k);L(N.armL,'z',zl);L(N.armR,'z',zr);L(N.foreL,'x',fl,k);L(N.foreR,'x',fr,k);L(N.head,'x',hx,k);L(N.head,'y',hy,8);
 X.y=(X.y||0)+(y-(X.y||0))*Math.min(1,dt*16);R.position.set(0,X.y+lf*Math.cos(th),-lf*Math.sin(th));
 if(N.cans){N.cans.position.y=N.cans.userData.p0.y+(s===4?.02:Math.abs(Math.sin(X.wk*2))*.025*a);N.cans.rotation.z=Math.sin(X.wk*1.5)*.04*a}
 if(N.fan)N.fan.rotation.z+=dt*(s===2||s===3?34:s===4?3:11);
 if(N.panel&&!X.noPanel)N.panel.rotation.x=Math.sin(X.wk*2)*.10*a;
 e.eyes.color.setHex(s===1||s===2||s===3?0xffffff:s===4?(Math.sin(X.t*26)>0?0xffcc33:0x4a3408):s===5?(Math.sin(X.t*40)>0?0xffffff:0x59b0ff):0xffcc33)}
/* ---------- дрон: крен по движению, бровь опускается при прицеливании, ствол выезжает */
function bmDrone(e,X,N,s,dt,L,M){const R=X.root,dx=P.pos.x-e.pos.x,dz=P.pos.z-e.pos.z,pt=Math.max(-.5,Math.min(.75,Math.atan2(e.pos.y-P.pos.y-1,Math.hypot(dx,dz)||1)));
 L(R,'x',pt*.7+X.fw*.025,6);L(R,'z',-X.sd*.05+Math.sin(X.t*2.1)*.04,6);M(R,'y',Math.sin(X.t*2.7+e.seed)*.06,6);
 L(N.brow,'x',s===3?-.30:s===2?.10:s===1?.24:.02+Math.sin(X.t*.9)*.03,s===3?26:9);M(N.brow,'y',s===1?-.03:0,10);
 M(N.barrel,'z',s===3?.18:s===2?.09:s===1?.05:0,s===3?34:9);L(N.eye,'y',s===0?Math.sin(X.t*1.4)*.16:0,8);if(N.eye)N.eye.rotation.z+=dt*(s?5:.6);
 X.rs=(X.rs||4)+((s===2||s===3?15:s===1?9:4)-(X.rs||4))*Math.min(1,dt*6);X.spin=(X.spin||0)+dt*X.rs*.5;if(N.ring)N.ring.quaternion.copy(N.ring.userData.q0).multiply(BM_EY.setFromAxisAngle(BM_UP,X.spin));
 for(let i=0;i<3;i++){const t=N['thr'+i];if(!t)continue;L(t,'x',-X.fw*.03,6);L(t,'z',X.sd*.04,6);t.scale.y=1+Math.sin(X.t*38+i*2)*.09+Math.min(.35,X.sp*.03)}
 const b=X.blue?0x59b0ff:0xff2a3a;e.eyes.color.setHex(s===3?0xffffff:s===2||s===1?(Math.sin(X.t*34)>0?0xffffff:b):b)}
/* ---------- голем: тяжёлый шаг, замах молотом, рывок плечом, брикет из магазина */
function bmGolem(e,X,N,s,dt,L,M){const a=Math.min(1,X.sp/3.2),run=s===3;X.wk+=dt*(run?17:1.4+X.sp*1.05);const w=Math.sin(X.wk),w2=Math.cos(X.wk);
 let tx=.06+.08*a,ty=w*.10*a,tz=w2*.035*a,hy=-Math.abs(w2)*.10*a,hx=0,hh=Math.sin(X.t*.8)*.12,al=.10-w*.35*a,ar=-.02+w*.10*a,ah=-.12,sh=w*.10*a,zl=.06,ll=-w*.48*a,lr=w*.48*a,kl=Math.max(0,w2)*.55*a,kr=Math.max(0,-w2)*.55*a,k=9;
 if(X.slam>0){tx=.52;al=-.85;ar=-.35;sh=-.55;ah=-.05;hx=-.3;hy=-.16;ll=-.25;lr=.1;kl=.3;kr=.2;k=24}
 else if(X.thr>0){tx=.22;ty=-.35;al=-.8;ah=-.1;zl=.1;k=20}
 if(s===1){const q=Math.min(1,X.st/.6);tx=.06-.32*q;al=-2.35*q;ah=-.7*q;sh=-.95*q;ar=-.75*q;hx=.18*q;ty=-.12*q;zl=.16;k=10;if(q===1)hy+=Math.sin(X.t*46)*.015}
 else if(s===2){tx=.46;ty=.52;hx=-.36;hh=-.42;hy=-.20;sh=-.16;ar=-.35;al=.65;ah=-.5;ll=-.55;lr=.55;kl=.45;kr=.5;tz=Math.sin(X.t*44)*.015;k=8}
 else if(s===3){tx=.58;ty=.62;hx=-.42;hh=-.5;hy=-.14+Math.abs(w)*.08;sh=-.22;ar=-.5;al=.85;ah=-.5;ll=-w*.85;lr=w*.85;kl=Math.max(0,w2)*.9;kr=Math.max(0,-w2)*.9;k=16}
 else if(s===4){const q=Math.min(1,X.st/.7);tx=-.18*q;al=-1.2*q;zl=.9*q;sh=-.4*q;ar=-.6*q;lr=-.75*q;kr=.9*q;hy+=.05*q}
 else if(s===5){if(X.st<.24){al=-1.05;zl=-.42;ah=-1.15;tx=.14;ty=.22}else{al=-2.45;ah=-.65;zl=.12;tx=-.16;ty=.30}k=15}
 else if(s===6){al=-1.5+Math.sin(X.t*11)*.5;zl=.8;sh=-.5+Math.cos(X.t*10)*.3;tx=-.1;tz=Math.sin(X.t*9)*.14}
 L(N.torso,'x',tx,k);L(N.torso,'y',ty,k);L(N.torso,'z',tz,k);M(N.hips,'y',hy,k);L(N.head,'x',hx,k);L(N.head,'y',hh-ty*.6,6);L(N.armL,'x',al,k);L(N.armL,'z',zl,k);L(N.foreL,'x',ah,k);L(N.shR,'x',sh,k);L(N.armR,'x',ar,k);L(N.fistR,'x',s===1?-.35:X.slam>0?.2:-.05,k);
 L(N.thighL,'x',ll,k);L(N.thighR,'x',lr,k);L(N.shinL,'x',kl,k);L(N.shinR,'x',kr,k);L(N.footL,'x',-(ll+kl)*.6,k);L(N.footR,'x',-(lr+kr)*.6,k);
 for(let i=0;i<4;i++){const b=N['brick'+i];if(!b)continue;const u=b.userData;u.s0=Math.min(1,u.s0+dt*.45);b.visible=u.s0>.15;b.scale.setScalar(Math.max(.05,u.s0))}
 if(!e.remote||s){if(s===2&&Math.random()<dt*30)puff(new V3(e.pos.x+rnd(-1.4,1.4),e.pos.y+.2,e.pos.z+rnd(-1.4,1.4)),1,0xf3efe6,3,.5,-2)}
 const b=X.blue?0x59b0ff:0xff2a3a;e.eyes.color.setHex((s===1||s===2||s===4||s===5)&&Math.sin(X.t*30)>0?0xffffff:b)}
/* ---------- вторая пачка: позы из mob_anims.json (тот же расчёт, что в blender/mob_anim.py) */
const BM_CH={},BM_WV={s:a=>Math.sin(a),c:a=>Math.cos(a),a:a=>Math.abs(Math.sin(a)),p:a=>Math.max(0,Math.sin(a)),n:a=>Math.max(0,-Math.cos(a))},BM_D=Math.PI/180,BM_SP={keto:[9,3,.8],banan:[8,3,.6],bambun:[7,2.5,.85],jelly:[4,1,0],can:[10,1,0]},BM_TAZ=[20,78,140,196,254,318],BM_PAZ=[-52,52,180],BM_E=new THREE.Euler(),BM_Q=new THREE.Quaternion(),BM_AX=new V3();
function bmSplit(ch){if(!ch.includes('*'))return[[ch,0,1]];const[n,a]=ch.split('.');return[[n.replace('*','L')+'.'+a,0,1],[n.replace('*','R')+'.'+a,Math.PI,'yzX'.includes(a)?-1:1]]}
function bmComp(type){const A=BM_AN[type],all={},st={};for(const k in A){const S=A[k],o=st[k]={w:S.w,k:S.k||12,c:[],key:null};
  for(const ch in S.c||{}){const d=S.c[ch];for(const[n,ph,sg]of bmSplit(ch)){o.c.push([n,d,ph,sg]);all[n]=1}}
  if(S.key)o.key=S.key.map(([t,m])=>{const q={};for(const ch in m)for(const[n,,sg]of bmSplit(ch)){q[n]=m[ch]*sg;all[n]=1}return[t,q]})}
 const nodes={};for(const n in all){const[a,x]=n.split('.');(nodes[a]=nodes[a]||[]).push([x,n])}
 return BM_CH[type]={st,all:Object.keys(all).map(n=>[n,/\.(S|sx|sy|sz)$/.test(n)?1:0]),nodes}}
function bmGen(e,X,N,s,dt){const C=BM_CH[e.type]||bmComp(e.type),S=C.st[s]||C.st[0],V=BM_SP[e.type],amp=Math.min(1,X.sp/V[0]),R=X.root,c=X.c||(X.c={}),T_=X.tg||(X.tg={});X.wk+=dt*(V[1]+X.sp*V[2]);
 for(const[n,d]of C.all)T_[n]=d;
 for(const[n,d,ph,sg]of S.c){const b=d[0];let r=typeof b==='number'?b:b[0]+b[1]*amp;for(let i=1;i<d.length;i++){const w=d[i],m=w[3]===undefined?1:w[3];r+=w[1]*BM_WV[w[0]]((S.w?X.wk:X.t)*m+(w[2]||0)*BM_D+ph*m)*(S.w?amp:1)}T_[n]=r*sg}
 if(S.key){const K=S.key;let i=0;while(i<K.length-1&&X.st>K[i+1][0])i++;const a=K[i],b=K[Math.min(i+1,K.length-1)];let f=a===b?0:Math.max(0,Math.min(1,(X.st-a[0])/(b[0]-a[0])));f=f*f*(3-2*f);for(const n in a[1])T_[n]=a[1][n]+((b[1][n]||0)-a[1][n])*f;for(const n in b[1])if(!(n in a[1]))T_[n]=b[1][n]*f}
 const kk=Math.min(1,dt*S.k);for(const[n,d]of C.all){const v=c[n]===undefined?d:c[n];c[n]=v+(T_[n]-v)*kk}
 const G=(n,d)=>c[n]===undefined?d||0:c[n];
 for(const nm in C.nodes){if(nm==='T'||nm==='petal')continue;const o=nm==='root'?R:N[nm];if(!o)continue;let x=0,y=0,z=0,px=0,py=0,pz=0,S_=1,sx=1,sy=1;for(const[a,n]of C.nodes[nm]){const v=c[n];if(a==='x')x=v;else if(a==='y')y=v;else if(a==='z')z=v;else if(a==='X')px=v;else if(a==='Y')py=v;else if(a==='Z')pz=v;else if(a==='S')S_=v;else if(a==='sx')sx=v;else if(a==='sy')sy=v}
  const u=o.userData,spin=e.type==='can'&&nm==='spin';
  if(spin){if(s===0)X.roll=(X.roll||0)+X.sp/.58*dt;else{const r=X.roll||0;X.roll=r+(Math.round(r/6.28318)*6.28318-r)*Math.min(1,dt*14)}X.lay=X.lay===undefined?90:X.lay;X.lay+=((s===0?90:0)-X.lay)*Math.min(1,dt*14);py-=.06*X.lay/90;BM_E.set(X.roll+x*BM_D,y*BM_D,(X.lay+z)*BM_D,'XZY')}
  else BM_E.set(x*BM_D,y*BM_D,z*BM_D,'XYZ');
  if(nm==='root')o.quaternion.setFromEuler(BM_E);else o.quaternion.copy(u.q0).multiply(BM_Q.setFromEuler(BM_E));
  const p=u.p0;o.position.set((p?p.x:0)+px,(p?p.y:0)+py,(p?p.z:0)+pz);o.scale.set(S_*sx,S_*sy,S_*sx)}
 const b0=BM_T[e.type].e0;
 if(e.type==='can'){for(let i=0;i<3;i++)if(N['petal'+i]){const a=BM_PAZ[i]*BM_D;N['petal'+i].quaternion.setFromAxisAngle(BM_AX.set(Math.cos(a),0,-Math.sin(a)),G('petal.o')*BM_D)}
  e.eyes.color.setHex((s===1&&X.st>.4||s===2)&&Math.sin(X.t*44)>0?0xffffff:X.blue?0x59b0ff:b0);
  if(s===3&&Math.random()<dt*50)puff(new V3(e.pos.x-X.fw*Math.sin(e.g.rotation.y)*.03,e.pos.y+.7,e.pos.z-X.fw*Math.cos(e.g.rotation.y)*.03),2,0xff8a2a,3,.35);
  if(s===1&&Math.random()<dt*26){const y=e.g.rotation.y,q=Math.random()<.5?1:-1;puff(new V3(e.pos.x+Math.cos(y)*q*.7,e.pos.y+.7,e.pos.z-Math.sin(y)*q*.7),1,0xffb13b,3,.35)}}
 else if(e.type==='jelly'){for(let j=0;j<6;j++)for(let L=0;L<3;L++){const o=N['t'+j+['','b','c'][L]];if(!o)continue;const a=BM_TAZ[j]*BM_D;o.quaternion.setFromAxisAngle(BM_AX.set(Math.cos(a),0,-Math.sin(a)),(G(L?'T.curl':'T.splay')+G('T.wave')*Math.sin(X.t*3.2-L*.9+j*1.3)*(.6+.25*L))*BM_D)}
  if(N.eye&&s!==0){}else if(N.eye){const p=Math.atan2(e.pos.y+.4-P.pos.y-1,Math.hypot(P.pos.x-e.pos.x,P.pos.z-e.pos.z)||1);N.eye.rotateX(Math.max(-.2,Math.min(.35,p)))}
  if(X.glv)X.glv.color.setHex(s===1&&Math.sin(X.t*40)>0?0xffc8a0:0xffffff)}
 else if(e.type==='banan'){X.sy=X.sy||0;if(s===1)X.sy+=dt*28;else{X.sy+=(Math.round(X.sy/6.28318)*6.28318-X.sy)*Math.min(1,dt*12)}R.rotation.set(R.rotation.x,X.sy,R.rotation.z);if(s===1&&Math.random()<dt*40)puff(new V3(e.pos.x+rnd(-1.4,1.4),e.pos.y+1.5,e.pos.z+rnd(-1.4,1.4)),1,0xff2da6,2,.3);e.eyes.color.setHex((s===2||s===1)&&Math.sin(X.t*34)>0?0xffffff:b0)}
 else if(e.type==='keto')e.eyes.color.setHex(s===1||s===2?0xffffff:b0);
 else e.eyes.color.setHex((s===1||s===2)&&Math.sin(X.t*30)>0?0xffffff:b0)}
/* ---------- снаряды: вид узнаём по типу, цвету и радиусу; сам шар невидим, модель — его потомок */
let BM_SG=null;
function bmSkin(p){if(p.dhead||p.kind==='dcorpse')return null;if(p.kind==='shell')return'shell';if(p.kind==='bullet')return'bullet';if(p.kind==='blob')return'clot';if(p.kind==='bomb')return p.r>.5?'caramel':'bottle';if(p.kind!=='orb'||!p.m.material||!p.m.material.color)return null;
 const h=p.m.material.color.getHex(),r=p.r;return h===0x5fe0c8?'mint':h===BLUE?(r<.25?'needle':'can'):h===0xf3efe6?'brick':h===0xffe135?'banana':h===0xe8a420?'beer':h===0xff9a4d?'cap':h===0xffd060?'seal':h===0xff3a2a?'debt':h===EX_G?(r<.3?'candle':'bull'):h===EX_R?'bear':null}
function bmShots(dt){const M=BM_M.shots;if(!bmReady('shots'))return;for(const p of proj){if(p.dead)continue;
  if(p.sk===undefined){p.sk=null;const k=p.owner==='enemy'?bmSkin(p):null,src=k&&M.getObjectByName('s_'+k);if(src){const a=new THREE.Group(),o=src.clone(true);o.position.set(0,0,0);o.quaternion.identity();a.add(o);p.m.add(a);p.m.material.visible=false;p.sk={a,o,d:BM_AN.shots[k]||{},t:Math.random()*9,c:p.m.material.color.getHex()}}}
  const K=p.sk;if(!K)continue;K.t+=dt;
  if(p.owner!=='enemy'&&!K.g){K.g=1;if(!BM_SG){const q=M.getObjectByName('s_seal');let mp=null;q.traverse(o=>{if(o.isMesh&&o.material.map)mp=o.material.map});BM_SG=new THREE.MeshBasicMaterial({color:0xffc85a,map:mp,alphaTest:.5})}K.o.traverse(o=>{if(o.isMesh)o.material=BM_SG})}
  if(p.vel.lengthSq()>.01)K.a.lookAt(BM_AX.copy(p.m.position).add(p.vel));
  const w=K.d.spin,b=K.d.wob;if(w)K.o.rotation.set(w[0]*BM_D*K.t,w[1]*BM_D*K.t,w[2]*BM_D*K.t);if(b){const q=Math.sin(K.t*b[1])*b[0];K.o.scale.set(1+q,1+q*.6,1-q)}
  if(p.kind!=='bullet'&&!p.g&&Math.random()<dt*9)puff(p.m.position,1,K.c,1,.3,1)}}
/* ---------- обломки: узел модели отрывается и летит; голем тает в лужу карамели */
function bmPiece(o,e,v,av,life=1.9){if(BM_PCS.length>36)bmDrop(BM_PCS.shift());scene.attach(o);BM_PCS.push({o,v,r:new V3(rnd(-av,av),rnd(-av,av),rnd(-av,av)),t:life,y:groundAt(e.pos.x,e.pos.z,e.pos.y+.8)+.22,s:o.scale.x,m:curMap})}
function bmDrop(p){if(p.o.parent)p.o.parent.remove(p.o)}
function bmDie(e){const X=e.g.userData.bm;if(!X)return;e.mats.forEach(m=>m.emissive.setHex(0));e.g.updateMatrixWorld(true);
 if(e.type==='vend'){const N=X.N,sv=[N.head,N.armL,N.armR,N.cans,X.noPanel?null:N.panel];e.eyes.color.setHex(0x2a1c04);
  for(const o of sv)if(o){const q=o.getWorldPosition(new V3()).sub(e.pos),d=new V3(q.x,0,q.z).normalize().multiplyScalar(rnd(3,7));d.y=rnd(5,10);bmPiece(o,e,d,8)}
  if(N.body)bmPiece(N.body,e,new V3(rnd(-1.5,1.5),4,rnd(-1.5,1.5)),2.2)}
 else if(BM_AN[e.type]){for(const n of{can:['plateL','plateR','petal0','petal1','petal2','tab','jaw'],jelly:['eye','cap','sugar'],keto:['head','bottles','footL','footR','body'],banan:['jaw','head','drum','foreL','foreR','leg0','leg1','leg2','leg3','body'],bambun:['oar','head','foreL','foreR','hose0','shinL','shinR','torso']}[e.type]){const o=X.N[n];if(!o)continue;const q=o.getWorldPosition(new V3()).sub(e.pos),d=new V3(q.x+rnd(-.3,.3),0,q.z+rnd(-.3,.3)).normalize().multiplyScalar(rnd(3,7));d.y=rnd(4,9);bmPiece(o,e,d,n==='body'||n==='torso'?2:8)}}
 else if(e.type==='golem'){e.eyes.color.setHex(0x3a0a0a);scene.add(e.g);BM_PCS.push({o:e.g,melt:1,t:1.5,T:1.5,y0:e.pos.y,X,m:curMap})}}
function bmFrame(dt){BM_U.value+=dt;bmShots(dt);if(!BM_PCS.length)return;BM_PCS=BM_PCS.filter(p=>{p.t-=dt;if(p.t<=0||p.m!==curMap){bmDrop(p);return false}const o=p.o;
 if(p.melt){const k=1-p.t/p.T,q=k*k,N=p.X.N;o.scale.set(1+q*.45,Math.max(.04,1-q*.97),1+q*.45);for(const n of['armL','shR','head'])if(N[n])N[n].rotation.x+=((n==='head'?.6:-.4)-N[n].rotation.x)*Math.min(1,dt*4);
  if(Math.random()<dt*40)puff(new V3(o.position.x+rnd(-1.8,1.8),p.y0+.3+(1-q)*rnd(0,3),o.position.z+rnd(-1.8,1.8)),2,Math.random()<.6?0xa2541a:0xf3efe6,2,.7,10);return true}
 p.v.y-=24*dt;o.position.addScaledVector(p.v,dt);o.rotation.x+=p.r.x*dt;o.rotation.y+=p.r.y*dt;o.rotation.z+=p.r.z*dt;if(o.position.y<p.y&&p.v.y<0){o.position.y=p.y;p.v.y*=-.36;p.v.x*=.6;p.v.z*=.6;p.r.multiplyScalar(.5)}
 if(p.t<.4)o.scale.setScalar(Math.max(.01,p.s*p.t/.4));return true})}
