"""Generate stock-style options for the local desktop build."""
from compilar import root,dest,game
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
def build(folder):
 menus={}
 for f in ['ui/options.menu','ui_mp/options.menu','ui_mp/spanish/options.menu','ui/vid_restart.menu','ui_mp/vid_restart.menu','ui/options_graphics.menu']:
  s=get(folder,f) or (get('main',f) if folder=='uo' else None)
  if not s:continue
  if f.endswith('/options.menu'):s=addoptions(s)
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
