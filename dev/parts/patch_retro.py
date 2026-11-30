import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Текстуры окружения: parts/retro.js → регион /*RETRO-BEGIN*/../*RETRO-END*/ сразу после tex() и хуки в ядре (арена, площадь).
   Хуки карт живут в story.js, beer_world.js, isle_*.js, exch_world.js, l2.js. Запускать перед glow."""
s=open(INDEX).read()
mod='/*RETRO-BEGIN*/\n'+open(os.path.join(PARTS,'retro.js')).read().strip()+'\n/*RETRO-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*RETRO-BEGIN*/' in s:
    a=s.index('/*RETRO-BEGIN*/');b=s.index('/*RETRO-END*/')+len('/*RETRO-END*/');s=s[:a]+mod+s[b:]
else:
    k="const M=(c,o={})=>new THREE.MeshStandardMaterial(";assert s.count(k)==1;s=s.replace(k,mod+'\n'+k,1)
rep("draw(g,w,h);if(!noGrain){grain(g,w,h);retroPass(g,w,h)}\n","draw(g,w,h);if(!noGrain)retroPass(g,w,h);\n")
rep(" const floor=M(0xffffff,{map:floorTex,roughness:.85})"," ugtUse(floorTex,'stl');ugtUse(ceilTex,'ceil');\n const floor=M(0xffffff,{map:floorTex,roughness:.85})")
rep("const mats={crate:M(0xffffff,{map:crateTex","ugtUse(crateTex,'crate1');\nconst mats={crate:M(0xffffff,{map:crateTex")
open(INDEX,'w').write(s);print('retro ok')
