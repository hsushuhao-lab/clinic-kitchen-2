"""R11 runtime-only build. Legacy R2-R10 sources stay in Git but are not shipped."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,shutil,subprocess
from build_character_portraits import build as build_characters
from verify_character_assets import main as verify_characters
from build_workspace_art import build as build_workspace
from verify_workspace_art import main as verify_workspace
from build_chibi_world import build as build_chibi
from verify_chibi_world import main as verify_chibi
from build_clinic_assets import build as build_clinic
from build_service_art import build as build_service
from verify_service_art import main as verify_service
from build_r6_art import main as build_r6

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'web-dist'
CORE=('index.html','r11.css','src/clinic-rules.js','src/r11-world.js','src/r11-game.js')

class References(HTMLParser):
    def __init__(self):super().__init__();self.paths=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ('script','img','source') and a.get('src'):self.paths.append(a['src'])
        if tag=='link' and a.get('href'):self.paths.append(a['href'])

def main():
    build_characters();verify_characters();build_workspace();verify_workspace()
    build_chibi();verify_chibi();build_clinic();build_service();verify_service();build_r6()

    for script in CORE:
        if script.endswith('.js'):subprocess.run(['node','--check',script],cwd=ROOT,check=True)
    subprocess.run([
        'node','--test',
        'tests/shift_rules.test.cjs','tests/rush_rules.test.cjs','tests/clinic_rules.test.cjs',
        'tests/service_rules.test.cjs','tests/r6_rules.test.cjs','tests/r7_rules.test.cjs','tests/r8_rules.test.cjs','tests/r11_rules.test.cjs'
    ],cwd=ROOT,check=True)

    files=list(CORE)
    files.extend('assets/workspace/'+name+'.webp' for name in (
        'tofu-cube','pork-cut','douban-paste','garlic-cut','scallion-cut','chili-cut','pepper','wok-clean','stove'))
    files.extend(('assets/candidates/environments/clinic_scene.webp','assets/candidates/environments/cooking_scene.webp'))
    for directory in ('assets/cooking','assets/ingredients/mapo_tofu','assets/ui','assets/r11/doctors','assets/r11/events','assets/r11/intro'):
        files.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/directory).iterdir() if p.is_file() and p.suffix in ('.png','.webp','.b64'))
    for directory in ('chibi','clinic','service'):
        manifest=json.loads((ROOT/f'assets/{directory}/manifest.json').read_text(encoding='utf-8'))
        files.extend(e['path'] for e in manifest['assets'])
    for p in (ROOT/'assets/service').iterdir():
        if p.is_file() and p.suffix=='.webp':
            rel=p.relative_to(ROOT).as_posix()
            if rel not in files:files.append(rel)
    if (ROOT/'assets/finale').exists():
        for p in (ROOT/'assets/finale').iterdir():
            if p.is_file() and p.suffix in ('.png','.webp'):
                rel=p.relative_to(ROOT).as_posix()
                if rel not in files:files.append(rel)

    assert len(files)==len(set(files))
    if OUT.is_symlink():raise ValueError('Output must not be a symlink')
    if OUT.exists():shutil.rmtree(OUT)
    for rel in files:
        src=ROOT/rel
        if not src.is_file() or src.is_symlink():raise ValueError('Missing/nonregular runtime asset: '+rel)
        dst=OUT/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)

    def check(owner,ref):
        u=urlsplit(ref.strip().strip('"\''))
        if u.scheme=='data' or not u.path:return
        if u.scheme or u.netloc or u.path.startswith('/'):raise ValueError('Unexpected external resource: '+ref)
        target=((OUT/owner).parent/unquote(u.path)).resolve()
        if not target.is_relative_to(OUT.resolve()) or not target.is_file():raise ValueError('Unpackaged dependency: '+ref)

    refs=References();refs.feed((OUT/'index.html').read_text(encoding='utf-8'))
    for ref in refs.paths:check('index.html',ref)
    for rel in CORE:
        if rel.endswith('.css'):
            for ref in re.findall(r'url\(([^)]+)\)',(OUT/rel).read_text(encoding='utf-8')):check(rel,ref)

    manifest={
        'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'renderer':'canvas-chibi-r11',
        'release_status':'BUILD_VERIFIED_PENDING_DEPLOYMENT',
        'gameplay_version':'R11_INTERACTIVE_KITCHEN_M7',
        'files':[]
    }
    for rel in sorted(files):
        raw=(OUT/rel).read_bytes()
        manifest['files'].append({'path':rel,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    (OUT/'build-info.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    assert {p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file()}==set(files)|{'build-info.json'}
    print('R11 runtime allowlist PASS:',len(files),'files')

if __name__=='__main__':main()
