/*DBR-BEGIN*/
/* ================= Дебаг-комната (аркада) и панель тестера: только ник «torch» =================
   Карта 'dbg' — ровное поле с сеткой и стенами по краям. Панель — клавиша ` (или F7) в любой игре тестера.
   F8 — остановка времени мира (игрок двигается), F9 — телепорт к прицелу.
   Хуки (patch_debug.py): DBR1 кадр, DBR2 updWaves, DBR3 reset, DBR4 begin, DBR5 setMap, DBR6 dt мира, DBR7 updFx,
   DBR8 pointerlockchange, DBR9 ноуклип в updPlayer, <!--DBR10--> кнопка карты в меню, DBR11 loadMap. */
const DBR={open:false,stop:false,k:1,noclip:false,hud:true,cols:false,n:1,at:'aim',colM:null,colKey:'',fN:0,fT:0,fps:0,ms:0,calls:0,tris:0,hudT:0,ui:null,hd:null};
const DBR_W={x0:-70,x1:70,z0:-150,z1:30};
const DBR_NAMES={vend:'Автомат',can:'Банка',drone:'Дрон',golem:'Голем',keto:'Кетональщик',jelly:'Медуза',banan:'Бананини',bambun:'Бамбун',
 boss:'Ген. директор',queen:'Карамельная Царица',alt:'Альтушка',pep:'Пепсштейн'};
// боссы, привязанные к своей арене: «здесь» — экспериментально (ИИ ждёт геометрию своего уровня)
const DBR_ARENA={queen:'ИИ живёт в резервуаре L2 — здесь только под полом',alt:'ездит по петле палубы L3 — здесь по той же петле',pep:'стоит на платформе храма L4 (0, 9, −129) — здесь висит в воздухе'};
function dbrOpen(){return DBR.open}
function dbrK(){return dbgOn()?(DBR.stop?0:DBR.k):1}
function dbrNoclip(){return DBR.noclip&&dbgOn()}
// подсветка кнопки карты; зовётся из setMap ещё до объявления DBR — трогать только DOM
function dbrMapSel(id){const b=document.getElementById('mapD');if(b){b.classList.toggle('sel',id==='dbg');b.setAttribute('aria-checked',id==='dbg')}}

