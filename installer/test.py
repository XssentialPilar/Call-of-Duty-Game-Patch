from pathlib import Path
import os,subprocess,shutil,tempfile,json,hashlib,pefile
os.chdir(Path(__file__).parent)
import sys
sys.path.insert(0,str(Path('../renderer').resolve()))
from compilar import stock as original
patch=Path('../renderer/Juego')
files=['CoDSP.exe','CoDMP.exe','CoDUOSP.exe','CoDUOMP.exe']
def run(case,undo=False,success=True):
 p=subprocess.run([str(Path('test.exe').resolve())],env=dict(os.environ,COD1_CASE=str(case),COD1_OP='undo' if undo else 'install'),timeout=25)
 assert p.returncode==(0 if success else 1),(case,p.returncode,undo)
def dig(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state(root):return {str(p.relative_to(root)):dig(p) for p in root.rglob('*') if p.is_file()}
for bits in range(1,16):
 with tempfile.TemporaryDirectory(prefix='CoD test ñ ') as tmp:
  root=Path(tmp)
  for i,name in enumerate(files):
   if bits&(1<<i):
    shutil.copyfile(original(name),root/name)
    sub=root/('main' if i<2 else 'uo')
    sub.mkdir(exist_ok=True)
    if bits%2:
     (sub/'autoexec.cfg').write_bytes(b'seta name "Local"')
     (sub/'zzzz_display.pk3').write_bytes(b'other version')
    (sub/'savegame').write_bytes(b'saved')
   elif bits not in (1,2,4,8):(root/name).write_bytes(b'unknown')
  old=state(root)
  run(root)
  for i,name in enumerate(files):
   if bits&(1<<i):
    sub='main' if i<2 else 'uo'
    assert dig(root/name)==dig(patch/name)
    assert dig(root/'backup-og-exe'/name)==dig(original(name))
    assert not (root/(name+'.cod1-original')).exists()
    assert not (root/('Display - '+name)).exists()
    assert dig(root/sub/'zzzz_display.pk3')==dig(patch/sub/'zzzz_display.pk3' if sub=='main' else Path('uo.pk3'))
    if bits%2:assert (root/sub/'autoexec.cfg').read_bytes()==b'seta name "Local"'
   elif (root/name).exists():assert (root/name).read_bytes()==b'unknown'
  installed=state(root);run(root,False,False);assert installed==state(root)
  run(root,True);assert state(root)==old
  print(bits,'ok',flush=True)
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);(root/'main').mkdir()
 (root/files[0]).write_bytes(b'unknown')
 before=state(root);run(root,False,False);assert state(root)==before
 shutil.copyfile(original(files[0]),root/files[0])
 (root/'main/zzzz_display.pk3').write_bytes(b'original')
 before=state(root)
 with (root/'main/zzzz_display.pk3').open('rb') as lock:
  run(root,False,False)
 assert state(root)==before
 run(root)
 (root/'main/zzzz_display.pk3').write_bytes(b'user edit')
 before=state(root);run(root,True,False);assert state(root)==before
 print('unknown / rollback / changed config ok')
pe=pefile.PE('CoD1_Display_Setup.exe')
assert b'COD1_CASE'.decode().encode('utf-16le') not in Path('CoD1_Display_Setup.exe').read_bytes()
for dll in pe.DIRECTORY_ENTRY_IMPORT:print(dll.dll,' '.join(x.name.decode() if x.name else str(x.ordinal) for x in dll.imports))
