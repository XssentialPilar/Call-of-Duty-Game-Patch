"""Build a local graphics edition from four recognized Call of Duty releases only."""
from pathlib import Path
import subprocess,hashlib,struct,json,shutil,pefile
from ediciones import builds,names,glyph,color,quad,text_sites
root=Path(__file__).resolve().parent
import os
import pad_editions
game=Path(os.environ['COD1_GAME_ROOT'])
dest=root/'Juego'
obj=root/'obj'
obj.mkdir(exist_ok=True)
def check(cond,why):
 if not cond:raise ValueError(why)
def stock(k):
 for p in [game/k,game/'backup-og-exe'/k,game/(k+'.cod1-original')]:
  if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==builds[k][0]:return p
 raise ValueError(k)
def compile_display(k,spec):
 sha,screen,table,scene,pic,gradient,rot,calls=spec
 original=stock(k).read_bytes()
 check(hashlib.sha256(original).hexdigest()==sha,k)
 image=pefile.PE(data=original,fast_load=True)
 image.parse_data_directories(directories=[1,2])
 entry,start,get,setter,command={
  'CoDSP.exe':(0x42ff90,0x42eb30,0x4319f0,0x431cf0,0x4213d0),
  'CoDMP.exe':(0x439bf6,0x4383d0,0x43b880,0x43bbb0,0x42a870),
  'CoDUOSP.exe':(0x431e4d,0x4307b0,0x4337f0,0x433a60,0x422860),
  'CoDUOMP.exe':(0x43bdc5,0x43a470,0x43d9e0,0x43dc50,0x42c3b0)}[k]
 imports={s.name:s.address for d in image.DIRECTORY_ENTRY_IMPORT for s in d.imports}
 oh=image.OPTIONAL_HEADER
 base=oh.ImageBase
 check(base==0x400000 and oh.FileAlignment==oh.SectionAlignment==4096 and not oh.DATA_DIRECTORY[4].Size,k)
 rva=(oh.SizeOfImage+4095)&~4095
 here=obj/k[:-4];here.mkdir(exist_ok=True)
 (here/'edition.h').write_text(''.join(f'#define {a} {hex(b)}u\n' for a,b in zip(['SCREEN','SCENE','PICTURE','GRADIENT','ROTATED'],(screen,scene,pic,gradient,rot))))
 out=here/'display.dll'
 with (here/'edition.h').open('a') as header:
  for name,value in dict(BASE_SP=int(k=="CoDSP.exe"),CVGET=get,CVSET=setter,ADDCMD=command,STARTVARS=start,EXPANSION=int('UO' in k),ENUMMODE=imports[b'EnumDisplaySettingsA'],FINDPK=imports[b'FindFirstFileA'],CLOSEPK=imports[b'FindClose']).items():
   header.write(f'#define {name} {hex(value)}u\n')
  pad_editions.definitions(header,k,imports)
  wndsite={'CoDSP.exe':0x4fd833,'CoDMP.exe':0x4eeb23,'CoDUOSP.exe':0x502eb8,'CoDUOMP.exe':0x4f44d8}[k]
  woff=image.get_offset_from_rva(wndsite-base)
  opcode=bytes.fromhex('8b0d') if 'UO' in k else bytes([161])
  check(original[woff:woff+len(opcode)]==opcode,'window procedure')
  wndptr=struct.unpack_from('<I',original,woff+len(opcode))[0]
  header.write(f'#define GAME_PROC {hex(wndptr)}u\n')
  for key,api in [('WIN_DEFAULT',b'DefWindowProcA'),('WIN_STYLE',b'GetWindowLongA'),('WIN_SHOW',b'ShowWindow')]:
   header.write(f'#define {key} {hex(imports[api])}u\n')
  vm,dispatch={'CoDSP.exe':(0x14bd648,0x44f270),'CoDMP.exe':(0x18e2b5c,0x465770),
               'CoDUOSP.exe':(0x482df44,0x451570),'CoDUOMP.exe':(0x4957f24,0x468890)}[k]
  header.write(f'#define UI_VM {hex(vm)}u\n#define UI_DISPATCH {hex(dispatch)}u\n')
  # Renderer material registry used by the stock StretchPic callback.
  off=image.get_offset_from_rva(pic-base)
  check(original[off+0x3a:off+0x3c]==b'\x3b\x05' and original[off+0x5a:off+0x5d]==b'\x8b\x04\x85','Material table')
  count=struct.unpack_from('<I',original,off+0x3c)[0]
  check(struct.unpack_from('<I',original,off+0x5d)[0]==count+4,'Material pointers')
  header.write('#define MATERIALS %su\n'%hex(count))
  notice,textfn,label=text_sites[k]
  # Same four functions in all clients, one fewer export before them in MP.
  # Keep the original addresses for delegation, including renderer restarts.
  prompt_exports={}
  for i,n in enumerate(('MeasureLabel','DrawLabel','MeasureNotice','DrawNotice')):
   slot_addr=table+(0x68 if 'MP' in k else 0x70)+(0,8,12,16)[i]
   tag=b'\xc7\x05'+struct.pack('<I',slot_addr)
   check(original.count(tag)==1,(k,n,'text export'))
   pos=original.index(tag)+6
   target=struct.unpack_from('<I',original,pos)[0]
   check(0x400000<target<0x540000,(n,target))
   header.write(f'#define STOCK_{n} {target:#x}u\n')
   prompt_exports[n]=pos
  header.write('#define NOTICES %su\n#define LABELS %su\n'%(hex(textfn),hex(textfn-8)))
  header.write('#define QUAD %su\n'%hex(quad[k]))
  clear,state={'CoDSP.exe':(0x41047c,0x1439260),'CoDUOSP.exe':(0x411681,0x4842100),
               'CoDMP.exe':(0x418949,0x15b8aa0),'CoDUOMP.exe':(0x419df6,0x4ad3d60)}[k]
  off=image.get_offset_from_rva(clear-base)
  check(original[off-6:off-4]==b'\xff\x15' and struct.pack('<I',state) in original[off:off+100],'cinematic clear')
  header.write(f'#define CLEAR_PC {hex(clear)}u\n#define CLIENT_STATE {hex(state)}u\n#define MOVIE_STATE {7 if "MP" in k else 3}\n')
  tag=b'\xc7\x05'+struct.pack('<I',table+28)
  check(original.count(tag)==1,'movie')
  movie=struct.unpack_from('<I',original,original.index(tag)+6)[0]
  header.write('#define MOVIE %su\n'%hex(movie))
  header.write('#define TINT %su\n#define WHITE %su\n'%tuple(map(hex,color[k])))
 subprocess.run(['i686-w64-mingw32-clang++','-Os','-mno-sse','-mno-sse2','-std=c++17','-fno-exceptions','-fno-rtti','-ffreestanding','-fno-stack-protector','-nostdlib','-shared','-Wl,--image-base,'+hex(base+rva-4096),'-Wl,--entry,ViewScene,--no-insert-timestamp','-I',here,root/'display.cpp','-o',out],check=True)
 view=pefile.PE(str(out))
 check(not getattr(view,'DIRECTORY_ENTRY_IMPORT',None),'Unexpected external runtime')
 exports={e.name.decode():view.OPTIONAL_HEADER.ImageBase+e.address for e in view.DIRECTORY_ENTRY_EXPORT.symbols}
 run={'@RunInput@4'} if k=='CoDSP.exe' else set()
 check(set(exports)==set(names)|run|set(prompt_exports)|set(pad_editions.adapters[:len(pad_editions.sites[k])])|{"ControlKey","GameWindow@16","@PadText@8"},exports)
 sections=[s for s in view.sections if s.Name.rstrip(b'\0') in [b'.text',b'.rdata']]
 check(all(not (s.Characteristics & 0x80000000) for s in sections),'Graphics sections must be read-only')
 # Keep zero-initialized controller state separate from read-only data and code.
 state=[s for s in view.sections if s.Name.rstrip(b'\0') in (b'.bss',b'.data') and s.Misc_VirtualSize]
 check(len(state)==1 and state[0].Misc_VirtualSize<=65536 and not any(state[0].get_data()),'pad state')
 sections=sorted(sections+state,key=lambda s:s.VirtualAddress)
 data=bytearray(original)
 # Select the wrapper only for the renderer's window class.
 data[woff:woff+len(opcode)+4]=bytes([185 if 'UO' in k else 184])+struct.pack('<I',exports['GameWindow@16'])+bytes([144])*(len(opcode)-1)
 # Leave Alt+Tab with Windows. Skip only the paired legacy task-switch
 # handlers. Focus messages, cursor release and video restoration stay native.
 capture={'CoDSP.exe':0x453f20,'CoDMP.exe':0x46bfb0,'CoDUOSP.exe':0x456b20,'CoDUOMP.exe':0x46f9a0}[k]
 pos=image.get_offset_from_rva(capture-base)
 check(original[pos:pos+2]==bytes([0x51,0xa1]) and original[pos:pos+8]==original[pos+128:pos+136],'task switch pair')
 for delta,api in [(0,b'RegisterHotKey'),(128,b'UnregisterHotKey')]:
  startpos=pos+delta
  check(bytes([255,21])+struct.pack('<I',imports[api]) in original[startpos:startpos+120],api)
  check(bytes([255,21])+struct.pack('<I',imports[b'SystemParametersInfoA']) in original[startpos:startpos+120],'legacy switch')
  data[startpos]=0xc3
 keysite={'CoDSP.exe':0x40d32d,'CoDMP.exe':0x40ec95,'CoDUOSP.exe':0x40e3e5,'CoDUOMP.exe':0x40f55b}[k]
 off=image.get_offset_from_rva(keysite-base)
 check(original[off-2:off+5]==bytes([0x6a,3,0xe8])+struct.pack('<i',dispatch-keysite-5),'UI key event')
 struct.pack_into('<i',data,off+1,exports['ControlKey']-keysite-5)
 pad_editions.connect(k,image,data,exports)
 header=image.sections[-1].get_file_offset()+40
 check(header+40*len(sections)<=image.sections[0].PointerToRawData and len(data)%4096==0,'PE layout')
 for s in sections:
  raw=bytes(s.Misc_VirtualSize) if s in state else s.get_data()
  # The linker may put a build-id page between constants and .data.
  # Keep the linked addresses contiguous for the Windows image loader.
  if s.Name.startswith(b'.rdata'):
   span=state[0].VirtualAddress-s.VirtualAddress
   check(len(raw)<=span<=len(raw)+8192,'controller state layout')
   raw=raw.ljust(span,b'\0')
  pos=rva+s.VirtualAddress-4096
  check(pos==((oh.SizeOfImage+4095)&~4095),(k,s.Name,hex(pos),hex(oh.SizeOfImage),len(raw)))
  check(pos>=rva and len(raw)>0,'Unexpected layout')
  length=(len(raw)+4095)&~4095
  text=s.Name.startswith(b'.text')
  section=b'.codpad' if s in state else b'.codview' if text else b'.coddata'
  flags=0xc0000040 if s in state else 0x60000020 if text else 0x40000040
  struct.pack_into('<8sIIIIIIHHI',data,header,section,len(raw),pos,length,len(data),0,0,0,0,flags)
  header+=40
  data.extend(raw.ljust(length,b'\0'))
  oh.SizeOfImage=pos+length
  if text:oh.SizeOfCode+=length
  else:oh.SizeOfInitializedData+=length
 from recursos import resources
 pos=oh.SizeOfImage
 res=resources(image,k,pos)
 length=(len(res)+4095)&~4095
 check(header+40<=image.sections[0].PointerToRawData,'resources')
 struct.pack_into('<8sIIIIIIHHI',data,header,b'.codres',len(res),pos,length,len(data),0,0,0,0,0x40000040)
 struct.pack_into('<II',data,oh.DATA_DIRECTORY[2].get_file_offset(),pos,len(res))
 data.extend(res.ljust(length,b'\0'))
 oh.SizeOfImage+=length
 oh.SizeOfInitializedData+=length
 struct.pack_into('<H',data,image.FILE_HEADER.get_field_absolute_offset('NumberOfSections'),len(image.sections)+len(sections)+1)
 sites=[ip for ip in range(entry,entry+52) if original[image.get_offset_from_rva(ip-base)]==232 and ip+5+struct.unpack_from('<i',original,image.get_offset_from_rva(ip-base)+1)[0]==start]
 check(len(sites)==1,sites)
 struct.pack_into('<i',data,image.get_offset_from_rva(sites[0]-base)+1,exports['DisplayStart']-sites[0]-5)
 for field in ('SizeOfImage','SizeOfCode','SizeOfInitializedData'):
  struct.pack_into('<I',data,oh.get_field_absolute_offset(field),getattr(oh,field))
 locs={}
 # Use the same client area for windowed desktop resolution as for fullscreen.
 style={'CoDMP.exe':0x4eebe0,'CoDSP.exe':0x4fd8f0,'CoDUOMP.exe':0x4f45bf,'CoDUOSP.exe':0x502f9c}[k]
 # Expose the window in the task switcher. Never create it as TOPMOST.
 ex=image.get_offset_from_rva(style-base)-15
 check(original[ex:ex+4]==struct.pack('<I',8) and original[ex-4:ex]==bytes([199,68,36,84]),'exclusive window')
 struct.pack_into('<I',data,ex,0x40000)
 if run:
  check(original[0xca70:0xca76]==bytes.fromhex('83 f8 ff 74 5b 53'),'binding setter')
 for va in (style+1,style+18):
  off=image.get_offset_from_rva(va-base)
  check(struct.unpack_from('<I',original,off)[0]==0x10c80000,'Window flags')
  struct.pack_into('<I',data,off,0x90000000)
 for n,delta,old in zip(names[:5]+['ViewMovie'],[0,12,16,20,24,28],[scene,pic,gradient,rot,quad[k],movie]):
  item=b'\xc7\x05'+struct.pack('<II',table+delta,old)
  check(original.count(item)==1,(k,n))
  offset=original.index(item)+6
  struct.pack_into('<I',data,offset,exports[n])
  locs[n]=offset
 for n,pos in prompt_exports.items():
  struct.pack_into('<I',data,pos,exports[n])
  locs[n]=pos
 for call in calls:
  offset=image.get_offset_from_rva(call-base)
  check(original[offset]==0xe8 and struct.unpack_from('<i',original,offset+1)[0]+call+5==pic,'Unexpected glyph renderer')
  struct.pack_into('<i',data,offset+1,exports['ViewPic']-call-5)
 ip,adjust=glyph[k]
 for call,ptr,n in [(notice,textfn,'ViewNotice'),(label,textfn-8,'ViewLabel')]:
  offset=image.get_offset_from_rva(call-base)
  check(original[offset:offset+9]==b'\xff\x15'+struct.pack('<I',ptr)+b'\x83\xc4\x24',n)
  data[offset:offset+6]=b'\xe8'+struct.pack('<i',exports[n]-call-5)+b'\x90'
 offset=image.get_offset_from_rva(ip-base)
 check(original[offset:offset+6]==b'\xff\x15'+struct.pack('<I',adjust),'Glyph adjust')
 data[offset:offset+6]=b'\xe8'+struct.pack('<i',exports['ViewGlyph']-ip-5)+b'\x90'
 verified=pefile.PE(data=bytes(data),fast_load=True)
 check(verified.OPTIONAL_HEADER.AddressOfEntryPoint==oh.AddressOfEntryPoint and len(verified.sections)==len(image.sections)+len(sections)+1,'headers')
 struct.pack_into('<I',data,oh.get_field_absolute_offset('CheckSum'),verified.generate_checksum())
 (here/k).write_bytes(data)
 print(k, [s.Name for s in view.sections],hex(oh.SizeOfImage),flush=True)
 return dict(sha=hashlib.sha256(data).hexdigest(),graphics=exports,locs=locs)
if __name__=='__main__':
 manifest={k:compile_display(k,v) for k,v in builds.items()}
 (obj/'compilacion.json').write_text(json.dumps(manifest,indent=2))