/* ---------- карта ---------- */
function dbrBuild(){const W=DBR_W,cx=(W.x0+W.x1)/2,cz=(W.z0+W.z1)/2,w=W.x1-W.x0,d=W.z1-W.z0;
 scene.background=new THREE.Color(0x1a2131);scene.fog=new THREE.Fog(0x1a2131,140,330);
 const sky=makeSky(0x0c1322,0x2c3854,0x141926);mapGroup.add(sky);mapAnims.push(()=>sky.position.copy(camera.position));
 const hemi=new THREE.HemisphereLight(0xdfe8ff,0x3a3f4c,.62),sun=shadowLight(new THREE.DirectionalLight(0xfff4e0,.75),70,240);sun.position.set(40,90,-30);sun.target.position.set(0,0,-40);mapGroup.add(sun.target);addLights([hemi,sun]);
 // пол: плитка 10×10 м, тонкие линии через 1 м, жирные — через 10 м
 const ft=tex(512,512,(g,W2,H)=>{g.fillStyle='#3a404d';g.fillRect(0,0,W2,H);g.fillStyle='#424957';g.fillRect(0,0,W2/2,H/2);g.fillRect(W2/2,H/2,W2/2,H/2);
  g.fillStyle='rgba(255,255,255,.16)';for(let i=1;i<10;i++){const p=Math.round(i*W2/10);g.fillRect(p-1,0,2,H);g.fillRect(0,p-1,W2,2)}
  g.fillStyle='rgba(255,207,26,.75)';g.fillRect(0,0,W2,5);g.fillRect(0,0,5,H)},w/10,d/10,true);
 ft.magFilter=THREE.LinearFilter;
 const fl=deco(new THREE.PlaneGeometry(w,d).rotateX(-Math.PI/2),M(0xffffff,{map:ft,roughness:.85,metalness:0}),cx,0,cz);fl.receiveShadow=true;level.push(fl);
 solid(cx,-2,cz,w+2,2,d+2);
 // оси: X — красная, Z — синяя, начало координат — белый крест
 deco(new THREE.BoxGeometry(w,.02,.12),new THREE.MeshBasicMaterial({color:0xff4d5e}),cx,.012,0);
 deco(new THREE.BoxGeometry(.12,.02,d),new THREE.MeshBasicMaterial({color:0x4d8bff}),0,.013,cz);
 deco(new THREE.CylinderGeometry(.6,.6,.03,24),new THREE.MeshBasicMaterial({color:0xffffff}),0,.015,0);
 // стены по краям — с коллизией
 const wallM=M(0xffffff,{map:stripeTex('#59627c','#6a7590',8,w/4,1),roughness:.7}),capM=new THREE.MeshBasicMaterial({color:0xffcf1a}),H=9;
 for(const [x,z,ww,dd] of [[cx,W.z0-.5,w+2,1],[cx,W.z1+.5,w+2,1],[W.x0-.5,cz,1,d],[W.x1+.5,cz,1,d]]){addBox(x,0,z,ww,H,dd,wallM);deco(new THREE.BoxGeometry(ww+.02,.25,dd+.02),capM,x,H,z)}
 const sg=deco(new THREE.PlaneGeometry(26,6.5),new THREE.MeshBasicMaterial({map:signTex('ДЕБАГ-КОМНАТА','#ffcf1a','#141a28',1024,256,'bold 120px "Russo One",Arial'),transparent:true}),0,5,W.z0+.02);sg.userData.noCast=1;
 const sg2=deco(new THREE.PlaneGeometry(22,3.2),new THREE.MeshBasicMaterial({map:signTex('`  —  ПАНЕЛЬ   ·   F8 — СТОП   ·   F9 — ТЕЛЕПОРТ','#e8eefc','#141a28',1024,150,'bold 52px Rubik,Arial')}),0,1.7,W.z0+.03);sg2.userData.noCast=1;
 // полигон движения у правой стены: ступени .5/1/2/4 м, столб для отскоков, гейзер
 const bm=M(0x6b7590,{roughness:.6}),hm=M(0xffcf1a,{roughness:.5});
 [.5,1,2,4].forEach((h,i)=>addBox(48,0,4-i*6,5,h,4,i%2?bm:hm));
 addBox(60,0,-30,2.4,14,2.4,bm);addBox(40,0,-48,10,6,1.2,hm);
 addPad(56,0,-12,0,22,0);
 // ориентиры высоты: шесты 1..5 м
 for(let i=1;i<=5;i++)deco(new THREE.BoxGeometry(.12,i,.12),new THREE.MeshBasicMaterial({color:i%2?0xffffff:0xffcf1a}),-60+i*2.5,i/2,20);
 mapB={x0:W.x0,x1:W.x1,z0:W.z0,z1:W.z1};
 spawns=[[-50,-120],[50,-120],[-50,0],[50,0],[0,-130],[0,-60],[-40,-60],[40,-60],[-20,-20],[20,-20]].map(([x,z])=>new V3(x,0,z))}
function dbrStart(){wave=0;toSpawn=[];$('wave').textContent='ДЕБАГ-КОМНАТА';$('left').textContent='` — панель';banner('ДЕБАГ-КОМНАТА · ` — ПАНЕЛЬ');P.pos.set(0,.05,10);P.yaw=0}
function dbrWaves(dt){spawnTick(dt);DBR.lt=(DBR.lt||0)-dt;if(DBR.lt<=0){DBR.lt=.3;$('wave').textContent='ДЕБАГ-КОМНАТА';$('left').textContent='врагов: '+enemies.filter(e=>!e.dead).length+' · ` — панель'}}

