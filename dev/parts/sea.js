/* ================= МОРЕ ПИВА =================
   Высота волн — сумма SEA_W (та же, что в seaH: по ней плавают игрок, шлюпки и тачка). Вся картинка считается по мировой точке:
   толща пива (тёмный янтарь в глубине, золото на просвет в гребнях), три вида пены (шапки, гребни, кружево), пена у борта, носовой бурун,
   кильватер, пузырьки газа, отражение закатного неба и солнечная дорожка. Узор привязан к сетке 1/16 м. Проверка: blender/sea_view.py. */
const SEA_GLSL=`
float sh(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float sn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh(i),sh(i+vec2(1.,0.)),f.x),mix(sh(i+vec2(0.,1.)),sh(i+vec2(1.,1.)),f.x),f.y);}
float sf(vec2 p){return .5*sn(p)+.28*sn(p*2.07+vec2(3.1,7.7))+.16*sn(p*4.21+vec2(9.2,1.3))+.06*sn(p*8.3+vec2(5.,2.));}
/* пузырь: x — расстояние до края ближайшего, y — номер, zw — сдвиг от его центра */
vec4 sb(vec2 p){vec2 i=floor(p);float d1=9.,d2=9.,id=0.;vec2 o=vec2(0.);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=i+vec2(float(x),float(y)),c=g+vec2(.18+.64*sh(g),.18+.64*sh(g+17.3)),q=p-c;float d=dot(q,q);if(d<d1){d2=d1;d1=d;id=sh(g+5.1);o=q;}else if(d<d2)d2=d;}return vec4(sqrt(d2)-sqrt(d1),id,o);}
/* пена: свет сверху-сбоку, тень уходит в сирень заката; k — плотность, lod — насколько близко */
vec3 sfoam(vec2 p,float k,float sun,float lod){vec3 hi=mix(vec3(.94,.80,.66),vec3(1.,.97,.86),sun),lo=mix(vec3(.80,.60,.50),vec3(.97,.78,.48),sun);float big=sn(p*.7);vec3 c=mix(lo,hi,.45+.55*big);if(lod<.02)return c;
 for(int i=0;i<3;i++){float s=i==0?.8:i==1?1.55:2.7;vec4 b=sb(p*s+float(i)*7.3);float r=.14+.30*b.y,l=length(b.zw),in_=smoothstep(r,r*.8,l);vec3 q=mix(lo,hi,smoothstep(-.9,.6,dot(b.zw,vec2(-.6,.8))/r));q+=vec3(.16,.14,.10)*smoothstep(r*.42,r*.12,length(b.zw-vec2(-.35,.42)*r));q=mix(q,lo*.84,smoothstep(r*.74,r*.98,l)*.5);c=mix(c,q,in_*step(i==0?.45:i==1?.3:.35,b.y)*(i==0?.75:i==1?.6:.5)*lod);}return c;}
`;
const SEA_SUM=()=>SEA_W.map(([dx,dz,a,l,s,ph])=>{const k=(6.2832/l).toFixed(4);return `{float q=(${dx.toFixed(3)}*p.x+${dz.toFixed(3)}*(p.y+uT*3.))*${k}+uT*${s.toFixed(2)}+${ph.toFixed(2)};r.x+=${a.toFixed(3)}*sin(q);float c=${a.toFixed(3)}*${k}*cos(q);r.y+=c*${dx.toFixed(3)};r.z+=c*${dz.toFixed(3)};}`}).join('');
const SEA_VS=`uniform float uT;varying vec3 vW;vec3 swell(vec2 p){vec3 r=vec3(0.);${SEA_SUM()}return r;}
void main(){vec3 p=(modelMatrix*vec4(position,1.)).xyz;p.y+=swell(p.xz).x;vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SEA_FS=`uniform float uT,uFn,uFf;uniform vec3 uSun,uFog;varying vec3 vW;vec3 swell(vec2 p){vec3 r=vec3(0.);${SEA_SUM()}return r;}`+SEA_GLSL+`
float hullD(vec2 p){float hw=p.y<=30.?13.:max(.04,13.-(p.y-30.)*.42-pow((p.y-30.)/28.,3.)*1.4);return max(abs(p.x)-hw,max(p.y-57.6,-96.-p.y));}
vec3 sky(vec3 d){float e=max(d.y,0.),s=max(dot(d,normalize(uSun)),0.);vec3 c=mix(vec3(1.,.52,.26),vec3(.74,.22,.60),smoothstep(0.,.22,e));c=mix(c,vec3(.12,.05,.40),smoothstep(.2,.72,e));return c+vec3(1.,.62,.26)*(pow(s,6.)*.5+pow(s,28.)*.6);}
void main(){float hd=hullD(vW.xz);if(hd<-.25)discard;vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;float lod=smoothstep(75.,14.,dist),far=smoothstep(30.,140.,dist);
 vec2 p=mix((floor(vW.xz*16.)+.5)/16.,vW.xz,smoothstep(14.,34.,dist)),fl=p+vec2(0.,uT*3.);vec3 w=swell(p);
 vec2 wr=vec2(sn(p*.55+uT*.35),sn(p*.55-uT*.3+9.))-.5;float n1=sn(p*1.3+wr*1.6+vec2(uT*.5,-uT*.4)),n2=sn(p*1.3+wr*1.6+vec2(uT*.5+.22,-uT*.4)),n3=sn(p*1.3+wr*1.6+vec2(uT*.5,-uT*.4+.22));
 float m1=sn(p*4.1-uT*.9),m2=sn(p*4.1-uT*.9+vec2(.3,0.)),m3=sn(p*4.1-uT*.9+vec2(0.,.3));
 vec3 N=normalize(vec3(-w.y+(n1-n2)*.75*(1.-far*.6)+(m1-m2)*.28*lod,1.,-w.z+(n1-n3)*.75*(1.-far*.6)+(m1-m3)*.28*lod));
 vec3 Ls=normalize(uSun);float nv=max(dot(N,V),0.),F=.03+.97*pow(1.-nv,5.),cr=clamp(w.x*.75+.5,0.,1.),sun=clamp(dot(N,normalize(Ls+vec3(0.,.35,0.)))*.9+.1,0.,1.);
 /* толща: смотрим вниз — темно, вдоль гребня — золото на просвет */
 float th=mix(1.,.25,cr)*(.35+.65*nv);vec3 c=mix(vec3(1.,.66,.14),vec3(.80,.42,.05),smoothstep(.1,.5,th));c=mix(c,vec3(.46,.20,.022),smoothstep(.4,1.,th));
 c*=.50+.46*sun;float back=pow(clamp(dot(-V,Ls)*.5+.5,0.,1.),4.)*smoothstep(.42,1.,cr+n1*.25);c+=vec3(1.,.52,.07)*back*.42;
 /* взвесь: пена и пузырьки в глубине, со сдвигом по взгляду */
 vec2 dp=p-V.xz/max(V.y,.25)*.55;c+=vec3(.75,.42,.10)*smoothstep(.55,.8,sf(dp*.22+vec2(uT*.05,uT*.2)))*.22*(1.-F);
 if(lod>.02){for(int i=0;i<2;i++){vec2 q=(p-V.xz/max(V.y,.3)*(.25+.5*float(i)))*(1.5-float(i)*.45)+vec2(0.,float(i)*7.),g=floor(q);float h=sh(g+3.),t=fract(h*9.+uT*(.18+h*.3));if(h>.66){vec2 o=fract(q)-vec2(.3+.4*sh(g+1.7),.3+.4*sh(g+8.9));float r=.07+.11*sh(g+2.2),l=length(o);c+=vec3(1.,.78,.38)*(smoothstep(r,r*.75,l)*smoothstep(r*.45,r*.95,l)*.7+smoothstep(r*.4,0.,length(o+r*.35))*.9)*lod*sin(t*3.1416)*(.75-.3*float(i));}}}
 vec3 R=reflect(-V,N);R.y=abs(R.y);c=mix(c,sky(R),F*.62);
 float sp=max(dot(R,Ls),0.),gl=step(.62,sn(p*7.+vec2(uT*3.,uT*1.7)))*lod+(1.-lod)*.4;c+=vec3(1.,.80,.46)*(pow(sp,420.)*5.+pow(sp,60.)*(.22+.7*gl)+pow(sp,14.)*.05);
 /* пена */
 float n=sf(fl*.16+wr*.5+vec2(uT*.02,0.)),nb=sf(fl*.55+wr),cap=smoothstep(.60,.70,n+(nb-.5)*.16),crest=smoothstep(.72,1.02,w.x*.95+nb*.75-.12+cap*.2);
 float ed=smoothstep(3.4+nb*2.2,.2,hd),bow=0.,wake=0.;
 if(vW.z>26.){float bz=58.-vW.z,ax=abs(vW.x)-max(hd<99.?0.:0.,0.);float arm=smoothstep(2.6,.2,abs(hd-1.2-max(bz,0.)*.10-nb*1.6));bow=arm*smoothstep(34.,2.,bz)*smoothstep(-5.,1.,bz+3.);}
 float wz=-96.-vW.z;if(wz>0.){float hw=4.5+wz*.17,t=sf(vec2(p.x*.5,fl.y*.28)+wr*2.);wake=smoothstep(hw+3.,hw-3.5,abs(p.x)+ (t-.5)*7.)*smoothstep(.22,.55,t+.16*exp(-wz*.03))*smoothstep(150.,8.,wz);float v=abs(abs(p.x)-(6.+wz*.34));wake=max(wake,smoothstep(2.4,.3,v+nb*1.8)*smoothstep(120.,4.,wz)*.8);}
 else{float v=abs(hd-4.-max(0.,20.-vW.z)*.12);wake=smoothstep(2.2,.2,v+nb*1.6)*step(vW.z,20.)*.55;}
 /* кружево: цепочки мелких пузырей вокруг шапок */
 float lace=0.;if(lod>.02){vec4 a=sb(fl*1.1+wr*1.5),b=sb(fl*4.6+3.);lace=smoothstep(.22,.06,a.x)*smoothstep(.30,.20,length(b.zw))*smoothstep(.42,.60,n+nb*.16)*lod;}else lace=smoothstep(.5,.62,n)*.14;
 float foam=clamp(max(max(cap,crest),max(max(ed*smoothstep(.2,.5,nb+.18),bow),wake))+lace*.8,0.,1.),edge=smoothstep(0.,.35,foam);
 vec3 fc=sfoam(fl+wr*.3,foam,sun,lod);fc*=.74+.28*sun;fc+=vec3(1.,.50,.16)*back*.16;c*=1.-.25*smoothstep(0.,.5,foam)*(1.-edge);c=mix(c,fc,edge*mix(.72,.98,foam));
 c=mix(c,uFog,smoothstep(uFn,uFf,dist));gl_FragColor=vec4(c,1.);}`;
/* сетка моря: у яхты часто, к горизонту редко */
function seaGeo(R,n,cz){const g=new THREE.PlaneGeometry(2,2,n,n).rotateX(-Math.PI/2),p=g.attributes.position,f=u=>Math.sign(u)*Math.pow(Math.abs(u),2.1)*R;for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i)),0,f(p.getZ(i)));return g}
/* пенный вал: снизу янтарь на просвет, сверху кипящая пена */
const WAVE_VS='varying vec3 vL,vW,vN;void main(){vL=position;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}';
const WAVE_FS='uniform float uT,uFn,uFf;uniform vec3 uSun,uFog;varying vec3 vL,vW,vN;'+SEA_GLSL+`
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 N=normalize(vN);if(dot(N,V)<0.)N=-N;vec2 s=vec2(vL.z,vL.y*1.15+vL.x*.45),p=(floor(s*16.)+.5)/16.;vec2 q=p+vec2(uT*.4,-uT*2.6);float n=sf(q*.55),st=sn(vec2(p.x*1.6+n,p.y*.35-uT*1.7)),k=clamp(vL.y/2.9,0.,1.);
 float nv=max(dot(N,V),0.),sun=clamp(dot(N,normalize(uSun+vec3(0.,.5,0.)))*.7+.3,0.,1.);vec3 c=mix(vec3(.98,.62,.13),vec3(.42,.15,.01),clamp((1.-k)*.9+n*.35-.2,0.,1.))*(.6+.6*sun);c+=vec3(1.,.55,.1)*pow(1.-nv,2.)*.5+vec3(1.,.85,.55)*pow(1.-nv,5.)*.5;c+=vec3(1.,.7,.25)*smoothstep(.62,.85,st)*.35*(1.-k);
 float f=smoothstep(.38,.62,k+n*.55-.22+st*.12);f=max(f,smoothstep(.16,.0,k)*.8*smoothstep(.3,.6,n));vec3 fc=sfoam(q*.9,f,sun,smoothstep(60.,10.,dist))*(.85+.25*sun);c=mix(c,fc,f);c=mix(c,uFog,smoothstep(uFn,uFf,dist));gl_FragColor=vec4(c,mix(.86,.98,f));}`;
/* бассейн на променаде: то же пиво, но спокойное */
const POOL_VS='varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
const POOL_FS='uniform float uT,uFn,uFf;uniform vec3 uSun,uFog;varying vec3 vW;'+SEA_GLSL+`
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;float lod=smoothstep(40.,10.,dist);vec2 p=mix((floor(vW.xz*16.)+.5)/16.,vW.xz,smoothstep(14.,34.,dist)),wr=vec2(sn(p*.9+uT*.3),sn(p*.9-uT*.26+9.))-.5;float n1=sn(p*1.6+wr*2.+uT*.3),n2=sn(p*1.6+wr*2.+uT*.3+vec2(.2,0.)),n3=sn(p*1.6+wr*2.+uT*.3+vec2(0.,.2));
 vec3 N=normalize(vec3((n1-n2)*.5,1.,(n1-n3)*.5)),Ls=normalize(uSun);float nv=max(dot(N,V),0.),F=.03+.97*pow(1.-nv,5.);vec3 c=mix(vec3(.96,.60,.10),vec3(.62,.30,.03),clamp(nv*.8+n1*.3-.1,0.,1.))*.85;
 /* сетка бликов на дне */
 vec4 a=sb(p*.9+wr*1.4);float ca=smoothstep(.55,0.,a.x);c+=vec3(.42,.27,.05)*ca*ca*(1.-F)*(.35+.65*n1);
 vec3 R=reflect(-V,N);float e=clamp(R.y,0.,1.);c=mix(c,mix(vec3(1.,.50,.26),vec3(.45,.12,.50),smoothstep(0.,.5,e)),F*.6);c+=vec3(1.,.80,.46)*pow(max(dot(R,Ls),0.),160.)*2.;
 float f=smoothstep(.56,.66,sf(p*.42+wr*.6+uT*.04));vec3 fc=sfoam(p+wr*.4,f,.6,lod)*.92;c=mix(c,fc,smoothstep(0.,.4,f)*.95);
 c=mix(c,uFog,smoothstep(uFn,uFf,dist));gl_FragColor=vec4(c,1.);}`;
