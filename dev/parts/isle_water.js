/* ================= ВОДА ОСТРОВА =================
   Море, бассейн, ручей, водопад и фонтан рисуются одним набором функций: узор привязан к сетке мира (1/8 м вблизи, крупнее вдали),
   цвет идёт ступенями с упорядоченным растром, сетка бликов и пена — с чёткими краями. Высота волн — SEA4_W (она же в sea4H: по ней плавают лодки и игрок).
   Глубина берётся из карты высот (L4.depthTex). Проверка без игры: blender/isle_view.py. */
const SEA4_W=[[.3,1,.12,19,1.0,0],[1,.4,.08,9,1.5,1.2],[-.7,.7,.05,5,2.2,2.1],[.9,-.4,.03,2.6,3.1,4]];
function sea4H(x,z,t){let h=0;for(const [dx,dz,a,l,s,ph] of SEA4_W){const k=6.2832/l;h+=a*Math.sin((dx*x+dz*z)*k+t*s+ph)}return SEA4_Y+h}
const SEA4_SUM=SEA4_W.map(([dx,dz,a,l,s,ph])=>{const k=(6.2832/l).toFixed(4);return `{float q=(${dx.toFixed(3)}*p.x+${dz.toFixed(3)}*p.z)*${k}+uT*${s.toFixed(2)}+${ph.toFixed(2)};h+=${a.toFixed(3)}*sin(q);float c=${a.toFixed(3)}*${k}*cos(q);hx+=c*${dx.toFixed(3)};hz+=c*${dz.toFixed(3)};}`}).join('');
const SEA4_VS=`uniform float uT;uniform sampler2D uDep;uniform vec4 uTG;varying vec3 vW;varying vec3 vN;varying float vH;
void main(){vec3 p=(modelMatrix*vec4(position,1.)).xyz;vec2 tuv=(p.xz-uTG.xy)/uTG.zw;vec2 dd=texture2D(uDep,tuv).rg;float damp=clamp(dd.r*4.,.15,1.);float h=0.,hx=0.,hz=0.;
`+SEA4_SUM+` h*=damp;hx*=damp;hz*=damp;p.y+=h;vH=h;vN=normalize(vec3(-hx,1.,-hz));vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const ISLE_GLSL=`
float wh(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float wn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(wh(i),wh(i+vec2(1.,0.)),f.x),mix(wh(i+vec2(0.,1.)),wh(i+vec2(1.,1.)),f.x),f.y);}
float wf(vec2 p){return .55*wn(p)+.3*wn(p*2.1+vec2(3.1,7.7))+.15*wn(p*4.3+vec2(9.2,1.3));}
/* сетка бликов: x — расстояние до границы ячейки, y — номер ячейки */
vec2 wc(vec2 p,float t){vec2 i=floor(p);float a=9.,b=9.,id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=i+vec2(float(x),float(y)),c=g+.5+.36*sin(t+6.2832*vec2(wh(g),wh(g+17.3))),q=p-c;float d=dot(q,q);if(d<a){b=a;a=d;id=wh(g+5.1);}else if(d<b)b=d;}return vec2(sqrt(b)-sqrt(a),id);}
/* растр 4×4 по номеру пикселя */
float wb(vec2 c){vec2 a=mod(c,4.),b=floor(a/2.),d=a-2.*b;float k=d.x<.5?(d.y<.5?0.:3.):(d.y<.5?2.:1.),q=b.x<.5?(b.y<.5?0.:3.):(b.y<.5?2.:1.);return (k*4.+q+.5)/16.-.5;}
/* шаг сетки: 1/8 м рядом, дальше крупнее */
float wg(float dist){return 8./exp2(clamp(floor(log2(max(dist,1.)/20.)),0.,4.));}
float wst(float v,float n,float b){return floor(clamp(v,0.,1.)*n+.5+b*.85)/n;}
vec3 wsky(vec3 d,vec3 sun){float e=max(d.y,0.);vec3 c=mix(vec3(.66,.90,1.),vec3(.16,.52,.96),smoothstep(0.,.55,e));float s=max(dot(d,sun),0.);return c+vec3(1.,.92,.70)*(pow(s,8.)*.25+pow(s,60.)*.6);}
`;
const SEA4_FS=`uniform float uT,uFn,uFf;uniform vec3 uSun,uFog;uniform sampler2D uDep;uniform vec4 uTG;varying vec3 vW;varying vec3 vN;varying float vH;`+ISLE_GLSL+`
vec3 ramp(float k){vec3 c=mix(vec3(.66,.98,.86),vec3(.32,.92,.84),smoothstep(0.,.17,k));c=mix(c,vec3(.08,.76,.82),smoothstep(.14,.36,k));c=mix(c,vec3(.02,.58,.82),smoothstep(.34,.58,k));c=mix(c,vec3(.01,.40,.74),smoothstep(.56,.80,k));return mix(c,vec3(.01,.27,.64),smoothstep(.78,1.,k));}
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;float g=wg(dist),lod=smoothstep(95.,18.,dist);vec2 px=floor(vW.xz*g),p=(px+.5)/g;float by=wb(px);
 vec2 tuv=(p-uTG.xy)/uTG.zw;float dep=texture2D(uDep,tuv).r*9.-.6;if(tuv.x<0.||tuv.y<0.||tuv.x>1.||tuv.y>1.)dep=9.;
 vec2 wr=vec2(wn(p*.35+uT*.25),wn(p*.35-uT*.22+9.))-.5;float n=wf(p*.16+wr*.6);
 /* цвет по глубине — ступенями; гребни светлее впадин */
 float k=1.-exp(-max(dep,0.)*.36);k+=(n-.5)*.16-vH*.45*smoothstep(.4,2.5,dep);vec3 c=ramp(wst(k,9.,by));
 /* сетка бликов: мелкая у берега, крупная на глубине */
 vec2 a=wc(p*.62+wr*1.2,uT*.9),b=wc(p*.2+wr*.5+3.,uT*.45);float th=.05+.10*n;
 c+=vec3(.20,.16,.10)*step(a.x,th)*lod*(1.-smoothstep(1.2,5.,dep))*(.5+.5*step(.35,a.y));
 c+=vec3(.03,.11,.13)*step(b.x,.05+.05*n)*smoothstep(.8,3.5,dep)*(.5+.5*lod);c-=vec3(.0,.035,.045)*step(b.y,.22)*smoothstep(2.,5.,dep);
 vec3 N=normalize(vN+vec3(wr.x*.22+(step(b.x,.12)-.5)*.02,0.,wr.y*.22));float nv=max(dot(N,V),0.),F=.02+.98*pow(1.-nv,5.);vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 Ls=normalize(uSun);
 c=mix(c,wsky(R,Ls),wst(F,8.,by)*.55);
 /* солнечная дорожка: квадратные искры */
 float sp=pow(max(dot(R,Ls),0.),22.),tw=wh(floor(p*g*.5)+floor(uT*7.)*.37);c+=vec3(1.,.95,.80)*(step(.955,tw)*step(.12,sp)*1.1+wst(sp,4.,by)*.16);
 /* накат: кромка, бегущая полоса, кружево между ними */
 float nb=wf(p*.5+wr*1.4),e=dep+vH*1.4+(nb-.5)*.45,edge=step(e,.16),roll=dep*2.1-uT*.75+nb*1.3+n*1.4,ph=fract(roll/3.1416),band=step(.80,ph)*step(dep,1.9)*step(.10,dep),thin=step(abs(ph-.70),.035)*step(dep,1.5);
 vec2 lc=wc(p*1.5+wr*2.,uT*1.3);float hole=step(.13+.35*smoothstep(1.,.80,ph),lc.x+.16);float foam=max(edge,max(band*hole,thin*step(.4,nb)));
 /* гребни на глубине: короткие штрихи вдоль волны */
 float cr=step(.20,vH+(wn(p*vec2(.8,2.2)+uT*.3)-.5)*.22)*step(.5,smoothstep(3.,6.,dep))*step(.56,wn(p*vec2(1.6,5.)-uT*.5));
 c=mix(c,mix(vec3(.80,.95,.98),vec3(1.),step(.45,nb+by*.2)),foam);c=mix(c,vec3(.90,.98,1.),cr*.85);
 float al=mix(.34,.97,smoothstep(.0,3.4,dep));al=max(max(al,foam*.96),max(cr,F*.6));al=max(al,step(a.x,th)*lod*.6*(1.-smoothstep(1.2,5.,dep)));
 c=mix(c,uFog,smoothstep(uFn,uFf,dist));gl_FragColor=vec4(c,al);}`;
/* небо: ступенчатый градиент, кучевые облака из кругов с плоским низом, солнце; узор — по сетке направлений */
const ISKY_FS=`uniform vec3 uSun,uHor;uniform float uT;varying vec3 vD;`+ISLE_GLSL+`
/* облака одного слоя: x — есть ли, y — светлота; n — клеток на оборот (целое, иначе шов), b — высота низа, k — размер */
vec2 cloud(vec2 q,float n,float b,float k,float seed){vec2 r=vec2(0.);float s=n/6.28318,x=q.x*s,i0=floor(x);for(int i=-1;i<=1;i++){float id=i0+float(i),mi=mod(id,n),h=wh(vec2(mi,seed));if(h<.42)continue;float cx=(id+.5+(wh(vec2(mi,seed+3.))-.5)*.5)/s,by=b+(wh(vec2(mi,seed+5.))-.5)*b*.5,w=k*(.6+.8*wh(vec2(mi,seed+9.)));
 for(int j=0;j<6;j++){float f=float(j),o=(f-2.5)/2.5,rr=w*(1.-.55*abs(o))*(.55+.35*wh(vec2(mi+f,seed)));vec2 c=vec2(cx+o*w*1.7,by+rr*.35),d=q-c;if(d.y+rr*.35<0.||q.y<by)continue;float l=length(d);if(l<rr){float t=.5+.5*dot(d/rr,vec2(-.45,.85));r=vec2(1.,max(r.y*step(.5,r.x),t));}}}return r;}