/* ---------- луч из прицела по коллизиям (boxes) и рельефу ---------- */
function dbrRay(maxD){const o=camera.position.clone(),d=new V3();camera.getWorldDirection(d);let best=maxD,nrm=null;
 for(const b of boxes){if(o.x>b.min.x&&o.x<b.max.x&&o.y>b.min.y&&o.y<b.max.y&&o.z>b.min.z&&o.z<b.max.z)continue;let t0=0,t1=best,ax=-1;
  for(let a=0;a<3;a++){const c=a?a>1?'z':'y':'x',dv=d[c];if(Math.abs(dv)<1e-9){if(o[c]<b.min[c]||o[c]>b.max[c]){t0=1e9;break}continue}
   let ta=(b.min[c]-o[c])/dv,tb=(b.max[c]-o[c])/dv;if(ta>tb){const q=ta;ta=tb;tb=q}if(ta>t0){t0=ta;ax=a}if(tb<t1)t1=tb;if(t0>t1)break}
  if(t0<=t1&&t0<best&&t0>0){best=t0;nrm=ax}}
 if(!TERR&&d.y<-1e-4){const t=-o.y/d.y;if(t>0&&t<best){best=t;nrm=1}}
 if(TERR){for(let t=.5;t<best;t+=.5){const x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t;if(TERR.h(x,z)>y){best=t;nrm=1;break}}}
 return{p:o.addScaledVector(d,best),hit:best<maxD,top:nrm===1&&d.y<0,d}}
function dbrSpot(){const r=dbrRay(90);let p=r.p;if(DBR.at!=='aim'||!r.hit){const f=new V3(-Math.sin(P.yaw),0,-Math.cos(P.yaw));p=P.pos.clone().addScaledVector(f,14)}
 else if(!r.top){const back=r.d.clone().setY(0);if(back.lengthSq()>1e-6)p.addScaledVector(back.normalize(),-2.2)}
 p.y=groundAt(p.x,p.z,(r.top?p.y:P.pos.y+1.5)+.3);return p}
function dbrTeleport(){const r=dbrRay(400);if(!r.hit){banner('ТЕЛЕПОРТ: ПРИЦЕЛ В ПУСТОТУ');return}const p=r.p.clone();
 if(!r.top){const back=r.d.clone().setY(0);if(back.lengthSq()>1e-6)p.addScaledVector(back.normalize(),-1)}p.y=groundAt(p.x,p.z,p.y+.6)+.05;
 P.pos.copy(p);P.vel.set(0,0,0);P.slam=false;P.dashT=0;puff(new V3(p.x,p.y+1,p.z),30,0xffcf1a,6,.5);sfx('dash');banner('ТЕЛЕПОРТ')}

/* ---------- враги и боссы ---------- */
function dbrTypes(){const all=[...new Set([...(typeof TYPES!=='undefined'?TYPES:[]),...Object.keys(ENEMY)])].filter(t=>ENEMY[t]);
 return{mobs:all.filter(t=>!ENEMY[t].boss),boss:all.filter(t=>ENEMY[t].boss)}}
function dbrArenaOf(t){for(const L of LEVELS)for(let j=0;j<L.rooms.length;j++){const w=L.rooms[j].waves||[];if(w.some(x=>x&&x[t]))return{id:L.id,j}}return null}
function dbrSpawn(t){if(state!=='play'||!ENEMY[t])return;if(mode==='coop'&&!isHost){banner('СПАВН — ТОЛЬКО У ХОСТА');return}
 if(t==='pep'&&typeof loadPep==='function')loadPep();if(t==='alt'&&typeof loadGirls==='function')loadGirls();
 const base=dbrSpot(),n=ENEMY[t].boss?1:DBR.n;
 for(let i=0;i<n;i++){const a=i/n*Math.PI*2,rr=n>1?2.2+n*.35:0,p=base.clone().add(new V3(Math.cos(a)*rr,0,Math.sin(a)*rr));if(n>1)p.y=groundAt(p.x,p.z,base.y+1);
  try{spawnEnemy(t,p)}catch(err){console.error('dbrSpawn',t,err);banner('ОШИБКА СПАВНА: '+t);return}}
 if(DBR_ARENA[t]&&curMap!==({queen:'l2',alt:'l3',pep:'l4'})[t])feed.unshift({label:'ЭКСП.: '+DBR_ARENA[t],t:4})}
