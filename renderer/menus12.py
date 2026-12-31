"""Generate stock-style options for the local desktop build."""
from compilar import root,dest,game
import pad_end
import padmenus
import re,zipfile
def clean(s):
 return '\n'.join(x.strip() for x in re.sub(r'/\*.*?\*/|//[^\r\n]*','',s,flags=re.S).splitlines() if x.strip())+'\n'
def get(folder,name):
 data=None
 for path in sorted((game/folder).glob('*.pk3')):
  if path.name.lower()=='zzzz_display.pk3':continue
  with zipfile.ZipFile(path) as z:
   if name in z.namelist():data=z.read(name).decode('latin1')
 return clean(data) if data else None
def addoptions(s):
 start=s.rindex('itemDef',0,s.index('"@MENU_GRAPHICS"'))
 end=s.index('itemDef',start+8)
 button=s[start:end].replace('@MENU_GRAPHICS','@MENU_LANGUAGE').replace('400 260','400 335').replace('open options_graphics;','close options_graphics; open cd_languages;')
 return s[:start].replace('close options_graphics;','close cd_languages; close options_graphics;')+button+s[start:].replace('open options_graphics;','close cd_languages; open options_graphics;').replace('close options_graphics;','close cd_languages; close options_graphics;').replace('close options_menu;','close cd_languages; close options_menu;')
def button(name,y,caption,action,filter='',x=5,width=350):
 return f'''itemDef {{
 name {name}
 type ITEM_TYPE_BUTTON
 {caption}
 rect {x} {y} {width} 16
 textalign ITEM_ALIGN_CENTER
 textalignx {width//2}
 textaligny 12
 textscale .24
 style WINDOW_STYLE_FILLED
 backcolor OPTIONS_CONTROL_BACKCOLOR
 forecolor OPTIONS_CONTROL_FORECOLOR
 visible 1
 {filter}
 mouseEnter {{ play "mouse_over"; }}
 action {{ play "mouse_click"; {action} }}
 }}
 '''
def labels():
 translations=[
 ('english','Aspect ratio','Automatic','ascii'),('british','Aspect ratio','Automatic','ascii'),
 ('spanish','Relación de aspecto','Automático','cp1252'),('french','Format d’image','Automatique','cp1252'),
 ('german','Seitenverhältnis','Automatisch','cp1252'),('italian','Formato schermo','Automatico','cp1252'),
 ('russian','Формат экрана','Авто','cp1251'),('polish','Proporcje ekranu','Automatycznie','cp1250'),
 ('korean','화면 비율','자동','cp949'),('taiwanese','畫面比例','自動','cp950'),
 ('japanese','画面比率','自動','cp932'),('chinese','屏幕比例','自动','gbk'),('thai','อัตราส่วนภาพ','อัตโนมัติ','cp874')]
 for lang,aspect,auto,enc in translations:
  yield lang,(aspect+':').encode(enc).decode('latin1'),auto.encode(enc).decode('latin1')
