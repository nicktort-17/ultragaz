/* ================= СВЕТ И ЦВЕТ КАРТ =================
   Цветовой сценарий карты — dev/parts/vibe.json (VIBE). При загрузке карты все её лампы, светящиеся лужи и полосы запекаются
   в сетку по миру (ugBake): цвет, главное направление света и открытость точки; стены заслоняют свет. Сетка лежит в двух
   текстурах, каждый PBR-материал читает её в шейдере. Так одновременно светят десятки цветных ламп, а не LPOOL ближайших.
   vibePost — цветокоррекция: экспозиция, сочность, контраст, раздельное тонирование, мягкая постеризация с дизерингом. */
const VIBE=/*VIBE-JSON*/;
const UG_MAX=2.6,ug1=()=>{const t=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1,THREE.RGBAFormat);t.needsUpdate=true;return t};
const UGU={ugA:{value:ug1()},ugB:{value:ug1()},ugO:{value:new THREE.Vector4(0,0,0,1)},ugN:{value:new THREE.Vector4(1,1,1,1)},ugK:{value:new THREE.Vector4(0,0,1,1)},ugSh:{value:new THREE.Color(1,1,1)},ugEnv:{value:new THREE.Color(1,1,1)}};
var UGV={on:0,pool:1,cfg:null,g:null,ms:0};
/* общие юниформы попадают во все PBR-материалы, в том числе в те, у которых есть свой onBeforeCompile */
Object.defineProperty(THREE.Material.prototype,'onBeforeCompile',{configurable:true,get(){const m=this;if(!Object.prototype.hasOwnProperty.call(m,'_ugw'))Object.defineProperty(m,'_ugw',{value:function(s,r){if(m._obc)m._obc.call(m,s,r);if(m.isMeshStandardMaterial&&s.uniforms)for(const k in UGU)s.uniforms[k]=UGU[k]}});return m._ugw},set(f){Object.defineProperty(this,'_obc',{value:f,writable:true,configurable:true})}});
THREE.Material.prototype.customProgramCacheKey=function(){return this._obc?this._obc.toString():''};
const UG_GLSL=`
uniform sampler2D ugA,ugB;uniform vec4 ugO,ugN,ugK;uniform vec3 ugSh,ugEnv;
vec2 ugUv(vec3 g,float j){float c=mod(j,ugN.w),r=floor(j/ugN.w+.001);return vec2((c*ugN.x+g.x+.5)/(ugN.x*ugN.w),(r*ugN.z+g.z+.5)/(ugN.z*ceil(ugN.y/ugN.w)));}
void ugGet(vec3 w,vec3 n,out vec3 e,out float ao){vec3 g=clamp((w+n*ugO.w*.6-ugO.xyz)/ugO.w,vec3(0.),ugN.xyz-1.);float j=min(floor(g.y),max(ugN.y-2.,0.)),f=g.y-j;vec2 u=ugUv(g,j),v=ugUv(g,j+1.);
 vec4 a=mix(texture2D(ugA,u),texture2D(ugA,v),f),b=mix(texture2D(ugB,u),texture2D(ugB,v),f);vec3 d=b.xyz*2.-1.;float l=min(1.,length(d)),k=dot(n,d/max(length(d),.01));
 e=a.rgb*a.rgb*${UG_MAX.toFixed(1)}*mix(.8,.16+1.1*max(0.,k*.62+.38),l);e/=1.+.34*max(e.r,max(e.g,e.b));ao=a.a;}
void ugDir(vec3 w,out vec3 d){vec3 g=clamp((w+vec3(0.,ugO.w*.6,0.)-ugO.xyz)/ugO.w,vec3(0.),ugN.xyz-1.);float j=min(floor(g.y),max(ugN.y-2.,0.));d=mix(texture2D(ugB,ugUv(g,j)).xyz,texture2D(ugB,ugUv(g,j+1.)).xyz,g.y-j)*2.-1.;}
`;
THREE.ShaderChunk.lights_physical_pars_fragment=UG_GLSL+THREE.ShaderChunk.lights_physical_pars_fragment;
THREE.ShaderChunk.lights_fragment_maps+=`
#if defined(RE_IndirectDiffuse)&&defined(STANDARD)
 iblIrradiance*=ugEnv*ugK.z;radiance*=ugEnv*ugK.w;
 if(ugK.x>.5){vec3 ugE;float ugAo;ugGet(cameraPosition-vViewPosition*mat3(viewMatrix),normalize(geometry.normal*mat3(viewMatrix)),ugE,ugAo);
  irradiance=irradiance*mix(vec3(1.),mix(ugSh,vec3(1.),smoothstep(0.,1.,ugAo)),ugK.y)+ugE*PI;radiance*=mix(1.,.35+.65*ugAo,ugK.y);}
#endif
`;
/* металл не чернеет: цвет основы остаётся виден, а не только отражение */
THREE.ShaderChunk.lights_physical_fragment=THREE.ShaderChunk.lights_physical_fragment.replace('diffuseColor.rgb * ( 1.0 - metalnessFactor )','diffuseColor.rgb * ( 1.0 - metalnessFactor * .62 )');
/* свечение берёт и насыщенные цвета: янтарь и неон горят, хотя по яркости они темнее белого */
if(THREE.LuminosityHighPassShader)THREE.LuminosityHighPassShader.fragmentShader=THREE.LuminosityHighPassShader.fragmentShader.replace('dot( texel.xyz, luma )','max(texel.r,max(texel.g,texel.b))*.6+dot(texel.xyz,luma)*.4');
const ugRGB=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
function ugBake(C){const t0=performance.now(),B=C.box||[mapB.x0-2,mapB.x1+2,C.y[0],C.y[1],mapB.z0-2,mapB.z1+2],W=[B[1]-B[0],B[3]-B[2],B[5]-B[4]];
 let c=2;for(const k of[2,2.5,3,3.5,4,5,6,8]){c=k;if(W.reduce((a,w)=>a*(Math.ceil(w/k)+1),1)<=(C.max||130000))break}
 const nx=Math.ceil(W[0]/c)+1,ny=Math.ceil(W[1]/c)+1,nz=Math.ceil(W[2]/c)+1,N=nx*ny*nz;
 // заслонки: коробки карты в сетке помельче
 let s=1;while(W[0]*W[1]*W[2]/(s*s*s)>2.5e6)s*=1.2;const ox=Math.ceil(W[0]/s),oy=Math.ceil(W[1]/s),oz=Math.ceil(W[2]/s),O=new Uint8Array(ox*oy*oz),rg=(a,b,o,n)=>{let i=Math.floor((a-o)/s+.3),j=Math.floor((b-o)/s-.3);if(j<i)i=j=Math.floor(((a+b)/2-o)/s);return[Math.max(0,i),Math.min(n-1,j)]},dr=new Set(doors.map(d=>d.box));
 for(const b of boxes){if(dr.has(b)||b.ugNo)continue;const [x0,x1]=rg(b.min.x,b.max.x,B[0],ox),[y0,y1]=rg(b.min.y,b.max.y,B[2],oy),[z0,z1]=rg(b.min.z,b.max.z,B[4],oz);for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++){const k=(y*oz+z)*ox;for(let x=x0;x<=x1;x++)O[k+x]=1}}
 const occ=(x,y,z)=>{const i=Math.floor((x-B[0])/s),j=Math.floor((y-B[2])/s),k=Math.floor((z-B[4])/s);return i>=0&&j>=0&&k>=0&&i<ox&&j<oy&&k<oz&&O[(j*oz+k)*ox+i]};
 const clear=(x,y,z,X,Y,Z)=>{const dx=X-x,dy=Y-y,dz=Z-z,d=Math.sqrt(dx*dx+dy*dy+dz*dz),n=Math.floor((d-s*1.1)/(s*.9));for(let i=1;i<=n;i++){const t=(s*.55+(i-.5)*s*.9)/d;if(t<1&&occ(x+dx*t,y+dy*t,z+dz*t))return false}return true};
 const E=new Float32Array(N*3),D=new Float32Array(N*4),A=new Float32Array(N),S=new Uint8Array(N),at=(i,j,k)=>(j*nz+k)*nx+i;
 const DR=[];for(const x of[-1,0,1])for(const y of[-1,0,1])for(const z of[-1,0,1]){const n=Math.abs(x)+Math.abs(y)+Math.abs(z);if(n===1||n===3)DR.push([x/Math.sqrt(n),y/Math.sqrt(n),z/Math.sqrt(n)])}
 for(let j=0;j<ny;j++)for(let k=0;k<nz;k++)for(let i=0;i<nx;i++){const q=at(i,j,k),x=B[0]+i*c,y=B[2]+j*c,z=B[4]+k*c;if(occ(x,y,z)){S[q]=1;continue}let a=0;for(const d of DR){let t=s*.6;while(t<7&&!occ(x+d[0]*t,y+d[1]*t,z+d[2]*t))t+=s*.95;a+=Math.min(1,t/7)}A[q]=Math.min(1,a/DR.length*1.22)}
 // лампы, площадки и полосы: [x,y,z, цвет, сила, радиус, полуразмеры]
 const LS=[];for(const v of vLights)LS.push([v.p.x,v.p.y,v.p.z,v.c,v.i,v.d,0,0,0]);for(const l of C.L||[])LS.push(l);
 if(C.props&&typeof L2M!=='undefined')for(const p of L2M.props){const q=C.props[p[0]];if(q)LS.push([p[1]+Math.sin(p[4])*q[3],p[2]+q[4],p[3]+Math.cos(p[4])*q[3],q[0],q[1],q[2],q[5]||0,0,q[6]||0])}
 if(C.pools)for(const p of pools)LS.push([(p.x0+p.x1)/2,p.y+.5,(p.z0+p.z1)/2,C.pools[0],C.pools[1],C.pools[2],Math.max(0,(p.x1-p.x0)/2-1.5),0,Math.max(0,(p.z1-p.z0)/2-1.5)]);
 for(const [lx,ly,lz,lc,li,R,hx,hy,hz] of LS){const [r,g,b]=ugRGB(lc),I=li*C.gk,lm=r*.3+g*.59+b*.11+.05,lo=(p,h,o)=>Math.max(0,Math.ceil((p-h-R-o)/c)),hi=(p,h,o,n)=>Math.min(n-1,Math.floor((p+h+R-o)/c));
  for(let j=lo(ly,hy,B[2]);j<=hi(ly,hy,B[2],ny);j++)for(let k=lo(lz,hz,B[4]);k<=hi(lz,hz,B[4],nz);k++)for(let i=lo(lx,hx,B[0]);i<=hi(lx,hx,B[0],nx);i++){const q=at(i,j,k);if(S[q])continue;const x=B[0]+i*c,y=B[2]+j*c,z=B[4]+k*c,
   px=Math.max(lx-hx,Math.min(lx+hx,x)),py=Math.max(ly-hy,Math.min(ly+hy,y)),pz=Math.max(lz-hz,Math.min(lz+hz,z)),dx=px-x,dy=py-y,dz=pz-z,d=Math.sqrt(dx*dx+dy*dy+dz*dz);if(d>=R||!clear(x,y,z,px,py,pz))continue;
   const f=Math.pow(1-d/R,1.45)*I,w=f*lm,n=w/Math.max(d,.3);E[q*3]+=r*f;E[q*3+1]+=g*f;E[q*3+2]+=b*f;D[q*4]+=dx*n;D[q*4+1]+=dy*n;D[q*4+2]+=dz*n;D[q*4+3]+=w}}
 // собственный цвет воздуха зала
 for(const Z of C.z||[]){if(!Z.amb)continue;const [r,g,b]=ugRGB(Z.amb);for(let k=0;k<nz;k++)for(let i=0;i<nx;i++){const x=B[0]+i*c,z=B[4]+k*c;if(x<Z.b[0]||x>Z.b[1]||z<Z.b[2]||z>Z.b[3])continue;for(let j=0;j<ny;j++){const q=at(i,j,k),f=Z.ai*(.3+.7*A[q]);E[q*3]+=r*f;E[q*3+1]+=g*f;E[q*3+2]+=b*f;D[q*4+3]+=f*.3}}}
 // ячейки внутри стен берут свет соседей, чтобы на стыках не было чёрной каймы
 for(let it=0;it<2;it++){const T0=S.slice();for(let j=0;j<ny;j++)for(let k=0;k<nz;k++)for(let i=0;i<nx;i++){const q=at(i,j,k);if(!T0[q])continue;let n=0;const e=[0,0,0],d=[0,0,0,0];let a=0;for(const [x,y,z] of[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){const X=i+x,Y=j+y,Z=k+z;if(X<0||Y<0||Z<0||X>=nx||Y>=ny||Z>=nz)continue;const p=at(X,Y,Z);if(T0[p])continue;n++;a+=A[p];for(let m=0;m<3;m++)e[m]+=E[p*3+m];for(let m=0;m<4;m++)d[m]+=D[p*4+m]}
   if(n){S[q]=0;A[q]=a/n;for(let m=0;m<3;m++)E[q*3+m]=e[m]/n;for(let m=0;m<4;m++)D[q*4+m]=d[m]/n}}}
 const cols=Math.max(1,Math.min(ny,Math.floor(4096/nx))),rows=Math.ceil(ny/cols),TW=nx*cols,TH=nz*rows,pa=new Uint8Array(TW*TH*4),pb=new Uint8Array(TW*TH*4);
 for(let j=0;j<ny;j++)for(let k=0;k<nz;k++)for(let i=0;i<nx;i++){const q=at(i,j,k),o=((Math.floor(j/cols)*nz+k)*TW+(j%cols)*nx+i)*4,w=Math.max(D[q*4+3],1e-4);for(let m=0;m<3;m++){pa[o+m]=Math.round(Math.sqrt(Math.min(1,E[q*3+m]/UG_MAX))*255);pb[o+m]=Math.round((Math.max(-1,Math.min(1,D[q*4+m]/w))*.5+.5)*255)}pa[o+3]=Math.round(A[q]*255);pb[o+3]=255}
 const mk=d=>{const t=new THREE.DataTexture(d,TW,TH,THREE.RGBAFormat);t.magFilter=t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;return t};UGU.ugA.value.dispose();UGU.ugB.value.dispose();UGU.ugA.value=mk(pa);UGU.ugB.value=mk(pb);
 UGU.ugO.value.set(B[0],B[2],B[4],c);UGU.ugN.value.set(nx,ny,nz,cols);UGV.g={E,A,B,c,nx,ny,nz};UGV.on=1;UGV.ms=performance.now()-t0}
