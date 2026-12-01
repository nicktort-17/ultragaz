/* ===== Пепсштейн, модель 2 (models/mob_pep.json, blender/mob_pep.py) — сборка и анимации. Вклеивается в pep.js вместо PEP_V2.
 Тот же расчёт, что в blender/pep_anim.py и pep_trans.py. Узлы — по userData.name; поворот узла — Эйлер XYZ от позы в файле (q0), сдвиг — от p0.
 Корпус, боевые тайминги и попадания считает pep.js; R.v2 — признак новой модели. Старая models/pep.json — запасная (PEP_NEW=false или сбой загрузки). */
const _p2e=new THREE.Euler(0,0,0,'XYZ'),_p2q=new THREE.Quaternion(),_p2q2=new THREE.Quaternion(),_p2v=new V3(),_p2w=new V3(),_p2s=new V3(),_p2d=Math.PI/180;
const pep2k=(t,t0,d,a)=>t>=t0?(a==null?1:a)*Math.exp(-(t-t0)/d*4):0,pep2b=k=>1+2.2*Math.pow(k-1,3)+1.2*Math.pow(k-1,2);
function pep2find(root,n){let r=null;root.traverse(o=>{if(!r&&o.userData.name===n)r=o});return r}
function pep2r(o,x,y,z){o.quaternion.copy(o.userData.q0).multiply(_p2q.setFromEuler(_p2e.set(x||0,y||0,z||0)))}
function pep2p(o,x,y,z){o.position.copy(o.userData.p0);o.position.x+=x||0;o.position.y+=y||0;o.position.z+=z||0}
function pep2once(R,k,c){if(!c||R.once.has(k))return false;R.once.add(k);return true}
function pep2Mats(){const M={};PEP_T.traverse(o=>{if(!o.isMesh)return;const n=o.material.name;if(M[n])return;const m=M[n]=n==='glowv'?new THREE.MeshBasicMaterial({vertexColors:true,name:n}):o.material.clone();if(n==='glowv')return;
  for(const t of[m.map,m.roughnessMap])if(t&&t.magFilter!==THREE.NearestFilter){t.encoding=THREE.LinearEncoding;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}
  m.vertexColors=true;m.flatShading=false;m.side=THREE.FrontSide;m.envMap=ENV;m.envMapIntensity=.7;if(n==='syr')m.depthWrite=false});
 M.screen=new THREE.MeshBasicMaterial({map:pepTickTex().tx});return M}
function pep2Clone(n,M){const o=pep2find(PEP_T,n).clone(true);o.position.set(0,0,0);o.quaternion.identity();o.scale.set(1,1,1);
 o.traverse(m=>{m.userData.p0=m.position.clone();m.userData.q0=m.quaternion.clone();if(!m.isMesh)return;const k=m.material.name;m.material=M[k]||M.pal;m.castShadow=k==='pal';m.receiveShadow=false;if(k==='syr')m.renderOrder=3});return o}
/* табло: рисунок атласа → живая лента котировок */
function pep2Screen(o,i,M){o.traverse(m=>{if(!m.isMesh)return;const g=m.geometry=m.geometry.clone(),a=g.attributes.uv;let u0=9,u1=-9,v0=9,v1=-9;for(let k=0;k<a.count;k++){u0=Math.min(u0,a.getX(k));u1=Math.max(u1,a.getX(k));v0=Math.min(v0,a.getY(k));v1=Math.max(v1,a.getY(k))}
  const b=new Float32Array(a.count*2);for(let k=0;k<a.count;k++){b[k*2]=(a.getX(k)-u0)/(u1-u0||1)*.7+i*.17;b[k*2+1]=1-(a.getY(k)-v0)/(v1-v0||1)}g.setAttribute('uv',new THREE.BufferAttribute(b,2));m.material=M.screen;m.castShadow=false})}