def graphics(s):
 header=s[s.index('itemDef'):s.rindex('itemDef',0,s.index('"@MENU_VIDEO_MODE"'))]
 s=s.replace('uiScript getLanguage;', 'uiScript getLanguage; exec "cd_open";')
 s=re.sub(r'rect\s+5\s+(\d+)\s+OPTIONS_CONTROL_SIZE',lambda m:'rect 5 '+str(int(m[1])+15 if int(m[1])>=95 else int(m[1]))+' OPTIONS_CONTROL_SIZE',s)
 start=s.rindex('itemDef',0,s.index('"@MENU_VIDEO_MODE"'))
 end=s.index('itemDef',start+8)
 mode=s[start:end]
 ratio=mode.replace('@MENU_VIDEO_MODE','@CDVIDEO_RATIO').replace('ui_r_mode','cd_ratio').replace('5 80','5 95').replace('show graphicsapply;', 'exec "cd_changed"; show graphicsapply;')
 ratio=re.sub(r'cvarFloatList\s*\{[^}]*\}', 'cvarFloatList { "@CDVIDEO_AUTO" 0 "4:3" 1 "16:9" 2 "16:10" 3 }',ratio)
 mode=re.sub(r'cvar "ui_r_mode".*?cvarFloatList\s*\{[^}]*\}', '',mode,flags=re.S).replace('ITEM_TYPE_MULTI','ITEM_TYPE_BUTTON').replace('show graphicsapply;', 'show graphicsapply; open cd_modes;')
 mode+='''itemDef { name cd_current type ITEM_TYPE_TEXT cvar "cd_resolution" rect 179 80 140 13 textalignx 0 textaligny 11 textscale .225 forecolor 1 1 1 1 visible 1 decoration }
 '''
 # Select labels with the live engine language rather than the installer locale.
 localized=[]
 for lang,aspect,auto in labels():
  idx='english french german italian spanish british russian polish korean taiwanese japanese chinese thai'.split().index(lang)
  test='cvarTest "cl_language" showCvar { "'+str(idx)+'" }'
  localized.append(ratio.replace('@CDVIDEO_RATIO',aspect).replace('@CDVIDEO_AUTO',auto).replace('name graphics','name aspect'+str(idx)+' '+test))
 s=s[:start]+mode+''.join(localized)+s[end:]
 start=s.rindex('itemDef',0,s.index('name language'))
 end=s.rindex('itemDef',0,s.index('name graphicsapply'))
 s=s[:start]+s[end:]
 s=s[:s.rindex('}')]
 s+='''menuDef { name cd_modes fullScreen 0 popup rect OPTIONS_WINDOW_POS OPTIONS_WINDOW_SIZE
 focusColor UI_FOCUS_COLOR onESC { close cd_modes; }
 '''+header.replace('@MENU_GRAPHICS','@MENU_VIDEO_MODE').replace('OPTIONS_WINDOW_BACKCOLOR','0 0 0 1')
 for i in range(10):
  s+=button('row'+str(i),43+22*i,'cvar "cd_row%d"'%i,'exec "set cd_pick %d"; exec "cd_list"; close cd_modes;'%(i+1),'cvarTest "cd_has%d" showCvar { "1" }'%i)
 s+=button('pages',269,'text ">>"','exec "cd_next";','cvarTest "cd_pages" hideCvar { "1" }')
 s+=button('done',295,'text "@MENU_BACK"','close cd_modes;')+'}\n'
 s+='''menuDef { name cd_languages fullScreen 0 rect OPTIONS_WINDOW_POS OPTIONS_WINDOW_SIZE
 focusColor UI_FOCUS_COLOR onOpen { uiScript getLanguage; exec "cd_languages"; }
 onESC { close cd_languages; }
 '''+header.replace('@MENU_GRAPHICS','@MENU_LANGUAGE')
 for i,label in enumerate('ENGLISH FRENCH GERMAN ITALIAN SPANISH BRITISH RUSSIAN POLISH KOREAN TAIWANESE JAPANESE CHINESE THAI'.split()):
  s+=button('language'+str(i),46+18*i,'text "@MENU_'+label+'"',f'setCvar ui_language "{i}"; uiScript verifyLanguage; open language_restart_popmenu;',f'cvarTest "cd_lang{i}" showCvar {{ "1" }}')
 return s+button('done',295,'text "@MENU_BACK"','close cd_languages;')+'}\n}\n'