/* после сборки карты: палитра, лампы залов, запекание */
function vibeApply(id){const C=VIBE[id]||VIBE.dbg,K=UGU.ugK.value;UGV.cfg=C;UGV.on=0;UGV.g=null;UGV.pool=1;K.set(0,C.ao||0,1,1);UGV.env=new THREE.Color(C.env?C.env[0]:0xffffff);UGV.ez=C.env?.35:1;UGV.ew=C.env?C.env[1]:1;
 if(C.bg&&scene.background&&scene.background.isColor)scene.background.set(C.bg);for(const Q of[L3,L4])if(Q&&C.fog){if(Q.seaM){Q.seaM.uniforms.uFog.value.set(C.fog[0]);Q.seaM.uniforms.uFn.value=C.fog[1];Q.seaM.uniforms.uFf.value=C.fog[2]}if(Q.sky&&Q.sky.material.uniforms.uHor)Q.sky.material.uniforms.uHor.value.set(C.fog[0])}if(C.fog&&scene.fog){scene.fog.color.set(C.fog[0]);scene.fog.near=C.fog[1];scene.fog.far=C.fog[2]}
 for(const l of mapGroup.children){if(C.hemi&&l.isHemisphereLight){l.color.set(C.hemi[0]);l.groundColor.set(C.hemi[1]);l.intensity=C.hemi[2]}else if(C.sun&&l.isDirectionalLight){l.color.set(C.sun[0]);l.intensity=C.sun[1]}}
 if(C.sh)UGU.ugSh.value.set(C.sh).multiplyScalar(.85);
 const keep=(C.keep||[]).map(h=>new THREE.Color(h).getHex());for(const v of vLights)for(const Z of C.z||[])if(Z.c&&v.p.x>Z.b[0]&&v.p.x<Z.b[1]&&v.p.z>Z.b[2]&&v.p.z<Z.b[3]){const q=new THREE.Color(v.c);if(!keep.some(h=>{const p=new THREE.Color(h);return Math.abs(p.r-q.r)+Math.abs(p.g-q.g)+Math.abs(p.b-q.b)<.35})&&q.r>=q.b)v.c=q.lerp(new THREE.Color(Z.c),.85).getHex();break}
 if(C.gk&&(C.box||C.y))try{ugBake(C);UGV.pool=C.pool==null?1:C.pool}catch(e){console.warn('glow',e)}
 postMenu=null}
