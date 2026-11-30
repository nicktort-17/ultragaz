/* ================= УРОВЕНЬ 5: ЧЁРНЫЙ ПОНЕДЕЛЬНИК — биржа под островом =================
   Механика «пол-график»: столбы-свечи пяти уровней (0…4, 2 — вровень с полом).
   удар в пол — столб вниз, соседи вверх с подбросом; парирование — памп под тобой; убийство — столб проседает;
   ниже нуля — маржин-колл (столб уходит в бездну на 5 с); гонг — график переворачивается.
   Столбами управляет хост, клиенты получают уровни через storyNet (exNet/exSync). */
var L5=null,EXM=null;
const EX_F=6,EX_D=1.8,EX_G=0x2bff84,EX_R=0xff2a3a,EX_A=0xffb52a,EX_CZ=-156,EX_PZ=-300;
const exTop=t=>EX_F+(t-2)*EX_D;
const exHost=()=>mode==='solo'||isHost;
function exNoise(dur,type,f,v,f2){if(ac&&!muted)try{nz(dur,type,f,v,f2)}catch(e){}}
function exTone(dur,type,f,f2,v){if(ac&&!muted)try{tone(dur,type,f,f2,v)}catch(e){}}
function exBell(v=1){exTone(1.8,'sine',196,188,.34*v);exTone(1.3,'sine',392,380,.2*v);exTone(.9,'triangle',587,560,.12*v);exTone(.25,'square',1200,700,.05*v)}

/* ---------- материалы: чёрный мрамор, золото, неон, бегущие строки ---------- */
function exMats(){if(EXM)return EXM;const E={envMap:ENV};
 let sd=7;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;
 const vein=(g,w,h,n,c,a)=>{g.lineCap='round';for(let i=0;i<n;i++){let x=R()*w,y=R()*h,an=R()*6.3;g.strokeStyle='rgba('+c+','+(a*(.35+R()*.65))+')';g.lineWidth=R()<.2?3:1;g.beginPath();g.moveTo(x,y);for(let k=0;k<9;k++){an+=(R()-.5)*1.5;x+=Math.cos(an)*(10+R()*30);y+=Math.sin(an)*(10+R()*30);g.lineTo(x,y)}g.stroke()}};
 const marble=tex(512,512,(g,w,h)=>{g.fillStyle='#15151c';g.fillRect(0,0,w,h);for(let i=0;i<40;i++){g.fillStyle='rgba(60,62,80,'+R()*.12+')';g.beginPath();g.ellipse(R()*w,R()*h,20+R()*90,8+R()*40,R()*3,0,7);g.fill()}
  vein(g,w,h,20,'205,170,100',.4);vein(g,w,h,16,'190,195,215',.22);g.strokeStyle='#06060a';g.lineWidth=5;for(let i=0;i<=w;i+=128){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.moveTo(0,i);g.lineTo(w,i);g.stroke()}
  g.strokeStyle='rgba(255,255,255,.07)';g.lineWidth=2;for(let i=4;i<=w;i+=128){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.moveTo(0,i);g.lineTo(w,i);g.stroke()}},1,1);
 const floor=tex(512,512,(g,w,h)=>{for(let y=0;y<4;y++)for(let x=0;x<4;x++){g.fillStyle=(x+y)%2?'#1c1c25':'#101017';g.fillRect(x*128,y*128,128,128)}vein(g,w,h,20,'200,180,130',.22);g.strokeStyle='#8a6420';g.lineWidth=4;for(let y=0;y<4;y++)for(let x=0;x<4;x++){g.save();g.translate(x*128+64,y*128+64);if((x+y)%2){g.rotate(Math.PI/4);g.strokeRect(-26,-26,52,52);g.fillStyle='#d8a038';g.fillRect(-6,-6,12,12)}g.restore()}
  g.strokeStyle='#050508';g.lineWidth=4;for(let i=0;i<=w;i+=128){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.moveTo(0,i);g.lineTo(w,i);g.stroke()}},1,1);
 const panel=tex(256,512,(g,w,h)=>{const gr=g.createLinearGradient(0,0,w,0);gr.addColorStop(0,'#0c0c12');gr.addColorStop(.5,'#20202b');gr.addColorStop(1,'#0c0c12');g.fillStyle=gr;g.fillRect(0,0,w,h);g.fillStyle='#08080c';for(let x=24;x<w-20;x+=26)g.fillRect(x,40,9,h-80);g.fillStyle='rgba(255,255,255,.07)';for(let x=33;x<w-20;x+=26)g.fillRect(x,40,2,h-80);
  g.fillStyle='#b27e26';g.fillRect(0,20,w,8);g.fillRect(0,h-28,w,8);g.fillRect(0,0,6,h);g.fillRect(w-6,0,6,h);g.fillStyle='#e8b850';g.fillRect(0,20,w,2);g.fillRect(0,h-28,w,2);
  for(const y of[14,h-14]){g.fillStyle='#e8b850';g.beginPath();g.moveTo(w/2-18,y);g.lineTo(w/2,y-12);g.lineTo(w/2+18,y);g.lineTo(w/2,y+12);g.fill()}},1,1);
 const ceil=tex(256,256,(g,w,h)=>{g.fillStyle='#0b0b10';g.fillRect(0,0,w,h);g.strokeStyle='#2e2415';g.lineWidth=10;g.strokeRect(5,5,w-10,h-10);g.strokeStyle='#6e501c';g.lineWidth=3;g.strokeRect(18,18,w-36,h-36);g.beginPath();g.moveTo(18,18);g.lineTo(w-18,h-18);g.moveTo(w-18,18);g.lineTo(18,h-18);g.stroke()},1,1);
 // бок столба: шкала высоты, 16 м → 1024 px, деление = один уровень
 const side=tex(128,1024,(g,w,h)=>{g.fillStyle='#14141b';g.fillRect(0,0,w,h);vein(g,w,h,14,'200,170,110',.2);g.fillStyle='#08080c';g.fillRect(0,0,8,h);g.fillRect(w-8,0,8,h);const st=1024/16*EX_D;for(let k=1;k<9;k++){const y=Math.round(k*st);g.fillStyle='#8a6420';g.fillRect(8,y-3,w-16,6);g.fillStyle='rgba(255,255,255,.06)';g.fillRect(8,y+3,w-16,3);g.font='900 34px "Russo One",Arial';g.textAlign='center';g.fillStyle='#4b3a1c';g.fillText('−'+k*10+'%',w/2,y+st*.62)}},1,1);
 const top=tex(256,256,(g,w,h)=>{g.fillStyle='#1a1a22';g.fillRect(0,0,w,h);vein(g,w,h,10,'200,170,110',.22);g.strokeStyle='rgba(255,255,255,.07)';g.lineWidth=2;for(let i=32;i<w;i+=32){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.moveTo(0,i);g.lineTo(w,i);g.stroke()}g.strokeStyle='#8a6420';g.lineWidth=5;g.strokeRect(22,22,w-44,h-44);g.fillStyle='#b27e26';for(const x of[22,w-22])for(const y of[22,h-22])g.fillRect(x-7,y-7,14,14)},1,1);
 const grid=tex(128,128,(g,w,h)=>{g.fillStyle='#050003';g.fillRect(0,0,w,h);g.strokeStyle='#ff2a3a';g.lineWidth=4;g.strokeRect(0,0,w,h);g.strokeStyle='rgba(255,42,58,.28)';g.lineWidth=2;g.beginPath();g.moveTo(w/2,0);g.lineTo(w/2,h);g.moveTo(0,h/2);g.lineTo(w,h/2);g.stroke()},1,1,true);
 const arrow=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');g.fillStyle='#fff';g.beginPath();g.moveTo(64,10);g.lineTo(118,70);g.lineTo(86,70);g.lineTo(86,118);g.lineTo(42,118);g.lineTo(42,70);g.lineTo(10,70);g.fill();return new THREE.CanvasTexture(c)})();
 ugtUse(marble,'exmar');ugtUse(floor,'exflo');ugtUse(ceil,'exceil');ugtUse(top,'extop');
 EXM={marble:M(0xffffff,{map:marble,roughness:.22,metalness:.25,...E,envMapIntensity:.55}),floor:M(0xffffff,{map:floor,roughness:.16,metalness:.2,...E,envMapIntensity:.6}),panel:M(0xffffff,{map:panel,roughness:.35,metalness:.35,...E,envMapIntensity:.45}),ceil:M(0xffffff,{map:ceil,roughness:.8}),
  gold:M(0xe0a040,{metalness:.9,roughness:.26,...E,envMapIntensity:1.1}),dgold:M(0x7a5420,{metalness:.85,roughness:.38,...E}),black:M(0x1c1638,{metalness:.5,roughness:.35,...E,envMapIntensity:.5}),steel:M(0x7d838c,{metalness:.85,roughness:.3,...E}),
  colS:M(0xffffff,{map:side,roughness:.3,metalness:.3,...E,envMapIntensity:.5}),colT:M(0xffffff,{map:top,roughness:.24,metalness:.25,...E,envMapIntensity:.55}),
  glass:new THREE.MeshStandardMaterial({color:0x9fd8c8,roughness:.04,metalness:.2,transparent:true,opacity:.16,...E,depthWrite:false,side:THREE.DoubleSide}),seal:new THREE.MeshStandardMaterial({color:0x6fe0a8,roughness:.05,metalness:.3,transparent:true,opacity:.34,...E,depthWrite:false}),
  neonG:new THREE.MeshBasicMaterial({color:EX_G}),neonR:new THREE.MeshBasicMaterial({color:EX_R}),neonA:new THREE.MeshBasicMaterial({color:EX_A}),grid:new THREE.MeshBasicMaterial({map:grid,color:0x9a2a34}),wood:M(0x6c2418,{roughness:.45,metalness:.1}),leather:M(0x9c1830,{roughness:.55}),arrow};
 return EXM}
/* экран с графиком: up — растёт (зелёный), иначе падает */
const EX_SC={};
function exScreenTex(k){if(EX_SC[k])return EX_SC[k];let sd=31+k*97;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;const up=k%2===0;
 return EX_SC[k]=tex(256,160,(g,w,h)=>{g.fillStyle='#04070a';g.fillRect(0,0,w,h);g.strokeStyle='rgba(90,130,120,.25)';g.lineWidth=1;for(let i=0;i<w;i+=32){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.stroke()}for(let i=0;i<h;i+=32){g.beginPath();g.moveTo(0,i);g.lineTo(w,i);g.stroke()}
  let y=up?h*.78:h*.24;for(let x=12;x<w-8;x+=16){const d=(up?-1:1)*(4+R()*9)+(R()-.5)*26,a=y,b=Math.max(18,Math.min(h-18,y+d));g.fillStyle=b<a?'#2bff84':'#ff2a3a';g.fillRect(x,Math.min(a,b),10,Math.max(4,Math.abs(a-b)));g.fillRect(x+4,Math.min(a,b)-7,2,Math.abs(a-b)+14);y=b}
  g.font='900 20px "Russo One",Arial';g.fillStyle=up?'#2bff84':'#ff2a3a';g.fillText(['ПЕП +12%','ГАЗ −38%','СИР +4%','ПИВ −66%','АНГ +400%','КОЛ −99%'][k%6],10,24)},1,1,true)}
/* бегущая строка */
const EX_LED={};
function exLedTex(txt){if(EX_LED[txt])return EX_LED[txt];const c=document.createElement('canvas');c.width=2048;c.height=64;const g=c.getContext('2d');g.fillStyle='#050507';g.fillRect(0,0,2048,64);g.noFit=true;g.font='46px "Russo One",Arial';g.textBaseline='middle';let x=12;while(x<2048){for(const p of txt.split('|')){g.fillStyle=/−|▼|ПРОДА|КРАХ/.test(p)?'#e0424c':/\+|▲|ПОКУП/.test(p)?'#2ad878':'#dca032';g.fillText(p,x,34);x+=g.measureText(p).width+64;if(x>2048)break}}
 
 const t=new THREE.CanvasTexture(c);t.wrapS=THREE.RepeatWrapping;t.anisotropy=MAXA;return EX_LED[txt]=t}
