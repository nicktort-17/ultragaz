import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Оружие 2–4 (parts/guns5.js → регион /*GUN5-BEGIN*/../*GUN5-END*/ после MOBS) и хуки вьюмодели. Запускать последним."""
s=open(INDEX).read()
mod='/*GUN5-BEGIN*/\n'+open(os.path.join(PARTS,'guns5.js')).read().strip()+'\n/*GUN5-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*GUN5-BEGIN*/' in s:
    a=s.index('/*GUN5-BEGIN*/');b=s.index('/*GUN5-END*/')+len('/*GUN5-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*MOBS-END*/')==1;s=s.replace('/*MOBS-END*/','/*MOBS-END*/\n'+mod,1)
for n in('shaker','mentos','gazyava'): rep("{f:'%s',"%n,"{f:'gun_%s',"%n)
rep("gripInfo(pick(/^Рукоять/)","gripInfo(pick(/^(Рукоять|grip)/)")
rep("pick(/^Спусковая[ _]скоба/));","pick(/^(Спусковая[ _]скоба|guard)/));")
rep(" if(i===0&&boxIn(m,/^Барабан$/,m)){"," if(gun5Setup(i,m,g)){}\n else if(i===0&&boxIn(m,/^Барабан$/,m)){")
rep("m.traverse(o=>{if(o.isMesh)o.renderOrder=0});gzSetupGun(i,m);","m.traverse(o=>{if(o.isMesh)o.renderOrder=o.userData.ro||0});gzSetupGun(i,m);")
rep(" fireCount++;heroFire(selfHero)}"," gun5Shot(i,alt);fireCount++;heroFire(selfHero)}")
rep(" // ледяные гильзы шейкера"," gun5Frame(dt,g,u);\n // ледяные гильзы шейкера")
open(INDEX,'w').write(s);print('guns ok')
