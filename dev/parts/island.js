/* ================= УРОВЕНЬ 4: ОСТРОВ ПЕПСШТЕЙНА — летний полдень =================
   Здесь рельеф, море, причал, ворота, живность и заставка. Постройки, зелень и механики — l4.js (карта l4_map.json), вода и небо — isle_water.js. */
let L4=null;
/* ---------- сборка уровня ---------- */
function buildL4(){L4={t:0,intro:{t:0},M:null,birds:[],flames:[],smokes:[],flags:[],boats:[]};L4.M=isleMats();const M=L4.M;
 scene.background=new THREE.Color(0xa8d6f6);scene.fog=new THREE.Fog(0xc2e4fa,90,330);mapB={x0:-80,x1:80,z0:-200,z1:170};
 const sun=new V3(-.42,.78,.46).normalize();L4.sun=sun;
 const hemi=new THREE.HemisphereLight(0xd2e8ff,0xb8a078,.5),dl=shadowLight(new THREE.DirectionalLight(0xfff2dc,.9),46,150);addLights([hemi,dl]);followSun(dl,sun.x*80,sun.y*80,sun.z*80);
 L4.sky=isleSky(sun);
 buildTerrain();
 // море
 const seaM=new THREE.ShaderMaterial({uniforms:{uT:{value:0},uSun:{value:sun},uFog:{value:new THREE.Color(0xc2e4fa)},uFn:{value:90},uFf:{value:330},uDep:{value:L4.depthTex},uTG:{value:new THREE.Vector4(TG.x0,TG.z0,(TG.nx-1)*TG.c,(TG.nz-1)*TG.c)}},
  vertexShader:SEA4_VS,fragmentShader:SEA4_FS,transparent:true,depthWrite:false,side:THREE.DoubleSide});
 const sea=new THREE.Mesh(new THREE.PlaneGeometry(700,700,280,280).rotateX(-Math.PI/2),seaM);sea.position.set(0,SEA4_Y,-20);sea.frustumCulled=false;sea.renderOrder=1;sea.userData.dyn=1;mapGroup.add(sea);L4.seaM=seaM;
 buildPier();
 isleGate(addDoor(0,1.25,-1,6,3.4,false,M.plank,'sink'),{posts:false,lt:1.25,pd:.9,lm:M.plank,lx:3.1,lz:.66,sill:4});
 isleGate(addDoor(0,4,-50.9,6,2.6,false,M.dwood,'slide'),{pw:.8,pd:.9,lt:.8,pm:M.stucco,cap:1,sign:'ВИЛЛА',sw:3,signBack:1});
 isleGate(addDoor(0,9,-103.4,6,3.2,false,M.dwood,'slide'),{pw:3.65,pd:1.2,lt:1.1,pm:M.stone,cap:1,sign:'ХРАМ ПЕПСШТЕЙНА',sw:5.2,sbg:'#1f3f8a',signBack:1});
 isleGate(addDoor(0,9.5,-138.7,6,4.2,false,M.gold,'sink'),{pw:.9,pd:1.2,lt:.8,pm:M.stone,cap:1,sill:4.8,sm:M.stone,bm:M.dark});
 l4Build();buildSeaLife();buildLife();
 // машина Альтушки для заставки
 L4.car=buildMoneyCar();mapGroup.add(L4.car);L4.car.userData.dynamic=1;
 {const G=buildGirl(ALT_O);L4.car.userData.seat.add(G.g);G.g.position.set(0,-.93*1.3+.15,0);L4.girl=G}
 resetL4();
 mapAnims.push(dt=>{const t=lvT;if(typeof bloomPass!=='undefined'&&bloomPass){bloomPass.threshold=.965;bloomPass.strength=.36}seaM.uniforms.uT.value=t;L4.sky.material.uniforms.uT.value=t;L4.sky.position.copy(camera.position);WIND.uWT.value=t;if(L4.terrMat.userData.U)L4.terrMat.userData.U.uT.value=t;
  for(const b of L4.boats){b.g.position.y=sea4H(b.x,b.z,t)-.15;b.g.rotation.set(Math.sin(t*1.3+b.x)*.04,b.ry,Math.sin(t*1.1+b.z)*.05)}
  if(L4.yacht){L4.yacht.position.y=SEA4_Y+Math.sin(t*.35)*.15;L4.yacht.rotation.z=Math.sin(t*.4)*.012}
  if(L4.speed){const s=L4.speed,a=t*.09;s.g.position.set(70+Math.cos(a)*45,sea4H(0,0,t)-.1,30+Math.sin(a)*35);s.g.rotation.y=-a+Math.PI;s.g.rotation.x=-.06;if(Math.random()<dt*25)puff(new V3(s.g.position.x-Math.sin(s.g.rotation.y)*-3.4,SEA4_Y+.1,s.g.position.z-Math.cos(s.g.rotation.y)*-3.4),2,0xffffff,2.5,.9,6)}
  if(state==='play'){for(const s of L4.smokes)if(Math.random()<dt*(s.f?8:5))puff(s.p.clone().add(new V3(rnd(-s.r,s.r)*.5,0,rnd(-s.r,s.r)*.5)),1,s.c,.8,2.4,-1.6);
   if(L4.mist&&Math.random()<dt*9)puff(L4.mist.p.clone().add(new V3(rnd(-1.2,1.2),0,rnd(-1.6,1.6))),1,0xf4fbff,1.2,1.1,-.8);
   if(L4.fountain&&Math.random()<dt*30){const a=rnd(0,6.28);puff(L4.fountain.p.clone().add(new V3(Math.cos(a)*.1,0,Math.sin(a)*.1)),1,0xe8f8ff,2.4,.9,9)}}
  updLife(dt,t)});
 for(let i=0;i<5;i++)addBeacon(i)}