function exLed(x,y,z,ry,w,h,txt,sp=.03){const t=exLedTex(txt).clone();t.needsUpdate=true;t.repeat.set(w/(h*32),1);const m=deco(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:t}),x,y,z);m.rotation.y=ry;m.userData.dyn=1;m.castShadow=false;
 const f=deco(new THREE.BoxGeometry(w+.3,h+.3,.12),exMats().black,x-Math.sin(ry)*.08,y,z-Math.cos(ry)*.08);f.rotation.y=ry;f.userData.dyn=1;mapAnims.push(dt=>{t.offset.x=(t.offset.x+dt*sp)%1});return m}
function exScreen(x,y,z,ry,w,h,k){const m=deco(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:exScreenTex(k)}),x,y,z);m.rotation.y=ry;m.userData.noCast=true;return m}
/* слить коробки [x,y,z,w,h,d] в одну геометрию */
function exBoxes(L){const pos=[],nor=[];for(const [x,y,z,w,h,d] of L){const g=new THREE.BoxGeometry(w,h,d).toNonIndexed();g.translate(x,y,z);pos.push(...g.attributes.position.array);nor.push(...g.attributes.normal.array)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));return g}

/* ---------- столбы ---------- */
const EX_CG={};
function exCol(room,x,z,w,d,tier=2){const m=exMats(),H=16,key=w+'x'+d;
 if(!EX_CG[key]){const b=wbox(w-.08,H,d-.08,1);b.translate(0,-H/2,0);const uv=b.attributes.uv,dm=[d,d,w,w,w,w];for(let f=0;f<6;f++)for(let i=0;i<4;i++){const k=f*4+i;if(f===2||f===3)uv.setXY(k,(i%2)*w/4,(i<2?1:0)*d/4);else uv.setXY(k,(i%2)*dm[f]/4,i<2?1:0)}
  const t=.14,a=w/2-.06,c=d/2-.06,L=[[0,-.03,a-t/2,0,0,0]];L.length=0;for(const s of[-1,1]){L.push([0,-.05,s*(c-t/2),w-.1,.14,t],[s*(a-t/2),-.05,0,t,.14,d-.1]);for(const q of[-1,1])L.push([s*a,-5,q*c,.1,10,.1])}
  EX_CG[key]={b,e:exBoxes(L),a:new THREE.PlaneGeometry(Math.min(w,d)*.5,Math.min(w,d)*.5).rotateX(-Math.PI/2)}}
 const G=EX_CG[key],g=new THREE.Group(),y=exTop(tier);g.position.set(x,y,z);mapGroup.add(g);
 const body=new THREE.Mesh(G.b,[m.colS,m.colS,m.colT,m.colS,m.colS,m.colS]);g.add(body);level.push(body);
 const em=new THREE.MeshBasicMaterial({color:EX_A}),edge=new THREE.Mesh(G.e,em);g.add(edge);
 const am=new THREE.MeshBasicMaterial({map:m.arrow,color:EX_G,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}),ar=new THREE.Mesh(G.a,am);ar.position.y=.07;ar.visible=false;ar.renderOrder=3;g.add(ar);
 const box={min:new V3(x-w/2,y-H,z-d/2),max:new V3(x+w/2,y,z+d/2)};boxes.push(box);
 const c={i:L5.cols.length,room,x,z,w,d,H,g,body,em,ar,am,box,top:y,tier,t0:tier,sp:5,launch:0,warn:null,st:'',goneT:0,slT:0,nb:[]};L5.cols.push(c);return c}
function exLink(){for(const a of L5.cols)for(const b of L5.cols){if(a===b||a.room!==b.room)continue;const dx=Math.abs(a.x-b.x),dz=Math.abs(a.z-b.z),tx=Math.abs(dx-(a.w+b.w)/2)<.3,tz=Math.abs(dz-(a.d+b.d)/2)<.3;if((tx&&dz<.5)||(tz&&dx<.5))a.nb.push(b)}}
const exOn=(c,p,pad=0)=>Math.abs(p.x-c.x)<c.w/2+pad&&Math.abs(p.z-c.z)<c.d/2+pad;
function exColAt(x,z,y,tol=.8){if(!L5)return null;for(const c of L5.cols)if(c.st!=='gone'&&Math.abs(x-c.x)<c.w/2&&Math.abs(z-c.z)<c.d/2&&Math.abs(y-c.top)<tol)return c;return null}
function exWarn(c,d,k,t,o){if(c.st==='gone'||(c.warn&&c.warn.k==='margin'))return;if(k==='margin'&&c.min)return;if(k!=='margin'&&d===0)return;c.warn=Object.assign({d,k,t,m:t},o||{});if(k==='margin'){const v=sndV(c.x,c.top,c.z);if(v>.05)sfx('siren',.5*v)}}
function exApply(c,w){if(w.k==='margin'){c.st='gone';c.goneT=5;c.sp=15;c.launch=0;const v=sndV(c.x,c.top,c.z);if(v>.03){sfx('press',.8*v);shake=Math.max(shake,.25*v)}puff(new V3(c.x,c.top+.2,c.z),30,EX_R,8,.7,8);return}
 const nt=Math.max(c.min||-9,c.tier+w.d);if(nt<0){exWarn(c,0,'margin',1.5);return}c.tier=Math.min(4,nt);c.sp=w.sp||6;c.launch=w.launch&&w.d>0?w.launch:0;c.boost=w.launch||0;
 const v=sndV(c.x,c.top,c.z);if(v>.06)exTone(.35,'sawtooth',w.d>0?90:140,w.d>0?170:60,.05*v)}
/* тела, стоящие на столбе */
function exRiders(c){const r=[];if(P.alive&&exOn(c,P.pos)&&Math.abs(P.pos.y-c.top)<.16&&P.vel.y<=2)r.push(P);for(const e of enemies)if(!e.dead&&!e.remote&&!(ENEMY[e.type].fly)&&exOn(c,e.pos)&&Math.abs(e.pos.y-c.top)<.16&&e.vel.y<=2)r.push(e);return r}
function exColsUpd(dt){const hb=Math.sin(lvT*22)>0,RM=story?story.room:0;let moved=false;
 for(const c of L5.cols){c.slT-=dt;if(c.warn){c.warn.t-=dt;if(c.warn.t<=0){const w=c.warn;c.warn=null;if(exHost())exApply(c,w)}}
  if(c.st==='gone'&&exHost()){c.goneT-=dt;if(c.goneT<=0){c.st='';c.tier=2;c.sp=7;c.launch=0}}
  const tg=c.st==='gone'?-24:exTop(c.tier),dy=tg-c.top;
  if(Math.abs(dy)>1e-4){moved=true;const rd=c.st==='gone'&&dy<0?null:exRiders(c),st=Math.sign(dy)*Math.min(Math.abs(dy),c.sp*dt);c.top+=st;c.box.max.y=c.top;c.box.min.y=c.top-c.H;c.g.position.y=c.top;
   if(rd)for(const b of rd){b.pos.y=c.top;if(b===P){P.grounded=true;P.lastG=T}}
   if(Math.abs(tg-c.top)<1e-4&&c.launch&&rd){for(const b of rd)exToss(b,c.launch,c);c.launch=0}}
  const w=c.warn;let col=c.st==='gone'?0x400008:c.tier>2?EX_G:c.tier<2?EX_R:EX_A,k=c.room===RM||c.room<0?1:.55;
  if(w)col=hb?(w.k==='margin'?EX_R:0xffffff):(w.k==='margin'?0x300006:w.d>0?EX_G:EX_R);c.em.color.setHex(col).multiplyScalar(k);
  c.ar.visible=!!w&&w.k!=='margin';if(w){c.am.color.setHex(w.d>0?EX_G:EX_R);c.ar.rotation.y=w.d>0?0:Math.PI;c.am.opacity=.5+.5*Math.abs(Math.sin(lvT*12))}}
 if(moved){if(P.alive)exPush(P.pos,.4,1.75);for(const e of enemies)if(!e.dead&&!e.remote&&!ENEMY[e.type].fly)exPush(e.pos,ENEMY[e.type].boss?1.7:e.r*.8,ENEMY[e.type].boss?3.8:2.5)}}
/* столб поднялся рядом с телом (или тело опустилось вместе со своим) — вытолкнуть из бока по кратчайшей оси.
   Без этого moveStep выбрасывает тело на дальнюю сторону коробки. */
function exPush(p,r,h){for(const b of boxes){if(!ov(p,r,h,b)||b.max.y-p.y<=.02||b.max.y-b.min.y<1.2)continue;const a=p.x+r-b.min.x,c=b.max.x-p.x+r,d=p.z+r-b.min.z,f=b.max.z-p.z+r,m=Math.min(a,c,d,f);if(m>r+.9)continue;if(m===a)p.x=b.min.x-r-2e-3;else if(m===c)p.x=b.max.x+r+2e-3;else if(m===d)p.z=b.min.z-r-2e-3;else p.z=b.max.z+r+2e-3}}
function exToss(b,v,c){if(b===P){P.vel.y=v;P.grounded=false;P.slam=false;P.slide=false;sfx('jet',.6);return}
 if(ENEMY[b.type].boss){if(typeof exBossToss==='function')exBossToss(b);return}b.vel.y=v;b.onGround=false;b.stun=Math.max(b.stun||0,.9);b.leaping=false;b.lw=0;b.exAir=1.6;damage(b,1.2,99,'pump')}
/* удар в пол */
function exSlam(){if(!L5)return;exSlamAt(P.pos.x,P.pos.y,P.pos.z,true)}
function exSlamAt(x,y,z,mine){if(!L5)return;if(mine)exGlassSlam(x,y,z);const c=exColAt(x,z,y,.9);if(mine&&L5.fin&&typeof exFinSlam==='function')exFinSlam();if(!c||c.slT>0)return;c.slT=.25;
 if(mine){addStyle('ОБВАЛ',18);puff(new V3(x,y+.2,z),30,EX_R,9,.5,6)}if(!exHost())return;let up=0,foes=0;
 exApply(c,{d:-1,k:'slam',sp:17});for(const n of c.nb)if(n.st!=='gone'&&n.tier<4){up++;foes+=enemies.filter(e=>!e.dead&&!ENEMY[e.type].fly&&exOn(n,e.pos)&&Math.abs(e.pos.y-n.top)<.4).length;n.warn=null;exApply(n,{d:1,k:'slam',sp:20,launch:12})}
 if(mine&&foes)addStyle(foes>1?'ПОДБРОС ×'+foes:'ПОДБРОС',45*foes)}
/* парирование */
function exParry(){if(!L5||!P.alive)return;if(mode==='coop'&&!isHost&&mp()){pushFx(['E',0,1,r1(P.pos.x),r1(P.pos.y),r1(P.pos.z)]);return}exPump(P.pos.x,P.pos.y,P.pos.z,true)}
function exPump(x,y,z,mine){const c=exColAt(x,z,y,.9);if(!c||c.tier>=4)return;c.warn=null;exApply(c,{d:2,k:'pump',sp:24,launch:13});if(mine)addStyle('ПАМП',60)}
/* убийство на столбе */
function exOnKill(e){if(!L5||!exHost()||!story||story.phase!=='fight')return;const c=exColAt(e.pos.x,e.pos.z,e.pos.y,3.4);if(c&&!c.warn)exWarn(c,-1,'kill',.35,{sp:9})}
/* гонг */
function exAddGong(x,y,z,ry,room,lesson){const m=exMats(),g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=ry;mapGroup.add(g);const add=(geo,mt,px,py,pz)=>{const o=new THREE.Mesh(geo,mt);o.position.set(px,py,pz);g.add(o);return o};
 for(const s of[-1,1])add(new THREE.BoxGeometry(.28,4.2,.28),m.black,s*1.9,-.1,0);add(new THREE.BoxGeometry(4.5,.34,.4),m.gold,0,2.05,0);for(const s of[-1,1])add(new THREE.CylinderGeometry(.03,.03,.7,5),m.steel,s*.7,1.65,0);
 const sw=new THREE.Group();sw.position.y=1.9;g.add(sw);const d=new THREE.Mesh(new THREE.CylinderGeometry(1.45,1.35,.16,24).rotateX(Math.PI/2),m.gold);d.position.y=-1.9;sw.add(d);const hub=new THREE.Mesh(new THREE.SphereGeometry(.42,14,8),m.dgold);hub.scale.z=.5;hub.position.set(0,-1.9,.1);sw.add(hub);
 const gm=new THREE.MeshBasicMaterial({color:EX_A}),r=new THREE.Mesh(new THREE.TorusGeometry(1.45,.07,6,32),gm);r.position.y=-1.9;sw.add(r);const r2=new THREE.Mesh(new THREE.TorusGeometry(.85,.035,5,28),gm);r2.position.set(0,-1.9,.1);sw.add(r2);
 const v={gong:1,pos:new V3(x,y,z),sw,gm,room,lesson,spin:0};valves.push(v);L5.gongs.push(v);return v}