function dbrBosses(){return enemies.filter(e=>!e.dead&&!e.remote&&ENEMY[e.type]&&ENEMY[e.type].boss)}
function dbrBossHp(k){const bs=dbrBosses();if(!bs.length){banner('НЕТ БОССА');return}for(const e of bs){e.hp=Math.max(.5,(e.maxHp||ENEMY[e.type].hp)*k)}banner('БОСС: '+Math.round(k*100)+'% HP')}
function dbrNextPhase(){const bs=dbrBosses();if(!bs.length){banner('НЕТ БОССА');return}
 for(const e of bs){if(e.type==='pep'){damage(e,1e6,99,'x');continue}const th={boss:.5,queen:.5,alt:.55}[e.type]||.5;if(e.hp>e.maxHp*th)e.hp=e.maxHp*(th-.04);else e.hp=Math.max(.5,e.maxHp*.02)}banner('БОСС: СЛЕДУЮЩАЯ ФАЗА')}
function dbrKillAll(quiet){for(const e of enemies.slice())if(!e.dead&&!e.remote){if(quiet)kill(e,'x',true);else damage(e,1e6,99,'x')}toSpawn=[];telegraphs.forEach(t=>scene.remove(t.m));telegraphs=[];banner(quiet?'ВРАГИ УБРАНЫ':'ВРАГИ УБИТЫ')}
function dbrClearProj(){let n=0;proj=proj.filter(p=>{if(p.owner==='enemy'&&!p.dhead){scene.remove(p.m);if(p.mark)scene.remove(p.mark);n++;return false}return true});
 if(typeof quakes!=='undefined'){quakes.forEach(q=>{if(q.m)scene.remove(q.m);if(q.c)scene.remove(q.c)});quakes=[]}
 if(typeof wrings!=='undefined'){wrings.forEach(w=>scene.remove(w.m));wrings=[]}
 if(typeof kmarks!=='undefined'){for(const k of kmarks){scene.remove(k.m);scene.remove(k.f)}kmarks=[]}
 telegraphs.forEach(t=>scene.remove(t.m));telegraphs=[];banner('СНАРЯДЫ УБРАНЫ: '+n)}

/* ---------- игрок, время, отладка ---------- */
function dbrNoclipMove(dt,wish){const sp=k('ShiftLeft')||k('ShiftRight')?48:22;P.vel.set(wish.x*sp,(k('Space')?14:0)-(k('KeyC')?14:0),wish.z*sp);P.dashT=0;P.slam=false;P.slide=false;P.pos.addScaledVector(P.vel,dt);return{ground:false,wall:null}}
function dbrFull(){if(!P.alive)return;P.hp=100;P.stam=3;gas=100;coinCh=4;banner('ПОЛНОЕ HP')}
function dbrStyle(i){styleV=i>=7?STYLE_MAX:RANK_T[i]+5;banner('СТИЛЬ: '+['D','C','B','A','S','SS','SSS','SSS+'][Math.min(7,i)])}
function dbrSetStop(v){DBR.stop=v;banner(v?'ВРЕМЯ ОСТАНОВЛЕНО':'ВРЕМЯ ИДЁТ'+(DBR.k!==1?' ×'+DBR.k:''));dbrSync()}
function dbrCols(){const want=DBR.cols&&dbgOn()&&state!=='menu',key=curMap+':'+boxes.length;
 if(DBR.colM&&(!want||DBR.colKey!==key)){scene.remove(DBR.colM);DBR.colM.geometry.dispose();DBR.colM=null}
 if(!want||DBR.colM)return;const a=new Float32Array(boxes.length*72);let i=0;
 for(const b of boxes){const x=[b.min.x,b.max.x],y=[b.min.y,b.max.y],z=[b.min.z,b.max.z],v=(p,q,r)=>{a[i++]=x[p];a[i++]=y[q];a[i++]=z[r]};
  for(const q of[0,1])for(const r of[0,1]){v(0,q,r);v(1,q,r)}for(const p of[0,1])for(const r of[0,1]){v(p,0,r);v(p,1,r)}for(const p of[0,1])for(const q of[0,1]){v(p,q,0);v(p,q,1)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(a,3));
 const m=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:0x3dff7a,transparent:true,opacity:.8,depthTest:true,fog:false}));m.frustumCulled=false;m.renderOrder=5;scene.add(m);DBR.colM=m;DBR.colKey=key}