void main(){vec3 d=normalize(vD),Ls=normalize(uSun);float el=asin(clamp(d.y,-1.,1.)),az=atan(d.x,d.z);vec2 px=floor(vec2(az*(d.y>.8?60.:230.),el*230.)),q=(px+.5)/230.;float by=wb(px),e=max(q.y,0.)/1.5708;
 vec3 c=mix(vec3(.60,.89,1.),vec3(.22,.62,.98),smoothstep(0.,.30,wst(e,22.,by)));c=mix(c,vec3(.07,.36,.88),smoothstep(.22,.95,wst(e,22.,by)));
 float s=max(dot(d,Ls),0.);c+=vec3(1.,.94,.72)*(wst(pow(s,14.),5.,by)*.22+wst(pow(s,90.),4.,by)*.35);c=mix(c,vec3(1.,.99,.90),step(.9985,s));
 vec2 a=cloud(vec2(q.x+uT*.0012,q.y),25.,.42,.085,7.),b=cloud(vec2(q.x+uT*.002,q.y),44.,.20,.055,21.),f=cloud(vec2(q.x+uT*.0008,q.y),82.,.075,.026,40.);
 vec3 lo=vec3(.62,.82,.97),mi=vec3(.84,.95,1.);
 for(int i=0;i<3;i++){vec2 v=i==0?f:i==1?a:b;float t=v.y+by*.10;vec3 k=t>.62?vec3(1.):t>.40?mi:lo;if(i==0)k=mix(k,uHor,.35);c=mix(c,k,v.x*(i==0?.85:.96));}
 c=mix(c,uHor,wst(smoothstep(.10,-.01,d.y),6.,by));gl_FragColor=vec4(c,1.);}`;
function isleSky(sun){const sky=new THREE.Mesh(new THREE.SphereGeometry(300,32,16),new THREE.ShaderMaterial({uniforms:{uSun:{value:sun},uT:{value:0},uHor:{value:new THREE.Color(0x8cdcff)}},side:THREE.BackSide,depthWrite:false,
 vertexShader:'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.9999;}',fragmentShader:ISKY_FS}));sky.renderOrder=-10;sky.frustumCulled=false;sky.userData.dyn=1;mapGroup.add(sky);return sky}
/* спокойная и текущая вода. uK: 0 — бассейн и чаши, 1 — ручей (uv: x 0..1 поперёк, y — метры вдоль), 2 — падающая вода (uv: метры по кругу, метры сверху вниз; uD — высота) */
const IW_VS='varying vec3 vW;varying vec2 vU;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
const IW_FS=`uniform float uT,uFn,uFf,uK,uD;uniform vec3 uSun,uFog;uniform vec4 uB;varying vec3 vW;varying vec2 vU;`+ISLE_GLSL+`
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 Ls=normalize(uSun),c;float al=1.,g=wg(dist);
 if(uK<1.5){vec2 px=floor(vW.xz*g),p=(px+.5)/g;float by=wb(px);vec2 wr=vec2(wn(p*.8+uT*.3),wn(p*.8-uT*.27+9.))-.5;float F=.03+.97*pow(1.-max(V.y,0.),5.);vec3 R=reflect(-V,normalize(vec3(wr.x*.2,1.,wr.y*.2)));R.y=abs(R.y);
  if(uK<.5){float n=wf(p*.4+wr*.6);vec2 a=wc(p*.95+wr*1.1,uT*1.1);float ed=min(min(p.x-uB.x,uB.y-p.x),min(p.y-uB.z,uB.w-p.y));if(uD>0.)ed=uD-length(p-uB.xy);
   c=mix(vec3(.30,.88,.94),vec3(.04,.60,.86),wst(.30+n*.7,5.,by));float ln=step(a.x,.06+.08*n);c+=vec3(.30,.20,.12)*ln*(.45+.55*step(.4,a.y));al=mix(.50,.66,n)+ln*.25;
   float rp=uD>0.?step(.86,fract(length(p-uB.xy)*1.1-uT*.9))*.5:0.;float fm=max(step(ed,.10+.12*wn(p*1.6+uT*.5)),rp*step(.45,wn(p*2.2-uT)));c=mix(c,vec3(.94,1.,1.),fm);al=max(al,fm*.9);}
  else{vec2 q=vec2((vU.x-.5)*4.,vU.y-uT*1.5),u=(floor(q*g)+.5)/g;float n=wf(u*vec2(1.,.4)),cur=1.-abs(vU.x-.5)*2.;vec2 a=wc(vec2(u.x*.9,u.y*.42)+wr*.8,uT*.6);c=mix(vec3(.16,.64,.58),vec3(.04,.40,.52),wst(cur*.8+n*.3,5.,by));
   float st=step(.68,wn(vec2(u.x*2.6,u.y*.55)))*step(.4,n);c=mix(c,vec3(.56,.92,.84),st*.8);c+=vec3(.10,.16,.13)*step(a.x,.07);float fm=step(cur,.10+.30*wn(u*vec2(1.4,1.1)))*step(.35,wn(u*2.1+4.));c=mix(c,vec3(.92,1.,.97),fm);al=.66+st*.2+fm*.25;}
  c=mix(c,wsky(R,Ls),wst(F,6.,by)*.5);float tw=wh(floor(p*g*.5)+floor(uT*6.)*.37);c+=vec3(1.,.96,.84)*step(.965,tw)*step(.35,pow(max(dot(R,Ls),0.),14.));al=max(al,F*.6);}
 else{vec2 q=vec2(vU.x,vU.y*.5-uT*(1.6+vU.y*.12)),u=(floor(vec2(vU.x,q.y*2.)*g)+.5)/g;vec2 px=floor(vec2(vU.x,vU.y)*g);float by=wb(px),col=wn(vec2(u.x*1.7,3.)),n=wn(vec2(u.x*3.1+sin(vU.y*.7),u.y*.8)),m=wn(vec2(u.x*7.,u.y*1.7+col*4.)),k=wst(n*.7+m*.35+smoothstep(uD*.6,uD,vU.y)*.25,4.,by);
  c=mix(vec3(.22,.66,.86),vec3(.56,.88,.97),smoothstep(0.,.5,k));c=mix(c,vec3(.96,1.,1.),smoothstep(.5,.9,k));float tp=smoothstep(.5,.0,vU.y);c=mix(c,vec3(.90,.99,1.),tp*.7);al=mix(.62,.96,step(.5,k));al*=step(.16,n+m*.4+tp);}
 c=mix(c,uFog,smoothstep(uFn,uFf,dist));gl_FragColor=vec4(c,al);}`;
/* k — вид воды, b — края (x0,x1,z0,z1 или центр круга), d — радиус круга или высота падения */
function iwMat(k,b,d){const U=L4.seaM.uniforms,m=new THREE.ShaderMaterial({uniforms:{uT:U.uT,uSun:U.uSun,uFog:U.uFog,uFn:U.uFn,uFf:U.uFf,uK:{value:k},uD:{value:d||0},uB:{value:new THREE.Vector4(...(b||[0,0,0,0]))}},vertexShader:IW_VS,fragmentShader:IW_FS,transparent:true,depthWrite:false,side:THREE.DoubleSide});return m}
function iwMesh(g,m,x,y,z){const q=new THREE.Mesh(g,m);q.position.set(x||0,y||0,z||0);q.userData.dyn=1;q.renderOrder=2;mapGroup.add(q);return q}
/* падающая вода по кругу: r0 — верх, r1 — низ */
function iwCurtain(x,y,z,r0,r1,h){const g=new THREE.CylinderGeometry(r0,r1,h,28,4,true),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*6.283*(r0+r1)/2,(1-u.getY(i))*h);return iwMesh(g,iwMat(2,null,h),x,y+h/2,z)}
/* лента ручья по ломаной CREEK_L: в метрах вдоль русла */
const CREEK_L=[[-17.5,-21],[-12,-23.5],[-6,-25],[0,-27.5],[6,-26.5],[11,-28.5],[17.5,-31]];
function iwCreekGeo(Y){const C=CREEK_L,pts=[];for(let i=0;i<C.length-1;i++)for(let k=0;k<8;k++){const t=k/8;pts.push([C[i][0]+(C[i+1][0]-C[i][0])*t,C[i][1]+(C[i+1][1]-C[i][1])*t])}pts.push(C[C.length-1]);
 const P=[],UV=[],I=[];let acc=0;for(let i=0;i<pts.length;i++){const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)],tx=b[0]-a[0],tz=b[1]-a[1],L=Math.hypot(tx,tz)||1,nx=-tz/L,nz=tx/L,w=i<4?2.9:1.9;
  if(i)acc+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);P.push(pts[i][0]+nx*w,Y,pts[i][1]+nz*w,pts[i][0]-nx*w,Y,pts[i][1]-nz*w);UV.push(0,acc,1,acc);if(i){const q=(i-1)*2;I.push(q,q+2,q+1,q+1,q+2,q+3)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(UV,2));g.setIndex(I);return g}
/* водопад: полотно с изгибом у подножия, два слоя */
function iwFallGeo(w,h){const g=new THREE.PlaneGeometry(w,h,6,14),p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++){const k=.5+p.getY(i)/h;p.setZ(i,Math.pow(1-k,2)*.9-.3-(k>.93?.9*(k-.93)/.07:0));u.setXY(i,u.getX(i)*w,(1-u.getY(i))*h)}return g}
function iwBuild(M){
 iwMesh(iwCreekGeo(.42),iwMat(1));const fx=-17.2,fz=-21,top=10.5,bot=.35;
 for(const [w,x,z,a] of[[3.6,1.6,0,0],[2.4,1.9,.35,.15]]){const q=iwMesh(iwFallGeo(w,top-bot),iwMat(2,null,top-bot),fx+x,(top+bot)/2,fz+z);q.rotation.y=Math.PI/2+a}
 for(const p of M.ponds){if(p[0]==='pool')iwMesh(new THREE.PlaneGeometry(p[2]-p[1],p[4]-p[3]).rotateX(-Math.PI/2),iwMat(0,[p[1],p[2],p[3],p[4]]),(p[1]+p[2])/2,p[5],(p[3]+p[4])/2);
  else iwMesh(new THREE.CircleGeometry(p[3],40).rotateX(-Math.PI/2),iwMat(0,[p[1],p[2],0,0],p[3]),p[1],p[4],p[2])}
 const [,x,z,,wy]=M.ponds.find(p=>p[0]==='disc'),y=wy-.6;iwMesh(new THREE.CircleGeometry(1.6,28).rotateX(-Math.PI/2),iwMat(0,[x,z,0,0],1.6),x,y+2.4,z);iwCurtain(x,y+.6,z,1.72,1.9,1.82);iwCurtain(x,y+2.42,z,.66,.8,.66);
 for(let i=0;i<8;i++){const a=i/8*Math.PI*2,c=Math.cos(a),s=Math.sin(a),g=new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(c*3.7,.9,s*3.7),new THREE.Vector3(c*2.9,2.1,s*2.9),new THREE.Vector3(c*2.2,.62,s*2.2)),8,.05,4,false),u=g.attributes.uv;for(let k=0;k<u.count;k++)u.setXY(k,u.getY(k)*.4,u.getX(k)*2);iwMesh(g,iwMat(2,null,2),x,y,z)}
 L4.mist={p:new V3(fx+2.6,bot+.3,fz),t:0};L4.fountain={p:new V3(x,y+3.5,z)}}