function exGong(v){if(!L5||(!v.lesson&&(v.room!==story.room||story.phase==='done')))return;v.spin=1;if(L5.gongT>0){sfx('ding',.3);return}if(mode==='coop'&&!isHost&&mp()){pushFx(['E',0,2,L5.gongs.indexOf(v)]);exBell(.6);return}
 L5.gongT=v.lesson?1.5:7;L5.gongN=(L5.gongN||0)+1;exBell(1);shake=Math.max(shake,.15);ring(v.pos,5,EX_A);addStyle('ГОНГ',30);banner('ГОНГ — РЫНОК РАЗВЕРНУЛСЯ');for(const c of L5.cols)if(c.room===v.room&&c.st!=='gone'){const d=(c.min||0)+4-2*c.tier;exWarn(c,d,'gong',v.lesson?.35:.8,{sp:v.lesson?7:13,launch:d>=2&&!v.lesson?11:0})}}
/* рыночные события: рисунок по столбам зала */
const EX_PAT={chess:c=>(c.gx+c.gz)%2?1:-1,rise:c=>Math.round(c.gx*4/Math.max(1,c.nx-1))-c.tier,fall:c=>Math.round((c.nx-1-c.gx)*4/Math.max(1,c.nx-1))-c.tier,wave:c=>[1,3,3,1,2][c.gz%5]-c.tier,flat:c=>2-c.tier};
function exMarket(room,pat,t=1.1){const f=EX_PAT[pat];for(const c of L5.cols)if(c.room===room&&c.st!=='gone'&&!(c.warn&&c.warn.k==='margin'))exWarn(c,Math.max(-c.tier,f(c)),'mk',t,{sp:5});const v=.5;sfx('charge',v);exTone(.2,'square',660,660,.05);L5.news={chess:'ВОЛАТИЛЬНОСТЬ',rise:'БЫЧИЙ ТРЕНД',fall:'МЕДВЕЖИЙ ТРЕНД',wave:'ГОЛОВА И ПЛЕЧИ',flat:'СТАБИЛИЗАЦИЯ'}[pat];feed.unshift({label:'ТОРГИ: '+L5.news,t:2.6})}
function exCrash(room,n,t=1.8){const L=L5.cols.filter(c=>c.room===room&&c.st!=='gone'&&!c.warn);for(let i=0;i<n&&L.length;i++)exWarn(L.splice(Math.floor(Math.random()*L.length),1)[0],0,'margin',t)}
/* сеть: один символ на столб */
function exNet(){if(!L5)return 0;let s='';for(const c of L5.cols){const w=c.warn;s+=(c.tier+5*(c.st==='gone'?4:w?(w.k==='margin'?3:w.d>0?1:2):0)).toString(36)}return s+'.'+(L5.fin?1:0)+'.'+enemies.filter(e=>!e.dead&&e.inv5).map(e=>e.id+':'+e.inv5).join(',')}
function exSync(s){if(!L5||typeof s!=='string')return;const [a,f,iv]=s.split('.'),im={};for(const q of(iv||'').split(',')){const[i,b]=q.split(':');if(b)im[i]=+b}for(const e of enemies)if(e.remote){const b=im[e.id]||0;if(b&&!e.inv5&&typeof exInvFx==='function')exInvFx(e);e.inv5=b}L5.cols.forEach((c,i)=>{const n=parseInt(a[i],36);if(isNaN(n))return;const t=n%5,k=Math.floor(n/5);if(k===4){if(c.st!=='gone'){c.st='gone';c.sp=15}}else{if(c.st==='gone'){c.st='';c.sp=7}if(t!==c.tier){const up=t>c.tier;c.tier=t;c.sp=up?18:10;c.launch=up&&t-c.tier<3?11:0}}
  if(k>=1&&k<=3){if(!c.warn)c.warn={d:k===1?1:-1,k:k===3?'margin':'net',t:9,m:9}}else c.warn=null});L5.fin=L5.fin||(f==='1'?{t:0}:null);if(f==='0')L5.fin=null}
/* точка появления: верх столба или пол; если столб в бездне — ближайший твёрдый пол */
function exGround(x,z){let y=-99;for(const b of boxes)if(x>b.min.x&&x<b.max.x&&z>b.min.z&&z<b.max.z&&b.max.y<=13&&b.max.y>y)y=b.max.y;return y}
function exSpawnPos(sp){let y=exGround(sp.x,sp.z);if(y<1){const R=roomOf(),L=R?R.sp:[];for(const a of L){const q=exGround(a[0],a[2]);if(q>1)return new V3(a[0],q,a[2])}return sp}return new V3(sp.x,y,sp.z)}
function exLine(x0,z0,x1,z1,hex,dur,w=2.2){const L=Math.hypot(x1-x0,z1-z0),m=new THREE.Mesh(new THREE.PlaneGeometry(w,L).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:hex,transparent:true,opacity:.32,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide}));m.position.set((x0+x1)/2,EX_F+.12,(z0+z1)/2);m.rotation.y=Math.atan2(x1-x0,z1-z0);scene.add(m);L5.fx.push({m,t:dur,k:'line'});return m}
/* падающая свеча / обломок: метка на полу, удар через delay */
const EX_DG=new THREE.RingGeometry(.82,1,36).rotateX(-Math.PI/2),EX_DC=new THREE.CircleGeometry(1,36).rotateX(-Math.PI/2);
function exDrop(x,z,delay,r,dmg,hex,local,y0){const y=(y0!=null?y0:Math.max(exGround(x,z),-5))+.08,mt=new THREE.MeshBasicMaterial({color:hex,transparent:true,opacity:.8,depthWrite:false,side:THREE.DoubleSide}),mk=new THREE.Mesh(EX_DG,mt);mk.position.set(x,y,z);mk.scale.setScalar(r);scene.add(mk);const f=new THREE.Mesh(EX_DC,new THREE.MeshBasicMaterial({color:hex,transparent:true,opacity:.2,depthWrite:false,blending:THREE.AdditiveBlending}));f.position.set(x,y+.01,z);f.scale.setScalar(.01);scene.add(f);
 const b=new THREE.Mesh(new THREE.BoxGeometry(r*.9,r*2.2,r*.9),hex===0x9a948a?exMats().marble:new THREE.MeshBasicMaterial({color:hex}));b.position.set(x,y+46,z);b.rotation.y=Math.random()*3;scene.add(b);L5.drops.push({mk,f,b,x,z,y,t:0,d:delay,r,dmg,local})}
function exDropsUpd(dt){for(const q of L5.drops){q.t+=dt;const k=Math.min(1,q.t/q.d);q.f.scale.setScalar(q.r*k+.01);q.mk.material.opacity=.5+.5*Math.abs(Math.sin(q.t*16));const fk=Math.max(0,(q.t-(q.d-.35))/.35);q.b.position.y=q.y+q.r*1.1+46*(1-fk);q.b.visible=fk>0;
  if(q.t>=q.d){q.done=true;const p=new V3(q.x,q.y+.4,q.z),v=sndV(q.x,q.y,q.z);puff(p,30,q.mk.material.color.getHex(),10,.6,8);ring(p,q.r*1.6,q.mk.material.color.getHex());if(v>.03){sfx('slam',.8*v);shake=Math.max(shake,.3*v)}
   const hit=q.local?(P.alive?[{pos:P.pos,vel:P.vel,local:true}]:[]):exHost()?targets():[];for(const c of hit){const d=Math.hypot(c.pos.x-q.x,c.pos.z-q.z);if(d<q.r+.3&&Math.abs(c.pos.y-q.y)<3.2)hitTarget(c,q.dmg,new V3(c.pos.x-q.x,0,c.pos.z-q.z).normalize().multiplyScalar(9).setY(8))}
   if(!q.local&&exHost()){const c=exColAt(q.x,q.z,q.y,1.2);if(c&&!c.warn)exWarn(c,-1,'drop',.3,{sp:9})}}}
 L5.drops=L5.drops.filter(q=>{if(q.done){scene.remove(q.mk);scene.remove(q.f);scene.remove(q.b)}return!q.done})}

/* ---------- строительство ---------- */
/* стена вдоль X/Z от y0 до y1 с проёмами {c,w,y,h} */
function exWall(ax,k,a,b,y0,y1,mat,ops=[],t=1){let c=a;const put=(p,q,yy,h)=>{if(q-p<.02||h<.02)return;ax==='x'?addBoxW((p+q)/2,yy,k,q-p,h,t,mat,8):addBoxW(k,yy,(p+q)/2,t,h,q-p,mat,8)};
 for(const o of ops.slice().sort((p,q)=>p.c-q.c)){const l=o.c-o.w/2,r=o.c+o.w/2;put(c,l,y0,y1-y0);put(l,r,y0,o.y-y0);put(l,r,o.y+o.h,y1-o.y-o.h);c=r}put(c,b,y0,y1-y0)}
