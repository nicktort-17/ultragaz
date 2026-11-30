/* ================= ТЕКСТУРЫ: ЧИСТЫЙ РИСУНОК, СОЧНЫЙ ЦВЕТ =================
   Пакет — models/textures.js (dev/tools/tex_juicy.py): крупные формы, 32 px/м, 5–7 цветов на палитру, точечная фильтрация, без шума.
   ugtUse(текстура, имя) подменяет картинку, когда пакет загрузится; остальные рисованные текстуры проходят retroPass. */
var UGT={img:{},q:[],st:0};
function ugtSet(t,im){t.image=im;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=MAXA;t.generateMipmaps=true;t.needsUpdate=true;for(const c of t.userData&&t.userData.ugtC||[])ugtSet(c,im)}
function ugtLoad(){if(UGT.st)return;UGT.st=1;const s=document.createElement('script');s.src='models/textures.js';s.onload=()=>{s.remove();const D=window.__UGT||{};delete window.__UGT;for(const n in D){const im=new Image();im.onload=()=>{UGT.img[n]=im;UGT.q=UGT.q.filter(([t,k])=>{if(k!==n)return true;ugtSet(t,im);return false})};im.src=D[n]}};s.onerror=()=>{s.remove();UGT.st=0;console.warn('textures.js')};document.head.appendChild(s)}
function ugtUse(t,n){if(!t)return t;ugtLoad();if(UGT.img[n])ugtSet(t,UGT.img[n]);else UGT.q.push([t,n]);return t}
/* новая бесшовная текстура из пакета; до загрузки — ровный цвет */
function ugtTex(n,hex){const c=document.createElement('canvas');c.width=c.height=4;const g=c.getContext('2d');g.fillStyle=hex||'#6a625a';g.fillRect(0,0,4,4);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;return ugtUse(t,n)}
/* копия текстуры со своим повтором; картинка придёт и ей, когда пакет загрузится */
function ugtClone(t,rx,ry){const c=t.clone();c.needsUpdate=true;c.wrapS=c.wrapT=THREE.RepeatWrapping;c.repeat.set(rx,ry);c.magFilter=THREE.NearestFilter;if(!t.userData)t.userData={};(t.userData.ugtC=t.userData.ugtC||[]).push(c);return c}
/* рисованная текстура → чёткий пиксель: блоки, насыщенность, меньше цветов с решётчатым дизерингом; прозрачность не трогаем */
const RETRO_B=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
function retroPass(g,w,h){try{const b=Math.max(1,Math.min(2,Math.round(Math.max(w,h)/256))),D=g.getImageData(0,0,w,h),p=D.data,q=17;for(let y=0;y<h;y+=b)for(let x=0;x<w;x+=b){let r=0,gr=0,bl=0,n=0;const x1=Math.min(w,x+b),y1=Math.min(h,y+b);for(let j=y;j<y1;j++)for(let i=x;i<x1;i++){const k=(j*w+i)*4;if(!p[k+3])continue;r+=p[k];gr+=p[k+1];bl+=p[k+2];n++}
  if(!n)continue;{r/=n;gr/=n;bl/=n;const L=r*.3+gr*.59+bl*.11,u=v=>Math.max(0,Math.min(255,(L+(v-L)*1.28-128)*1.07+130));r=u(r);gr=u(gr);bl=u(bl)}const dt=(RETRO_B[((y/b|0)&3)*4+((x/b|0)&3)]/16-.47)*q*.7,f=v=>Math.max(0,Math.min(255,Math.round((v+dt)/q)*q));r=f(r);gr=f(gr);bl=f(bl);for(let j=y;j<y1;j++)for(let i=x;i<x1;i++){const k=(j*w+i)*4;if(p[k+3]){p[k]=r;p[k+1]=gr;p[k+2]=bl}}}g.putImageData(D,0,0)}catch(e){}}
function retroTex(t){t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=MAXA;return t}
/* мип-уровни на полступени резче: вдали не мылится, анизотропия гасит рябь */
THREE.ShaderChunk.map_fragment=THREE.ShaderChunk.map_fragment.replace('texture2D( map, vUv )','texture2D( map, vUv, -0.6 )');
setTimeout(ugtLoad,300);
