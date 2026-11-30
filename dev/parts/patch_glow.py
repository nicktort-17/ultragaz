import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *  # пути окружения
"""Свет и цвет карт: parts/glow.js + parts/vibe.json → регион /*GLOW-BEGIN*/../*GLOW-END*/ сразу после RETRO и хуки в ядре (загрузка карты, кадр, пост).
   Хуки внутри STORY живут в story.js (UGV.pool в пуле ламп). Запускать последним, после retro."""
import json
s=open(INDEX).read()
v=json.dumps(json.load(open(os.path.join(PARTS,'vibe.json'))),ensure_ascii=False,separators=(',',':')).replace('},"','},\n"')
mod='/*GLOW-BEGIN*/\n'+open(os.path.join(PARTS,'glow.js')).read().strip().replace('/*VIBE-JSON*/',v)+'\n/*GLOW-END*/'
def rep(a,b):
    global s
    if b in s: return
    if s.count(a)!=1: print('ANCHOR FAIL',s.count(a),repr(a[:100]));sys.exit(1)
    s=s.replace(a,b)
if '/*GLOW-BEGIN*/' in s:
    a=s.index('/*GLOW-BEGIN*/');b=s.index('/*GLOW-END*/')+len('/*GLOW-END*/');s=s[:a]+mod+s[b:]
else:
    assert s.count('/*RETRO-END*/')==1;s=s.replace('/*RETRO-END*/','/*RETRO-END*/\n'+mod,1)
# пост: экспозиция, сочность, контраст, тонирование теней и света, постеризация с дизерингом
rep("const GradeShader={uniforms:{tDiffuse:{value:null},sat:{value:1.28},con:{value:1.08},vig:{value:.32},warm:{value:new THREE.Vector3(1.03,1.0,.97)}},",
    "const GradeShader={uniforms:{tDiffuse:{value:null},sat:{value:1.26},con:{value:.3},vig:{value:.3},vib:{value:.25},expo:{value:1.05},lv:{value:48},sh:{value:new THREE.Vector3(0,0,.04)},hi:{value:new THREE.Vector3(1.04,1,.94)},warm:{value:new THREE.Vector3(1.02,1.0,.98)}},")
rep("'uniform sampler2D tDiffuse;uniform float sat,con,vig;uniform vec3 warm;varying vec2 vUv;void main(){vec4 c=texture2D(tDiffuse,vUv);float l=dot(c.rgb,vec3(.299,.587,.114));c.rgb=mix(vec3(l),c.rgb,sat);c.rgb=(c.rgb-.5)*con+.5;c.rgb*=warm;float d=distance(vUv,vec2(.5));c.rgb*=1.0-vig*smoothstep(.35,.85,d);gl_FragColor=c;}'",
    "'uniform sampler2D tDiffuse;uniform float sat,con,vig,vib,expo,lv;uniform vec3 warm,sh,hi;varying vec2 vUv;float by(vec2 p){p=mod(p,4.);float a=mod(p.x+2.*mod(p.y,2.),4.);return(a*4.+mod(p.x*2.+p.y*3.,4.))/16.-.47;}void main(){vec4 t=texture2D(tDiffuse,vUv);vec3 c=t.rgb*expo;float l=dot(c,vec3(.299,.587,.114)),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b));c=max(vec3(0.),mix(vec3(l),c,sat+vib*(1.-(mx-mn)/max(mx,.02))));c=mix(c,c*c*(3.-2.*min(c,vec3(1.))),con*step(c,vec3(1.)));l=clamp(dot(c,vec3(.299,.587,.114)),0.,1.);c+=sh*(1.-l)*(1.-l);c*=mix(vec3(1.),hi,l);c*=warm;float d=distance(vUv,vec2(.5));c*=1.-vig*smoothstep(.35,.85,d);if(lv<200.)c=floor(c*lv+.5+by(gl_FragCoord.xy)*.9)/lv;gl_FragColor=vec4(c,t.a);}'")
rep("optimizeMap();applyShadows();curMap=id}","optimizeMap();applyShadows();vibeApply(id);curMap=id}")
rep("if(postMenu!==inMenu){postMenu=inMenu;if(gradePass){const u=gradePass.uniforms;u.warm.value.set(...(inMenu?[.95,1,1.06]:[1.03,1,.97]));u.sat.value=inMenu?1.12:1.28;u.vig.value=inMenu?.4:.32}if(bloomPass){bloomPass.strength=inMenu?.55:.42;bloomPass.threshold=inMenu?.88:.93;bloomPass.radius=inMenu?.5:.4}}",
    "if(postMenu!==inMenu){postMenu=inMenu;vibePost(inMenu)}")
rep("if(composer)composer.render();else renderer.render(rs,camera);renderer.clearDepth();if(state!=='menu'&&P.alive&&state!=='dead'&&!tpOn)renderer.render(gunScene,gunCam);",
    "ugOn(!inMenu);if(composer)composer.render();else renderer.render(rs,camera);ugOn(0);renderer.clearDepth();if(state!=='menu'&&P.alive&&state!=='dead'&&!tpOn){ugGun(dt);renderer.render(gunScene,gunCam)}")
open(INDEX,'w').write(s);print('glow ok')
