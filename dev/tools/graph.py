# Граф кода игры для graphify (https://github.com/Graphify-Labs/graphify).
# index.html graphify считает документом и не разбирает, поэтому скрипт из него выгружается
# в dev/out/graph/index_html.js с теми же номерами строк, что и в index.html.
# Результат — graphify-out/graph.json в корне (в .gitignore). Запускать после правок index.html:
#   python dev/tools/graph.py
#   graphify explain "spawnEnemy"     |  graphify path "a" "b"  |  graphify query "..."
# Не запускать /graphify . по всему репозиторию — он затрёт этот граф графом без кода игры.
import os,re,sys,shutil,subprocess
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from ugenv import *
SRC=os.path.join(OUT,'graph')
html=open(INDEX).read()
blocks=list(re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>',html,re.S))
if not blocks: sys.exit('в index.html не найден встроенный <script>')
js=''
for m in blocks:
    js+='\n'*(html.count('\n',0,m.start(1))-js.count('\n'))+m.group(1)
shutil.rmtree(SRC,ignore_errors=True);os.makedirs(SRC)
open(os.path.join(SRC,'index_html.js'),'w').write(js)
exe=shutil.which('graphify')
if not exe: sys.exit('graphify не найден: uv tool install graphifyy')
env=dict(os.environ,GRAPHIFY_BACKEND='none')   # только разбор кода, без LLM и сети
# --no-gitignore: dev/out в .gitignore; --force: полная пересборка
sys.exit(subprocess.run([exe,'extract',SRC,'--code-only','--no-gitignore','--force','--out',ROOT],env=env).returncode)
