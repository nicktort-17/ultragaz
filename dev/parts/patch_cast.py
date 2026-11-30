import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Банкобот, рука от первого лица и Карамельная Царица из Blender: parts/cast.js → регион /*CAST-BEGIN*/../*CAST-END*/ после GUN5 и хуки. Запускать после guns.
   Хуки Царицы внутри региона STORY живут в story.js, загрузка моделей — в mobs.js."""
s=open(INDEX).read()
mod='/*CAST-BEGIN*/\n'+open(os.path.join(PARTS,'cast.js')).read().strip()+'\n/*CAST-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*CAST-BEGIN*/' in s:
    a=s.index('/*CAST-BEGIN*/');b=s.index('/*CAST-END*/')+len('/*CAST-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*GUN5-END*/')==1;s=s.replace('/*GUN5-END*/','/*GUN5-END*/\n'+mod,1)
# герой
rep("loadMuscle()}\n const mt=heroMats(color,COS.pattern[cos.pattern][0])","loadMuscle()}\n if(bmReady('hero'))return buildHeroM(color,opt,cos);\n const mt=heroMats(color,COS.pattern[cos.pattern][0])")
rep("function setHeroColor(h,col){if(h.human)","function setHeroColor(h,col){if(h.mdl)return heroRecolor(h,col);if(h.human)")
rep("if(h.cape)updCape(h,s,dt)}","if(h.cape)updCape(h,s,dt);if(h.mdl)heroExtra(h,s,dt)}")
# рука: новая модель у робота, прежняя — у «Качка»; запасные цвета без триколора
rep("function fpSkinApply(root,on,inFist){root.traverse(m=>{if(!m.isMesh)return;","function fpSkinApply(root,on,inFist){root.traverse(m=>{if(!m.isMesh)return;if(m.userData.f2){m.visible=!on;return}")
rep("else{m.material=m.userData.om;m.visible=m.userData.ov}})}","else{m.material=m.userData.om;m.visible=m.userData.ov&&!m.userData.f1}})}")
rep("red=new THREE.MeshStandardMaterial({color:0xd0122c,metalness:.4,roughness:.3}),\n chrome","red=new THREE.MeshStandardMaterial({color:0x0e2a80,metalness:.4,roughness:.3}),\n chrome")
rep("mt.color.getHex()===0xd0122c))return t==='BoxGeometry'","mt.color.getHex()===0x0e2a80))return t==='BoxGeometry'")
rep(" white=new THREE.MeshStandardMaterial({color:0xf2f5fa,metalness:.25,roughness:.3}),red="," white=new THREE.MeshStandardMaterial({color:0x8fc4f4,metalness:.25,roughness:.3}),red=")
rep("if(mt.color&&mt.color.getHex()===0xf2f5fa)return","if(mt.color&&mt.color.getHex()===0x8fc4f4)return")
# Царица рассыпается, кадр осколков
rep("else if((!quiet||src==='self')&&BM_T[e.type])bmDie(e);","else if((!quiet||src==='self')&&BM_T[e.type])bmDie(e);if(e.type==='queen')queenShatter(e);")
rep("else if(EX_T[e.type])exDie2(e);puff(center(e),40","else if(EX_T[e.type])exDie2(e);else if(e.type==='queen')queenShatter(e);puff(center(e),40")
rep("exFrame();bmFrame(dt);","exFrame();bmFrame(dt);castFrame(dt);")
open(INDEX,'w').write(s);print('cast ok')
