/* ================= ОСТРОВ: ветер, коллизия валунов, инстансы ================= */
const WIND={uWT:{value:0},uWA:{value:1}};
function windify(mat,amp=1){mat.onBeforeCompile=sh=>{sh.uniforms.uWT=WIND.uWT;sh.uniforms.uWA={value:amp};
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute float aWind;uniform float uWT,uWA;')
   .replace('#include <begin_vertex>',`#include <begin_vertex>
 {
 #ifdef USE_INSTANCING
 vec3 ip=instanceMatrix[3].xyz;
 #else
 vec3 ip=modelMatrix[3].xyz;
 #endif
 float ph=dot(ip.xz,vec2(.21,.17));float w=aWind*uWA;
 transformed.x+=(sin(uWT*1.4+ph)*.55+sin(uWT*3.9+ph*2.+position.y*1.3+position.x)*.18)*w;
 transformed.z+=(cos(uWT*1.1+ph*1.3)*.45+cos(uWT*4.3+ph+position.z*1.7)*.15)*w;
 transformed.y-=abs(sin(uWT*1.7+ph))*w*.12;}`)};
 mat.customProgramCacheKey=()=>'wind'+amp;return mat}
/* ---------- коллизия камней: верх каждого валуна растеризуется в сетку 0.5 м и вливается в TERR.h —
   по камням можно ходить, сквозь них не пройти (крутой бок = стена); для пуль — невидимые грубые прокси ---------- */
function rockField(){if(L4.rockF)return L4.rockF;const c=.5,x0=TG.x0,z0=TG.z0,nx=Math.ceil((TG.nx-1)*TG.c/c)+1,nz=Math.ceil((TG.nz-1)*TG.c/c)+1,H=new Float32Array(nx*nz).fill(-1e9);
 const a=new V3(),b=new V3(),d=new V3();
 const F={c,x0,z0,nx,nz,H,add(geo,mat){const p=geo.attributes.position,ix=geo.index,n=ix?ix.count:p.count;
   for(let t=0;t<n;t+=3){a.fromBufferAttribute(p,ix?ix.getX(t):t).applyMatrix4(mat);b.fromBufferAttribute(p,ix?ix.getX(t+1):t+1).applyMatrix4(mat);d.fromBufferAttribute(p,ix?ix.getX(t+2):t+2).applyMatrix4(mat);
    const det=(b.z-d.z)*(a.x-d.x)+(d.x-b.x)*(a.z-d.z);if(Math.abs(det)<1e-7)continue;
    const i0=Math.max(0,Math.floor((Math.min(a.x,b.x,d.x)-x0)/c)),i1=Math.min(nx-1,Math.ceil((Math.max(a.x,b.x,d.x)-x0)/c)),j0=Math.max(0,Math.floor((Math.min(a.z,b.z,d.z)-z0)/c)),j1=Math.min(nz-1,Math.ceil((Math.max(a.z,b.z,d.z)-z0)/c));
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const px=x0+i*c,pz=z0+j*c,l1=((b.z-d.z)*(px-d.x)+(d.x-b.x)*(pz-d.z))/det,l2=((d.z-a.z)*(px-d.x)+(a.x-d.x)*(pz-d.z))/det,l3=1-l1-l2;
     if(l1<-.03||l2<-.03||l3<-.03)continue;const y=l1*a.y+l2*b.y+l3*d.y,k=j*nx+i;if(y>H[k])H[k]=y}}},
  h(x,z){const i=Math.round((x-x0)/c),j=Math.round((z-z0)/c);return i<0||j<0||i>=nx||j>=nz?-1e9:H[j*nx+i]}};
 return L4.rockF=F}
function rockCollide(geo,mat,proxyGeo){rockField().add(geo,mat);const m=new THREE.Mesh(proxyGeo,new THREE.MeshBasicMaterial());m.visible=false;m.matrixAutoUpdate=false;m.matrix.copy(mat);m.matrixWorld.copy(mat);
 proxyGeo.computeBoundingSphere();level.push(m)}
function rockTerrain(){const F=L4.rockF;if(!F||!TERR||TERR.base)return;const base=TERR.h;TERR.base=base;TERR.h=(x,z)=>{const t=base(x,z),r=F.h(x,z);return r>t?r:t}}
/* ---------- расстановка: инстансинг с поворотом и масштабом ---------- */
function vegInst(geo,mat,list,shadow=true,recv=true){if(!list.length)return null;const im=new THREE.InstancedMesh(geo,mat,list.length),o=new THREE.Object3D();
 list.forEach((t,i)=>{o.position.set(t[0],t[1],t[2]);o.rotation.set(t[5]||0,t[3]||0,t[6]||0);const s=t[4]||1;o.scale.set(s*(t[7]||1),s,s*(t[7]||1));o.updateMatrix();im.setMatrixAt(i,o.matrix)});
 im.castShadow=shadow;im.receiveShadow=recv;if(mat.userData.depth)im.customDepthMaterial=mat.userData.depth;im.userData.dyn=1;im.frustumCulled=true;im.computeBoundingSphere&&im.computeBoundingSphere();
 // InstancedMesh в r128 не пересчитывает сферу по инстансам: ставим свою
 {const bs=new THREE.Sphere();const pts=list.map(t=>new V3(t[0],t[1],t[2]));bs.setFromPoints(pts);bs.radius+=14;im.geometry=im.geometry.clone();im.geometry.boundingSphere=bs}
 mapGroup.add(im);return im}