function pep2Assemble(g){const M=pep2Mats(),R={M,g,v2:1,once:new Set(),hp:{},cur:{}},F=pep2find;
 R.host=pep2Clone('HOST',M);R.p1=pep2Clone('PH1',M);R.p2=pep2Clone('PH2',M);R.p3=pep2Clone('PH3',M);g.add(R.p1,R.p2,R.p3);R.p1.scale.setScalar(PEP_SC[1]);R.p2.scale.setScalar(PEP_SC[2]);R.p3.scale.setScalar(PEP_SC[3]);
 const P1=n=>F(R.p1,'P1_'+n),P2=n=>F(R.p2,'P2_'+n),P3=n=>F(R.p3,'P3_'+n),H=n=>F(R.host,'H_'+n),LR=f=>({L:f('L'),R:f('R')});
 R.b1=P1('body');R.b1y=R.b1.position.y;R.seat1=P1('seat');R.ban1=P1('banner');R.gun=LR(s=>P1('gun'+s));R.bar=LR(s=>P1('bar'+s));R.mz=LR(s=>P1('mz'+s));R.pod=LR(s=>P1('pod'+s));R.pm=LR(s=>P1('pm'+s));
 R.l1=[0,1,2,3].map(i=>pepLeg(R.p1,P1('hip'+i),P1('knee'+i),1.75,2.95));
 R.pel=P2('pelvis');R.pely=R.pel.position.y;R.chest=P2('chest');R.seat2=P2('seat');R.neck2=P2('neck');R.skF=P2('skirtF');R.skB=P2('skirtB');
 R.arm=LR(s=>P2('arm'+s));R.elb=LR(s=>P2('elb'+s));R.fist=LR(s=>P2('fist'+s));R.thigh=LR(s=>P2('thigh'+s));R.knee2=LR(s=>P2('knee'+s));R.foot2=LR(s=>P2('foot'+s));
 R.b3=P3('body');R.b3y=R.b3.position.y;R.seat3=P3('seat');R.core=P3('core');R.dome=P3('dome');R.halo=P3('halo');R.cab=P3('cables');
 R.wing=[0,1,2,3,4,5].map(i=>{const w=P3('wing'+i);pep2Screen(P3('scr'+i),i,M);return{w,q0:w.quaternion.clone(),s:i<3?-1:1}});R.tooth=[...Array(12).keys()].map(i=>P3('tooth'+i));
 R.pod3=LR(s=>P3('pod'+s));R.pm3=LR(s=>P3('pm'+s));R.can=LR(s=>P3('can'+s));R.cm=LR(s=>P3('cm'+s));R.l3=[0,1,2,3,4,5,6,7].map(i=>pepLeg(R.p3,P3('hip'+i),P3('knee'+i),3.6,5.6));
 R.hd=H('head');R.jaw=H('jaw');R.neck=H('neck');R.tor=H('torso');R.hips=H('hips');R.harm=LR(s=>H('arm'+s));R.hfore=LR(s=>H('fore'+s));R.hhand=LR(s=>H('hand'+s));R.hleg=LR(s=>H('leg'+s));R.hshin=LR(s=>H('shin'+s));
 for(const k of['hd','jaw','neck','tor'])R[k+'q']=R[k].quaternion.clone();R.hdHome={par:R.hd.parent,pos:R.hd.position.clone(),s:R.hd.scale.clone()};R.hdBase=R.hdq;
 R.HN={hips:R.hips,torso:R.tor,neck:R.neck,head:R.hd,jaw:R.jaw};for(const s of['L','R'])Object.assign(R.HN,{['arm'+s]:R.harm[s],['fore'+s]:R.hfore[s],['hand'+s]:R.hhand[s],['leg'+s]:R.hleg[s],['shin'+s]:R.hshin[s]});
 // мишень старика прежнего размера: сам он стал ростом с игрока
 R.hbox=new THREE.Mesh(new THREE.BoxGeometry(1.1,1.8,1.1).translate(0,.55,0),new THREE.MeshBasicMaterial({visible:false}));R.hbox.name='hitbox';R.host.add(R.hbox);
 const tag=(o,w)=>o.traverse(m=>{if(m.isMesh)m.userData.pw=w}),ms=o=>{const a=[];o.traverse(m=>{if(m.isMesh)a.push(m)});return a};tag(R.host,'host');tag(R.core,'core');for(const o of R.tooth)tag(o,'core');tag(R.dome,'dome');
 const mh=ms(R.host);R.hl={1:ms(R.p1).concat(mh),2:ms(R.p2).concat(mh),3:ms(R.p3).concat(mh),61:mh};R.hph=1;
 R.coreG=pepGlow(0xff5a20,4);R.core.add(R.coreG);R.eyeG=pepGlow(0xff8a20,.3);R.hd.add(R.eyeG);R.eyeG.position.set(0,.15,.28);
 R.shield=new THREE.Mesh(new THREE.IcosahedronGeometry(1,2),new THREE.MeshBasicMaterial({color:0xff9a3a,transparent:true,opacity:.22,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));
 R.shieldW=new THREE.Mesh(R.shield.geometry,new THREE.MeshBasicMaterial({color:0xffc060,transparent:true,opacity:.5,wireframe:true,blending:THREE.AdditiveBlending,depthWrite:false}));R.shield.add(R.shieldW);R.shield.visible=false;R.b1.add(R.shield);R.shield.position.set(0,1.5,.3);
 const bm=()=>new THREE.MeshBasicMaterial({color:0xff4a1e,transparent:true,opacity:.85,blending:THREE.AdditiveBlending,depthWrite:false}),cyl=new THREE.CylinderGeometry(1,1,1,10,1,true).translate(0,.5,0).rotateX(Math.PI/2);R.beamG=cyl;
 R.beam2=new THREE.Mesh(cyl,bm());R.beams3=[new THREE.Mesh(cyl,bm()),new THREE.Mesh(cyl,bm())];const am=new THREE.MeshBasicMaterial({color:0xff2a1a,transparent:true,opacity:.5,blending:THREE.AdditiveBlending,depthWrite:false});R.aim3=[new THREE.Mesh(cyl,am),new THREE.Mesh(cyl,am)];
 R.cable=new THREE.Mesh(new THREE.CylinderGeometry(.06,.06,1,6,1,true).translate(0,.5,0).rotateX(Math.PI/2),new THREE.MeshStandardMaterial({color:0x2a2a30,metalness:.8,roughness:.4}));for(const b of[R.beam2,...R.beams3,...R.aim3,R.cable]){b.visible=false;scene.add(b)}
 R.mzG={L:pepGlow(0xff4a20,1.6),R:pepGlow(0xff4a20,1.6)};R.cm.L.add(R.mzG.L);R.cm.R.add(R.mzG.R);R.mzG.L.visible=R.mzG.R.visible=false;R.ventG=pepGlow(0xff6a20,2.8);R.chest.add(R.ventG);R.ventG.position.set(0,1.17,1.25);R.ventG.visible=false;
 R.hostAt=0;pepHostTo(R,1);return R}
/* старик в полёте: мировая точка сиденья + сдвиг, сам висит на группе врага */
function pep2HostFree(R,pos,q){if(R.host.parent!==R.g){R.g.add(R.host);R.hostAt=-1}R.host.scale.setScalar(1);R.host.visible=true;R.host.position.copy(R.g.worldToLocal(_p2w.copy(pos)));R.g.getWorldQuaternion(_p2q2).invert();R.host.quaternion.copy(_p2q2).multiply(q)}
function pep2Legs(R,on){for(const s of['L','R'])R.hleg[s].visible=on}

/* ---------- старик: позы в градусах ---------- */
function pep2HostPose(t,o){const S=Math.sin,br=S(t*1.7),P={legL:[-80,0,0],legR:[-80,0,0],shinL:[74,0,0],shinR:[74,0,0],armL:[-26,0,0],armR:[-26,0,0],foreL:[-54,0,0],foreR:[-54,0,0],handL:[38,0,0],handR:[38,0,0],torso:[0,0,0],head:[0,0,0],jaw:[6,0,0],neck:[2*br,0,0],hips:[0,0,0]};
 if(o.stand){const k=o.wk||0,w=o.walk||0,sw=S(w),cw=Math.cos(w);P.legL=[-20*sw*k-4,0,0];P.legR=[20*sw*k-4,0,0];P.shinL=[26*Math.max(0,S(w+1.9))*k+7,0,0];P.shinR=[26*Math.max(0,S(w+1.9+Math.PI))*k+7,0,0];P.hips=[0,6*sw*k,4*cw*k];P.torso=[10,-8*sw*k,-4*cw*k];
  P.armL=[-12+16*sw*k,0,4];P.armR=[-12-16*sw*k,0,-4];P.foreL=[-22,0,0];P.foreR=[-22,0,0];P.handL=[8,0,0];P.handR=[8,0,0]}
 if(o.wind){P.armR=[P.armR[0]+58*o.wind,0,-14*o.wind];P.foreR[0]-=40*o.wind}
 if(o.flick){P.armR=[P.armR[0]-92*o.flick,0,-10*o.flick];P.foreR[0]+=46*o.flick;P.handR[0]-=46*o.flick}
 if(o.raise)for(const [s,k] of[['L',1],['R',-1]]){P['arm'+s]=[P['arm'+s][0]-112*o.raise,0,22*k*o.raise];P['fore'+s][0]+=20*o.raise;P['hand'+s][0]-=50*o.raise}
 if(o.beg){const b=o.beg;for(const [s,k] of[['L',1],['R',-1]]){P['arm'+s]=[-44*b+5*S(t*5+k),0,6*k*b];P['fore'+s]=[-62*b+5*S(t*5+k),0,-14*k*b];P['hand'+s]=[-18*b,0,0]}}
 P.torso=[P.torso[0]+(o.lean||0)*57+1.6*br,P.torso[1]+2*S(t*.9),P.torso[2]+(o.scream?S(t*13)*2.5:0)];
 if(o.scream){P.jaw=[30+4*S(t*30),0,0];P.head=[-12+3*S(t*23),4*S(t*11),0]}else if(o.talk){P.jaw=[6+17*Math.abs(S(t*11)),0,0];P.head=[4*S(t*5),5*S(t*2.3),4*S(t*3.1)]}else P.head=[2*S(t*1.1),5*S(t*.7),2*S(t*1.6)];
 if(o.sleep){P.head=[13+3*br,10,14];P.jaw=[4+3*br,0,0];P.torso=[14+2*br,0,5]}
 if(o.daze){P.head=[16+9*S(t*3.1),26*S(t*2.6),14*Math.cos(t*2.6)];P.torso=[8+3*S(t*2),5*S(t*2.2),6*S(t*2.2)];P.jaw=[16,0,0];P.armL=[-30+5*S(t*2.2),0,8];P.armR=[-30-5*S(t*2.2),0,-8];P.foreL=[-46,0,0];P.foreR=[-46,0,0]}
 return P}
function pep2Host(e,R,dt,o){const t=T+(e?e.seed||0:0);if(e&&e.talk>0){e.talk-=dt;o.talk=1}const P=pep2HostPose(t,o);
 if(o.look&&!o.daze&&!o.sleep){R.hd.getWorldPosition(_p2v);_p2w.copy(o.look).sub(_p2v);R.hd.parent.getWorldQuaternion(_p2q2).invert();_p2w.applyQuaternion(_p2q2);P.head[1]+=pepC(Math.atan2(_p2w.x,_p2w.z),-.9,.9)/_p2d;P.head[0]+=pepC(-Math.atan2(_p2w.y,Math.hypot(_p2w.x,_p2w.z)),-.45,.2)/_p2d}
 const k=Math.min(1,dt*14);for(const n in P){const v=P[n],c=R.hp[n]||(R.hp[n]=v.slice());for(let i=0;i<3;i++)c[i]+=(v[i]-c[i])*k;pep2r(R.HN[n],c[0]*_p2d,c[1]*_p2d,c[2]*_p2d)}}
/* спящий босс у портика */
function pep2Sleep(pr,dt){const R=pr.R;pep2p(R.b1,0,-1.6+Math.sin(pr.t*1.3)*.03,0);pep2r(R.b1,.13,0,0);pep2r(R.ban1,.25,0,0);pep2Host(null,R,Math.max(dt,.016),{sleep:1});pr.g.updateMatrixWorld(true);
 for(const L of R.l1){if(!L.init){_pv2.copy(L.rest).multiplyScalar(1.22);pr.g.localToWorld(_pv2);_pv2.y=PEP_Y;L.foot.copy(_pv2);L.init=true}pepIK(L,L.foot)}}

/* ---------- общая развилка: вызывается из pepAnim ---------- */
function pep2Anim(e,R,ac,at,t,dt,V){const g=R.g;
 if(ac!==R.lastAc){R.lastAc=ac;R.once.clear()}
 if(ac!==20&&ac!==40&&!R.wreck&&ac!==61){R.host.position.set(0,0,0);R.host.quaternion.identity();R.host.scale.setScalar(1/PEP_SC[pepPh(ac)]);pep2Legs(R,pepPh(ac)!==2)}else pep2Legs(R,!(ac===40&&at<3.2));
 if(ac===20){pep2T12(e,R,at,t,dt,V);return}if(ac===40){pep2T23(e,R,at,t,dt,V);return}
 if(V.v1)pep2P1(e,R,ac,at,t,dt,V);if(V.v2)pep2P2(e,R,ac,at,t,dt,V);if(V.v3)pep2P3(e,R,ac,at,t,dt,V)}
const pep2puff=(o,x,y,z,n,hex,sp,l,gr)=>{o.localToWorld(_p2v.set(x,y,z));pepPuff(_p2v,n,hex,sp,l,gr)};
const pep2shake=(e,v)=>{shake=Math.max(shake,v*Math.max(.15,sndV(e.pos.x,e.pos.y,e.pos.z)))};

/* ---------- фаза I: трон-паук ---------- */
function pep2P1(e,R,ac,at,t,dt,V){const g=R.g,S=Math.sin,C=R.cur,sp=e.spd||0;let low=.035*S(t*1.9),bob=0,tilt=0,roll=0,spread=1,pod=0,o={look:V.look};
 R.dist1=(R.dist1||0)+sp*dt;const mv=pepC(sp/3);bob=.07*S(R.dist1*2.6)*mv;roll=.022*S(R.dist1*1.3)*mv;tilt=.03*mv;
 let spin=2;
 if(ac===5){const r=pepE(pepC((at-.6)/.9)),st=pepE(pepC((at-1.75)/.22))*(1-pepC((at-2.0)/.08));low=1.6*(1-r)+.22*pep2k(at,1.5,.8)-.30*st+.40*pep2k(at,2.06,.7);tilt=.13*(1-r)-.16*st+.08*pep2k(at,2.06,.6);roll=at>.45&&at<1.15?S(t*34)*.05:0;spin=30*pepC((at-1.1)/.8);pod=.5*pep2b(pepC((at-1.4)/.3))*(1-pepE(pepC((at-1.9)/.3)));if(at<1.4)pod=0;
  o={look:at>.45?V.look:null,sleep:at<.4,scream:at>1.4&&at<2.6,raise:at>1.6?pep2b(pepC((at-1.6)/.3))*(1-pepE(pepC((at-2.4)/.4))):0};
  R.p1.updateMatrixWorld(true);R.l1.forEach((L,i)=>{const q=pepC((at-.7-i*.12)/.3);_pv2.copy(L.rest).multiplyScalar(1.22-.22*r);g.localToWorld(_pv2);_pv2.y=PEP_Y+(q>0&&q<1?.9*S(Math.PI*q):0);if(i%4===0||i===2){_pv2.y+=2.4*st}L.ov=_pv2.clone();L.foot.copy(_pv2);L.foot.y=PEP_Y;L.init=true;L.up=false;if(pep2once(R,'leg'+i,q>=1))pepPuff(L.foot,6,0xd8c8b0,4,.6,-1)});
  if(pep2once(R,'steam',at>.5))for(const s of[-1,1])pep2puff(R.b1,s*1.02,2.9,-.8,14,0xe8e0d8,3,1,-2);
  if(pep2once(R,'slam',at>2.06)){pep2shake(e,.5);sfx('slam',.8);ring(new V3(e.pos.x,PEP_Y+.15,e.pos.z),7,0xffa030);pepPuff(_p2v.set(e.pos.x,PEP_Y+.3,e.pos.z),36,0xd8c8b0,8,.8,-1)}}
 else for(const L of R.l1)L.ov=null;
 const fire=ac===11&&at>.9&&at<3.3;
 if(ac===11){spin=at<.9?at/.9*34:at<3.3?34:Math.max(0,34-(at-3.3)*40);low+=.1*pepC(at/.6);tilt-=.035*pepC((at-.9)/.1)*(1-pepC((at-3.3)/.3));o.scream=fire;if(fire){bob+=.018*S(t*60);roll+=.012*S(t*47)}}
 ['L','R'].forEach((s,i)=>{pep2p(R.gun[s],0,0,fire?-Math.abs(S(t*38+i*2))*.09:0);pep2r(R.gun[s],fire?.02*S(t*60+i*2):0)});
 R.gsp=(R.gsp||0)+(spin-(R.gsp||0))*Math.min(1,dt*4);R.gan=(R.gan||0)+R.gsp*dt;pep2r(R.bar.L,0,0,R.gan);pep2r(R.bar.R,0,0,-R.gan);
 let pk=[0,0];if(ac===12){pod=(at<.5?pep2b(pepC(at/.45)):1)*(1-pepE(pepC((at-2)/.4)));o.raise=.35*pepC(at/.4)*(1-pepC((at-2)/.4));for(let i=0;i<12;i++){const k=pep2k(at,.6+i*.09,.3);pk[i%2]+=k*.10;tilt-=k*.010}}
 pep2r(R.pod.L,-.62*pod);pep2r(R.pod.R,-.62*pod);pep2p(R.pod.L,0,0,-pk[0]);pep2p(R.pod.R,0,0,-pk[1]);
 if(ac===13){const up=at<.64?pepE(pepC(at/.62)):1-pepC((at-.66)/.07);tilt=-.25*up+.10*pep2k(at,.73,.6);low+=-.38*up+.34*pep2k(at,.73,.7);o.scream=at>.4&&at<1.1;o.raise=.5*up;if(at<.74)for(const i of[0,2]){const L=R.l1[i];_pv2.copy(L.rest).multiplyScalar(.92+.12*up);_pv2.z+=.5*up;g.localToWorld(_pv2);_pv2.y=PEP_Y+3*Math.max(0,up);L.ov=_pv2.clone();L.foot.copy(_pv2).setY(PEP_Y)}}
 if(ac===14){o.wind=pepE(pepC(at/.40))*(1-pepC((at-.42)/.1));o.flick=at>.42?pep2b(pepC((at-.42)/.13))*(1-pepE(pepC((at-.85)/.4))):0;o.talk=at>.5}
 if(ac===15){const k=pepE(pepC(at/.4));o.raise=k;o.talk=1}
 if(ac===16){const k=pepE(pepC(at/.25));low+=(.95+.05*S(t*3))*k;roll=.085*S(t*2.2)*k;tilt=.13*k;spread=1.28;o={daze:1}}
 if(ac===17){const k=pepE(pepC(at/.7))*(1-pepE(pepC((at-2.6)/.5))),go=at>.9&&at<2.6;low+=.28*k;tilt=.15*k-(at<.4?.08*pepC(at/.3):0);roll=.012*S(t*18)*(go?1:0);o.scream=go;o.lean=.25*k;spread=1.22;if(go&&Math.random()<dt*20)pep2puff(R.b1,rnd(-1,1),rnd(-1,0),rnd(-1,1),2,0xffd060,6,.3,4)}
 const K=Math.min(1,dt*16);C.low=(C.low==null?low:C.low)+(low-(C.low==null?low:C.low))*K;C.tilt=(C.tilt||0)+(tilt-(C.tilt||0))*K;C.roll=(C.roll||0)+(roll-(C.roll||0))*K;pep2p(R.b1,0,-C.low+bob,0);pep2r(R.b1,C.tilt,0,C.roll);g.updateMatrixWorld(true);
 R.l1.forEach((L,i)=>{L.grp=(i===0||i===3)?0:1});const ch=ac===17;pepGait(R,R.l1,g,{thr:ch?2.2:1.45,dur:ch?.18:.32,lift:ch?.8:1.1,lead:ch?.12:.25,vx:V.vx,vz:V.vz,gy:V.gy,spread,onStep:L=>{if(Math.random()<.5)sfx('press',.25*Math.max(.2,sndV(L.foot.x,L.foot.y,L.foot.z)))}},dt);
 C.ban=(C.ban||0)+(pepC(sp/8)*.30-C.tilt*1.4+.05*S(t*2.1)-(C.ban||0))*Math.min(1,dt*5);pep2r(R.ban1,C.ban,0,-C.roll*1.5);pep2Host(e,R,dt,o)}

/* ---------- фаза II: мех-костюм ---------- */
const P2_BASE=o=>Object.assign({pel:0,lean:0,tw:0,hip:0,sway:0,thL:0,thR:0,knL:.05,knR:.05,shL:0,shR:0,elL:-.1,elR:-.1,abL:.1,abR:.1},o);
const P2_KNEEL=P2_BASE({thL:-1.30,knL:1.55,thR:.22,knR:1.70,lean:.36,shR:-.55,elR:-.5,abL:.06});
function pep2Mech(R,P,dt,rate){const A=R.p2a2||(R.p2a2={}),k=Math.min(1,dt*(rate||18));for(const n in P)A[n]=A[n]==null?P[n]:A[n]+(P[n]-A[n])*k;pep2p(R.pel,A.sway,A.pel,0);pep2r(R.pel,0,A.tw*.4+A.hip,A.sway*.6);pep2r(R.chest,A.lean,A.tw-A.hip,-A.sway*.5);
 for(const s of['L','R']){const sg=s==='L'?1:-1;pep2r(R.thigh[s],A['th'+s]);pep2r(R.knee2[s],A['kn'+s]);pep2r(R.foot2[s],-A['th'+s]-A['kn'+s]*.92);pep2r(R.arm[s],A['sh'+s],0,sg*A['ab'+s]);pep2r(R.elb[s],A['el'+s])}
 const f=Math.max(-.95,Math.min(0,Math.min(A.thL,A.thR))*.72-Math.max(0,A.lean)*.35)+.03*Math.sin(T*2),b=-(Math.max(0,Math.max(A.thL,A.thR))*.5+Math.max(0,A.lean)*.3);A.sf=(A.sf||0)+(f-(A.sf||0))*Math.min(1,dt*14);A.sb=(A.sb||0)+(b-(A.sb||0))*Math.min(1,dt*8);pep2r(R.skF,A.sf);pep2r(R.skB,-A.sb+.04*Math.sin(T*2.4));return A}
function pep2Ground(e,R){R.p2.updateMatrixWorld(true);let m=1e9;for(const s of['L','R'])for(const z of[.9,-.4])m=Math.min(m,R.foot2[s].localToWorld(_p2v.set(0,-.98,z)).y);R.p2.position.y+=e.pos.y-m;R.p2.updateMatrixWorld(true)}
function pep2ScaleP2(R,v){if(R.p2sc===v)return;R.p2sc=v;for(const o of[R.chest,R.skF,R.skB,...['L','R'].flatMap(s=>[R.thigh[s],R.arm[s],R.elb[s],R.fist[s]])])o.scale.setScalar(1)}
function pep2P2(e,R,ac,at,t,dt,V){const S=Math.sin,sp=pepC(e.spd/5.5),g=R.g;pep2ScaleP2(R,1);R.p2.scale.setScalar(PEP_SC[2]);R.p2.rotation.set(0,0,0);R.p2.position.set(0,0,0);R.wph=(R.wph||0)+e.spd*dt/3.1*Math.PI;const w=R.wph,sw=S(w);
 if(sp>.1&&Math.abs(sw)>.97&&!R.stepD){R.stepD=1;pepSnd('step',.7*Math.max(.2,sndV(e.pos.x,e.pos.y,e.pos.z)));pep2shake(e,.12)}if(Math.abs(sw)<.9)R.stepD=0;
 const P=P2_BASE({thL:-.5*sw*sp,thR:.5*sw*sp,knL:.75*Math.max(0,S(w+1.6))*sp+.05,knR:.75*Math.max(0,S(w+1.6+Math.PI))*sp+.05,shL:.38*sw*sp,shR:-.38*sw*sp,elL:-.10-.18*sp*Math.max(0,-sw),elR:-.10-.18*sp*Math.max(0,sw),pel:.02*S(t*1.6),sway:.07*Math.cos(w)*sp,tw:.14*sw*sp,hip:-.10*sw*sp,lean:.05*sp+.015*S(t*1.6)});
 if(ac===21){const cr=1-pepE(pepC(at/1.6));Object.assign(P,{thL:-1.15*cr,thR:-1.05*cr,knL:.05+2*cr,knR:.05+1.95*cr,lean:.55*cr,shL:-.35*cr,shR:-.35*cr,elL:-1.2*cr-.1,elR:-1.2*cr-.1,abL:.1+.25*cr,abR:.1+.25*cr})}
 if(ac===31){const u=at<.82?pepE(pepC(at/.8)):1-pepC((at-.82)/.12),dn=at>=.82?pepC((at-.82)/.12)*(1-pepC((at-1.3)/.5)):0;Object.assign(P,{shL:-2.75*u-1.22*dn,shR:-2.75*u-1.22*dn,elL:-.65*u-.05*dn,elR:-.65*u-.05*dn,lean:-.2*u+.92*dn,thL:-.15*u-.95*dn,thR:.1*u-.55*dn,knL:.2*u+1.62*dn,knR:.1*u+1.55*dn,abL:.22*u+.1*dn,abR:.22*u+.06*dn})}
 if(ac===32||ac===33){const s=ac===33?'R':'L',o=s==='R'?'L':'R',sg=s==='R'?1:-1,fly=proj.some(q=>!q.dead&&q.e===e&&q.side===s&&(q.kind==='pfist'||q.kind==='parried')),u=pepE(pepC(at/.55)),go=pepC((at-.66)/.09),rec=pep2k(at,.76,1);if(fly||at<1.2)R.punT=at;const b=1-pepE(pepC((at-(R.punT||at))/.35));
  const F=(a,v)=>P[a]=v*b;F('sh'+s,.75*u*(1-go)-1.55*go);F('el'+s,-1.25*u*(1-go)-.04*go);F('ab'+s,.1+.12*u);F('tw',sg*(-.5*u*(1-go)+.42*go-.22*rec));F('hip',sg*(-.2*u+.34*go));F('lean',.02+.2*go-.2*rec);F('sh'+o,-.35*u+.5*go);F('el'+o,-.7*u);F('th'+o,-.4*u);F('kn'+o,.55*u);F('th'+s,.28*u);F('kn'+s,.12);
  const fp=proj.find(q=>!q.dead&&q.e===e&&q.side===s&&q.kind==='pfist');if(fp)pepBeamSet(R.cable,R.elb[s].getWorldPosition(new V3()),fp.m.position,1)}
 for(const s of['L','R'])R.fist[s].visible=!proj.some(q=>!q.dead&&q.e===e&&q.side===s&&(q.kind==='pfist'||q.kind==='parried'));
 if(ac===38){let f=pepE(pepC(at/.75));for(const h of[1,1.55,2.1]){if(at>h-.16&&at<=h)f=Math.min(f,(h-at)/.16);else if(at>h&&at<=h+.32)f=Math.min(f,pepC((at-h)/.32)*.85)}if(at>2.1)f=0;const dn=(at>.84?1-f:0)*(1-pepC((at-2.35)/.4));Object.assign(P,{shL:-2.7*f-1.2*dn,shR:-2.7*f-1.2*dn,elL:-.55*f-.05*dn,elR:-.55*f-.05*dn,abL:.02+.2*f,abR:.02+.2*f,lean:-.17*f+.86*dn,thL:-1.08*dn,thR:-.6*dn,knL:.05+1.75*dn,knR:.05+1.5*dn})}
 if(ac===34||ac===39){const cr=at<.55?pepE(pepC(at/.5)):0,air=pepC((at-.55)/.12)*(1-pepC((at-1.6)/.12)),ld=pepC((at-1.66)/.1)*(1-pepC((at-1.95)/.6));Object.assign(P,{thL:-.95*cr-.75*air-.85*ld,thR:-.85*cr-.3*air-.7*ld,knL:.05+1.6*cr+1.25*air+1.5*ld,knR:.05+1.5*cr+.8*air+1.3*ld,shL:.75*cr-2.4*air-.4*ld,shR:.75*cr-2.4*air-.4*ld,elL:-.5*cr-.4*air-.7*ld,elR:-.5*cr-.4*air-.7*ld,lean:.32*cr-.05*air+.42*ld,abL:.15,abR:.15})}
 if(ac===35){const u=pepE(pepC(at/.8))*(1-pepC((at-3.1)/.3));Object.assign(P,{lean:-.12*u+.015*S(t*41)*u,shL:.42*u,shR:.42*u,elL:-.55*u,elR:-.55*u,abL:.1+.42*u,abR:.1+.42*u,thL:-.3*u,thR:-.18*u,knL:.05+.48*u,knR:.05+.42*u})}
 if(ac===36){const u=pepE(pepC(at/.42))*(1-pepC((at-.52)/.1)),d=pepC((at-.52)/.1)*(1-pepE(pepC((at-.95)/.35)));Object.assign(P,{shR:-2.85*u-d,elR:-.35*u-.1*d,abR:.1+.15*u,tw:-.22*u+.28*d,lean:-.12*u+.4*d,thL:-.65*d,knL:.05+d,thR:-.1*d,knR:.05+.6*d,shL:.35*u+.3*d,elL:-.5*u})}
 if(ac===37){const k=pepE(pepC(at/.35));for(const n in P2_KNEEL)P[n]+=(P2_KNEEL[n]-P[n])*k;P.lean+=.05*S(t*2.1)*k;P.tw+=.1*S(t*1.4)*k}
 pep2Mech(R,P,dt,ac===30?12:20);pep2Ground(e,R);
 if(Math.random()<dt*5)pep2puff(R.chest,(Math.random()<.5?-1:1)*1.02,3.2,-.45,1,0xc8c0b8,1.5,1,-3);
 if(ac===35&&at>.75&&at<3.1){R.ventG.visible=true;R.ventG.material.opacity=.7+.3*S(t*30);if(at>.9){const from=R.ventG.getWorldPosition(new V3()),yaw=g.rotation.y,D=e.beamD||12,to=new V3(e.pos.x+S(yaw)*D,PEP_Y,e.pos.z+Math.cos(yaw)*D);pepBeamSet(R.beam2,from,to,.42+S(t*40)*.06);if(Math.random()<dt*40){puff(to,3,0xff6a30,7,.5,6);puff(to,1,0x2a2020,3,1,-2)}if(Math.random()<dt*8)pepSnd('laser',.5*Math.max(.3,sndV(to.x,to.y,to.z)))}}
 g.updateMatrixWorld(true);pep2Host(e,R,dt,{look:V.look,daze:ac===37,scream:(ac===31&&at>.4&&at<1.3)||(ac===38&&at>.4&&at<2.3)||(ac===36&&at<1)||((ac===34||ac===39)&&at<1.8),raise:ac===38&&at<2?.5:0})}

/* ---------- фаза III: паук-котёл ---------- */
function pep2Head(R,t,dt,wing,open,cs,hs){R.wing.forEach((W,i)=>{const k=i%3;pep2r(W.w,0,0,W.s*(Math.sin(t*2+i)*.03+(Array.isArray(wing)?wing[k]:wing)*(.42+.16*k)))});R.hsa=(R.hsa||0)+hs*dt;pep2r(R.halo,0,0,R.hsa);pep2r(R.core,0,0,-R.hsa*2.2);R.core.scale.setScalar(Math.max(.05,cs));
 R.tooth.forEach((o,i)=>{const a=(i+.5)/12*Math.PI*2;o.quaternion.setFromAxisAngle(_p2s.set(-Math.sin(a),Math.cos(a),0),-open*1.15)})}
function pep2P3(e,R,ac,at,t,dt,V){const S=Math.sin,g=R.g,C=R.cur,spd=R.wreck?0:e.spd,vx=R.wreck?0:V.vx,vz=R.wreck?0:V.vz;let low=.06*S(t*1.1),tilt=0,roll=0,spread=1,wing=-.16,cs=1,open=.12+.1*S(t*1.7),hs=R.rg?1.8:.5,o={look:V.look},off=null,air=false,pod=0,canZ=0;const mv=pepC(spd/2.5);
 R.dist3=(R.dist3||0)+spd*dt;low+=.13*S(R.dist3*1.5)*mv;roll=.02*S(R.dist3*.75)*mv;tilt=.03*mv;
 if(ac===41){const u=pepC(at/2);if(u<1){off=new V3(0,PEP_Y+18,-162).lerp(_p2v.set(e.pos.x,PEP_Y,e.pos.z),u);off.y+=S(Math.PI*u)*9;tilt=-.4*(1-u);air=true}low+=1.4*pep2k(at,2,1);const f=pepE(pepC((at-2.5)/.5))*(1-pepE(pepC((at-4.2)/.5)));wing=[0,1,2].map(k=>at>2.5+k*.16?-1+1.28*pep2b(pepC((at-2.5-k*.16)/.42))-.42*pepE(pepC((at-4.2)/.5)):-1);canZ=at>2.8?pep2b(pepC((at-2.8)/.3))-1:-1;hs=.3+6*f;low-=.35*f;cs=.65+.35*pepC((at-2.5)/.5);o.scream=f>.3;o.raise=f;
  if(pep2once(R,'land',u>=1)){pep2shake(e,.9);pepPuff(_p2v.set(e.pos.x,PEP_Y+.4,e.pos.z),60,0xd8c8b0,14,1.1,-1)}}
 if(ac===51){wing=(.62*pep2b(pepC(at/.4))+.07*S(t*14))*(1-pepE(pepC((at-4)/.4)))-.16*pepE(pepC((at-4)/.4));low+=.25*pepC(at/.5);tilt-=.06*pepC(at/.5)*(1-pepC((at-4)/.4));o.raise=pepC(at/.4)*(1-pepC((at-4)/.4));o.scream=at>.4&&at<3.8}
 const ch=ac===52&&at<1.3,fire=ac===52&&at>=1.3&&at<4;if(ac===52){tilt+=.05*pepC(at)*(1-pepC((at-4)/.4));low+=.35*pepC(at)*(1-pepC((at-4)/.4));o.scream=fire}
 let pk=[0,0];if(ac===53){pod=(at<.5?pep2b(pepC(at/.45)):1)*(1-pepE(pepC((at-2.4)/.5)));for(let i=0;i<18;i++){const k=pep2k(at,.5+i*.1,.3);pk[i%2]+=k*.14;tilt-=k*.006;low+=k*.02}}
 if(ac===54){o.scream=at%1.15>.5&&at%1.15<.9;tilt+=.03}
 if(ac===55){const k=pepE(pepC(at/.8));low+=1.8*k;cs=1+.18*Math.min(at,4)*k;open=.55*k+.1*S(t*18)*k;hs=3;roll=.006*S(t*40)*Math.min(at,6);o.scream=1;wing=-.3*k}
 if(ac===56){const k=pepE(pepC(at/.3));low+=2.7*k;roll=.05*S(t*2.3)*k;spread=1+.13*k;wing=-.6*k;open=.9*k;cs=.8+.12*Math.abs(S(t*9));o={daze:1};tilt=.05*k}
 if(ac===57){const k=pepE(pepC(at/.6))*(at<4.3?1:Math.max(0,1-(at-4.3)/.4));low+=.6*k;tilt=.12*k;cs=1+.25*k+.05*S(t*22)*k;open=1.15*k;wing=.42*k-.16*(1-k);hs=.5+7*k;o.scream=k>.4;roll=.012*S(t*31)*k;
  if(at>.9&&at<4.3){R.core.getWorldPosition(_pv);const cx=_pv.x,cy=_pv.y,cz=_pv.z,fx=S(g.rotation.y),fz=Math.cos(g.rotation.y);if(P.alive&&state==='play'){const dx=cx-P.pos.x,dz=cz-P.pos.z,d=Math.hypot(dx,dz),front=(-dx*fx-dz*fz)/(d||1);if(d<28&&d>2.2&&front>.15){const v=(6.5+6*(1-d/28))*pepC((at-.9)/.5);P.pos.x+=dx/d*v*dt;P.pos.z+=dz/d*v*dt}}
   if(Math.random()<dt*55){const a=g.rotation.y+rnd(-.7,.7),r=rnd(5,20),from=new V3(cx+S(a)*r,PEP_Y+rnd(.3,4.5),cz+Math.cos(a)*r),m=pepGlow(Math.random()<.5?0xff5a3a:0xffc080,rnd(.35,.8));m.position.copy(from);scene.add(m);PEP.fx.push({k:'sk',m,from,to:new V3(cx,cy,cz),t:0,T:rnd(.45,.8)})}
   if(Math.random()<dt*6)pepSnd('whine',.25)}}
 if(ac===58){const vol=R.rg?[.6,1.25,1.9,2.55]:[.7,1.5,2.3],end=vol[vol.length-1]+.25,k=pepE(pepC(at/.4))*(1-pepE(pepC((at-end)/.35)));let q=0;for(const v of vol)q+=pep2k(at,v,.4);wing=.46*k+.04*S(t*22)*k-.3*q-.16*(1-k);tilt=-.1*k+.1*q;low+=.3*k;o.scream=k>.5;o.raise=k}
 if(ac===59){const k=pepE(pepC(at/.4))*(1-pepE(pepC((at-1.2)/.3)));low+=.45*k;roll=.03*S(t*24)*pepC((at-.2)/.2)*(1-pepC((at-.9)/.2));tilt-=.05*k;o.scream=at>.5&&at<1.3;o.raise=.6*k;if(at>.6&&at<.9&&Math.random()<dt*30)pep2puff(R.b3,rnd(-2,2),-2,rnd(-2,2),6,0xd8c8b0,6,.6,-1)}
 if(ac===60){const k=pepE(pepC(at/2));low=2.9*k+.25*pep2k(at,2,.7);tilt=.12*k+.02*S(t*23)*(1-k);roll=.16*k+.03*S(t*17)*(1-k);spread=1+.30*k;wing=[0,1,2].map(j=>-.16-.85*pepE(pepC((at-.3-j*.4)/.5)));open=.1+.6*k;cs=Math.max(.3,(1-.55*k)*(1+.12*S(t*26)*(1-k)));hs=5*(1-k);o={scream:at<2.2,daze:at>=2.2&&at<2.8,raise:pepE(pepC(at/.4))};
  if(Math.random()<dt*6){pep2puff(R.b3,rnd(-3,3),rnd(-1,3),rnd(-2,3),20,0xffa040,9,.7,4);blast(_p2v,2.4,0xff7a2a);sfx('boom',.45)}
  if(pep2once(R,'slam',at>2)){pep2shake(e,.8);sfx('slam',1);pepPuff(_p2v.set(e.pos.x,PEP_Y+.4,e.pos.z),60,0xd8c8b0,12,1,-1)}
  if(pep2once(R,'dome',at>2.4)&&!R.domeOff){R.domeOff=1;R.seat3.getWorldPosition(_p2v);pepPuff(_p2v,60,0xe8d8c8,9,.8,4);sfx('crack',1);pepDebris(R.dome,new V3(rnd(-2,2),13,0).addScaledVector(_p2w.set(-S(g.rotation.y),0,-Math.cos(g.rotation.y)),5),new V3(-2.5,0,1.5))}
  if(at>2.8&&!R.wreck)pepEject(e,R);
  if(R.ej&&R.ej.t<1){const E=R.ej;E.t=Math.min(1,E.t+dt/1.25);const u=E.t;R.host.position.lerpVectors(E.from,E.to,u);R.host.position.y+=S(Math.PI*u)*5.5;R.host.rotation.set(u*Math.PI*2,g.rotation.y,0);if(Math.random()<dt*30)puff(R.host.position,2,0x9a948c,2,.8,-1);if(E.t>=1){R.host.rotation.set(0,Math.atan2(V.look.x-E.to.x,V.look.z-E.to.z),0);pepPuff(_p2v.copy(E.to).setY(PEP_Y+.3),40,0xd8c8b0,7,1,-1);sfx('slam',.7);shake=Math.max(shake,.3)}}
  if(R.ej){const a=R.ej.t>=1;o=a?{stand:1,beg:1,talk:1,lean:.18,look:V.look}:{stand:1,scream:1,raise:.8}}}
 if(ac===61){if(!R.wreck)pepEject(e,R,true);if(!R.domeOff){R.domeOff=1;R.dome.visible=false}low=2.9;roll=.16;tilt=.12;spread=1.30;wing=-1;open=.7;cs=.45+.08*S(t*7);hs=0;if(R.host.parent!==g){g.add(R.host);R.host.position.set(0,.64,0);R.host.quaternion.identity();R.host.scale.setScalar(1);R.host.visible=true}
  const mvh=pepC(e.spd/.9);R.hw=(R.hw||0)+dt*8.2*mvh;R.host.position.y=.64+.02*Math.abs(S(R.hw));R.host.rotation.set(0,0,0);o={stand:1,walk:R.hw,wk:mvh,beg:.35+.65*Math.max(0,S(t*1.6)),talk:t%1.6<.8,lean:.12,look:V.look};if(Math.random()<dt*3)pep2puff(R.b3,rnd(-3,3),rnd(-1,2),rnd(-3,3),6,0xffa040,5,.5,3)}
 const K=Math.min(1,dt*14),sm=(n,v)=>C[n]=C[n]==null?v:C[n]+(v-C[n])*K;sm('l3',low);sm('t3',tilt);sm('r3',roll);sm('o3',open);sm('c3',cs);const wv=Array.isArray(wing)?wing:[wing,wing,wing];C.w3=C.w3||wv.slice();for(let k=0;k<3;k++)C.w3[k]+=(wv[k]-C.w3[k])*K;
 pep2p(R.b3,0,-C.l3,0);pep2r(R.b3,C.t3,0,C.r3);if(!R.wreck){if(off)R.p3.position.copy(g.worldToLocal(off.clone()));else R.p3.position.set(0,0,0)}g.updateMatrixWorld(true);if(R.wreck)R.wreck.updateMatrixWorld(true);
 pep2Legs3(e,R,dt,{spread,vx,vz,gy:V.gy,air,ac,at});
 pep2Head(R,t,dt,C.w3,C.o3,C.c3,hs);R.coreG.material.opacity=pepC(.55*C.c3*(1+.2*S(t*9)));R.coreG.material.color.setHex(ac===55&&at>3?0xffd0a0:0xff5a20);
 pep2r(R.pod3.L,-.55*pod);pep2r(R.pod3.R,-.55*pod);pep2p(R.pod3.L,0,canZ*.9,-pk[0]);pep2p(R.pod3.R,0,canZ*.9,-pk[1]);C.cx=(C.cx||0)+(-C.t3*1.5+pepC(spd/5)*.1-(C.cx||0))*Math.min(1,dt*4);pep2r(R.cab,C.cx+.04*S(t*1.3),0,.04*Math.cos(t*1.1)-C.r3*1.5);
 R.mzG.L.visible=R.mzG.R.visible=ac===52&&at<4;if(R.mzG.L.visible){const s=ch?.6+at*1.4:2.4+S(t*30)*.3;R.mzG.L.scale.set(s,s,1);R.mzG.R.scale.set(s,s,1)}
 ['L','R'].forEach((s,i)=>{let rc=ac===52&&at>=1.3?pep2k(at,1.3,.5,.55)+(fire?.06*Math.abs(S(t*43+i*2)):0):ch?.03*pepC(at)*S(t*60):0;pep2p(R.can[s],0,0,canZ*1.7-rc);
  if(ch||fire){const yaw=g.rotation.y,D=e.beamD||12;let ang=(i?-1:1)*.55,dd=D;if(fire){const u=(at-1.3)/2.7;ang*=Math.cos(Math.PI*u);dd=D+4*S(2*Math.PI*u)}const a=yaw+ang,to=new V3(e.pos.x+S(a)*dd,PEP_Y,e.pos.z+Math.cos(a)*dd);
   R.b3.worldToLocal(_p2v.copy(to)).sub(R.can[s].position);const A=C['a'+s]||(C['a'+s]=[0,0]),kk=Math.min(1,dt*8);A[0]+=(pepC(-Math.atan2(_p2v.y,Math.hypot(_p2v.x,_p2v.z)),-.1,.3)-A[0])*kk;A[1]+=(pepC(Math.atan2(_p2v.x,_p2v.z),-.35,.35)-A[1])*kk;pep2r(R.can[s],A[0],A[1],0);R.can[s].updateMatrixWorld(true);const from=R.cm[s].getWorldPosition(new V3());
   if(fire){pepBeamSet(R.beams3[i],from,to,.55+S(t*35+i)*.08);if(Math.random()<dt*30)puff(to,3,0xff6a30,8,.5,6)}else pepBeamSet(R.aim3[i],from,to,.05)}
  else{const A=C['a'+s]||(C['a'+s]=[0,0]);A[0]+=((ac===60||ac===61?.3:0)-A[0])*Math.min(1,dt*4);A[1]+=(-A[1])*Math.min(1,dt*4);pep2r(R.can[s],A[0],A[1],0)}});
 if(fire&&Math.random()<dt*7)pepSnd('laser',.6);pep2Host(e,R,dt,o)}
function pep2Legs3(e,R,dt,o){const stabs=e.stabs||[];for(const L of R.l3)L.ov=null;
 for(const s of stabs){s.t+=dt;const L=R.l3[s.leg];if(!L)continue;const u=s.t,y=u<.55?PEP_Y+pepE(u/.55)*5.5:u<.67?PEP_Y+5.5*(1-(u-.55)/.12):PEP_Y;if(u>=.67&&!s.hit){s.hit=1;pepPuff(_pv.set(s.x,PEP_Y+.3,s.z),30,0xd8c8b0,7,.8,-1);ring(_pv,2.6,0xff3a1a);sfx('slam',.9*Math.max(.25,sndV(s.x,PEP_Y,s.z)));pep2shake(e,.35);if(pepAuth())pepHitNear(s.x,s.z,1.8,34,12,PEP_Y+3)}
  if(u<1.15){const k=pepE(pepC(u/.5));L.ov=new V3(L.foot.x+(s.x-L.foot.x)*k,y,L.foot.z+(s.z-L.foot.z)*k);if(u>=.67)L.foot.set(s.x,PEP_Y,s.z)}}
 e.stabs=stabs.filter(s=>s.t<1.15);
 if(o.air)for(const L of R.l3){_pv2.copy(L.rest).multiplyScalar(.62);R.p3.localToWorld(_pv2);_pv2.y+=2.6;L.ov=_pv2.clone();L.init=false}
 R.l3.forEach((L,i)=>{L.grp=[0,1,0,1,1,0,1,0][i]});pepGait(R,R.l3,R.p3,{thr:2.6,dur:.5,lift:2.4,lead:.35,vx:o.vx,vz:o.vz,gy:o.gy,spread:o.spread,onStep:L=>{pepSnd('step',.8*Math.max(.15,sndV(L.foot.x,L.foot.y,L.foot.z)));pep2shake(e,.1);pepPuff(_pv.copy(L.foot).setY(PEP_Y+.2),6,0xd8c8b0,4,.6,-1)}},dt)}

/* ---------- переход I→II: оседает, оружие отстреливается, из-под котла выезжают ноги меха, взрыв пара, руки и кулаки по очереди, удар в пол ---------- */
function pep2T12(e,R,t0,t,dt,V){const S=Math.sin,g=R.g,at=t0,k=pepE(pepC(at/.8)),lift=pepE(pepC((at-1.05)/.5));
 if(at<1.6){pep2r(R.b1,.16*k*(1-lift),0,S(t*15)*.05*k*(1-lift)+(at>1.2?S(t*40)*.03:0));if(at<1.02)pep2p(R.b1,0,-1.5*k-.25*pep2k(at,.8,.6),0);g.updateMatrixWorld(true);const sh=1-.96*pepE(pepC((at-.85)/.4));
  for(const L of R.l1){if(at<.85){_pv2.copy(L.rest).multiplyScalar(1+.22*k);g.localToWorld(_pv2);_pv2.y=V.gy(_pv2.x,_pv2.z);L.hip.scale.setScalar(1);pepIK(L,_pv2)}else{L.hip.scale.setScalar(Math.max(.02,sh));L.knee.quaternion.setFromAxisAngle(PZ,-2.1*pepE(pepC((at-.85)/.3))-.6)}}
  if(!R.shed){R.shed=1}
  const rgt=_p2s.set(Math.cos(g.rotation.y),0,-S(g.rotation.y)).clone(),fwd=new V3(S(g.rotation.y),0,Math.cos(g.rotation.y));
  for(const [n,o,a,b,c,tt] of[['gL',R.gun.L,6,3,8,.85],['gR',R.gun.R,-6,3,8,.92],['bn',R.ban1,0,7,4,.95],['pL',R.pod.L,5.5,-2,11,1.0],['pR',R.pod.R,-5.5,-2,11,1.06]])if(pep2once(R,n,at>tt)){o.getWorldPosition(_p2v);puff(_p2v,14,0xffc060,9,.5,8);sfx('crack',.5);pep2shake(e,.25);pepDebris(o,rgt.clone().multiplyScalar(a).addScaledVector(fwd,b).setY(c))}
  if(Math.random()<dt*25*k)pep2puff(R.b1,rnd(-1,1),rnd(-.5,1),rnd(-1,1),3,0xd8d0c8,5,.8,-2);if(Math.random()<dt*14)pep2puff(R.b1,rnd(-1,1),0,1.2,3,0xffd060,7,.4,8)}
 if(pep2once(R,'fall',at>.8)){pep2shake(e,.5);sfx('slam',.8);pepPuff(_p2v.set(e.pos.x,PEP_Y+.3,e.pos.z),40,0xd8c8b0,8,.8,-1)}
 if(at>=1.02){R.p2sc=0;R.p2.scale.setScalar(PEP_SC[2]);R.p2.rotation.set(0,0,0);R.p2.position.set(0,0,0);for(const s of['L','R'])R.fist[s].visible=true;
  const q1=pepC((at-1.6)/.35),cr=1-pepE(pepC((at-2.5)/.75)),u=pepE(pepC((at-3)/.4))*(1-pepC((at-3.45)/.12)),dn=pepC((at-3.45)/.12)*(1-pepE(pepC((at-3.85)/.6))),A=P2_BASE({thL:-1.15*cr,thR:-1.05*cr,knL:.05+2*cr,knR:.05+1.95*cr,lean:.55*cr,shL:-.35*cr,shR:-.35*cr,elL:-1.2*cr-.1,elR:-1.2*cr-.1,abL:.1+.25*cr,abR:.1+.25*cr});
  for(const [n,a,b] of[['shL',-2.75,-1.22],['shR',-2.75,-1.22],['lean',-.2,.85],['elL',-.6,0],['elR',-.6,0],['thL',-.15,-.95],['thR',.1,-.5],['knL',.2,1.6],['knR',.1,1.45],['abL',.22,.1],['abR',.22,.06]])A[n]+=a*u+b*dn;if(at<1.1)R.p2a2=null;pep2Mech(R,A,dt,26);
  const sc=(o,v)=>o.scale.setScalar(Math.max(.001,v));for(const s of['L','R']){const d=s==='R'?.18:0;sc(R.thigh[s],.08+.92*pepE(pepC((at-1.05)/.6)));sc(R.arm[s],at>1.95+d?.2+.8*pep2b(pepC((at-1.95-d)/.3)):0);sc(R.elb[s],at>2.15+d?.2+.8*pep2b(pepC((at-2.15-d)/.26)):0);sc(R.fist[s],at>2.38+d?.3+.7*pep2b(pepC((at-2.38-d)/.22)):0);
   for(const [n,o,tt] of[['ar',R.arm,2.2],['el',R.elb,2.38],['fi',R.fist,2.58]])if(pep2once(R,n+s,at>tt+d)){o[s].getWorldPosition(_p2v);pepPuff(_p2v,10,0xffd060,7,.4,8);pepPuff(_p2v,6,0xd8d0c8,3,.7,-2);sfx('press',.6);pep2shake(e,.15)}}
  sc(R.chest,at>=1.6?.5+.5*pep2b(q1):0);sc(R.skF,at>1.75?pep2b(pepC((at-1.75)/.25)):0);sc(R.skB,at>1.8?pep2b(pepC((at-1.8)/.25)):0);pep2Ground(e,R);
  if(at<1.6){R.pel.getWorldPosition(_p2v);R.b1.position.copy(R.b1.userData.p0);R.b1.position.y=(_p2v.y-e.pos.y+1.45)/PEP_SC[1];R.b1.updateMatrixWorld(true)}
  if(pep2once(R,'boom',at>=1.6)){pep2puff(R.pel,0,1.6,0,90,0xe8e0d8,12,1.2,-1);pepPuff(_p2v,40,0xff7a2a,9,.5,2);blast(_p2v,5,0xffb060);sfx('boom',1);pep2shake(e,.8)}
  if(pep2once(R,'hit',at>3.57)){pep2shake(e,.8);sfx('slam',1);_p2v.set(e.pos.x+S(g.rotation.y)*4.5,PEP_Y+.3,e.pos.z+Math.cos(g.rotation.y)*4.5);pepPuff(_p2v,60,0xd8c8b0,10,1,-1);ring(_p2v.clone(),6,0xffa030)}
  if(at>2.4&&Math.random()<dt*16)pep2puff(R.chest,(Math.random()<.5?-1:1)*1.02,3.2,-.45,1,0xd8d0c8,2,1,-3)}
 const p=new V3();if(at<1.55){R.b1.updateMatrixWorld(true);R.seat1.getWorldPosition(p);(R.hA||(R.hA=new V3())).copy(p);R.seat1.getWorldQuaternion(_p2q)}else{const u=pepC((at-1.55)/.75);R.seat2.getWorldPosition(p);R.seat2.getWorldQuaternion(_p2q);p.lerpVectors(R.hA||p,p.clone(),pepE(u));p.y+=1.6*S(Math.PI*u)}
 const q=_p2q.clone();pep2HostFree(R,p,q);pep2Legs(R,at<2.1);R.host.updateMatrixWorld(true);pep2Host(e,R,dt,{look:at>2.6?V.look:null,scream:at<1.5||(at>2.9&&at<4.4),raise:pepE(pepC((at-.5)/.4))*(1-pepE(pepC((at-2.2)/.3)))+pepE(pepC((at-3)/.3))*(1-pepE(pepC((at-4.2)/.4))),lean:.18*k*(1-pepC((at-1.3)/.4))})}

/* ---------- переход II→III: паук садится позади меха, засасывает его пастью, старик прыгает под купол ---------- */
function pep2Off(e){let d=9;const x=S0=>e.pos.x-Math.sin(e.g.rotation.y)*S0,z=S0=>e.pos.z-Math.cos(e.g.rotation.y)*S0;while(d>6.5&&(Math.abs(x(d))>18||z(d)<-135||z(d)>-107))d-=.5;return d}
function pep2T23(e,R,at,t,dt,V){const S=Math.sin,g=R.g,D0=R.t23||(R.t23=pep2Off(e)),off=D0*(1-pepE(pepC((at-5.2)/1.6))),kd=pepE(pepC(at/.6)),P=P2_BASE({});if(at<.1)R.t23=pep2Off(e);
 for(const n in P)P[n]+=(P2_KNEEL[n]-P[n])*kd;
 if(at<4.62){pep2ScaleP2(R,1);if(at>3.1){const q=pepE(pepC((at-3.1)/.35)),f=pepC((at-3.5)/.4);P.lean+=(.65+.12*S(t*19))*q;P.shL=-2*q+.5*S(t*17)*f;P.shR=P.shR*(1-q)-2.1*q+.5*S(t*15+1)*f;P.elL=-.4*q;P.elR=-.5;P.thL=P.thL*(1-.5*f)+.3*S(t*16)*f;P.thR=P.thR*(1-f)+.5*S(t*18+2)*f;P.knL*=1-.3*f;P.abL=P.abR=.3*q}
  R.p2.scale.setScalar(PEP_SC[2]);R.p2.rotation.set(0,0,0);R.p2.position.set(0,0,0);pep2Mech(R,P,dt,18);pep2Ground(e,R);const by=R.p2.position.y,drag=pepE(pepC((at-3.15)/.7)),fly=pepE(pepC((at-3.65)/.95)),s=PEP_SC[2]*(1-.9*Math.pow(fly,1.5));
  if(drag>0){R.p2.scale.setScalar(s);R.p2.rotation.set(-.15*drag+fly,.25*S(t*9)*drag*(1-fly)+1.4*fly,0);const y0=by,z0=-1.6*drag,y1=5.4-4.6*s*(1-fly),z1=-(off-4.2);R.p2.position.set(0,y0+(y1-y0)*fly,z0+(z1-z0)*fly);if(drag>.1&&fly<.4&&Math.random()<dt*40)pep2puff(g,rnd(-2,2),.2,R.p2.position.z+1,3,0xffd060,6,.4,8)}
  if(at<3.6&&Math.random()<dt*22){pep2puff(R.chest,(Math.random()<.5?-1:1)*.7,rnd(.6,1.8),-.9,2,0xd8d0c8,4,.9,-2);pep2puff(R.chest,rnd(-1,1),1,.9,2,0xffd060,7,.4,8)}}
 for(const [n,tt,x] of[['b1',.25,.7],['b2',.7,-.7]])if(pep2once(R,n,at>tt)){pep2puff(R.chest,x,1.2,-1,30,0xff8030,8,.5,2);blast(_p2v,3,0xff7a2a);sfx('boom',.7);pep2shake(e,.4)}
 if(pep2once(R,'kneel',at>.45)){pep2shake(e,.5);sfx('slam',.9);pepPuff(_p2v.set(e.pos.x,PEP_Y+.3,e.pos.z),30,0xd8c8b0,7,.8,-1)}
 if(at>=.95){const u=pepC((at-1)/2),ld=pep2k(at,3,1),su=pepE(pepC((at-3)/.3))*(1-pepC((at-4.6)/.1)),open=.1+1.05*pepE(pepC((at-2.75)/.35))*(1-pepC((at-4.6)/.1)),chp=pep2k(at,4.62,.9),fl=pepE(pepC((at-5.05)/.5))*(1-pepE(pepC((at-6.6)/.6)));
  if(u<1){const a=new V3(0,PEP_Y+18,-162),b=g.localToWorld(new V3(0,0,-D0));b.y=PEP_Y;a.lerp(b,u);a.y+=S(Math.PI*u)*9;R.p3.position.copy(g.worldToLocal(a))}else R.p3.position.set(0,0,-off);
  pep2p(R.b3,0,-1.5*ld-.5*su+.5*pep2k(at,4.62,1)*S((at-4.62)*18)+.35*fl+.06*S(t*1.1),0);pep2r(R.b3,u<1?-.4*(1-u):.1*su-.12*fl+.1*pep2k(at,4.62,.6),0,.012*S(t*31)*su);g.updateMatrixWorld(true);pep2Legs3(e,R,dt,{spread:1+.1*ld,vx:0,vz:0,gy:V.gy,air:u<1});
  const wing=[0,1,2].map(k=>at>5.05+k*.16?-1+1.28*pep2b(pepC((at-5.05-k*.16)/.42))-.44*pepE(pepC((at-6.7)/.6)):-1),cs=.65+.55*su+.05*S(t*24)*su+.9*chp+.35*pepE(pepC((at-5)/.5)),hs=.3+8*su+7*pepE(pepC((at-5)/.6))*(1-.93*pepC((at-6.8)/.8));pep2Head(R,t,dt,wing,open,cs,hs);R.coreG.material.opacity=pepC(.5*cs);
  const q=at>5.35?pep2b(pepC((at-5.35)/.3)):0,pd=at>5.6?pep2b(pepC((at-5.6)/.25)):0;for(const s of['L','R']){pep2p(R.can[s],0,0,-1.7*(1-q));pep2r(R.can[s]);pep2p(R.pod3[s],0,-.9*(1-pd),0);pep2r(R.pod3[s])}
  for(const [n,o,tt] of[['cn',R.can,5.6],['pd',R.pod3,5.8]])if(pep2once(R,n,at>tt)){sfx('press',.7);for(const s of['L','R']){o[s].getWorldPosition(_p2v);pepPuff(_p2v,8,0xd8d0c8,4,.7,-2)}pep2shake(e,.2)}
  const dm=pepE(pepC((at-2.5)/.4))*(1-pepC((at-4.25)/.18));pep2p(R.dome,0,2.6*dm,-.9*dm);pep2r(R.dome,-.55*dm);if(pep2once(R,'dm',at>4.42)){pep2puff(R.dome,0,.2,0,24,0xe8e0d8,5,.8,-1);sfx('press',.8)}
  if(pep2once(R,'land',u>=1)){pep2shake(e,1);pepPuff(g.localToWorld(_p2v.set(0,.4,-D0)),80,0xd8c8b0,15,1.1,-1)}
  if(su>.3&&Math.random()<dt*45){R.core.getWorldPosition(_p2w);const an=g.rotation.y+rnd(-1,1),r=rnd(4,12),from=new V3(_p2w.x+S(an)*r,PEP_Y+rnd(.3,6),_p2w.z+Math.cos(an)*r),m=pepGlow(Math.random()<.5?0xff5a3a:0xffc080,rnd(.35,.8));m.position.copy(from);scene.add(m);PEP.fx.push({k:'sk',m,from,to:_p2w.clone(),t:0,T:rnd(.4,.7)})}
  if(pep2once(R,'chomp',at>4.62)){pep2puff(R.core,0,0,.6,70,0xff8030,11,.6,2);blast(_p2v,5,0xff7a2a);sfx('boom',1);sfx('crack',1);pep2shake(e,.9)}
  if(pep2once(R,'roar',at>5.5)){pep2shake(e,.5);R.b3.getWorldPosition(_p2v);_p2v.y=PEP_Y+.15;ring(_p2v.clone(),12,0xffa030)}if(fl>.4&&Math.random()<dt*24)pep2puff(R.b3,(Math.random()<.5?-1:1)*.62,3.2,-1.85,1,0xd8d0c8,2,1.1,-4)}
 else R.p3.position.set(0,0,-60);
 g.updateMatrixWorld(true);const p=new V3();let q;if(at<3.25){R.seat2.getWorldPosition(p);(R.hA||(R.hA=new V3())).copy(p);q=R.seat2.getWorldQuaternion(new THREE.Quaternion())}else{const u=pepC((at-3.25)/.95);R.seat3.getWorldPosition(p);q=R.seat3.getWorldQuaternion(new THREE.Quaternion());p.lerpVectors(R.hA||p,p.clone(),u);p.y+=3.4*S(Math.PI*u);if(u<1)q.multiply(new THREE.Quaternion().setFromAxisAngle(PX,-2*Math.PI*pepE(u)))}
 pep2HostFree(R,p,q);R.host.updateMatrixWorld(true);pep2Host(e,R,dt,{look:at>4.5?V.look:null,daze:at<2.2,scream:(at>2.2&&at<4.4)||(at>5.4&&at<7),raise:pepE(pepC((at-3)/.25))*(1-pepE(pepC((at-4.1)/.3)))+pepE(pepC((at-5.4)/.3))*(1-pepE(pepC((at-6.9)/.4)))})}
