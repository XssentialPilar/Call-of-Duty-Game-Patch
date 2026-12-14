"""Derive UI materials from local archives without modifying the originals."""
from compilar import game,root,dest,check
import zipfile,subprocess,struct,re
from pathlib import Path
tool=root/'obj'/'Fondos.exe'
letters=root/'obj'/'Letras.exe'
subprocess.run(['i686-w64-mingw32-clang++','-O3','-static','-std=c++17','-Wall','-Wextra',root/'letras.cpp','-o',letters],check=True)
def fonts(pack):
 with zipfile.ZipFile(game/'main'/'pak5.pk3') as z:
  for size in (12,16,24,30,32):
   path=f'fonts/fontImage_{size}.dat'
   metrics=bytearray(z.read(path))
   check(len(metrics)==20552,path)
   pages=set()
   for i in range(256):
    start=i*80+48
    ref=bytes(metrics[start:start+32]).split(b'\0')[0]
    if not ref:continue
    check(re.fullmatch(rb'fonts/fontImage_[0-2]_'+str(size).encode()+rb'\.tga',ref),path)
    new=ref.replace(b'fontImage_',b'proporcional_')
    if ref not in pages:
     data=subprocess.check_output([letters],input=z.read(ref.decode()[:-4]+'.dds'))
     check(len(data)==18+4*1024**2,path)
     pack.writestr(new.decode(),data)
     pages.add(ref)
    metrics[start:start+32]=new.ljust(32,b'\0')
   pack.writestr(path,metrics)
subprocess.run(['i686-w64-mingw32-clang++','-O3','-static','-std=c++17','-Wall','-Wextra',root/'fondos.cpp','-o',tool],check=True)
def material(data):
 check(len(data)==18+512*512*4,'TGA')
 return data
mask=material(subprocess.check_output([tool,'vignette']))
def layer(name,x,y,condition):
 return ('\nitemDef { name layer_'+name+' style WINDOW_STYLE_SHADER rect 0 0 '+str(x)+' '+str(y)
   +' background "ui/assets/wide_'+name+'.tga" visible 1 decoration '+condition+' }\n')
def anchored(pack,archive,name):
 # Reserve two virtual coordinate bands for the native HUD renderer. Tag
 # the parent only, keeping stock item offsets, animation and owner draws.
 text=archive.read(name).decode('latin1')
 groups={'compass':1024,'stance':1024,'tankstatus':1024,'jeepstatus':1024,
         'health':2048,'weaponinfo':2048}
 found=set()
 def tag(m):
  group=m[2].lower()
  if group not in groups:return m[0]
  found.add(group)
  x=-25 if m[3]=='COMPASS_X' else int(m[3])
  return m[1]+str(x+groups[group])
 text=re.sub(r'(?is)(menuDef\s*\{\s*name\s*"(\w+)"[^{}]*?\brect\s+)(COMPASS_X|-?\d+)\b',tag,text)
 check({'compass','stance','health','weaponinfo'}<=found,(name,found))
 pack.writestr(name,text.encode('latin1'))
for version,loc,pkg in [('main','localized_spanish_pak0.pk3','pak0.pk3'),('uo','localized_spanish_pakuo00.pk3','pakuo03.pk3')]:
 where=dest/version
 with zipfile.ZipFile(game/version/loc) as localized,zipfile.ZipFile(game/version/pkg) as common,zipfile.ZipFile(where/'zzzz_display.pk3','w',zipfile.ZIP_DEFLATED) as pack:
  pack.writestr('ui/assets/wide_mask.tga',mask)
  if version=='main':
   fonts(pack)
   anchored(pack,localized,'ui/hud.menu')
   with zipfile.ZipFile(game/version/'pak8.pk3') as hud:anchored(pack,hud,'ui_mp/hud.menu')
  else:anchored(pack,common,'ui_mp/hud.menu')
  for mp in [False,True]:
   menu=''
   for variant in (['_mp'] if mp else ['','_british','_soviet']):
    prefix='ui_mp' if mp else 'ui'
    ext='.dds' if mp and version=='uo' else '.tga'
    def path(half):return prefix+'/assets/main_back_'+half+variant+ext
    stream=b''
    for archive,half in [(localized,'top'),(common,'bottom')]:
     raw=archive.read(path(half))
     stream+=struct.pack('<I',len(raw))+raw
    tag=version+(variant or '_us')
    pack.writestr('ui/assets/wide_'+tag+'.tga',material(subprocess.check_output([tool],input=stream)))
    condition='' if variant in ('','_mp') else 'cvarTest "ui_campaign" showCVar { "'+variant[1:]+'" }'
    menu+=layer(tag,636,476,condition)+layer('mask',635,475,condition)
    for half,y,h in [('top',0,320),('bottom',320,160)]:
     name='main_back_'+half+('' if mp else variant)
     shader=path(half) if mp else name
     menu+=f'itemDef {{ name {name} style WINDOW_STYLE_SHADER rect 0 {y} 639 {h} background "{shader}" visible 1 decoration {condition} }}\n'
   if mp:menu+='itemDef { name background_version_display type 1 rect 630 472 0 0 visible 1 cvar "shortversion" decoration textscale .23 textalign ITEM_ALIGN_RIGHT textalignx 0 textaligny 0 }\n'
   pack.writestr(prefix+'/menu_background.menu',menu)
 print(version,'materials ready')
