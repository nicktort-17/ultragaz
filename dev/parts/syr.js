/* ================= СИРОП =================
   Вязкая прозрачная жидкость, а не лава: сама почти не светится. Поверхность рисуется двумя проходами по одной плоскости:
   «умножение» — всё, что под ней, тонет в янтаре по закону поглощения (край золотой, глубина тёмная), «сложение» — рассеянный свет,
   иллюминаторы в стенках, пузырьки внутри, мениск у стен, глянец и отражения ламп. Толщина слоя — луч по карте дна (R: высота).
   Струи — жгуты, которые сужаются книзу и ложатся кольцами. Шейдеры проверяются в Blender: blender/syr_view.py. */
const SYR_VS=`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const SYR_CORE=`
uniform sampler2D sFl;uniform vec4 sFr,sSk;uniform vec3 sFh,sFogC;uniform vec2 sFog;uniform float uT;uniform vec3 sLm[6],sPt[8],sFa[2];varying vec3 vW;
const vec3 SIG=vec3(.62,1.12,3.4);
float sH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float sN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(sH(i),sH(i+vec2(1.,0.)),f.x),mix(sH(i+vec2(0.,1.)),sH(i+vec2(1.,1.)),f.x),f.y);}
float sFloor(vec2 p){return texture2D(sFl,(p-sFr.xy)*sFr.zw).r*sFh.y+sFh.x;}
float sThick(vec3 w,vec3 d){float t=.015;for(int i=0;i<9;i++){vec3 q=w+d*t;float g=q.y-sFloor(q.xz);if(g<.02||t>12.)break;t+=max(.05,g*.8);}return min(t,12.);}
vec2 sSnap(vec2 p,float k){return mix((floor(p*32.)+.5)/32.,p,smoothstep(9.,20.,k));}
/* высота: медленные широкие наплывы, складки, кольца вокруг струй */
float sHt(vec2 p){float t=uT*.05;vec2 q=p*.24+vec2(sN(p*.17+t),sN(p*.17-t+7.3))*1.5;float a=sN(q*1.2+vec2(t,-t*.8)),b=sN(q*vec2(3.1,1.3)+a*1.7-t),f=1.-abs(2.*b-1.),h=a*.36+f*f*.10;
 for(int i=0;i<2;i++){float r=length(p-sFa[i].xy),k=exp(-r*.55/max(sFa[i].z,.1));h+=k*(.22+.11*sin(r*6.-uT*1.7));}return h;}
vec3 sNrm(vec2 p){float e=.05,h=sHt(p);return normalize(vec3(h-sHt(p+vec2(e,0.)),e,h-sHt(p+vec2(0.,e))));}
float sFogK(float d){return smoothstep(sFog.x,sFog.y,d);}
/* пузырьки: слой на глубине dk, клетка c метров */
float sBub(vec3 w,vec3 d,float dk,float c,float s,float lim){float t=dk/max(-d.y,.2);if(t>lim)return 0.;vec2 q=(w.xz+d.xz*t)/c+vec2(s*3.7,uT*.012*s),i=floor(q);float h=sH(i+s*17.),r=.05+.15*sH(i+s*5.);if(h<.62)return 0.;
 vec2 o=fract(q)-vec2(.25+.5*sH(i+3.1),.25+.5*sH(i+8.7));float l=length(o),a=smoothstep(r,r*.8,l),e=smoothstep(r*.55,r*.95,l)*a,g=smoothstep(r*.45,r*.15,length(o+vec2(r*.32,r*.38)));return (e*.55+g*1.1*a)*exp(-dk*1.1);}