/* ---------- панель ---------- */
function dbrUI(){if(DBR.ui)return;const st=document.createElement('style');st.textContent=`
#dbrP{position:fixed;right:14px;top:56px;z-index:62;width:340px;max-height:calc(100vh - 70px);overflow:auto;background:rgba(10,14,24,.94);border:1px solid #ffcf1a;color:#eef;font:12px/1.35 Rubik,Arial,sans-serif;padding:10px 12px;box-shadow:0 6px 30px rgba(0,0,0,.55);display:none}
#dbrP h4{margin:0 0 4px;font:700 13px Oswald,Arial;letter-spacing:.18em;color:#ffcf1a}#dbrP h5{margin:9px 0 4px;font:600 11px Rubik;letter-spacing:.12em;color:#9fb3d9;text-transform:uppercase}
#dbrP .row{display:flex;flex-wrap:wrap;gap:4px;margin:3px 0;align-items:center}#dbrP small{color:#8b97b3}
#dbrP button{background:#1c2438;color:#fff;border:1px solid #3b4a6e;padding:3px 7px;font:12px Rubik,Arial;cursor:pointer}#dbrP button:hover{border-color:#ffcf1a}
#dbrP button.on{background:#ffcf1a;color:#111;border-color:#ffcf1a}#dbrP button.x{opacity:.75;font-style:italic}
#dbrP .bs{display:grid;grid-template-columns:1fr auto auto;gap:4px;align-items:center;margin:2px 0}#dbrP label{display:flex;align-items:center;gap:6px;margin:2px 0;cursor:pointer}
#dbrHud{position:fixed;left:10px;top:74px;z-index:61;font:11px/1.35 monospace;color:#cfe;background:rgba(0,0,0,.6);padding:3px 7px;display:none;pointer-events:none;white-space:pre;text-align:left}
#mapD{grid-column:1/-1}#mapD .art{height:5vh;min-height:30px;background:linear-gradient(0deg,rgba(255,207,26,.5) 2px,transparent 2px) 0 0/22px 22px,linear-gradient(90deg,rgba(255,207,26,.5) 2px,transparent 2px) 0 0/22px 22px,#1a2131}`;
 document.head.appendChild(st);const d=document.createElement('div');d.id='dbrP';document.body.appendChild(d);const h=document.createElement('div');h.id='dbrHud';document.body.appendChild(h);DBR.ui=d;DBR.hd=h;
 d.addEventListener('mousedown',e=>e.stopPropagation());d.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b)return;dbrAct(b.dataset.a,b.dataset.v);b.blur()});
 d.addEventListener('change',e=>{const c=e.target.closest('[data-c]');if(!c)return;const n=c.dataset.c;if(n in DBG){DBG[n]=c.checked;dbgSave()}else DBR[n]=c.checked;dbrSync()})}