function exSlab(x0,x1,z0,z1,top,h,mat){addBoxW((x0+x1)/2,top-h,(z0+z1)/2,x1-x0,h,z1-z0,mat||EXM.floor,4)}
/* золотая окантовка края пропасти (без коллизии) */
function exTrim(x0,x1,z0,z1,y){const g=EXM.gold,t=.18;decoW((x0+x1)/2,y-.02,z0,x1-x0,.06,t,g,1);decoW((x0+x1)/2,y-.02,z1,x1-x0,.06,t,g,1);decoW(x0,y-.02,(z0+z1)/2,t,.06,z1-z0,g,1);decoW(x1,y-.02,(z0+z1)/2,t,.06,z1-z0,g,1)}
function exPilaster(x,z,y0,H,w,ry){const m=EXM;decoW(x,y0,z,w,H,w,m.marble,4);decoW(x,y0,z,w+.4,.7,w+.4,m.gold,2);decoW(x,y0+H-1,z,w+.4,1,w+.4,m.gold,2);const n=m.neonA;for(const s of[-1,1]){const ox=Math.cos(ry)*s*w*.36,oz=-Math.sin(ry)*s*w*.36;decoW(x+Math.sin(ry)*(w/2+.03)+ox,y0+1.2,z+Math.cos(ry)*(w/2+.03)+oz,.08,H-2.8,.08,n,1)}}
function exDesk(x,z,ry,k){const m=EXM,c=Math.abs(Math.cos(ry))>.5,w=c?3.4:1.3,d=c?1.3:3.4;addBoxW(x,EX_F,z,w,1.05,d,m.wood,2);decoW(x,EX_F+1.05,z,w+.16,.08,d+.16,m.gold,2);decoW(x,EX_F,z,w+.1,.14,d+.1,m.black,2);const fx=Math.sin(ry),fz=Math.cos(ry);for(const s of[-1,1]){const px=x+fz*s*.85,pz=z-fx*s*.85;decoW(px,EX_F+1.1,pz,c?1.2:.34,.85,c?.34:1.2,m.black,1);exScreen(px+fx*.19,EX_F+1.54,pz+fz*.19,ry,1.05,.68,k+(s>0?1:0))}}
/* дверь биржи: тяжёлая створка с золотой звездой-бутылкой, проём в раме */
function exDoorMat(){if(EXM.door)return EXM.door;const t=tex(256,256,(g,w,h)=>{g.fillStyle='#17171e';g.fillRect(0,0,w,h);g.strokeStyle='#c8902e';g.lineWidth=8;g.strokeRect(10,10,w-20,h-20);g.lineWidth=3;g.strokeRect(24,24,w-48,h-48);g.beginPath();g.moveTo(w/2,24);g.lineTo(w/2,h-24);g.stroke();g.fillStyle='#e8b850';g.save();g.translate(w/2,h/2);for(let k=0;k<12;k++){g.rotate(Math.PI/6);g.beginPath();g.moveTo(-9,-26);g.lineTo(0,-84);g.lineTo(9,-26);g.fill()}g.restore();g.fillStyle='#17171e';g.beginPath();g.arc(w/2,h/2,30,0,7);g.fill();g.fillStyle='#e8b850';g.font='900 40px "Russo One",Arial';g.textAlign='center';g.fillText('₽',w/2,h/2+14)},1,1);return EXM.door=M(0xffffff,{map:t,metalness:.55,roughness:.3,envMap:ENV,envMapIntensity:.6})}
function exDoor(x,y,z,w,h,open,label){const d=addDoor(x,y,z,w,h,open,exDoorMat(),'slide'),m=EXM;for(const s of[-1,1]){decoW(x+s*(w/2+.35),y,z,.7,h+.7,1.3,m.gold,2)}decoW(x,y+h,z,w+1.4,.7,1.3,m.gold,2);if(label)for(const s of[-1,1])wsign(label,x,y+h+1.35,z+s*.68,s>0?0:Math.PI,5.4,.9,'#ffcf6a','#0b0b10');return d}
/* секрет: облигация */
function exBond(x,y,z,i){const t=tex(128,64,(g,w,h)=>{g.fillStyle='#e8d8a8';g.fillRect(0,0,w,h);g.strokeStyle='#8a6420';g.lineWidth=5;g.strokeRect(4,4,w-8,h-8);g.fillStyle='#2a6a3a';g.font='900 22px "Russo One",Arial';g.textAlign='center';g.fillText('ОБЛИГАЦИЯ',w/2,30);g.font='900 18px Arial';g.fillText('+500 ★',w/2,52)},1,1),g=new THREE.Group();g.position.set(x,y,z);const p=new THREE.Mesh(new THREE.PlaneGeometry(1.3,.66),new THREE.MeshBasicMaterial({map:t,side:THREE.DoubleSide}));g.add(p);const h=new THREE.Mesh(new THREE.TorusGeometry(.9,.05,6,28),EXM.neonG);g.add(h);mapGroup.add(g);plight(x,y,z,0x2bff84,.5,9);L5.bonds.push({g,p:g.position,i,y,got:false})}
/* бутылка-хранилище с чем-то живым внутри */
function exBottle(x,y,z,s){const g=new THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);const pts=[[0,0],[7,0],[8.6,.8],[9,2.5],[9,30],[8.6,36],[6.4,44],[3.8,50],[3.2,54],[3.2,60],[3.7,60.4],[3.7,62.4],[3.2,62.8],[0,62.8]].map(p=>new THREE.Vector2(p[0],p[1]));
 const gl=new THREE.Mesh(new THREE.LatheGeometry(pts,28),new THREE.MeshStandardMaterial({color:0x2fa85c,roughness:.06,metalness:.3,transparent:true,opacity:.3,envMap:ENV,envMapIntensity:1.2,depthWrite:false,side:THREE.DoubleSide}));gl.renderOrder=2;g.add(gl);
 const lq=new THREE.Mesh(new THREE.CylinderGeometry(8.2,8.2,40,24,1,true),new THREE.ShaderMaterial({uniforms:{uT:{value:0}},transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float uT;varying vec2 vU;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}void main(){vec2 q=vU*vec2(26.,18.);q.y-=uT*1.4;vec2 i=floor(q),f=fract(q)-.5;float r=h(i);float b=smoothstep(.34*r,.2*r,length(f))*step(.45,r);vec3 c=mix(vec3(.02,.22,.1),vec3(.1,.6,.3),vU.y)+b*vec3(.4,1.,.65);gl_FragColor=vec4(c*.5,.55*smoothstep(1.,.8,vU.y));}'}));lq.position.y=21;g.add(lq);
 const an=new THREE.Group();an.position.y=22;g.add(an);const co=new THREE.Mesh(new THREE.IcosahedronGeometry(2.1,0),M(0x050507,{roughness:.2,metalness:.6,flatShading:true}));an.add(co);const em=new THREE.MeshBasicMaterial({color:0xff2a3a}),eye=new THREE.Mesh(new THREE.BoxGeometry(1.9,.16,.1),em);eye.position.z=1.75;co.add(eye);const rr=[-1,1].map(q=>{const t=new THREE.Mesh(new THREE.TorusGeometry(2.6,.22,8,36),new THREE.MeshBasicMaterial({color:0xff3a4a}));t.position.x=q*4.2;t.rotation.y=.5*q;an.add(t);return t});
 const cap=new THREE.Mesh(new THREE.CylinderGeometry(4.1,4.5,1.8,21),M(0xc8902e,{metalness:.8,roughness:.3,envMap:ENV,flatShading:true}));cap.position.y=63;g.add(cap);mapGroup.add(g);g.userData={an,co,em,rr,lq};
 L5.bottles.push(g);return g}
function exBottleUpd(g,dt){const u=g.userData;u.lq.material.uniforms.uT.value=lvT;u.an.position.y=22+Math.sin(lvT*.5)*2.5;u.rr[0].rotation.x+=dt*.7;u.rr[1].rotation.x-=dt*.9;g.updateMatrixWorld();const p=u.an.getWorldPosition(new V3());u.co.rotation.y=Math.atan2(P.pos.x-p.x,P.pos.z-p.z);u.em.color.setHex(Math.sin(lvT*.9)>.96?0x200004:0xff2a3a)}

/* ---------- ХРАМ: начало уровня. Стеклянный пол над шахтой лифта: сломать рывком вниз ---------- */
const EX_TY=EX_F+30;
function exBuildTemple(){const m=EXM,T=EX_TY,Z=50,X=13,z0=34,z1=68,H=T+15;
 // пол с проёмом 7×7 над кабиной, стены, свод
 exSlab(-X,X,z0,Z-3.5,T,2,m.floor);exSlab(-X,X,Z+3.5,z1,T,2,m.floor);exSlab(-X,-3.5,Z-3.5,Z+3.5,T,2,m.floor);exSlab(3.5,X,Z-3.5,Z+3.5,T,2,m.floor);exTrim(-3.5,3.5,Z-3.5,Z+3.5,T);
 exWall('x',z0-.5,-X-1,X+1,T-2,H,m.marble);exWall('x',z1+.5,-X-1,X+1,T-2,H,m.marble);exWall('z',-X-.5,z0,z1,T-2,H,m.marble);exWall('z',X+.5,z0,z1,T-2,H,m.marble);exSlab(-X-1,X+1,z0-1,z1+1,H+1,1,m.ceil);
 // шахта от пола храма до кабины
 exWall('x',Z-3.8,-4.1,4.1,EX_F+12,T-2,m.panel,[],.6);exWall('x',Z+3.8,-4.1,4.1,EX_F+12,T-2,m.panel,[],.6);exWall('z',-3.8,Z-3.5,Z+3.5,EX_F+12,T-2,m.panel,[],.6);exWall('z',3.8,Z-3.5,Z+3.5,EX_F+12,T-2,m.panel,[],.6);
 for(let y=EX_F+15;y<T-3;y+=4)for(const s of[-1,1]){decoW(s*3.46,y,Z,.06,.14,7,m.neonG,1);decoW(0,y,Z+s*3.46,7,.14,.06,m.neonG,1)}
 // колонны, ступени-алтари вокруг стекла (с них хватает высоты), идол-бутылка
 for(const s of[-1,1]){for(const z of[38,45,55,62]){addBoxW(s*10,T,z,1.7,H-T,1.7,m.marble,4);decoW(s*10,T,z,2.4,.8,2.4,m.gold,2);decoW(s*10,H-1.2,z,2.4,1.2,2.4,m.gold,2)}addBoxW(s*6.4,T,Z,2.6,1.1,6,m.marble,2);decoW(s*6.4,T+1.1,Z,2.8,.12,6.2,m.gold,2);addBoxW(s*7.9,T,Z,1.6,2.2,4.4,m.marble,2);decoW(s*7.9,T+2.2,Z,1.8,.12,4.6,m.gold,2);
  for(const z of[41.5,58.5])wsign(z<50?'ПОКУПАЙ':'ПАДАЙ',s*(X-.06),T+6,z,-s*Math.PI/2,4,.9,'#ffcf6a','#0b0b10');exLed(s*(X-.1),T+10.5,51,-s*Math.PI/2,30,.9,'ЗАВЕЩАНИЕ ПЕПСШТЕЙНА|ВЕРУЙ В РОСТ|▼ ВСЁ, ЧТО ПАДАЕТ, БЫЛО НАВЕРХУ|НЕ БЕЙ В СТЕКЛО',.03*s)}
 addBoxW(0,T,37.5,7,1.2,3,m.marble,2);decoW(0,T+1.2,37.5,7.2,.12,3.2,m.gold,2);{const pts=[[0,0],[1.1,0],[1.25,.3],[1.25,3.2],[.9,4.2],[.45,5],[.4,6],[.5,6.2],[.5,6.6],[0,6.6]].map(p=>new THREE.Vector2(p[0],p[1])),b=new THREE.Mesh(new THREE.LatheGeometry(pts,10),m.gold);b.position.set(0,T+1.3,37.5);mapGroup.add(b)}
 wsign('ХРАМ РОСТА',0,T+10.6,z0+.06,0,11,1.8,'#ffcf6a','#0b0b10');wsign('ПРЫГНИ И НАЖМИ C: РЫВОК ВНИЗ ЛОМАЕТ СТЕКЛО',0,T+4.2,Z-9.4,0,9,.8,'#2bff84','#06080a');
 // стекло с трещинами
 const crack=k=>{let sd=91+k;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;const t=tex(512,512,(g,w,h)=>{g.clearRect(0,0,w,h);g.strokeStyle='#e8fff4';g.lineCap='round';for(let i=0;i<16;i++){let x=w/2,y=h/2,an=i/16*6.28+R()*.3;g.lineWidth=5;g.beginPath();g.moveTo(x,y);for(let q=0;q<8;q++){an+=(R()-.5)*.9;const l=14+R()*24;x+=Math.cos(an)*l;y+=Math.sin(an)*l;g.lineTo(x,y)}g.stroke()}g.lineWidth=3;for(const r of[60,120,190]){g.beginPath();for(let i=0;i<=20;i++){const q=r*(.85+R()*.3),an=i/20*6.28;g.lineTo(w/2+Math.cos(an)*q,h/2+Math.sin(an)*q)}g.stroke()}},1,1,true);return t};
 const gm=new THREE.MeshStandardMaterial({color:0x7fe8b8,roughness:.05,metalness:.3,transparent:true,opacity:.42,envMap:ENV,depthWrite:false}),gl=deco(new THREE.BoxGeometry(7,.5,7),gm,0,T-.25,Z);gl.userData.dyn=1;level.push(gl);solid(0,T-1.6,Z,7,1.6,7);const box=boxes[boxes.length-1];
 const fr=deco(exBoxes([[0,.02,0,.14,.1,7],[0,.02,0,7,.1,.14],[0,.02,3.4,7.1,.14,.3],[0,.02,-3.4,7.1,.14,.3],[3.4,.02,0,.3,.14,7.1],[-3.4,.02,0,.3,.14,7.1]]),m.gold,0,T,Z);fr.userData.dyn=1;
 const cr=deco(new THREE.PlaneGeometry(6.8,6.8).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({map:crack(1),transparent:true,depthWrite:false,opacity:.9}),0,T+.04,Z);cr.visible=false;cr.userData.dyn=1;
 const ar=deco(new THREE.PlaneGeometry(3,3).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({map:m.arrow,color:EX_G,transparent:true,depthWrite:false}),0,T+.06,Z);ar.userData.dyn=1;
 L5.gl={gl,box,fr,cr,ar,n:0};plight(0,T+9,50,0xffcf8a,1,40);plight(0,T+6,38,0xffb060,.7,22);plight(0,T-8,Z,0x2bff84,1,24);dust([[-12,12,35,67,T,T+14]],160,0xffe0a0)}
/* удар по стеклу храма: с высоты от 2.6 м — сразу, иначе с двух раз */
function exGlassSlam(x,y,z){const G=L5.gl;if(!G||G.n>1||Math.abs(x)>3.8||Math.abs(z-50)>3.8||Math.abs(y-EX_TY)>.8)return;const n=L5.airY-y>=2.6?2:G.n+1;if(mp())pushFx(['E',0,4,n]);exGlassDo(n)}
function exGlassDo(n){const G=L5&&L5.gl;if(!G||n<=G.n)return;G.n=n;G.cr.visible=true;sfx('crack',1);const p=new V3(0,EX_TY+.2,50);puff(p,30,0x9fffd0,8,.7,6);if(n<2){banner('СТЕКЛО ТРЕСНУЛО — ЕЩЁ РАЗ');return}
 exGlassSet(false);banner('ВНИЗ');sfx('boom',.5);shake=Math.max(shake,.4);for(let i=0;i<5;i++)puff(new V3(rnd(-3,3),EX_TY-.3,50+rnd(-3,3)),30,0xbfffe0,9,1.2,12);addStyle('РАЗБИЛ СТЕКЛО',60)}
function exGlassSet(on){const G=L5.gl;if(!G)return;const i=boxes.indexOf(G.box),j=level.indexOf(G.gl);if(on){if(i<0)boxes.push(G.box);if(j<0)level.push(G.gl);G.n=0;G.cr.visible=false}else{if(i>=0)boxes.splice(i,1);if(j>=0)level.splice(j,1)}G.gl.visible=G.ar.visible=G.fr.visible=on;if(!on)G.cr.visible=false}

function buildL5(){const m=exMats();storyMats();dressMats();L5={t:0,auras:[],cols:[],gongs:[],bonds:[],fx:[],drops:[],bottles:[],tapes:[],gongT:0,mkT:9,mkN:0,intro:{t:0},fin:null,crash:null,esc:null,airY:EX_F,safe:new V3(0,EX_F,46),debt:null,statues:[]};
 if(typeof exLoad==='function')exLoad();
 scene.background=new THREE.Color(0x05060b);scene.fog=new THREE.Fog(0x06070d,34,170);mapB={x0:-70,x1:70,z0:-360,z1:70};
 const hemi=new THREE.HemisphereLight(0xaab4e0,0x50301c,.5),dl=shadowLight(new THREE.DirectionalLight(0xffdca8,.5),34,90);addLights([hemi,dl]);followSun(dl,8,36,10);L5.hemi=hemi;L5.dl=dl;
 const F=EX_F,G=-30;
 /* === ЛИФТ И ВЕСТИБЮЛЬ (урок: удар в пол поднимает соседний столб) === */
 exSlab(-5.5,5.5,42,54,F,2,m.floor);exSlab(-5.5,5.5,34,36,F+3.6,40,m.marble);
 exWall('z',-6,34,54,G,F+12,m.panel);exWall('z',6,34,54,G,F+12,m.panel);exWall('x',54.5,-6.5,6.5,F-2,F+12,m.panel);exSlab(-6.5,6.5,34,46.5,F+13,1,m.ceil);exSlab(-6.5,6.5,53.5,55,F+13,1,m.ceil);exSlab(-6.5,-3.5,46.5,53.5,F+13,1,m.ceil);exSlab(3.5,6.5,46.5,53.5,F+13,1,m.ceil);exWall('x',42.2,-5.5,5.5,G,F-2,m.marble,[],.4);
 exCol(-1,-2.75,39,5.5,6,2);exCol(-1,2.75,39,5.5,6,2);
 wsign('УДАР В ПОЛ (C в прыжке)',0,F+6.6,36.04,0,7,.8,'#2bff84','#06080a');wsign('СТОЛБ ▼   СОСЕД ▲',0,F+5.7,36.04,0,7,.7,'#ffb52a','#06080a');
 for(const s of[-1,1]){exScreen(s*5.45,F+3,40,-s*Math.PI/2,3.6,2.2,s>0?4:1);exLed(s*5.44,F+8.4,45,-s*Math.PI/2,16,.8,'ПОКУПАЙ НА ПАДЕНИИ|ГАЗ −38%|ПЕП −100%|АНГИДРИД +400%|ДОЛГ +9%')}
 plight(0,F+5,48,0xffb060,.55,20);plight(0,F+8,38,0x2bff84,.4,16);
 exBuildTemple();
 // кабина лифта: решётка и бегущие стены шахты
 {const st=tex(128,256,(g,w,h)=>{g.fillStyle='#0c0c10';g.fillRect(0,0,w,h);g.fillStyle='#24242c';g.fillRect(0,0,w,26);g.fillRect(0,128,w,10);g.fillStyle='#c8902e';g.fillRect(0,26,w,5);g.fillStyle='#ffcf6a';g.fillRect(52,64,24,10);g.fillStyle='#3a1418';g.fillRect(16,168,96,54)},1,1);
  L5.shT=st;L5.shaft=[];for(const [x,z,ry,w] of[[0,53.9,Math.PI,11],[-5.4,50,Math.PI/2,8],[5.4,50,-Math.PI/2,8],[0,46.02,0,11]]){const t=st.clone();t.needsUpdate=true;t.repeat.set(w/4,1.5);const p=deco(new THREE.PlaneGeometry(w,12),new THREE.MeshBasicMaterial({map:t}),x,F+6,z);p.rotation.y=ry;p.userData.dyn=1;L5.shaft.push({p,t})}
  const c=new THREE.Group();c.position.set(0,F,50);mapGroup.add(c);const bar=[];for(let x=-3;x<=3.01;x+=.75)for(const s of[-1,1])bar.push([x,1.6,s*3,.06,3.2,.06]);for(let z=-2.25;z<3;z+=.75)for(const s of[-1,1])bar.push([s*3,1.6,z,.06,3.2,.06]);for(const y of[.06,1.1,3.2])for(const s of[-1,1]){bar.push([0,y,s*3,6.1,.1,.1],[s*3,y,0,.1,.1,6.1])}const cage=new THREE.Mesh(exBoxes(bar),m.gold);c.add(cage);const roof=new THREE.Mesh(new THREE.BoxGeometry(6.4,.3,6.4),m.black);roof.position.y=3.5;c.add(roof);L5.roof=roof;const lamp=new THREE.Mesh(new THREE.CylinderGeometry(.7,.9,.12,16),m.neonA);lamp.position.y=3.3;roof.add(lamp);lamp.position.y=-.2;L5.cage=c}
 exDoor(0,F+3.6,34.5,6,4.4,false,'');                                        // 0: вестибюль → зал
 /* === 5-1 ОПЕРАЦИОННЫЙ ЗАЛ === x±22, z −14…34 */
 {const X=22,Z0=-14,Z1=34,H=F+22;
  exSlab(-X,X,22,Z1,F,36);exSlab(-X,X,Z0,-2,F,36);exSlab(-X,-12,-2,22,F,36);exSlab(12,X,-2,22,F,36);exTrim(-12,12,-2,22,F);
  for(let gz=0;gz<3;gz++)for(let gx=0;gx<3;gx++){const c=exCol(0,-8+gx*8,2+gz*8,8,8);c.gx=gx;c.gz=gz;c.nx=3}
  exWall('x',Z1+.5,-X-1,X+1,G,H,m.panel,[{c:0,w:6,y:F+3.6,h:4.4}]);exWall('x',Z0-.5,-X-1,X+1,G,H,m.panel,[{c:0,w:6,y:F,h:5}]);exWall('z',-X-.5,Z0,Z1,G,H,m.panel);exWall('z',X+.5,Z0,Z1,G,H,m.panel);exSlab(-X-1,X+1,Z0-1,Z1+1,H+1,1,m.ceil);
  // балкон входа (обзор зала) и ложи по бокам на высоте верхней свечи
  exSlab(-8,8,29,Z1,F+3.6,.7);exTrim(-8,8,29,33.8,F+3.6);for(const s of[-1,1]){addBoxW(s*7.6,F,29.4,.8,2.9,.8,m.gold,2);exSlab(s>0?16:-X,s>0?X:-16,2,18,F+3.6,.7);exTrim(s>0?16:-X,s>0?X:-16,2,18,F+3.6);addBoxW(s*16.4,F,2.6,.8,2.9,.8,m.gold,2);addBoxW(s*16.4,F,17.4,.8,2.9,.8,m.gold,2);
   for(const z of[-8,10,26])exPilaster(s*21.2,z,F,20,1.5,-s*Math.PI/2);exScreen(s*21.92,F+12,1,-s*Math.PI/2,12,7.5,s>0?0:3);exScreen(s*21.92,F+12,18,-s*Math.PI/2,12,7.5,s>0?5:2);exLed(s*21.9,F+17.4,9.5,-s*Math.PI/2,30,1.1,'ГАЗ −38%|ПЕП −100%|СИРОП +4%|АНГИДРИД +400%|КОЛА −99%|ПИВО −66%|ПОКУПАЙ НА ПАДЕНИИ',.02*s)}
  exDesk(-16,27,Math.PI/2,0);exDesk(16,27,-Math.PI/2,2);exDesk(-19,-6,Math.PI/2,3);exDesk(19,-6,-Math.PI/2,5);
  exLed(0,F+8.3,Z0+.1,0,22,1.2,'▼ КРАХ РЫНКА|ВСЕ ПРОДАЮТ|ПОКУПАЙ НА ПАДЕНИИ|▼ МАРЖИН-КОЛЛ',.035);for(const s of[-1,1]){const gx=s*11,gz=Z0+1.6;exAddGong(gx,F+2.6,gz,0,0);addBoxW(gx,F,gz,5.4,.35,2,m.gold,2);wsign('ГОНГ: СТРЕЛЯЙ',gx,F+6.1,gz,0,5.6,1.1,'#ffcf6a','#120d06');plight(gx,F+4,gz+3,0xffb52a,1.2,16);const bm=deco(new THREE.CylinderGeometry(1.5,1.9,15,18,1,true),new THREE.MeshBasicMaterial({color:EX_A,transparent:true,opacity:.1,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide}),gx,F+8,gz);bm.userData.dyn=1;const ar=deco(new THREE.ConeGeometry(.5,.9,4).rotateX(Math.PI),m.neonA,gx,F+7.6,gz);ar.userData.dyn=1;mapAnims.push(()=>{const on=L5&&L5.gongT<=0;ar.position.y=F+7.6+Math.sin(lvT*4)*.3;ar.rotation.y=lvT*2;ar.visible=on;bm.material.opacity=on?.09+.05*Math.sin(lvT*4):.02})}for(const s of[-1,1])exScreen(s*10.5,F+12.6,Z0+.1,0,11,6.6,s>0?1:4);
  exDoor(0,F,Z0-.5,6,5,false,'АКВАРИУМ');                                       // 1
  // люстра — перевёрнутый график
  {const b=[],g2=[];for(let i=0;i<9;i++)for(let j=0;j<9;j++){const d=Math.hypot(i-4,j-4);if(d>4.3)continue;const h=7.2-d*1.35+((i*7+j*5)%3)*.6;(((i+j)%2)?b:g2).push([(i-4)*.9,-h/2,(j-4)*.9,.34,h,.34])}const c=new THREE.Group();c.position.set(0,H-.4,10);c.add(new THREE.Mesh(exBoxes(b),m.neonA),new THREE.Mesh(exBoxes(g2),m.gold));c.add(new THREE.Mesh(exBoxes([[0,.1,0,9,.4,9]]),m.black));mapGroup.add(c);c.userData.dynamic=1;mapAnims.push(dt=>{c.rotation.y=Math.sin(lvT*.12)*.15})}
  plight(0,F+13,10,0xffc070,.95,46);plight(-15,F+6,24,0xffb060,.5,22);plight(15,F+6,24,0xffb060,.5,22);plight(0,F+9,-9,0x2bff84,.55,26);plight(0,-4,10,0xff2a3a,.8,30);
  exBond(-19,F+4.8,10,0);const pl=deco(new THREE.PlaneGeometry(44,48).rotateX(-Math.PI/2),m.grid,0,G+.2,10);const t=m.grid.map.clone();t.needsUpdate=true;t.repeat.set(11,12);pl.material=m.grid.clone();pl.material.map=t;pl.userData.noCast=true}
 /* === АКВАРИУМ (передышка, вид на бутылку) === z −32…−15 */
 {exSlab(-4,4,-19,-15,F,10);exSlab(-4,4,-32,-29,F,10);for(const s of[-1,1])addBoxW(s*4.5,F-10,-24,1,9,10,m.marble,4);exTrim(-4,4,-29,-19,F);exSlab(-5,5,-32,-15,F+7.4,.4,m.black);
  // урок гонга: столб-стена и столб-яма меняются местами; гонг виден с любой точки
  exCol(-2,0,-21.5,8,5,4);exCol(-2,0,-26.5,8,5,0);solid(0,F+3.6,-19.1,8,3.8,.3);{const g=deco(new THREE.PlaneGeometry(8,3.6),m.glass,0,F+5.3,-19.1);g.userData.dyn=1}exAddGong(0,F+4.9,-30.4,0,-2,1);exAddGong(-3.5,F+4.6,-21.5,Math.PI/2,-2,1);wsign('СТРЕЛЯЙ В ГОНГ: ВЕРХ ⇄ НИЗ',0,F+6.5,-18.9,0,7.4,.7,'#ffb52a','#06080a');plight(0,F+4,-24,0xffb52a,.6,16);for(const s of[-1,1]){const g=deco(new THREE.PlaneGeometry(17,6.6),m.glass,s*4.02,F+3.4,-23.5);g.rotation.y=-s*Math.PI/2;g.userData.dyn=1;solid(s*4.5,F-1,-23.5,1,9,17);for(const z of[-31.6,-27.4,-23.5,-19.4,-15.3])decoW(s*4.1,F,z,.4,7,.4,m.gold,2);decoW(s*4.1,F,-23.5,.5,.5,17,m.gold,2)}
  for(const z of[-27.4,-19.4])decoW(0,F+6.7,z,8.2,.35,.4,m.gold,2);exLed(0,F+6,-31.3,0,7,.6,'АКТИВ «АНГИДРИД» +400%|ПРИЗНАКИ СОЗНАНИЯ|НЕ ОТКРЫВАТЬ',.05);
  const b=exBottle(-44,-30,-24,1);b.rotation.z=.06;plight(-30,F+4,-24,0x2bff84,1.2,40);plight(0,F+5.5,-23.5,0x7fe0c0,.5,18);
  // морское дно: тёмные скалы и взвесь
  {const rm=M(0x16242a,{roughness:1,flatShading:true});for(let i=0;i<26;i++){const s=i%2?1:-1,a=i*2.4,x=s*(14+((i*37)%30)),z=-23+Math.sin(a)*7;const r=deco(new THREE.DodecahedronGeometry(3+((i*13)%5),0),rm,x,-12+((i*7)%6),z);r.rotation.set(a,a*1.3,0);r.scale.y=1.6}dust([[-40,-5,-31,-16,-8,16],[5,40,-31,-16,-8,16]],420,0x7fe8c0)}}
 /* === 5-2 ТОРГОВАЯ ЯМА === x±26, z −92…−32 */
 {const X=26,Z0=-92,Z1=-32,H=F+28;exSlab(-X,X,-44,Z1,F,36);exSlab(-X,X,Z0,-80,F,36);exTrim(-X,X,-44,-32.3,F);exTrim(-X,X,-91.7,-80,F);
  for(let gz=0;gz<3;gz++)for(let gx=0;gx<4;gx++){const c=exCol(1,-12+gx*8,-50-gz*12,8,12);c.gx=gx;c.gz=gz;c.nx=4}
  exWall('x',Z1+.5,-X-1,X+1,G,H,m.panel,[{c:0,w:8,y:F,h:7}]);exWall('x',Z0-.5,-X-1,X+1,G,H,m.panel,[{c:0,w:6,y:F,h:5}]);exWall('z',-X-.5,Z0,Z1,G,H,m.panel);exWall('z',X+.5,Z0,Z1,G,H,m.panel);exSlab(-X-1,X+1,Z0-1,Z1+1,H+1,1,m.ceil);
  for(const s of[-1,1]){exSlab(s>0?19:-X,s>0?X:-19,-67,-57,F+3.6,.8);exTrim(s>0?19:-X,s>0?X:-19,-67,-57,F+3.6);exAddGong(s*25,F+6.6,-62,-s*Math.PI/2,1);decoW(s*22.5,G,-62,1.2,33,1.2,m.gold,3);
   for(const z of[-38,-50,-74,-86])exPilaster(s*25.2,z,z<-44&&z>-80?G:F,z<-44&&z>-80?60:24,1.6,-s*Math.PI/2);exScreen(s*25.92,F+16,-50,-s*Math.PI/2,12,7.5,s>0?1:3);exScreen(s*25.92,F+16,-74,-s*Math.PI/2,12,7.5,s>0?5:1);exLed(s*25.9,F+21.6,-62,-s*Math.PI/2,52,1.4,'МАРЖИН-КОЛЛ|ГАЗ −61%|▼ ПРОДАВАЙ|СИРОП −44%|ПЕП −100%|АНГИДРИД +900%|▼ КРАХ',.02*s);
   exDesk(s*15,-38.5,s>0?-Math.PI/2:Math.PI/2,s>0?1:3);exDesk(s*9,-87,0,s>0?5:0);addBoxW(s*21,F,-35.5,2.6,1.2,2.6,m.marble,2);addBoxW(s*21,F,-87.5,2.6,1.2,2.6,m.marble,2);L5.statues.push([s>0?'bull':'bear',s*21,F+1.2,-87.5,s>0?-.5:.5,.62],[s>0?'bear':'bull',s*21,F+1.2,-35.5,s>0?-2.6:2.6,.62])}
  // верхняя полка с облигацией: только с пампа
  exSlab(22,X,-80,-72,F+8.4,.6);exBond(24,F+9.6,-76,1);
  exDoor(0,F,Z0-.5,6,5,false,'ХРАНИЛИЩЕ');                                      // 2
  wsign('ТОРГОВАЯ ЯМА',0,F+10,Z0+.06,0,14,2.2,'#ffcf6a','#0b0b10');
  plight(0,F+14,-62,0xffc070,.8,56);plight(0,-2,-62,0xff2a3a,1.1,44);plight(-18,F+7,-38,0xffb060,.5,24);plight(18,F+7,-38,0xffb060,.5,24);plight(-16,F+7,-86,0x2bff84,.5,26);plight(16,F+7,-86,0xff2a3a,.5,26);
  const t=m.grid.map.clone();t.needsUpdate=true;t.repeat.set(13,9);const pl=deco(new THREE.PlaneGeometry(52,36).rotateX(-Math.PI/2),m.grid.clone(),0,G+.2,-62);pl.material.map=t;pl.userData.noCast=true;L5.gridT=[t]}
 /* === ШЛЮЗ ХРАНИЛИЩА (передышка) === z −112…−93 */
 {exSlab(-5,5,-112,-93,F,2);exWall('z',-5.5,-112,-93,F-2,F+9,m.panel);exWall('z',5.5,-112,-93,F-2,F+9,m.panel);exSlab(-6,6,-112,-93,F+9.5,.5,m.ceil);const d=deco(new THREE.TorusGeometry(4.6,.5,10,36),m.gold,0,F+4,-111);d.userData.dyn=1;const d2=deco(new THREE.TorusGeometry(4.1,.12,6,36),m.neonR,0,F+4,-110.6);d2.userData.dyn=1;for(const s of[-1,1]){exScreen(s*4.94,F+3.4,-98,-s*Math.PI/2,4,2.5,4);exLed(s*4.93,F+6.2,-102,-s*Math.PI/2,14,.7,'УРОВЕНЬ ДОСТУПА: НАСЛЕДНИК|ВЕС АКТИВА: ВЕСЬ ГАЗ МИРА',.03)}plight(0,F+6,-102,0xffb060,.6,20)}
 /* === 5-3 ХРАНИЛИЩЕ === центр (0,EX_CZ), зал 88×88: сплошной пол без пропастей, стеклянная печать 40×40 в центре,
    вокруг неё четыре тройки столбов. Столбы здесь не опускаются ниже пола (min 2): бегать можно везде. */
 {const X=44,C=EX_CZ,Z0=C-44,Z1=-112,H=F+34;
  const isCol=(i,j)=>(Math.abs(i)===3&&Math.abs(j)<=1)||(Math.abs(j)===3&&Math.abs(i)<=1);
  for(let j=-5;j<=5;j++){let st=null;const z=C+j*8;for(let i=-5;i<=6;i++){const free=i<=5&&!isCol(i,j)&&!(Math.abs(i)<=2&&Math.abs(j)<=2);if(free&&st===null)st=i;if(!free&&st!==null){exSlab(st*8-4,(i-1)*8+4,z-4,z+4,F,j===-5||j===5||st===-5||i-1===5?36:16);st=null}}
   for(let i=-5;i<=5;i++)if(isCol(i,j)){const c=exCol(2,i*8,z,8,8,(i+j)%2?4:2);c.gx=i+3;c.gz=j+3;c.nx=7;c.min=2}}
  exTrim(-20,20,C-20,C+20,F);
  {const g=deco(new THREE.BoxGeometry(40,1,40),m.seal,0,F-.5,C);g.userData.dyn=1;level.push(g);solid(0,F-1,C,40,1,40);L5.sealBox=boxes[boxes.length-1];L5.seal=g;const L=[];for(let i=-2;i<=2;i++){L.push([i*8,.02,0,.35,.12,40],[0,.02,i*8,40,.12,.35])}for(const s of[-1,1])L.push([s*19.8,.02,0,.5,.14,40],[0,.02,s*19.8,40,.14,.5]);const fr=deco(exBoxes(L),m.gold,0,F,C);fr.userData.dyn=1;L5.sealF=fr;
   const rg=deco(new THREE.RingGeometry(14.4,15.2,56).rotateX(-Math.PI/2),m.neonG.clone(),0,F+.1,C);rg.userData.dyn=1;L5.sealR=rg;const rg2=deco(new THREE.RingGeometry(5.4,6,40).rotateX(-Math.PI/2),rg.material,0,F+.1,C);rg2.userData.dyn=1;L5.sealR2=rg2;
   const b=exBottle(0,-92,C,1.35);L5.vault=b;plight(0,-6,C,0x2bff84,1.6,46)}
  exWall('x',Z1+.5,-X-1,X+1,G,H,m.panel,[{c:0,w:10,y:F,h:9}]);exWall('x',Z0-.5,-X-1,X+1,G,H,m.panel);exWall('z',-X-.5,Z0,Z1,G,H,m.panel);exWall('z',X+.5,Z0,Z1,G,H,m.panel);exSlab(-X-1,X+1,Z0-1,Z1+1,H+1,1,m.ceil);
  for(const sx of[-1,1])for(const sz of[-1,1]){addBoxW(sx*35,F,C+sz*35,4.4,H-F,4.4,m.marble,4);decoW(sx*35,F,C+sz*35,5,.8,5,m.gold,2);decoW(sx*35,F+9,C+sz*35,5,.5,5,m.gold,2)}
  for(const s of[-1,1]){for(const z of[-38,-18,18,38])exPilaster(s*43.1,C+z,F,30,1.8,-s*Math.PI/2);exLed(s*43.9,F+23,C,-s*Math.PI/2,80,1.8,s>0?'▲ БЫК|▲ ПОКУПАЙ|+900%':'▼ МЕДВЕДЬ|▼ ПРОДАВАЙ|−900%',.03*s);exScreen(s*43.92,F+15,C,-s*Math.PI/2,20,11,s>0?0:1);
   {const L=[],K=[];for(let y=0;y<4;y++)for(let z=0;z<4;z++){L.push([0,y*2.4,-18+z*2.6,.4,2.1,2.3]);K.push([-s*.25,y*2.4,-18+z*2.6,.1,.3,.3])}const g=new THREE.Group();g.position.set(s*43.7,F+1.4,C-10);g.add(new THREE.Mesh(exBoxes(L),m.steel),new THREE.Mesh(exBoxes(K),m.gold));mapGroup.add(g)}
   exAddGong(s*42.6,F+6.4,C,-s*Math.PI/2,2);exAddGong(s*26,F+6.4,C+s*42.6,s>0?Math.PI:0,2)}
  wsign('ХРАНИЛИЩЕ',0,F+17,Z0+.06,0,18,2.8,'#ffcf6a','#0b0b10');exScreen(0,F+25,Z0+.06,0,22,9,4);exBond(0,F+1.2,Z0+3,2);
  plight(0,F+18,C,0xffc070,1,74);plight(-32,F+8,C+30,0xff2a3a,.7,40);plight(32,F+8,C-30,0x2bff84,.7,40);plight(32,F+8,C+30,0xffb060,.5,38);plight(-32,F+8,C-30,0xffb060,.5,38)}
 /* === 5-4 ЦЕПЬ === якорная плита под донышком бутылки, z −300 */
 exBuildChain();
 dust([[-20,20,-12,32,F,24],[-24,24,-90,-34,F,28],[-42,42,EX_CZ-42,-114,F,30]],800,0xffcf8a);
 exLink();addBeacon(0);addBeacon(1);addBeacon(2);exReset();
 mapAnims.push(dt=>{if(!L5)return;for(const b of L5.bottles)if(Math.abs(b.position.z-P.pos.z)<110)exBottleUpd(b,dt);for(const v of L5.gongs){v.spin=Math.max(0,v.spin-dt*.6);v.sw.rotation.x=Math.sin(lvT*9)*.35*v.spin;v.gm.color.setHex(L5.gongT>0?0x503000:EX_A)}for(const b of L5.bonds)if(!b.got){b.g.rotation.y+=dt*1.6;b.g.position.y=b.y+Math.sin(lvT*2+b.i)*.15}})}

/* ---------- ЦЕПЬ: плита, бутылка сверху, шахта → море → небо ---------- */
function exBuildChain(){const m=EXM,z=EX_PZ,F=EX_F;const g=new THREE.Group();g.position.set(0,0,z);mapGroup.add(g);
 addBoxW(0,F-1.6,z,16,1.6,16,m.steel,3);decoW(0,F-.02,z,14.6,.06,14.6,m.colT,4);exTrim(-8,8,z-8,z+8,F);for(const s of[-1,1])for(const q of[-1,1]){addBoxW(s*7.2,F,z+q*7.2,1.2,1.4,1.2,m.gold,2);decoW(s*7.2,F-2.6,z+q*7.2,1.6,1.2,1.6,m.black,2)}
 const L5c=L5.chain={g,links:[],z};const lg=new THREE.TorusGeometry(.62,.2,6,12);lg.scale(1,1.5,1);const im=new THREE.InstancedMesh(lg,m.steel,4*13),o=new THREE.Object3D();let k=0;for(const s of[-1,1])for(const q of[-1,1])for(let i=0;i<13;i++){const t=i/12;o.position.set(s*(7.2-t*2.4),F+1.6+i*1.72,z+q*(7.2-t*2.4));o.rotation.set(0,(i%2)*Math.PI/2+Math.atan2(s,q),0);o.updateMatrix();im.setMatrixAt(k++,o.matrix)}im.userData.dyn=1;im.frustumCulled=false;mapGroup.add(im);L5c.im=im;
 // донышко бутылки с люком
 const b=exBottle(0,F+23,z,1.55);L5c.bot=b;const bt=new THREE.Group();bt.position.set(0,F+23,z);mapGroup.add(bt);L5c.bt=bt;const disc=new THREE.Mesh(new THREE.CylinderGeometry(13.4,11.4,1.4,28),new THREE.MeshStandardMaterial({color:0x1f7a40,roughness:.1,metalness:.3,transparent:true,opacity:.75,envMap:ENV}));bt.add(disc);const rim=new THREE.Mesh(new THREE.TorusGeometry(4.2,.5,8,32).rotateX(Math.PI/2),m.gold);rim.position.y=-.7;bt.add(rim);const hat=new THREE.Mesh(new THREE.CircleGeometry(4,32).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({color:0x04140a}));hat.position.y=-.76;bt.add(hat);L5c.hat=hat;
 // шахта
 const t=tex(256,256,(q,w,h)=>{q.fillStyle='#14141a';q.fillRect(0,0,w,h);for(let y=0;y<4;y++)for(let x=0;x<4;x++){q.fillStyle=['#1a1a22','#101016','#1e1a16','#15151d'][(x*3+y*5)%4];q.fillRect(x*64+3+(y%2)*16,y*64+3,58,58)}q.fillStyle='#b27e26';q.fillRect(0,0,w,10);q.fillStyle='#ff2a3a';q.fillRect(30,120,60,6);q.fillStyle='#2bff84';q.fillRect(160,190,60,6)},1,1);t.repeat.set(12,8);L5c.t=t;
 const sh=new THREE.Mesh(new THREE.CylinderGeometry(26,26,160,24,1,true),new THREE.MeshBasicMaterial({map:t,side:THREE.BackSide,color:0x9a9aa8}));sh.position.set(0,F,z);sh.userData.dyn=1;mapGroup.add(sh);L5c.sh=sh;
 const sun=new V3(.4,.6,-.5).normalize();L5c.sky=isleSky(sun);L5c.sky.visible=false;
 const low=new THREE.Group();low.position.set(0,-60,z);low.visible=false;mapGroup.add(low);const sea=new THREE.Mesh(new THREE.CircleGeometry(420,48).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x2f9ccc,fog:true}));low.add(sea);const is=(x,zz,r,c,h)=>{const q=new THREE.Mesh(new THREE.ConeGeometry(r,h,9),new THREE.MeshBasicMaterial({color:c}));q.position.set(x,h/2-1,zz);low.add(q)};is(0,0,62,0xe8d49a,3);is(0,-8,48,0x3c8a3c,9);is(-8,-26,26,0x2f7030,22);is(16,10,9,0xf2ead8,9);is(0,-34,12,0xb03048,17);L5c.low=low;
 const cm=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.75,depthWrite:false,fog:false});L5c.cl=[];for(let i=0;i<18;i++){const a=i*2.39,r=34+((i*17)%44),q=new THREE.Mesh(new THREE.IcosahedronGeometry(6+((i*5)%7),1),cm);q.scale.y=.45;q.position.set(Math.cos(a)*r,((i*23)%150)-60,z+Math.sin(a)*r);q.visible=false;q.userData.dyn=1;mapGroup.add(q);L5c.cl.push(q)}
 plight(0,F+9,z,0x9fffc8,1,40)}