def movement(s):
 # Fit 21 controls in the original space above keyBindStatus (y=324).
 pos=s.rindex('itemDef',0,s.index('cvar "+leanleft"'))
 template=s[s.rindex('itemDef',0,s.index('cvar "+moveright"')):pos]
 assert template.count('ITEM_TYPE_BIND')==1 and '+speed' not in s
 pat=r'rect\s+5\s+(\d+)\s+OPTIONS_CONTROL_SIZE'
 def place(m):
  index=(int(m[1])-40)//15
  return f'rect 5 {39+13.5*(index+2*(index>=4)):g} 350 12.5'
 row=re.sub(pat,'rect 5 ROW_Y 350 12.5',template)
 names=['Run','Courir','Rennen','Corri','Correr','Run','Бег','Bieg','달리기','奔跑','走る','奔跑','วิ่ง']
 toggles=['Toggle run','Course auto.','Rennen umschalten','Alterna corsa','Alternar correr','Toggle run','Перекл. бег','Przełącz bieg','달리기 전환','切換奔跑','走る切替','切换奔跑','สลับการวิ่ง']
 rows=[]
 for slot,y,captions in [(1,'93',names),(2,'106.5',toggles)]:
  item=row.replace('ROW_Y',y).replace('ITEM_TYPE_BIND','ITEM_TYPE_BUTTON').replace('cvar "+moveright"','')
  item=item.replace('show keyBindStatus',f'setCvar cd_hover "{slot+1}"; show keyBindStatus').replace('hide keyBindStatus','setCvar cd_hover "0"; hide keyBindStatus')
  item=item.replace('play "mouse_click";',f'play "mouse_click"; setCvar cd_capture "{slot}"; exec "cd_keys";')
  for i,label in enumerate(captions):
   enc={6:'cp1251',7:'cp1250',8:'cp949',9:'cp950',10:'cp932',11:'gbk',12:'cp874'}.get(i,'cp1252')
   title=(label+':  ').encode(enc).decode('latin1')
   rows.append(re.sub(r'text\s+"[^"]+"',lambda m:f'text "{title}"\ncvarTest "cd_runLang" showCvar {{ "{i}" }}',item))
  rows.append(f"""itemDef {{
 name runKey{slot}
 rect 178 {y} 172 12.5
 type 1
 cvar "cd_key{slot}"
 textalignx 0
 textaligny OPTIONS_CONTROL_YALIGN
 textscale OPTIONS_CONTROL_TXTSCALE
 forecolor OPTIONS_CONTROL_FORECOLOR
 visible 1
 cvarTest "cd_runLang" hideCvar {{ "-1" }}
 decoration
 }}
 """)
 s=re.sub(pat,place,s[:pos])+''.join(rows)+re.sub(pat,place,s[pos:])
 return s.replace('uiScript loadControls','setCvar cd_capture "0"; exec "cd_keys"; uiScript loadControls')
def controls(s):
 # Only a binding under the pointer enables Delete. Always disarm on exit.
 def mark(m):
  item=m[0]
  if 'ITEM_TYPE_BIND' not in item:return item
  for event,state in [('mouseEnter',1),('mouseExit',0)]:
   script=f' setCvar cd_hover "{state}"; '
   item,n=re.subn(r'(?i)('+event+r'\s*\{)',lambda t:t[1]+script,item,count=1)
   if not n:
    end=item.rindex('}')
    item=item[:end]+event+' {'+script+'}\n'+item[end:]
  return item
 s=re.sub(r'(?is)itemDef\s*\{(?:[^{}]|\{[^{}]*\})*\}',mark,s)
 assert s.count('setCvar cd_hover "1"')==s.count('ITEM_TYPE_BIND')
 s=re.sub(r'(?i)(onOpen\s*\{)',r'\1 setCvar cd_hover "0"; ',s,count=1)
 if re.search(r'(?i)onClose\s*\{',s):
  return re.sub(r'(?i)(onClose\s*\{)',r'\1 setCvar cd_hover "0"; ',s,count=1)
 return re.sub(r'(?i)onOpen',r'onClose { setCvar cd_hover "0"; setCvar cd_capture "0"; }\nonOpen',s,count=1)
def sound_panel(s):
 s,n=re.subn(r'(?i)exec\s+"setfromcvar ui_mss_khz\s+mss_khz";\s*exec\s+"setfromcvar ui_mss_3d_provider\s+mss_3d_provider";','exec "cd_sound_open";',s)
 assert n==1
 # The upper row holds the requested device. Show the real backend below
 # it only if the audio library had to fall back to a different provider.
 index=s.rindex('}')
 index=s.rindex('}',0,index)
 return s[:index]+"""itemDef {
 name audioFallback
 rect 5 181 350 18
 type 1
 cvar "cd_backend"
 textalign ITEM_ALIGN_LEFT
 textalignx 120
 textaligny 11
 textscale .21
 forecolor 1 .84 .45 1
 visible 1
 cvarTest "cd_fallback" showCvar { "1" }
 decoration
 }
 """+s[index:]