function dbrRender(){const d=DBR.ui,T2=dbrTypes(),b=(a,v,t,cl='')=>`<button data-a="${a}" data-v="${v}" class="${cl}">${t}</button>`,ck=(n,t,v)=>`<label><input type="checkbox" data-c="${n}" ${v?'checked':''}>${t}</label>`;
 const bossRows=T2.boss.map(t=>{const ar=dbrArenaOf(t),ex=DBR_ARENA[t];return`<div class="bs"><span>${DBR_NAMES[t]||ENEMY[t].name||t}</span>${b('spawn',t,ex?'здесь*':'здесь',ex?'x':'')}${ar?b('arena',ar.id+':'+ar.j,'арена '+ar.id.toUpperCase()+' →'):'<span></span>'}</div>`}).join('');
 d.innerHTML=`<h4>ДЕБАГ · TORCH</h4><small>\` или F7 — открыть/закрыть · F8 — стоп-время · F9 — телепорт к прицелу</small>
 <h5>Враги</h5><div class="row">${T2.mobs.map(t=>b('spawn',t,DBR_NAMES[t]||t)).join('')}</div>
 <div class="row"><small>сколько:</small>${[1,3,5,10].map(n=>b('n',n,'×'+n,DBR.n===n?'on':'')).join('')}<small style="margin-left:6px">где:</small>${b('at','aim','прицел',DBR.at==='aim'?'on':'')}${b('at','front','перед собой',DBR.at!=='aim'?'on':'')}</div>
 <h5>Боссы</h5>${bossRows}<small>* привязан к своей арене: в дебаг-комнате — эксперимент, честный бой — кнопка «арена»</small>
 <h5>Бой</h5><div class="row">${b('kill',0,'Убить всех')}${b('kill',1,'Убрать тихо')}${b('proj',0,'Очистить снаряды')}</div>
 <div class="row"><small>HP босса:</small>${[1,.6,.5,.25,.1,.01].map(k=>b('bhp',k,Math.round(k*100)+'%')).join('')}${b('phase',0,'След. фаза')}</div>
 <h5>Время мира</h5><div class="row">${b('stop',0,DBR.stop?'▶ Пустить':'⏸ Стоп',DBR.stop?'on':'')}${[.1,.25,.5,1,2,4].map(k=>b('k',k,'×'+k,!DBR.stop&&DBR.k===k?'on':'')).join('')}</div><small>игрок двигается и стреляет при любой скорости мира</small>
 <h5>Игрок</h5>${ck('god','Бессмертие',DBG.god)}${ck('ammo','Бесконечные патроны, газ и крышки',DBG.ammo)}${ck('fly','Полёт (Space — вверх, C — вниз)',DBG.fly)}${ck('noclip','Ноуклип (сквозь стены, Shift — быстрее)',DBR.noclip)}
 <div class="row">${b('tp',0,'Телепорт к прицелу')}${b('full',0,'Полное HP')}</div>
 <div class="row"><small>стиль:</small>${['D','C','B','A','S','SS','SSS'].map((r,i)=>b('style',i,r)).join('')}</div>
 <h5>Отладка</h5>${ck('hud','FPS, кадр, draw calls, треугольники',DBR.hud)}${ck('cols','Показать коллизии (boxes)',DBR.cols)}
 <div class="row">${b('room',0,'В дебаг-комнату')}${b('menu',0,'В меню')}</div>`}
function dbrSync(){if(DBR.ui&&DBR.open)dbrRender();dbrCols()}
function dbrAct(a,v){if(a==='spawn')dbrSpawn(v);else if(a==='arena'){const[id,j]=v.split(':');dbrShow(false);dbgGo(id,+j)}
 else if(a==='n'){DBR.n=+v;dbrSync()}else if(a==='at'){DBR.at=v;dbrSync()}
 else if(a==='kill')dbrKillAll(v==='1');else if(a==='proj')dbrClearProj();else if(a==='bhp')dbrBossHp(+v);else if(a==='phase')dbrNextPhase();
 else if(a==='stop')dbrSetStop(!DBR.stop);else if(a==='k'){DBR.k=+v;DBR.stop=false;banner('ВРЕМЯ МИРА ×'+DBR.k);dbrSync()}
 else if(a==='tp'){dbrShow(false);dbrTeleport()}else if(a==='full')dbrFull();else if(a==='style')dbrStyle(+v);
 else if(a==='room')dbrGoRoom();else if(a==='menu'){dbrShow(false);toMenu()}}