/* этап подъёма: 0 шахта, 1 море, 2 небо */
function exChainUpd(dt){const C=L5.chain,S=story,near=P.pos.z<-240;C.sh.visible=near&&(C.st||0)<1;if(!near){if(C.on){C.on=0;exAir(0)}C.sky.visible=false;C.low.visible=false;for(const q of C.cl)q.visible=false;return}
 if(!C.on){C.on=1;C.st=0;C.k=0;exAir(1)}const wi=S.phase==='exit'||S.phase==='done'?2:S.room===3?Math.min(2,S.wi):0;if(wi!==C.st){C.st=wi;exAir(wi+1);sfx('boom',.7);shake=Math.max(shake,.6);banner(wi===1?'ТОЛЩА МОРЯ':'НЕБО!');if(wi===1)for(let i=0;i<5;i++)puff(new V3(rnd(-7,7),EX_F+1,EX_PZ+rnd(-7,7)),30,0xbfeaff,10,1,-4)}
 C.k+=dt;C.t.offset.y-=dt*1.5;shake=Math.max(shake,.035);C.sh.visible=wi===0;C.sky.visible=wi===2;C.low.visible=wi===2;if(wi===2){C.sky.position.copy(camera.position);C.sky.material.uniforms.uT.value=lvT;C.low.position.y=Math.max(-190,-50-C.k*0);C.lowY=(C.lowY==null?-40:C.lowY)-dt*7;C.low.position.y=Math.max(-210,C.lowY)}else C.lowY=-40;
 for(const q of C.cl){q.visible=wi===2;q.position.y-=dt*26;if(q.position.y<-80)q.position.y+=150}
 if(Math.random()<dt*(wi===1?40:14))puff(new V3(rnd(-16,16),EX_F+rnd(8,20),EX_PZ+rnd(-16,16)),1,wi===1?0xbfeaff:wi===2?0xffffff:0xffb060,2,1.1,wi===1?26:34);
 // обломки: одинаковы у всех — по времени уровня
 const n=Math.floor(lvT/1.9);if(S.room===3&&S.phase==='fight'&&C.n!==n){C.n=n;const h=k=>{const v=Math.sin(n*12.9898+k*78.233)*43758.5453;return v-Math.floor(v)};exDrop((h(1)-.5)*13,EX_PZ+(h(2)-.5)*13,1.15,1.7+h(3)*.9,16,0x9a948a,true,EX_F)}
 const pull=S.phase==='exit'||S.phase==='done'?Math.min(1,(C.pull=(C.pull||0)+dt/4.5)):0;if(S.phase==='fight')C.pull=0;const y=EX_F+23-pull*17.5;C.bot.position.y=y;C.bt.position.y=y;C.im.position.y=-pull*0;C.im.visible=pull<.85;C.hat.material.color.setHex(pull>.3?0x2bff84:0x04140a);if(pull>=1)L5.escDone=true;exFlash(pull>.72?(pull-.72)/.28:0,'#d8ffe8')}