`;
const SYR_MUL=`
void main(){vec3 V=cameraPosition-vW;float k=length(V);V/=k;vec2 p=sSnap(vW.xz,k);vec3 N=normalize(mix(vec3(0.,1.,0.),sNrm(p),.7)),d=refract(-V,N,.675);float t=sThick(vec3(p.x,vW.y,p.y),d);
 gl_FragColor=vec4(mix(exp(-SIG*t),vec3(1.),sFogK(k)),1.);}`;
const SYR_ADD=`
void main(){vec3 V=cameraPosition-vW;float k=length(V);V/=k;vec2 p=sSnap(vW.xz,k);vec3 w=vec3(p.x,vW.y,p.y),N=sNrm(p);
 float m=0.;vec2 mg=vec2(0.);for(int i=0;i<4;i++){vec2 o=i==0?vec2(1.,0.):i==1?vec2(-1.,0.):i==2?vec2(0.,1.):vec2(0.,-1.);float s=smoothstep(w.y-.3,w.y+.1,sFloor(p+o*.17));m=max(m,s);mg+=o*s;}
 N=normalize(N-vec3(mg.x,0.,mg.y)*.45);vec3 d=refract(-V,N,.675);float t=sThick(w,d);vec3 T=exp(-SIG*t),E,E2,L;float ao,ao2;
 ugGet(w,vec3(0.,1.,0.),E,ao);ugDir(w,L);E+=vec3(.05,.04,.035);
 float th=1.-exp(-t*1.3);vec3 c=vec3(.55,.28,.045)*E*th*(.60+.40*exp(-t*.5))+vec3(1.,.70,.22)*E*T*.14*(1.-exp(-t*5.));
 for(int i=0;i<8;i++){vec3 o=sPt[i]-w;if(sPt[i].y>w.y+.1)continue;float a=clamp(dot(o,d),0.,t+.6),r=length(w+d*a-sPt[i]);c+=vec3(1.,.70,.22)*exp(-SIG*a*.5)*(exp(-r*1.15)*.5+exp(-r*r*9.)*.9);}
 float b=sBub(w,d,.10,.42,1.,t)+sBub(w,d,.42,.75,2.,t)+sBub(w,d,1.0,1.15,3.,t);c+=vec3(1.,.62,.2)*(E*.8+.05)*b*(.5+.5*T);
 vec3 R=reflect(-V,N);R.y=abs(R.y);float F=.035+.965*pow(1.-max(dot(N,V),0.),5.);ugGet(w+R*7.,-R,E2,ao2);c+=mix(vec3(.80,.68,.52),vec3(1.),F)*E2*(F+.035);
 vec3 H=normalize(L+V);float nh=max(dot(N,H),0.);c+=E*(pow(nh,200.)*1.6+pow(nh,28.)*.26)*length(L);
 for(int i=0;i<6;i++){float y=sLm[i].y-w.y;if(y<.5)continue;vec2 q=w.xz+R.xz*(y/max(R.y,.05))-sLm[i].xz;float l=length(q);c+=vec3(1.,.86,.58)*(smoothstep(.85,.45,l)*1.25+exp(-l*.9)*.12)*step(.05,R.y);}
 if(sSk.z>0.){vec2 q=w.xz+R.xz*((sFh.z-w.y)/max(R.y,.05))-sSk.xy,u=abs(q)/sSk.zw,g=abs(fract(q*.5)-.5);c+=vec3(1.,.80,.40)*step(max(u.x,u.y),1.)*step(max(g.x,g.y),.43)*(.10+.9*F)*.75;}
 c+=vec3(1.,.64,.22)*(E+.1)*(m*m*.34+smoothstep(.16,.0,t)*.12);
 c=c/(1.+.18*max(c.r,max(c.g,c.b)));gl_FragColor=vec4(c*(1.-sFogK(k)),0.);}`;
/* струя и её кольца на поверхности */
const SYR_FV=`uniform float uT,uH;varying vec3 vW,vN;varying vec2 vU;void main(){vU=uv;vec3 p=position;if(uH>2.5)p.xz*=1.+.10*sin(p.y*1.5+uT*2.6)+.05*sin(p.y*3.7+uT*4.1);vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const SYR_FF=`
uniform vec3 sFogC;uniform vec2 sFog;uniform float uT,uH,uR;varying vec3 vW,vN;varying vec2 vU;
void main(){vec3 V=cameraPosition-vW;float k=length(V);V/=k;vec3 n=normalize(vN);if(dot(n,V)<0.)n=-n;float a=vU.x*6.2832,y=floor(vU.y*uH*32.)/32.;a=floor(a*12.)/12.;
 float s=sin(a*3.+y*.8+sin(y*.7+uT*1.6)*.7),q=sin(a*7.-y*.35+uT*.5),b=sin(y*1.15+uT*2.6+sin(a*2.)*.6);vec3 tg=normalize(cross(n,vec3(0.,1.,.01)));
 n=normalize(n+tg*(s*.30+q*.12)+vec3(0.,.14*cos(y*1.15+uT*2.6),0.));float nv=max(dot(n,V),0.),th=uR*(.25+1.6*nv)*(1.+.15*b);vec3 T=exp(-vec3(.62,1.12,3.4)*th*1.1),E,L;float ao;
 ugGet(vW,n,E,ao);ugDir(vW,L);E+=vec3(.06,.05,.04);vec3 c=vec3(.56,.27,.038)*E*(1.-T*.6)+vec3(1.,.74,.24)*T*(E*.75+.10);
 vec3 H=normalize(L+V+vec3(0.,.15,0.));c+=E*(pow(max(dot(n,H),0.),70.)*1.1+pow(max(dot(n,normalize(V+vec3(.25,.35,.1))),0.),60.)*.7);c+=E*vec3(1.,.8,.55)*pow(1.-nv,4.)*.35;
 c=c/(1.+.18*max(c.r,max(c.g,c.b)));gl_FragColor=vec4(mix(c,sFogC,smoothstep(sFog.x,sFog.y,k)),.97);}`;
const SYR_U={fog:{value:new THREE.Vector2(28,130)},fogC:{value:new THREE.Color(0x34202c)}};
/* карта дна бассейна: коробки, растущие со дна, круглая стена и колонна резервуара; шаг 0,25 м */
function syrFloor(p,y0,rng){const st=.25,x0=p.r[0],z0=p.r[2],W=Math.round((p.r[1]-x0)/st),H=Math.round((p.r[3]-z0)/st),F=new Float32Array(W*H).fill(-99),t=L2M.tank;
 for(const b of L2M.boxes){const [x,y,z,w,h,d]=b,i0=Math.max(0,Math.round((x-w/2-x0)/st)),i1=Math.min(W,Math.round((x+w/2-x0)/st)),k0=Math.max(0,Math.round((z-d/2-z0)/st)),k1=Math.min(H,Math.round((z+d/2-z0)/st));if(y>.6||i1<=i0||k1<=k0)continue;for(let k=k0;k<k1;k++)for(let i=i0;i<i1;i++)F[k*W+i]=Math.max(F[k*W+i],y+h)}
 const D=new Uint8Array(W*H*4);for(let k=0;k<H;k++)for(let i=0;i<W;i++){const x=x0+(i+.5)*st,z=z0+(k+.5)*st;let f=F[k*W+i];if(t.z>p.r[2]&&t.z<p.r[3]){const r=Math.hypot(x-t.x,z-t.z);if(r>t.r-.1||r<2.5)f=99}D.fill(Math.round(Math.max(0,Math.min(1,(f-y0)/rng))*255),(k*W+i)*4,(k*W+i)*4+4)}
 const tx=new THREE.DataTexture(D,W,H,THREE.RGBAFormat);tx.magFilter=tx.minFilter=THREE.LinearFilter;tx.needsUpdate=true;return tx}
function syrPool(p,m){const deep=p.lo>1,y0=deep?-5:-1,rng=deep?14:13,x0=p.r[0],z0=p.r[2],w=p.r[1]-x0,d=p.r[3]-z0,far=(n,f)=>{const L=f.slice(0,n);while(L.length<n)L.push(new THREE.Vector3(0,-99,0));return L},inP=(x,z)=>x>x0-.5&&x<p.r[1]+.5&&z>z0-1&&z<p.r[3]+1;
 const sk=L2M.props.find(q=>q[0]==='skyglass'&&inP(q[1],q[3])),fa=L2M.falls.filter(f=>inP(f[0],f[2])).slice(0,2).map(f=>new THREE.Vector3(f[0],f[2],f[3]*.5));while(fa.length<2)fa.push(new THREE.Vector3(1e4,1e4,.1));
 const U=Object.assign({sFl:{value:syrFloor(p,y0,rng)},sFr:{value:new THREE.Vector4(x0,z0,1/w,1/d)},sFh:{value:new THREE.Vector3(y0,rng,sk?sk[2]-.2:0)},sSk:{value:new THREE.Vector4(sk?sk[1]:0,sk?sk[3]:0,sk?6:0,sk?12:0)},sFog:SYR_U.fog,sFogC:SYR_U.fogC,uT:L2_U,
  sLm:{value:far(6,L2M.hang.filter(h=>inP(h[0],h[2])).map(h=>new THREE.Vector3(h[0],h[1]-3.4,h[2])))},sPt:{value:far(8,L2M.ports.filter(q=>inP(q[0],q[2])).map(q=>new THREE.Vector3(q[0],q[1],q[2])))},sFa:{value:fa}},UGU),
  mk=(body,src,dst)=>new THREE.ShaderMaterial({uniforms:U,vertexShader:SYR_VS,fragmentShader:SYR_CORE+(body===SYR_ADD?UG_GLSL:'')+body,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:src,blendDst:dst});
 /* раньше всех прозрачных: метки, эффекты и пар над сиропом не должны попасть под умножение */
 m.material=mk(SYR_MUL,THREE.ZeroFactor,THREE.SrcColorFactor);m.renderOrder=-2;const a=new THREE.Mesh(m.geometry,mk(SYR_ADD,THREE.OneFactor,THREE.OneFactor));a.renderOrder=-1;a.userData.dyn=1;a.castShadow=false;m.add(a)}
function syrFallMat(h,r){return new THREE.ShaderMaterial({uniforms:Object.assign({uT:L2_U,uH:{value:h},uR:{value:r},sFog:SYR_U.fog,sFogC:SYR_U.fogC},UGU),vertexShader:SYR_FV,fragmentShader:UG_GLSL+SYR_FF,transparent:true,side:THREE.DoubleSide})}
/* жгут: широкая губа у носика, сужение книзу; кольца — спираль, медленно вращается на поверхности */
function syrFall(x,y,z,w,h){const r0=w*.5,P_=[];const n_=Math.max(16,Math.ceil(h*3));for(let i=0;i<=n_;i++){const u=i/n_,v=u*h;P_.push(new THREE.Vector2(r0*(.40+.54*Math.exp(-v*.9)+.14*Math.exp(-(h-v)*2.2)),-v))}P_.reverse();
 const f=deco(new THREE.LatheGeometry(P_,18),syrFallMat(h,r0*.30),x,y,z);f.scale.z=.6;f.renderOrder=-3;f.userData.dyn=1;f.castShadow=false;f.lookAt(0,y,z);
 const C=[];for(let i=0;i<=90;i++){const u=i/90,a=u*Math.PI*7,r=r0*(1.0-.66*u);C.push(new THREE.Vector3(Math.cos(a)*r,u*.42,Math.sin(a)*r))}
 const c=deco(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(C),110,r0*.17,7,false),syrFallMat(2,r0*.2),x,y-h,z);c.renderOrder=-3;c.userData.dyn=1;c.castShadow=false;return{x,y:y-h,z,c}}
/* иллюминаторы подсветки в стенках бассейнов */
function syrPorts(){const rim=SM.yel,gl=new THREE.MeshBasicMaterial({color:0xffc060});for(const [x,y,z,ry] of L2M.ports){const s=Math.sin(ry),c=Math.cos(ry);const d=deco(new THREE.CircleGeometry(.3,12),gl,x+s*.05,y,z+c*.05,ry);d.castShadow=false;const t=deco(new THREE.TorusGeometry(.34,.07,6,14),rim,x+s*.04,y,z+c*.04,ry);t.castShadow=false;plight(x+s*.8,y+.1,z+c*.8,0xffa83c,.34,8)}}
function syrFrame(dt){if(scene.fog){SYR_U.fog.value.set(scene.fog.near,scene.fog.far);SYR_U.fogC.value.copy(scene.fog.color)}for(const f of L2.falls||[])if(f.c){const y=Math.max(f.y,syrupLvl(f.x,f.z),0);f.c.position.y=y-.03;f.c.rotation.y-=dt*.7;f.c.scale.setScalar(1+.05*Math.sin(L2.t*1.3+f.x))}}