function dbrGoRoom(){dbrShow(false);setMap('dbg');if(typeof __ugBegin==='function')__ugBegin('solo',null);else begin('solo',null)}
function dbrShow(on){dbrUI();if(on&&!(dbgOn()&&state==='play'))on=false;DBR.open=on;if(on){dbrRender();fireHeld=altHeld=false;try{document.exitPointerLock&&document.exitPointerLock()}catch(e){}}
 DBR.ui.style.display=on?'block':'none';if(!on&&state==='play'&&!locked)lock()}
addEventListener('keydown',ev=>{if(!dbgOn()||state!=='play'||ev.repeat)return;const c=ev.code;
 if(c==='Backquote'||c==='F7'){ev.preventDefault();dbrShow(!DBR.open)}else if(c==='F8'){ev.preventDefault();dbrSetStop(!DBR.stop)}else if(c==='F9'){ev.preventDefault();dbrTeleport()}});
document.addEventListener('pointerlockchange',()=>{if(document.pointerLockElement&&DBR.open){DBR.open=false;if(DBR.ui)DBR.ui.style.display='none'}});

/* ---------- кадр: HUD (FPS, draw calls), коллизии, кнопка карты в меню ---------- */
function dbrFrame(dt){const on=dbgOn();
 if(!on){if(DBR.open)dbrShow(false);if(DBR.hd&&DBR.hd.style.display!=='none')DBR.hd.style.display='none';if(DBR.colM)dbrCols();if(!renderer.info.autoReset)renderer.info.autoReset=true;return}
 if(DBR.open&&state!=='play')dbrShow(false);
 const ri=renderer.info,hon=DBR.hud&&state!=='menu';
 if(hon){ri.autoReset=false;DBR.calls=ri.render.calls;DBR.tris=ri.render.triangles;ri.reset()}else if(!ri.autoReset)ri.autoReset=true;
 const now=performance.now();if(DBR.pf){const ms=now-DBR.pf;DBR.ms+=(ms-DBR.ms)*.1;DBR.fN++;DBR.fT+=ms}DBR.pf=now;
 DBR.hudT-=dt;if(DBR.hudT>0)return;DBR.hudT=.25;dbrUI();
 if(DBR.hd.style.display!==(hon?'block':'none'))DBR.hd.style.display=hon?'block':'none';
 if(hon){if(DBR.fT>0)DBR.fps=Math.round(DBR.fN*1000/DBR.fT);DBR.fN=0;DBR.fT=0;
  DBR.hd.textContent=`${DBR.fps} FPS · ${DBR.ms.toFixed(1)} мс\ndraw calls ${DBR.calls} · tris ${(DBR.tris/1000).toFixed(1)}k\nгеом ${ri.memory.geometries} · текст ${ri.memory.textures}\nврагов ${enemies.filter(e=>!e.dead).length} · снар ${proj.length} · boxes ${boxes.length}\nxyz ${P.pos.x.toFixed(1)} ${P.pos.y.toFixed(1)} ${P.pos.z.toFixed(1)}`+
   (DBR.stop?'\n⏸ ВРЕМЯ СТОИТ':DBR.k!==1?'\nмир ×'+DBR.k:'')+(DBR.noclip?'\nНОУКЛИП':DBG.fly?'\nПОЛЁТ':'')+(DBG.god?' · БЕССМ.':'')}
 dbrCols()}
setInterval(()=>{const b=document.getElementById('mapD');if(!b)return;const on=dbgOn();if(b.hidden===on)b.hidden=!on;if(!on&&mapId==='dbg'&&state==='menu')setMap('zavod')},500);
dbrUI();{const b=document.getElementById('mapD');if(b)b.onclick=()=>setMap('dbg')}
/*DBR-END*/