/* воздух: 0 биржа, 1 шахта, 2 море, 3 небо */
function exAir(k){if(!L5||!scene.fog)return;const c=[[0x0c0824,0x1c0c38,30,165],[0x18061c,0x240a24,28,120],[0x04306c,0x064884,14,80],[0x68c4ff,0x8cdcff,90,420]][k];scene.background=new THREE.Color(c[0]);scene.fog.color.setHex(c[1]);scene.fog.near=c[2];scene.fog.far=c[3];L5.hemi.intensity=[.6,.5,.66,.85][k];L5.dl.intensity=[.55,.45,.35,1.1][k];L5.hemi.color.setHex([0x8478f0,0x8850d8,0x3c9cf0,0x8cd4ff][k]);L5.hemi.groundColor.setHex([0xa0244c,0xa01830,0x10407c,0x6cac48][k])}
function exFlash(k,col){let e=document.getElementById('exfl');if(!e){if(k<=0)return;e=document.createElement('div');e.id='exfl';e.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:4;opacity:0';($('syr').parentNode||document.body).appendChild(e)}e.style.background=col||'#fff';e.style.opacity=Math.max(0,Math.min(1,k))}

/* ---------- сброс и очистка ---------- */
function exClearFx(){if(!L5)return;for(const f of L5.fx)scene.remove(f.m);L5.fx=[];for(const q of L5.drops){scene.remove(q.mk);scene.remove(q.f);scene.remove(q.b)}L5.drops=[];for(const t of L5.tapes)scene.remove(t.m);L5.tapes=[];for(const a of L5.auras||[])exAuraKill(a);L5.auras=[];L5.debt=null}
function exReset(){if(!L5)return;exClearFx();L5.intro={t:0};L5.fin=null;L5.crash=null;L5.escDone=false;L5.gongT=0;L5.mkT=9;for(const b of L5.bonds){b.got=false;b.g.visible=true}exColsHome(-9);exSealSet(false);exGlassSet(true);if(L5.chain){L5.chain.pull=0;L5.chain.st=0}exFlash(0);exAir(0)}
function exColsHome(room){for(const c of L5.cols)if(room===-9||c.room===room){c.tier=c.t0;c.st='';c.warn=null;c.launch=0;c.sp=40;c.top=exTop(c.tier);c.box.max.y=c.top;c.box.min.y=c.top-c.H;c.g.position.y=c.top}}
function exSealSet(broken){const on=!broken,i=boxes.indexOf(L5.sealBox);if(on&&i<0)boxes.push(L5.sealBox);if(!on&&i>=0)boxes.splice(i,1);L5.seal.visible=L5.sealF.visible=L5.sealR.visible=L5.sealR2.visible=on;if(!on&&level.includes(L5.seal))level.splice(level.indexOf(L5.seal),1);if(on&&!level.includes(L5.seal))level.push(L5.seal)}
function exRoomReset(){if(!L5||!story)return;exClearFx();L5.fin=null;L5.gongT=0;L5.mkT=9;exColsHome(story.room)}
function exClear(){if(!L5)return;exClearFx();exFlash(0);const b=document.getElementById('bossBar2');if(b)b.hidden=true;L5=null}

/* ---------- кадр уровня ---------- */
function exHint(id,txt){if(!L5.hint)L5.hint={};if(L5.hint[id])return;L5.hint[id]=1;feed.unshift({label:txt,t:6})}
function updL5(dt){const S=story;if(!L5||!S)return;L5.t+=dt;L5.gongT-=dt;exColsUpd(dt);exDropsUpd(dt);
 for(const f of L5.fx){f.t-=dt;if(f.m.material)f.m.material.opacity=.14+.26*Math.abs(Math.sin(T*18));if(f.up)f.up(f,dt)}L5.fx=L5.fx.filter(f=>{if(f.t<=0)scene.remove(f.m);return f.t>0});
 if(typeof exFoesUpd==='function')exFoesUpd(dt);
 // лифт: 5 секунд спуска
 const I=L5.intro;if(!I.land){if(S.room>=0)I.land=1;else if(P.alive&&P.grounded&&P.pos.y<EX_F+1){I.land=1;sfx('slam',.7);shake=Math.max(shake,.3);puff(new V3(P.pos.x,EX_F+.2,P.pos.z),30,0xffcf8a,7,.6,5)}if(S.room<0&&P.alive&&P.pos.y>EX_TY-2)exHint('glass','ЗАБЕРИСЬ НА АЛТАРЬ, ПРЫГНИ НА СТЕКЛО И НАЖМИ C')}if(I.land)I.t+=dt;if(L5.roof)L5.roof.visible=!!I.land;{const k=Math.max(0,Math.min(1,(5.2-I.t)/1.2)),on=I.land&&I.t<5.2&&S.room<0;for(const s of L5.shaft){s.t.offset.y-=dt*2.2*k;s.p.visible=on||s.p.position.z>50}if(L5.cage)L5.cage.position.y=EX_F+(on?Math.sin(I.t*31)*.012*k:0);
  if(on){shake=Math.max(shake,.02*k);if(P.alive&&state==='play'){P.pos.x=Math.max(-2.5,Math.min(2.5,P.pos.x));P.pos.z=Math.max(47.6,Math.min(52.4,P.pos.z))}if(I.t>.9&&!I.a){I.a=1;feed.unshift({label:'«…ПОКУПАЙ… НА ПАДЕНИИ…»',t:4});exTone(.5,'sawtooth',70,52,.08)}if(I.t>2.8&&!I.b){I.b=1;feed.unshift({label:'ЗАВЕЩАНИЕ ПЕПСШТЕЙНА ИСПОЛНЯЕТСЯ',t:4})}}
  else if(I.land&&!I.o){I.o=1;L5.cage.visible=false;sfx('door',.8);shake=Math.max(shake,.15);if(S.room<0){banner('ЧЁРНЫЙ ПОНЕДЕЛЬНИК');if(exHost())setDoor(doors[0],true,true);exHint('slam','УДАР В ПОЛ: СТОЛБ ▼, СОСЕД ▲')}}
  if(I.t<.3){L5.cage.visible=true;I.o=0}}
 // высота полёта (для финального удара) и последняя твёрдая опора
 if(P.grounded){if(!L5.wasG)L5.lastFall=L5.airY-P.pos.y;L5.airY=P.pos.y;const c=exColAt(P.pos.x,P.pos.z,P.pos.y,1);if(!c&&P.pos.y>EX_F-1&&P.alive)L5.safe.copy(P.pos)}else L5.airY=Math.max(L5.airY,P.pos.y);L5.wasG=P.grounded;
 if(P.alive&&P.pos.y<-7&&!L5.crash&&state==='play'){P.pos.copy(L5.safe);P.pos.y+=.3;P.vel.set(0,0,0);P.slam=false;P.iT=0;hurt(20);P.iT=1;banner('МАРЖИН-КОЛЛ: −20 HP')}
 // падение врагов в бездну
 if(exHost())for(const e of enemies.slice()){if(e.dead||e.remote||ENEMY[e.type].fly)continue;if(e.pos.y<-1.5){if(ENEMY[e.type].boss){if(typeof exBossFell==='function')exBossFell(e)}else{addStyle('МАРЖИН-КОЛЛ',90);damage(e,9999,99,'margin')}}
  else if(!ENEMY[e.type].boss)exHop(e,dt)}
 // рынок
 if(S.phase==='fight'&&exHost()){L5.mkT-=dt;if(S.room===1&&S.wi>=1&&L5.mkT<=0){L5.mkT=12;const L=S.wi===1?['chess','flat']:['rise','wave','fall'];exMarket(1,L[L5.mkN++%L.length]);if(S.wi>=2&&L5.mkN%3===0)setTimeout(()=>{if(L5&&story&&story.room===1)exCrash(1,2)},2200)}}
 if(S.room===0&&S.phase==='fight'){exHint('kill','УБИЙСТВО НА СТОЛБЕ — СТОЛБ ПРОСЕДАЕТ');exHint('gong','ВЫСТРЕЛИ В ГОНГ У ДВЕРИ — ГРАФИК ПЕРЕВЕРНЁТСЯ')}
 if(S.room===2&&S.phase==='fight'){exHint('bg1','ГОНГ НА СТЕНЕ: СТОЛБЫ ВЗЛЕТАЮТ И ПОДБРАСЫВАЮТ ЗВЕРЕЙ');if(L5.gongN>0)exHint('bg2','ПОДНЯТЫЙ СТОЛБ — СТЕНА: ЗАМАНИ НА НЕЁ ТАРАН')}
 // облигации
 for(const b of L5.bonds)if(!b.got&&P.alive&&b.p.distanceTo(new V3(P.pos.x,P.pos.y+1,P.pos.z))<1.7){b.got=true;b.g.visible=false;addStyle('ОБЛИГАЦИЯ',150);bankAdd(500);sfx('frag');puff(b.p,40,EX_G,8,.8,2);const n=L5.bonds.filter(q=>q.got).length;banner('ОБЛИГАЦИЯ '+n+' / '+L5.bonds.length+' · +500 ★')}
 // статуи быка и медведя, как только модели загрузились
 if(L5.statues.length&&typeof exStatue==='function'&&exStatue(L5.statues[0]))L5.statues.shift();
 exCrashUpd(dt);exChainUpd(dt);exBar2()}
/* враги запрыгивают на столбы, если упёрлись в стенку */
function exHop(e,dt){if(e.exAir>0)e.exAir-=dt;if(e.stun>0||e.wind>0||e.leaping||e.shk>0||e.dashT>0||!e.onGround){e.hopT=0;e.hx=e.pos.x;e.hz=e.pos.z;return}const mv=Math.hypot(e.pos.x-(e.hx??0),e.pos.z-(e.hz??0));e.hx=e.pos.x;e.hz=e.pos.z;e.hopT=mv<e.speed*dt*.25?(e.hopT||0)+dt:0;
 if(e.hopT>.3){let t=null,b=1e9;for(const c of targets()){const d=Math.hypot(c.pos.x-e.pos.x,c.pos.z-e.pos.z);if(d<b){b=d;t=c}}if(t&&b>2.6){e.hopT=-.4;e.vel.y=10.6;e.vel.x=(t.pos.x-e.pos.x)/b*e.speed;e.vel.z=(t.pos.z-e.pos.z)/b*e.speed;e.onGround=false}}}
/* обвал хранилища: печать лопается, бутылка рвётся вверх → все на якорной плите */
function exCrashUpd(dt){const S=story;if(!L5.crash){if(S.room===2&&S.phase==='clear'){L5.crash={t:0};banner('ОБВАЛ РЫНКА');sfx('boom',1.2);shake=1;for(const c of L5.cols)if(c.room===2){c.st='gone';c.goneT=60;c.sp=9+Math.random()*9;c.warn=null}}return}
 const C=L5.crash;C.t+=dt;const t=C.t;if(S.room>2){if(!C.end){C.end=1;exFlash(0)}return}
 shake=Math.max(shake,.12+t*.05);if(Math.random()<dt*14)puff(new V3(rnd(-18,18),EX_F+.3,EX_CZ+rnd(-18,18)),8,Math.random()<.5?EX_G:0xffffff,9,.8,-3);L5.sealR.material.color.setHex(Math.sin(t*24)>0?EX_R:0xffffff);
 if(L5.vault)L5.vault.position.y=-92+t*t*2.2;if(t>1.2&&!C.a){C.a=1;banner('ПЕЧАТЬ ЛОПАЕТСЯ — БУТЫЛКА РВЁТСЯ ВВЕРХ');sfx('crack',1)}
 if(t>3&&!C.b){C.b=1;sfx('boom',1.4);blast(new V3(0,EX_F,EX_CZ),16,EX_G);exSealSet(true);for(let i=0;i<6;i++)puff(new V3(rnd(-16,16),EX_F+1,EX_CZ+rnd(-16,16)),40,0x9fffc8,16,1.4,4)}
 exFlash(t<3.1?0:t<4?(t-3.1)/.9:1-(t-4.1),'#d8ffe8');
 if(t>3&&P.vel.y<-11)P.vel.y=-11;if(t>4&&!C.c){C.c=1;L5.vault.position.y=-92;if(P.alive){P.pos.set(rnd(-2,2),EX_F+.05,EX_PZ+5);P.vel.set(0,0,0);P.slam=false;P.yaw=0;P.pitch=.3}L5.safe.set(0,EX_F,EX_PZ);S.cp.set(0,EX_F,EX_PZ+5);banner('ДЕРЖИСЬ ЗА ЦЕПЬ')}}
/* вторая полоса босса */
function exBar2(){const bs=enemies.filter(e=>(e.type==='bull'||e.type==='bear')&&!e.dead);let el=document.getElementById('bossBar2');if(bs.length<2){if(el)el.hidden=true;return}
 if(!el){el=document.createElement('div');el.id='bossBar2';el.style.cssText='position:absolute;left:50%;top:124px;transform:translateX(-50%);width:min(520px,62%);text-align:center;text-shadow:0 2px 4px #000';el.innerHTML='<div style="font:400 15px/1 \'Russo One\',Arial,sans-serif;color:#ff9a9a;letter-spacing:.06em;margin-bottom:5px"></div><i style="display:block;height:11px;border-radius:6px;background:rgba(0,0,0,.6);overflow:hidden;border:1px solid rgba(255,160,160,.45)"><b style="display:block;height:100%;background:linear-gradient(90deg,#4a0008,#ff2a3a);transition:width .15s"></b></i>';$('bossBar').parentNode.appendChild(el)}
 const f=enemies.find(e=>ENEMY[e.type]&&ENEMY[e.type].boss&&!e.dead),o=bs.find(e=>e!==f);el.hidden=false;el.firstChild.textContent=ENEMY[o.type].name;el.querySelector('b').style.width=Math.max(0,o.hp/(o.maxHp||1)*100)+'%'}
const EX_EPI='<b>КОНЕЦ ТОРГОВ</b>Биржа обвалилась до дна, и дно тоже обвалилось. Бутылка с газом всего мира пробила остров, море и облака. Внутри кто-то впервые открыл глаза. <i>Люк в донышке захлопнулся за твоей спиной.</i>';
LEVELS.push({id:'l5',n:5,name:'ЧЁРНЫЙ ПОНЕДЕЛЬНИК',sub:'Биржа под островом. Пол — это график: удар в пол роняет твой столб и поднимает соседние, парирование подбрасывает, гонг переворачивает рынок.',
 desc:'Пол из столбов-свечей растёт и рушится от твоих ударов. На дне биржи — хранилище со всем газом мира.',boss:'Бык и Медведь',diff:7,par:600,build:buildL5,start:[0,36,64],open:[],
 rooms:[{name:'ОПЕРАЦИОННЫЙ ЗАЛ',trig:[-22,22,-13,28.6],bounds:[-21.6,21.6,-13.6,34.2],cp:[0,9.6,31.5],entry:0,exit:1,
   sp:[[-8,6,2],[8,6,2],[0,6,10],[-8,6,18],[8,6,18],[-17,6,-4],[17,6,-4],[0,6,-9],[-16,6,20],[16,6,20],[0,6,2]],waves:[{vend:4,can:3},{broker:1,vend:3,drone:2},{broker:2,can:3,ticker:1}]},
  {name:'ТОРГОВАЯ ЯМА',trig:[-25,25,-90,-35],bounds:[-25.6,25.6,-91.8,-32.2],cp:[0,6,-34],entry:1,exit:2,
   sp:[[-12,6,-50],[4,6,-50],[-4,6,-62],[12,6,-62],[-12,6,-74],[4,6,-74],[0,6,-85],[-14,6,-84],[14,6,-84],[-18,6,-84],[18,6,-84],[-8,6,-40]],waves:[{vend:4,can:3,ticker:1},{broker:2,vend:3,drone:2,ticker:1},{collector:1,broker:1,can:4,ticker:1},{collector:2,broker:1,vend:2,drone:2}]},
  {name:'ХРАНИЛИЩЕ',trig:[-43,43,-199,-114.5],bounds:[-43.6,43.6,-199.6,-112.4],cp:[0,6,-114],entry:2,exit:null,bossAt:[0,6,-156],
   sp:[[-12,6,-146],[12,6,-146],[-12,6,-166],[12,6,-166],[0,6,-190],[-38,6,-156],[38,6,-156]],waves:[{bull:1,bear:1}]},
  {name:'ЦЕПЬ',trig:[-9,9,-309,-291],bounds:[-10,10,-310,-290],cp:[0,6,-295],entry:null,exit:null,
   sp:[[-4,6,-303],[4,6,-303],[0,6,-300],[-4,6,-297],[4,6,-297],[0,6,-305]],waves:[{ticker:1,drone:2,can:2},{ticker:2,vend:2,can:2},{drone:4,ticker:2}]}]});
