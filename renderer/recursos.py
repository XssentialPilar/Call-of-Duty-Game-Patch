"""Keep the localized game resources and replace just the icon group."""
import struct
from pathlib import Path
def resources(pe,exp,rva):
 tree={}
 for kind in pe.DIRECTORY_ENTRY_RESOURCE.entries:
  for name in kind.directory.entries:
   for language in name.directory.entries:
    desc=language.data.struct
    if kind.id==14:group=name.id;lang=language.id
    if kind.id not in (3,14):
     tree.setdefault(kind.id,{}).setdefault(name.id,{})[language.id]=(pe.get_data(desc.OffsetToData,desc.Size),desc.CodePage)
 ico=(Path(__file__).resolve().parent.parent/'installer'/('CoDUOSP.exe.ico' if exp else 'CoDSP.exe.ico')).read_bytes()
 assert struct.unpack_from('<HHH',ico)==(0,1,6)
 g=ico[:6]
 for i in range(6):
  j=6+16*i
  size,pos=struct.unpack_from('<II',ico,j+8)
  tree.setdefault(3,{})[i+1]={lang:(ico[pos:pos+size],0)}
  g+=ico[j:j+12]+struct.pack('<H',i+1)
 tree[14]={group:{lang:(g,0)}}
 out=bytearray()
 def emit(node):
  p=len(out)
  out.extend(struct.pack('<IIHHHH',0,0,0,0,0,len(node))+bytes(len(node)*8))
  for j,(key,val) in enumerate(sorted(node.items())):
   if isinstance(val,dict):addr=emit(val)|0x80000000
   else:
    buf,cp=val
    addr=len(out)
    out.extend(struct.pack('<4I',rva+addr+16,len(buf),cp,0)+buf)
    out.extend(bytes(-len(out)%4))
   struct.pack_into('<II',out,p+16+j*8,key,addr)
  return p
 emit(tree)
 return out
