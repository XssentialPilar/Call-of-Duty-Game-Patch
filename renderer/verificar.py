"""Exercise the four linked adapters in an offline x86 emulator. No process or desktop."""
from compilar import *
import sys,math

from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_FPCW
manifest=json.loads((obj/'compilacion.json').read_text())
sizes=[(640,480),(1280,1024),(1920,1200),(1280,720),(1920,1080),(2560,1440),(3440,1440),(3840,2160),(5120,1440),(7680,4320),(1080,1920),(1280,801),(1919,1079),(1440,1440),(5760,1080),(800,4000),(16384,1024),(1280,401),(1920,600)]
def near(x,y):
 check(abs(x-y)<.005,(edition,w,h,x,y))
results={}
for edition,(sha,screen,table,scene,pic,grad,rot,calls) in builds.items():
 src=obj/edition[:-4]/edition
 exe=src.read_bytes()
 m=manifest[edition]
 check(hashlib.sha256(exe).hexdigest()==m['sha'],edition)
 check(hashlib.sha256(stock(edition).read_bytes()).hexdigest()==sha,edition)
 pe=pefile.PE(data=exe,fast_load=True)
 check(pe.verify_checksum(),edition)
 cpu=Uc(UC_ARCH_X86,UC_MODE_32)
 base=pe.OPTIONAL_HEADER.ImageBase
 cpu.mem_map(base,pe.OPTIONAL_HEADER.SizeOfImage)
 for sec in pe.sections:
  cpu.mem_write(base+sec.VirtualAddress,bytes(sec.get_data()))
 cpu.mem_map(0x100000,0x20000)
 sp=0x119ffc
 ref=0x101000
 end=0x110000
 from unicorn import UC_HOOK_CODE
 cpu.hook_add(UC_HOOK_CODE,lambda uc,addr,size,user:uc.emu_stop(),begin=end,end=end)
 cpu.mem_write(color[edition][1],struct.pack('<I',999))
 def tint(uc,addr,size,user):
  pos=uc.reg_read(UC_X86_REG_ESP)
  uc.reg_write(UC_X86_REG_ESP,pos+4)
  uc.reg_write(UC_X86_REG_EIP,struct.unpack('<I',uc.mem_read(pos,4))[0])
 cpu.hook_add(UC_HOOK_CODE,tint,begin=color[edition][0],end=color[edition][0])
 cpu.reg_write(UC_X86_REG_FPCW,0x37f)
 def call(i,args):
  dest=[scene,pic,grad,rot,quad[edition]][i]
  loc=m['locs'][names[i]]
  start=struct.unpack_from('<I',exe,loc)[0]
  check(start==m['graphics'][names[i]],'export')
  cpu.mem_write(sp,struct.pack('<I',end)+args)
  cpu.reg_write(UC_X86_REG_ESP,sp)
  rows=[]
  while start!=end:
   cpu.emu_start(start,dest,count=3000)
   if cpu.reg_read(UC_X86_REG_EIP)==end:break
   check(cpu.reg_read(UC_X86_REG_EIP)==dest,(edition,names[i],'callback'))
   esp=cpu.reg_read(UC_X86_REG_ESP)
   if i==4:
    xy,uv,material=struct.unpack('<3I',cpu.mem_read(esp+4,12))
    check(uv==ref+32 and material==5,'quad material')
    rows.append(bytes(cpu.mem_read(xy,32)))
   elif i:
    record=bytes(cpu.mem_read(esp+4,len(args)))
    if i!=1 or struct.unpack('<I',record[32:36])[0]!=999:rows.append(record)
   else:
    check(struct.unpack('<I',cpu.mem_read(esp+4,4))[0]==ref,'refdef')
    rows.append(bytes(cpu.mem_read(ref,24)))
   # The engine consumes the command at this boundary.
   start=struct.unpack('<I',cpu.mem_read(esp,4))[0]
   cpu.reg_write(UC_X86_REG_ESP,esp+4)
   check(len(rows)<=129,'number of draws')
  check(cpu.reg_read(UC_X86_REG_ESP)==sp+4,'stack')
  return rows
 for name in ('MeasureLabel','DrawLabel','MeasureNotice','DrawNotice'):
  location=m['locs'][name]
  check(struct.unpack_from('<I',exe,location)[0]==m['graphics'][name],(edition,name))
 for ip in calls:
  check(ip+5+struct.unpack('<i',cpu.mem_read(ip+1,4))[0]==m['graphics']['ViewPic'],'font')
 count=0
 for w,h in sizes:
  cpu.mem_write(screen,struct.pack('<ii',w,h))
  scale=min(w/640,h/480)
  dx=(w-640*scale)*.5;dy=(h-480*scale)*.5
  # Exercise UI bank selection in the linked x86 clients at their real
  # pixel sizes. Include a similar-looking unrelated material as control.
  registry=struct.unpack('<I',cpu.mem_read(pic+0x3c,4))[0]
  saved=bytes(cpu.mem_read(registry,12))
  cpu.mem_write(registry,struct.pack('<3I',2,0,ref+512))
  for symbol in (b'gfx/cdpad/cd1btn00', b'ui@GFX/CDPAD/CD1BTN15.tga', b'gfx/cdpad/cdplus', b'gfx/cdpad/cd1btn16'):
   cpu.mem_write(ref+512,symbol+b'\0')
   for extent in (14,18,22,26):
    args=struct.pack('<8fI',250*w/640,162*h/480,extent*w/640,extent*h/480,0,0,1,1,1)
    result,=call(1,args)
    rx,ry,rw,rh,l,t,u,v,shader=struct.unpack('<8fI',result)
    check(shader==1 and abs(rx+rw/2-(dx+(250+extent/2)*scale))<=.51,'horizontal button centre')
    check(abs(ry+rh/2-(dy+(162+extent/2)*scale))<=.51,'vertical button centre')
    near(rw,rh)
    if symbol.endswith(b'16'):
     check((l,t,u,v)==(0,0,1,1),'unrelated icon')
    else:
     check(rw==int(extent*scale+.5),'pixel alignment')
     cell=min((16,20,24,28,32,48,64,128),key=lambda n:abs(math.log(rw/n)))
     size=128 if symbol.endswith(b'plus') else 512
     near((u-l)*size,cell);near((v-t)*size*2,cell)
     check(0<=l<u<=1 and 0<=t<v<=1,'UV bounds')
    count+=1
  # Some native text styles round advances separately from the glyph
  # height. A rectangular submit must still select a single square cell.
  cpu.mem_write(ref+512,b'gfx/cdpad/cd1btn02\0')
  for ew,eh in ((19,18),(48,48)):
   args=struct.pack('<8fI',250*w/640,162*h/480,ew*w/640,eh*h/480,0,0,1,1,1)
   result,=call(1,args)
   rx,ry,rw,rh,l,t,u,v,shader=struct.unpack('<8fI',result)
   check(shader==1 and rw==rh and 0<u-l<=.25 and 0<v-t<=.125,'inline atlas guard')
   check(abs(rx+rw/2-(dx+(250+ew/2)*scale))<=.51,'inline centering')
   count+=1
  cpu.mem_write(registry,saved)
  # Check the physical edge inset independently of the fitted menu canvas.
  left=.04*w-8*scale
  right=w-640*scale-left
  bottom=h-480*scale-(.04*h-8*scale)
  for group,ox,x,y,gw,gh in [(1024,left,-25,345,160,160),(1024,left,100,434.375,40,40),
                              (2048,right,501,460,130,12),(2048,right,557.5,421.625,80,40)]:
   for kind,n in [(1,5),(2,7),(3,6)]:
    tail=bytes(range(4*n))
    row,=call(kind,struct.pack('<4f',w*(group+x)/640,h*y/480,w*gw/640,h*gh/480)+tail)
    for value,target in zip(struct.unpack('<4f',row[:16]),(ox+x*scale,bottom+y*scale,gw*scale,gh*scale)):near(value,target)
    check(row[16:]==tail,'HUD appearance')
    count+=1
  points=[55,312,168,425,55,538,-58,425]
  cpu.mem_write(ref,struct.pack('<8f',*[n*(h/480 if j%2 else w/640)+(0 if j%2 else 1024*w/640) for j,n in enumerate(points)]))
  xy,=call(4,struct.pack('<3I',ref,ref+32,5))
  for j,n in enumerate(struct.unpack('<8f',xy)):near(n,points[j]*scale+(bottom if j%2 else left))
  count+=1
  msg,ptr,label=text_sites[edition]
  for ip,pointer,callback,x,y,tx,ty in [
    (msg,ptr,'ViewNotice',6,352,8*scale+left,352*scale+bottom),
    (msg,ptr,'ViewNotice',2,16,8*scale+left,16*scale+.04*h-8*scale),
    (msg,ptr,'ViewNotice',320,180,w/2,dy+180*scale),
    (label,ptr-8,'ViewLabel',290,469,dx+290*scale,bottom+469*scale),
    (label,ptr-8,'ViewLabel',320,240,w/2,h/2)]:
   check(ip+5+struct.unpack('<i',cpu.mem_read(ip+1,4))[0]==m['graphics'][callback],callback)
   cpu.mem_write(pointer,struct.pack('<I',end))
   tail=struct.pack('<7I',0,12,13,14,15,16,17)
   cpu.mem_write(sp,struct.pack('<Iff',end-4,x,y)+tail)
   cpu.reg_write(UC_X86_REG_ESP,sp)
   cpu.emu_start(m['graphics'][callback],end,count=1500)
   check(cpu.reg_read(UC_X86_REG_EIP)==end,callback)
   args=cpu.mem_read(cpu.reg_read(UC_X86_REG_ESP)+4,36)
   check(args[8:]==tail,'text parameters')
   a,b=struct.unpack('<ff',args[:8])
   near(dx+a*scale,tx);near(dy+b*scale,ty)
   count+=1
  # The real follow layout reserves room for up to three lines, then
  # a title and timer. A nearby unrelated label retains its position.
  if 'MP' in edition:
   first=416 if 'UO' in edition else 426
   cpu.mem_write(ptr-16,struct.pack('<I',end-128))
   cpu.mem_write(end-128,b'\xb8'+struct.pack('<I',220)+b'\xc3')
   for x,y,font,fs,tx,ty in [
     (240,first,0,0x3e555555,210,410),
     (240,first+10,0,0x3e555555,210,422),
     (240,first+20,0,0x3e555555,210,434),
     (150,first-12,0,0x3eaaaaab,150,396),
     (250,first+27,4,0x3eaaaaab,250,453),
     (240,first,0,0x3e555556,240,None)]:
    tail=struct.pack('<7I',font,fs,0,ref,0,0,3)
    cpu.mem_write(sp,struct.pack('<Iff',end-4,x,y)+tail)
    cpu.reg_write(UC_X86_REG_ESP,sp)
    cpu.emu_start(m['graphics']['ViewLabel'],end,count=1500)
    check(cpu.reg_read(UC_X86_REG_EIP)==end,'spectator')
    args=cpu.mem_read(cpu.reg_read(UC_X86_REG_ESP)+4,36)
    check(args[8:]==tail,'spectator arguments')
    a,b=struct.unpack('<ff',args[:8])
    near(a,tx);near(dy+b*scale,dy+y*scale if ty is None else bottom+ty*scale)
    count+=1
  points=[55,380,100,425,55,470,10,425]
  cpu.mem_write(ref,struct.pack('<8f',*[n*(h/480 if j%2 else w/640) for j,n in enumerate(points)]))
  xy,=call(4,struct.pack('<3I',ref,ref+32,5))
  for j,n in enumerate(struct.unpack('<8f',xy)):near(n,points[j]*scale+(dy if j%2 else dx))
  count+=1
  ip=glyph[edition][0]
  entry=ip+5+struct.unpack('<i',cpu.mem_read(ip+1,4))[0]
  check(entry==m['graphics']['ViewGlyph'],'glyph link')
  for x,y,gw,gh in [(385,215,18,23),(.375,2.125,1.5,9.25),(503.5,7,27.125,12),(-.25,440.125,10,10),(2048+570,444.625,9,11),
                    (1024+140,442,11,14),(1024+205.5,442,9,12),(1024+206,442,8,13),
                    (1024+350,442,10,13),(1024+610,442,10,13)]:
   cpu.mem_write(ref,struct.pack('<4f',x,y,gw,gh))
   cpu.mem_write(sp,struct.pack('<5I',end,ref,ref+4,ref+8,ref+12))
   cpu.reg_write(UC_X86_REG_ESP,sp)
   cpu.emu_start(entry,end,count=1200)
   got=struct.unpack('<4f',cpu.mem_read(ref,16))
   px,py=(right+(x-2048)*scale,bottom+y*scale) if x>=2048 else (dx+x*scale,dy+y*scale)
   if 1024<=x<1664:px,py=left+(x-1024)*scale,bottom+y*scale
   for value,target in zip(got,[px,py,gw*scale,gh*scale]):near(value,target)
   near(got[2]/got[3],gw/gh)
   count+=1
  for vw,vh in [(636,476),(635,475)]:
   tex,=call(1,struct.pack('<8fI',0,0,w*vw/640,h*vh/480,0,0,1,1,37))
   x,y,tw,th,s,t,u,v,k=struct.unpack('<8fI',tex)
   check((x,y,tw,th,k)==(0,0,w,h,37),'backdrop coverage')
   if vw==636:near((u-s)/(v-t)*4/3,w/h)
   else:check((s,t,u,v)==(0,0,1,1),'vignette')
   count+=1
  areas=[]
  for y,hh in [(0,2*h/3),(2*h/3,h/3)]:
   tiles=call(1,struct.pack('<8fI',0,y,w,hh,0,0,1,1,37))
   areas.extend(struct.unpack('<8fI',r) for r in tiles)
  near(sum(q[2]*q[3] for q in areas)/(w*h),1)
  count+=1
  for i,n in [(1,5),(2,7),(3,6)]:
   tail=bytes(range(4*n))
   for x,y,r,b in [(0,0,32,32),(304,224,32,32),(608,448,32,32),(213.5,151,205,12)]:
    raw=struct.pack('<4f',x*w/640,y*h/480,r*w/640,b*h/480)+tail
    row,=call(i,raw)
    check(row[16:]==tail,'lost shader parameters')
    for got,want in zip(struct.unpack('<4f',row[:16]),[dx+x*scale,dy+y*scale,r*scale,b*scale]):near(got,want)
    count+=1
  rows=call(1,struct.pack('<8fI',0,0,w,h,0,0,1,1,37))
  check(len(rows)==1 if 3*w==4*h else len(rows)>=3,'margins')
  quads=[struct.unpack('<8fI',row) for row in rows]
  near(sum(q[2]*q[3] for q in quads)/(w*h),1)
  check(quads[0][4:]==(0,0,1,1,37),'texture before decorative tint')
  count+=1
  registry=struct.unpack('<I',cpu.mem_read(pic+0x3c,4))[0]
  cpu.mem_write(registry,struct.pack('<3I',2,0,ref+64))
  for mat in (b'black',b'white',b'backscreen'):
   cpu.mem_write(ref+64,mat+b'\0')
   raw=struct.pack('<8fI',0,0,w,h,0,0,1,1,1)
   tiles=call(1,raw)
   if mat!=b'backscreen':check(tiles==[raw],'full-screen solid fade')
   elif 3*w!=4*h:check(len(tiles)>1,'artwork preserved')
   count+=1
  def layer(rect,uv=(0,0,1,1),kind=1):
   x,y,r,b=rect
   raw=struct.pack('<8fI',x*w/640,y*h/480,r*w/640,b*h/480,*uv,1)
   return [struct.unpack('<8fI',t[:36]) for t in call(kind,raw+(struct.pack('<II',17,2) if kind==2 else b''))]
  for mat,rect in [(b'white',(-10,-10,650,490)),(b'black',(0,0,640,480)),
                   (b'UI/Assets/fadebox.tga',(-1,-1,642,482)),(b'ui/assets/fadebox',(-3,-3,646,486))]:
   cpu.mem_write(ref+64,mat+b'\0')
   for kind in [1,2]:
    uv=(0,0,0,1) if mat==b'white' else (0,0,1,1)
    check(layer(rect,uv,kind)==[(0,0,w,h,*uv,1)],'solid overscan')
    count+=1
  for mat in [b'ui/assets/menu@bloodfade.tga',b'ui/assets/bloodfade']:
   cpu.mem_write(ref+64,mat+b'\0')
   strips=layer((0,0,640,480))
   near(sum(q[2]*q[3] for q in strips)/(w*h),1)
   near(strips[-1][3],480*scale)
   count+=1
  cpu.mem_write(ref+64,b'white\0')
  panel,=layer((0,445,640,45))
  near(panel[1],445*scale+dy);near(panel[2],w);near(panel[3],45*scale)
  count+=1
  for mat in [b'ui/assets/reticle_circle_quarter',b'gfx/reticle/scope@scope_overlay_us.dds',
              b'gfx/reticle/scope_overlay_ge',b'gfx/reticle/scope_overlay_rs',
              b'gfx/reticle/overlay_binoculars',b'gfx/reticle/scope@fieldglasses_overlay.dds']:
   cpu.mem_write(ref+64,mat+b'\0')
   for cx,cy,q,r in [(320,240,110,110),(324.25,235.8,260,200),(312,249,320,240),(320,240,520,400)]:
    boxes=[]
    quarter=mat.endswith(b'quarter')
    for i,j in ([(0,0),(1,0),(0,1),(1,1)] if quarter else [(0,0)]):
     x=cx+(i-1)*q;y=cy+(j-1)*r
     uv=(i,j,1-i,1-j)
     qw,rh=(q,r) if quarter else (2*q,2*r)
     tiles=layer((x,y,qw,rh),uv)
     check(tiles[-1][4:]==(*uv,1),'mask uv')
     for a,b in zip(tiles[-1],(dx+x*scale,dy+y*scale,qw*scale,rh*scale)):near(a,b)
     for a,b,c,d,*rest in tiles:
      bounds=max(0,a),max(0,b),min(w,a+c),min(h,b+d)
      l,t,right,bot=bounds
      check(right>l and bot>t and rest[-1]==1,'positive coverage')
      for x1,y1,x2,y2 in boxes:
       check(min(right,x2)-max(l,x1)<.005 or min(bot,y2)-max(t,y1)<.005,'mask overlap')
      boxes.append(bounds)
    check(abs(sum((c-a)*(d-b) for a,b,c,d in boxes)/(w*h)-1)<.00001,'mask hole')
    count+=1
  cpu.mem_write(ref+64,b'ui/assets/ordinary_panel\0')
  check(len(layer((60,40,260,200)))==1,'unrelated element')
  count+=1
  banner=layer((0,120,640,240))
  near(sum(q[2]*q[3] for q in banner)/(w*240*scale),1)
  near(banner[0][1],dy+120*scale)
  count+=1
  for degrees in [24,60,80,95,112]:
   tx=math.tan(math.radians(degrees/2))
   old=struct.pack('<4i2f',0,0,w,h,degrees,math.degrees(2*math.atan(tx*h/w)))
   cpu.mem_write(ref,old)
   row,=call(0,struct.pack('<I',ref))
   check(bytes(cpu.mem_read(ref,len(old)))==old,'scene restoration')
   fx,fy=struct.unpack('<ff',row[16:])
   near(fx,math.degrees(2*math.atan(tx*max(1,.75*w/h))))
   near(fy,math.degrees(2*math.atan(tx*max(.75,h/w))))
   count+=1
  old=struct.pack('<4i2f',25,30,150,150,50.,50.)
  cpu.mem_write(ref,old)
  check(call(0,struct.pack('<I',ref))==[old],'small scene')
  count+=1
 results[edition]=count
 print(edition,count,'ok',flush=True)
(root/'pruebas.json').write_text(json.dumps(dict(checks=results,sizes=sizes,sha={k:m['sha'] for k,m in manifest.items()}),indent=2))