def build(folder):
 menus=padmenus.panels(folder)
 # Keep the native menu scripts and placement supplied by this installation.
 for path in ['ui/victoryscreen.menu','ui/deadscreen.menu']:
  original=get(folder,path)
  if original:
   updated=pad_end.prompts(original)
   if updated!=original:menus[path]=updated.encode('latin1')
 targets={'ui/pregame.menu'}
 for path in (game/folder).glob('*.pk3'):
  if path.name.lower()=='zzzz_display.pk3':continue
  with zipfile.ZipFile(path) as z:
   targets.update(name for name in z.namelist() if re.fullmatch(r'ui_mp/scriptmenus/(?:[a-z]+/)?serverinfo_[a-z]+\.menu',name))
 for path in sorted(targets):
  original=get(folder,path)
  if original:
   updated=padmenus.live_prompt(original,path=='ui/pregame.menu')
   if updated!=original:menus[path]=updated.encode('latin1')
 for path in ['ui/options_move.menu','ui/options_look.menu','ui/options_misc.menu','ui/options_shoot.menu','ui_mp/options_multi.menu','ui_mp/options_shoot.menu']:
  s=get(folder,path)
  if not s:continue
  if folder=='main' and path=='ui/options_move.menu':s=movement(s)
  menus[path]=controls(s).encode('latin1')
 for path in ['ui/options_sound.menu','ui/snd_restart.menu','ui/options_graphics_defaults.menu']:
  s=get(folder,path) or (get('main',path) if folder=='uo' else None)
  if not s:continue
  if path.endswith('options_sound.menu'):s=sound_panel(s)
  elif path.endswith('snd_restart.menu'):
   s,n=re.subn(r'(?i)exec\s+"setfromcvar mss_khz\s+ui_mss_khz";\s*exec\s+"setfromcvar mss_3d_provider\s+ui_mss_3d_provider";','exec "cd_sound_apply";',s)
   assert n==1
   s=s.replace('exec "snd_restart"','exec "snd_restart"; exec "cd_sound_open";')
  else:s=s.replace('exec "setRecommended"','exec "cd_forget"; exec "setRecommended"')
  menus[path]=s.encode('latin1')
 for f in ['ui/options.menu','ui_mp/options.menu','ui_mp/spanish/options.menu','ui/vid_restart.menu','ui_mp/vid_restart.menu','ui/options_graphics.menu']:
  s=get(folder,f) or (get('main',f) if folder=='uo' else None)
  if not s:continue
  if f.endswith('/options.menu'):
   s=re.sub(r'(?i)(onClose\s*\{)',r'\1 exec "cd_keep"; ',addoptions(s),count=1)
   s=padmenus.insert(s,f)
  elif f.endswith('/vid_restart.menu'):s=re.sub(r'exec\s+"setfromcvar r_mode\s+ui_r_mode";','exec "cd_apply";',s,flags=re.I)
  else:s=graphics(s)
  menus[f]=s.encode('latin1')
  if f=='ui_mp/spanish/options.menu':
   for lang,_,_ in labels():
    menus['ui_mp/'+lang+'/options.menu']=menus[f]
 p=dest/folder/'zzzz_display.pk3'
 with zipfile.ZipFile(p) as old,zipfile.ZipFile(p.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED) as out:
  for info in old.infolist():
   if info.filename not in menus and not info.filename.endswith("/cdvideo.str"):out.writestr(info,old.read(info))
  for k,v in menus.items():out.writestr(k,v)
 p.with_suffix('.tmp').replace(p)
if __name__=='__main__':
 for folder in ['main','uo']:build(folder)