/* перед кадром мира сетка включена, перед меню и оружием — выключена; свет оружия берётся из точки игрока */
let ugGL=null;const ugC1=new THREE.Color(),ugC2=new THREE.Color();
function ugOn(k){const K=UGU.ugK.value,w=k&&UGV.env;K.x=k&&UGV.on?1:0;K.z=w?UGV.ez:1;K.w=w?UGV.ew:1;if(w)UGU.ugEnv.value.copy(UGV.env);else UGU.ugEnv.value.setRGB(1,1,1)}
function ugGun(dt){if(!ugGL){const H=gunScene.children.find(o=>o.isHemisphereLight),S=gunScene.children.find(o=>o.isDirectionalLight);ugGL={H,S,c:H.color.clone(),g:H.groundColor.clone(),s:S.color.clone()}}
 const C=UGV.cfg;ugC1.copy(ugGL.c);if(C&&C.hemi)ugC1.lerp(ugC2.set(C.hemi[0]),.35);const G=UGV.g;
 if(G){const p=camera.position,f=(v,o,n)=>Math.max(0,Math.min(n-1,Math.round((v-o)/G.c))),q=(f(p.y,G.B[2],G.ny)*G.nz+f(p.z,G.B[4],G.nz))*G.nx+f(p.x,G.B[0],G.nx),r=G.E[q*3],g=G.E[q*3+1],b=G.E[q*3+2],M_=Math.max(r,g,b);if(M_>.02){ugC2.setRGB(r/M_,g/M_,b/M_);ugC1.lerp(ugC2,.6*Math.min(1,M_*1.6));ugC1.multiplyScalar(.82+.34*Math.min(1,M_))}}
 if(UGV.env){UGU.ugEnv.value.lerp(UGV.env,.5);UGU.ugK.value.w=.85;UGU.ugK.value.z=.7}const k=Math.min(1,dt*5);ugGL.H.color.lerp(ugC1,k);ugC1.multiplyScalar(.5).lerp(ugC2.copy(ugGL.s),.35);ugGL.S.color.lerp(ugC1,k*.6);if(C&&C.hemi)ugGL.H.groundColor.lerp(ugC2.set(C.hemi[1]).multiplyScalar(.6),k)}
function vibePost(inMenu){const G=(UGV.cfg||VIBE.dbg).g,B=(UGV.cfg||VIBE.dbg).bl||[.45,.45,.88];if(gradePass){const u=gradePass.uniforms;u.warm.value.set(...(inMenu?[.95,1,1.06]:[1.02,1,.98]));u.sat.value=inMenu?1.12:G.sat;u.vig.value=inMenu?.4:G.vig;u.con.value=inMenu?.12:G.con;u.vib.value=inMenu?.05:G.vib;u.expo.value=inMenu?1:G.exp;u.sh.value.set(...(inMenu?[0,0,0]:G.sh));u.hi.value.set(...(inMenu?[1,1,1]:G.hi));u.lv.value=inMenu?255:48}
 if(bloomPass){bloomPass.strength=inMenu?.55:B[0];bloomPass.radius=inMenu?.5:B[1];bloomPass.threshold=inMenu?.88:B[2]}}
