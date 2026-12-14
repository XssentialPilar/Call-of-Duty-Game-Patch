"""Exercise linked window callbacks without switching the user's desktop."""
import json, re, struct
from compilar import obj, builds, pefile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_EAX

manifest = json.loads((obj/'compilacion.json').read_text())
for name in builds:
    folder = obj/name[:-4]
    defs = dict(re.findall(r'#define (\w+) (0x\w+)u', (folder/'edition.h').read_text()))
    pe = pefile.PE(str(folder/name), fast_load=True)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, pe.OPTIONAL_HEADER.SizeOfImage)
    for sec in pe.sections:
        cpu.mem_write(base+sec.VirtualAddress, bytes(sec.get_data()))
    stub = 0x10000000
    cpu.mem_map(stub, 0x10000)
    sp, end, hwnd = stub+0x8000, stub+0x1000, 0x12345
    for j, key in enumerate(('GAME_PROC','WIN_DEFAULT','WIN_STYLE','WIN_SHOW')):
        addr = stub+16*j
        cpu.mem_write(int(defs[key],16), struct.pack('<I',addr))
        cpu.mem_write(addr,struct.pack('<BIBH',0xb8,100+j,0xc2,16 if j<2 else 8))

    def trace(uc, addr, size, data):
        if (addr-stub)%16 == 0:
            args = uc.mem_read(uc.reg_read(UC_X86_REG_ESP)+4,8)
            calls.append(((addr-stub)//16,*struct.unpack('<II',args)))

    cpu.hook_add(UC_HOOK_CODE,trace,begin=stub,end=stub+63)
    for msg,wp,lp,style,path in [
        (0x104,9,1<<29,0,[1]), (0x105,9,1<<29,0,[1]),
        (0x100,9,0,0,[0]), (0x104,9,0,0,[0]), (6,1,0,0,[0]),
        (6,0,0,0x94080000,[0,2,3]), (6,0,0,0xb4080000,[0,2]),
        (6,0,0,0x94000000,[0,2]), (6,65536,0,0,[0])
    ]:
        calls = []
        cpu.mem_write(stub+33,struct.pack('<I',style))
        cpu.ctl_remove_cache(stub+32,stub+40)
        cpu.mem_write(sp,struct.pack('<5I',end,hwnd,msg,wp,lp))
        cpu.reg_write(UC_X86_REG_ESP,sp)
        cpu.emu_start(manifest[name]['graphics']['GameWindow@16'],end,count=500)
        assert calls == [(j,hwnd,[msg,msg,0xfffffff0,7][j]) for j in path], (name,calls)
        assert cpu.reg_read(UC_X86_REG_ESP)==sp+20
        assert cpu.reg_read(UC_X86_REG_EAX)==100+path[0]
    print(name, 'window callback OK')
