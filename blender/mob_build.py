# Сборка базовых врагов одной командой: python blender/mob_build.py [vend|drone|golem|can|jelly|keto|banan|bambun|shots …]
# Текстуры → Blender (по одному запуску на модель) → %TEMP%/ug_mob/<имя>.glb и лист видов <имя>_sheet.png
import os, sys, subprocess, tempfile
R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(R, '..', 'dev')); from ugenv import *
from PIL import Image
O = os.path.join(tempfile.gettempdir(), 'ug_mob'); W = sys.argv[1:] or ['vend', 'drone', 'golem', 'can', 'jelly', 'keto', 'banan', 'bambun', 'shots', 'broker', 'ticker', 'collector']
subprocess.run([sys.executable, '-X', 'utf8', os.path.join(R, 'mob_tex.py'), os.path.join(O, 'tex')], check=True)
for n in W:
    p = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(R, 'mob_%s.py' % n), '--', os.path.join(O, 'tex'), O], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('\n'.join(l for l in (p.stdout + p.stderr).splitlines() if any(k in l for k in ('RESULT', '!!', 'Error', 'Traceback', 'line ')))[:2500])
    vs = [v for v in ('34', 'front', 'side', 'back', 'top', 'bottom') if os.path.exists(os.path.join(O, '%s_%s.png' % (n, v)))]; vs = vs if n in ('drone', 'jelly') else vs[:4]
    k = 3 if len(vs) > 4 else 2; im = Image.new('RGB', (k * 700, 1400))
    for i, v in enumerate(vs): im.paste(Image.open(os.path.join(O, '%s_%s.png' % (n, v))).convert('RGB'), (i % k * 700, i // k * 700))
    im.save(os.path.join(O, n + '_sheet.png'))
