import os,sys,struct,pefile,re,hashlib,json,subprocess,zipfile
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('../renderer').resolve()))
from compilar import builds,stock
base=Path(os.environ['COD1_GAME_ROOT'])
patch=Path('../renderer/Juego')
sha=lambda b:hashlib.sha256(b).hexdigest()
def digest(data):return '{'+','.join(map(str,hashlib.sha256(data).digest()))+'}'
for k,ico in [('CoDSP.exe','call_of_duty_1.ico'),('CoDUOSP.exe','united_offensive.ico')]:
 Path(k+'.ico').write_bytes((base/ico).read_bytes())
if '--icons' in sys.argv:
 subprocess.run(['pwsh.exe','-NoProfile','-NonInteractive','-File','ModeIcons.ps1'],check=True)
 sys.exit(0)
expected=json.loads(Path('../renderer/pruebas.json').read_text())['sha']
controller=patch/'CoDGamepad.dll'
payload=controller.read_bytes()
if not 0<len(payload)<=32*1024*1024:
 raise ValueError('CoDGamepad.dll outside the installer file-size limit')
with pefile.PE(data=payload) as module:
 if (module.FILE_HEADER.Machine!=0x14c or module.OPTIONAL_HEADER.Magic!=0x10b
     or not module.FILE_HEADER.Characteristics&0x2000):
  raise ValueError('CoDGamepad.dll must be a PE32 x86 DLL')
 exports={s.name for s in module.DIRECTORY_ENTRY_EXPORT.symbols if s.address and not s.forwarder}
 if not {b'CodPadRead',b'CodPadClose',b'CodPadVersion'}<=exports:
  raise ValueError('Missing controller ABI exports')
 resources=next(e for e in module.DIRECTORY_ENTRY_RESOURCE.entries if e.id==10)
 for resource_id,notice in ((101,None),(102,'SDL-LICENSE.txt'),(103,'DB-LICENSE.txt')):
  item=next(e for e in resources.directory.entries if e.id==resource_id)
  r=item.directory.entries[0].data.struct
  blob=module.get_data(r.OffsetToData,r.Size)
  if not blob or (notice and blob!=(patch.parent/'devices'/notice).read_bytes()):
   raise ValueError(f'Controller mapping or license resource mismatch ({resource_id})')
 for section in ('DIRECTORY_ENTRY_IMPORT','DIRECTORY_ENTRY_DELAY_IMPORT'):
  for lib in getattr(module,section,()):
   if lib.dll.lower().startswith((b'sdl',b'libgcc',b'libwinpthread',b'libc++',b'libstdc++')):
    raise ValueError('Controller dependency must be statically linked: '+lib.dll.decode('ascii'))
for p in (base/'main').glob('*.pk3'):
 with zipfile.ZipFile(p) as z:
  if 'levelshots/deadscreen/american.jpg' in z.namelist():
   Path('american.jpg').write_bytes(z.read('levelshots/deadscreen/american.jpg'))
subprocess.run(['pwsh.exe','-NoProfile','-NonInteractive','-Command',r"""Add-Type -AssemblyName System.Drawing
$im=[Drawing.Image]::FromFile((Resolve-Path american.jpg).Path)
$im.Save((Join-Path $PWD 'map.bmp'),[Drawing.Imaging.ImageFormat]::Bmp)
$im.Dispose()"""],check=True)
subprocess.run(['pwsh.exe','-NoProfile','-NonInteractive','-File','icono.ps1'],check=True)
res=['1 24 "setup.manifest"','1 ICON "Display.ico"','2 ICON "CoDUOSP.exe.ico"','10 BITMAP "map.bmp"']
table=[]
for i,k in enumerate(['CoDSP.exe','CoDMP.exe','CoDUOSP.exe','CoDUOMP.exe']):
 a=stock(k).read_bytes();b=(patch/k).read_bytes()
 assert sha(a)==builds[k][0] and sha(b)==expected[k] and len(b)>len(a)
 delta=bytearray()
 j=0
 while j<len(b):
  if j<len(a) and a[j]==b[j]:j+=1;continue
  start=j
  while j<len(b) and (j>=len(a) or a[j]!=b[j]):j+=1
  delta+=struct.pack('<II',start,j-start)+b[start:j]
 Path(k+'.diff').write_bytes(delta)
 res.append(f'{100+i} RCDATA "{k}.diff"')
 table.append('{L"'+k+'",'+str(len(a))+','+str(len(b))+','+digest(a)+','+digest(b)+'}')