/* ---------- заставка: Альтушка довозит героя и уплывает (каждый запуск уровня) ---------- */
function resetL4(){if(!L4||!L4.car)return;l4Reset();L4.intro={t:0};const car=L4.car;car.visible=true;car.position.set(4.9,SEA4_Y-.2,150);car.rotation.set(0,0,0);car.userData.v=30;
 if(L4.girl){girlPose(L4.girl,'ride',1);setFace(L4.girl,'smirk')}}
function updL4(dt){if(!L4)return;if(typeof updKmarks==='function')updKmarks(dt);const I=L4.intro,car=L4.car,G=L4.girl;if(!car)return;I.t+=dt;const t=I.t;const S=story;
 if(G)girlPose(G,t<4.4||t>6?'ride':'rideTaunt',dt,{wind:new V3(0,0,car.userData.v||0)});
 if(t<4.2){const k=Math.min(1,t/4.2),e=1-Math.pow(1-k,3),z=150-(150-101.5)*e;car.position.set(4.9,sea4H(4.9,z,lvT)-.25,z);car.rotation.set(Math.sin(lvT*2)*.03,0,Math.sin(lvT*1.6)*.03);car.userData.v=(1-k)*30;
  if(Math.random()<dt*40){car.userData.inner.localToWorld(_hgv.set(rnd(-1,1),.2,-2.6));puff(_hgv,3,0xffffff,4,.7,8)}
  if(P.alive&&state==='play'&&S&&S.room<0&&!I.hop){car.updateMatrixWorld(true);car.userData.inner.localToWorld(_hgv.set(-.45,.25,-.35));P.pos.copy(_hgv);P.vel.set(0,0,0);P.grounded=true}
  if(t>.6&&!I.s1){I.s1=1;say(G,'ПРИЕХАЛИ. ОСТРОВ ПЕПСШТЕЙНА!',2.6)}}
 else if(!I.hop){I.hop=1;if(P.alive&&state==='play'&&S&&S.room<0){P.pos.set(.4,.7,95);P.vel.set(-1.5,5,-3)}say(G,'ДАЛЬШЕ САМ, НЕУДАЧНИК! ЦМОК!',3);setFace(G,'wink');sfx('throw');banner('ОСТРОВ ПЕПСШТЕЙНА')}
 else if(t>5.2&&car.visible){const k=t-5.2;car.rotation.y=-Math.min(Math.PI*.95,k*.9);const sp=Math.min(26,k*7);car.userData.v=sp;const fx=-Math.sin(car.rotation.y),fz=-Math.cos(car.rotation.y);car.position.x+=fx*sp*dt;car.position.z+=fz*sp*dt;car.position.y=sea4H(car.position.x,car.position.z,lvT)-.25;
  if(Math.random()<dt*60){car.userData.inner.localToWorld(_hgv.set(rnd(-1,1),.2,-2.6));puff(_hgv,3,0xffffff,5,.8,8)}if(k>12)car.visible=false}
 // глубокая вода: подводный вид, выносит обратно на берег
 const deep=TERR&&TERR.h(P.pos.x,P.pos.z)<SEA4_Y-1.4&&!(Math.abs(P.pos.x)<2.8&&P.pos.z>27&&P.pos.z<100&&P.pos.y>-.5);
 if(P.alive&&state==='play'&&deep&&P.pos.y<SEA4_Y-.2){L4.wetT=(L4.wetT||0)+dt;P.vel.y+=(sea4H(P.pos.x,P.pos.z,lvT)-1.3-P.pos.y)*14*dt;P.vel.multiplyScalar(1-Math.min(1,dt*3));if(L4.wetT>2.5){L4.wetT=0;P.pos.copy(S.cp).setY(S.cp.y+.05);P.vel.set(0,0,0);banner('ВЫНЕСЛО НА БЕРЕГ')}}else L4.wetT=0}
function clearL4(){if(typeof bloomPass!=='undefined'&&bloomPass){bloomPass.threshold=.93;bloomPass.strength=.42}L4=null;TERR=null}
LEVELS.push({id:'l4',n:4,name:'ОСТРОВ ПЕПСШТЕЙНА',sub:'Частный остров магната синей газировки. Пляж с канаткой, джунгли с домиками на деревьях, вилла с бассейном и полосатый храм на холме.',
 desc:'Альтушка высаживает тебя на причале. Пробейся через пляж, джунгли и виллу к храму с золотым куполом — там дремлет Пепсштейн, последний акционер. Канатки возят по воздуху, кокосы взрываются от пули.',boss:'Пепсштейн',diff:7,build:buildL4});   // маршрут, комнаты и волны — из карты (l4.js)
