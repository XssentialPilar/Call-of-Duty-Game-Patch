"""Per-build input addresses for the four original executables in ediciones.py."""
import struct
import prompt_formats
import pad_strings
import pad_tutorial
import pad_icons

# IN_Frame -> joystick poll, CL_CreateCmd -> CL_JoystickMove,
# cgame display key request, script getKeyBinding (campaign only).
sites = {
    "CoDSP.exe": ((0x450870,0x450af0),(0x40af99,0x40a900),(0x40323d,0x410a10),(0x44b22f,0x40d570)),
    "CoDMP.exe": ((0x466da0,0x467020),(0x40c299,0x40bc40),(0x4037c5,0x419f70)),
    "CoDUOSP.exe": ((0x452b30,0x452da0),(0x40be78,0x40b6f0),(0x40389b,0x411c20),(0x44d415,0x40e6a0)),
    "CoDUOMP.exe": ((0x469e50,0x46a0c0),(0x40c950,0x40c210),(0x403ce8,0x41b490))
}
# Cbuf_AddText, bindings, client yaw, frame duration, demo playback
state = {
    "CoDSP.exe": (0x4209d0,0x1423dc8,0x142f308,0x1439380,0),
    "CoDMP.exe": (0x42a090,0x14889a8,0x1493be4,0x15b8bbc,0x18ba6cc),
    "CoDUOSP.exe": (0x421ed0,0x48ca628,0x4837370,0x4842220,0),
    "CoDUOMP.exe": (0x42bc10,0x4e19b08,0x49637a0,0x4ad3e7c,0x4de960c)
}
# SEH text requests, all passing the current language and a zero fallback.
strings = {
    "CoDSP.exe": (0x14bd624,0x4a1300,(0x401974,0x49f071,0x49f0a3,0x49f1d0)),
    "CoDMP.exe": (0x18e2a2c,0x4b1590,(0x401e84,0x457e11,0x4af3a1,0x4af3d3,0x4af500)),
    "CoDUOSP.exe": (0x48ca4cc,0x4a5f60,(0x401ab0,0x4a3c51,0x4a3c83,0x4a3db0)),
    "CoDUOMP.exe": (0x4e19994,0x472a70,(0x401e80,0x45a812,0x470581,0x4705b3,0x4706e0))
}
adapters = ('PadFrame','@PadMove@4','PadKey','PadScript')

def definitions(header, edition, imports):
    from pathlib import Path
    prompt_formats.write_header(Path(header.name).with_name("prompt_formats.hpp"))
    pad_icons.header(Path(header.name).with_name("pad_banks.hpp"))
    pad_tutorial.header(Path(header.name).with_name("pad_tutorial.hpp"))
    pad_strings.header(Path(header.name).with_name("pad_strings.hpp"))
    constants = dict(zip(('CMD','BINDS','YAW','MSEC','DEMO'),state[edition]))
    constants['LANG'],constants['STRING'],_=strings[edition]
    constants['MODULE'] = imports[b'GetModuleFileNameA']
    constants['MP'] = int('MP' in edition)
    for key,(_,addr) in zip(('FRAME','MOVE','KEY','SCRIPT'),sites[edition]):
        constants['ORIG_'+key] = addr
    for key,api in zip(('SYSTEM','LOAD','PROC','FREE','TIME','FOREGROUND'),
                       (b'GetSystemDirectoryA',b'LoadLibraryA',b'GetProcAddress',
                        b'FreeLibrary',b'GetTickCount',b'GetForegroundWindow')):
        constants[key] = imports[api]
    for key,addr in constants.items():
        header.write(f'#define PAD_{key} {addr:#x}u\n')

def connect(edition, image, data, exports):
    for key,(call,target) in zip(adapters,sites[edition]):
        pos=image.get_offset_from_rva(call-image.OPTIONAL_HEADER.ImageBase)
        if data[pos:pos+5]!=b'\xe8'+struct.pack('<i',target-call-5):
            raise ValueError((edition,key,'Unexpected input callback'))
        struct.pack_into('<i',data,pos+1,exports[key]-call-5)

    _,lookup,locations=strings[edition]
    for call in locations:
        pos=image.get_offset_from_rva(call-image.OPTIONAL_HEADER.ImageBase)
        if (data[pos-4:pos-1]!=bytes.fromhex("6a 00 8b") or data[pos-1] not in (0xd0,0xd6)
            or data[pos:pos+5]!=bytes([232])+struct.pack('<i',lookup-call-5)
            or data[pos+5:pos+8]!=bytes.fromhex("83 c4 04")):
            raise ValueError((edition,call,"Unexpected localization callback"))
        struct.pack_into('<i',data,pos+1,exports['@PadText@8']-call-5)