gen='static const Build builds[]={'+','.join(table)+'};\n'
pk=[]
gen+='#include "legacy.h"\n'
for i,d in enumerate(['main','uo']):
 path=patch/d/'zzzz_display.pk3'
 if d=='uo':
  # UO normally inherits typefaces and the single-player HUD from main.
  # Include those components even if only one expansion executable exists.
  with zipfile.ZipFile(path) as u,zipfile.ZipFile(patch/'main/zzzz_display.pk3') as m,zipfile.ZipFile('uo.pk3','w') as out:
   for src in [u,m]:
    for info in src.infolist():
     if src==u or info.filename.startswith('fonts/') or info.filename=='ui/hud.menu':
      out.writestr(info,src.read(info))
  path=Path('uo.pk3')
 # Admit only the alternate input caption. The mission's original
 # click target, playerstart action, layout and localized key must survive.
 from menus12 import get
 from padmenus import live_prompt
 original=get(d,'ui/pregame.menu')
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  menu=z.read('ui/pregame.menu').decode('latin1')
  assert original and menu==live_prompt(original,True)
  assert menu.count('uiScript playerstart')==original.count('uiScript playerstart')==1
  assert menu.count('@MENU_CLICK_TO_START_THE_MISSION')==1
  assert menu.count('cvar "cd_padAccept"')==1
 pk.append(digest(path.read_bytes()))
 res.append(f'{110+i} RCDATA "{path.as_posix()}"')
gen+='static const BYTE pk[2][32]={'+','.join(pk)+'};\n'
res.append(f'112 RCDATA "{controller.as_posix()}"')
gen+=f'static const BYTE padHash[32]={digest(payload)};\nstatic const DWORD padSize={len(payload)};\n'
gen+='#include "translations.h"\n'
Path('data.h').write_text(gen,encoding='utf8')
manifest=Path('setup.manifest').read_text()
Path('setup.rc').write_text('\n'.join(res)+'\n#include "version.rc"\n')
run=lambda args:subprocess.run(args,check=True)
run(['i686-w64-mingw32-windres','setup.rc','-O','coff','-o','res.o'])
for test in [True,False]:
 Path('setup.manifest').write_text(manifest.replace('requireAdministrator','asInvoker') if test else manifest)
 run(['i686-w64-mingw32-windres','setup.rc','-O','coff','-o','res.o'])
 out='test.exe' if test else 'Call_of_Duty_Game_Patch_Setup.exe'
 run(['i686-w64-mingw32-clang++','-DTEST' if test else '-DNDEBUG','-Os','-march=i686','-mno-sse','-ffreestanding','-fno-exceptions','-fno-rtti','-fno-stack-protector','-mno-stack-arg-probe','-Wall','-Wextra','-nostdlib','-s','-Wl,--subsystem,windows:5.01','-Wl,--major-os-version=5','-Wl,--minor-os-version=1','-Wl,-e,_WinMainCRTStartup@0','-Xlinker','--stack=2097152,262144','setup.cpp','res.o','-lkernel32','-luser32','-lgdi32','-lshell32','-lole32','-lcomctl32','-o',out])
 pe=pefile.PE(out)
 rc=next(e for e in pe.DIRECTORY_ENTRY_RESOURCE.entries if e.id==10)
 entry=next(e for e in rc.directory.entries if e.id==112)
 resource=entry.directory.entries[0].data.struct
 if pe.get_data(resource.OffsetToData,resource.Size)!=payload:
  raise ValueError('Controller DLL mismatch in '+out)
 h=pe.OPTIONAL_HEADER
 assert (h.MajorSubsystemVersion,h.MinorSubsystemVersion)==(5,1)
 print(out,Path(out).stat().st_size,[d.dll for d in pe.DIRECTORY_ENTRY_IMPORT])
 pe.close()
Path(out+'.sha256').write_text(sha(Path(out).read_bytes())+'  '+out+'\n')
