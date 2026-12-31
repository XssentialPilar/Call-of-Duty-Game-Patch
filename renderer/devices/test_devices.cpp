// Link the same private SDL implementation into this test process. It only
// admits SDL virtual devices, even if a physical controller is connected.
#define CODPAD_TEST
#include "controller.cpp"
#include <cstdio>
#include <cstdlib>

#define CHECK(e) do { if(!(e)) { std::fprintf(stderr,"devices:%d %s (%s)\n",__LINE__,#e,SDL_GetError()); std::exit(1); } } while(0)
namespace {
void abi() {
    wchar_t path[MAX_PATH]{};
    DWORD n=GetFullPathNameW(L"CoDGamepad.dll",MAX_PATH,path,nullptr);
    CHECK(n>0 && n<MAX_PATH);
    auto dll=LoadLibraryW(path);
    CHECK(dll);
    auto version=reinterpret_cast<decltype(&CodPadVersion)>(GetProcAddress(dll,"CodPadVersion"));
    auto read=reinterpret_cast<decltype(&CodPadRead)>(GetProcAddress(dll,"CodPadRead"));
    auto close=reinterpret_cast<decltype(&CodPadClose)>(GetProcAddress(dll,"CodPadClose"));
    CHECK(version && read && close && version()==0x43445001u);
    pad::Sample v{};
    unsigned page=1,id=2;
    CHECK(read(4,&v,&page,&id)==1167 && !page && !id && !v.serial);
    close();
    CHECK(FreeLibrary(dll));
}
struct Device {
    Uint16 vendor,product;
    const char* name;
};
constexpr Device models[]={
    {0x045e,0x028e,"360"},{0x045e,0x02d1,"One"},{0x045e,0x0b13,"Series"},
    {0x054c,0x0268,"DS3"},{0x054c,0x05c4,"DS4"},{0x054c,0x09cc,"DS4 V2"},
    {0x054c,0x0ce6,"DualSense"},{0x054c,0x0df2,"Edge"},
    {0x057e,0x2009,"Switch Pro"},{0x057e,0x200e,"Joy-Con Pair"},
    {0x057e,0x2069,"Switch 2 Pro"},{0x057e,0x2068,"Joy-Con 2 Pair"},
    {0x0079,0x1800,"Wii U Pro"},{0,0,"Wii U GamePad"},
    {0x28de,0x1205,"Steam Deck"},{0x28de,0x1102,"Steam Controller"},{0x28de,0x1302,"Triton"}
};
SDL_JoystickID attach(unsigned page) {
    const auto& model=models[page];
    SDL_VirtualJoystickDesc d{};
    d.version=sizeof d;
    d.type=SDL_JOYSTICK_TYPE_GAMEPAD;
    d.name=model.name;
    d.vendor_id=model.vendor;
    d.product_id=model.product;
    d.naxes=SDL_GAMEPAD_AXIS_COUNT;
    d.nbuttons=SDL_GAMEPAD_BUTTON_COUNT;
    const auto id=SDL_AttachVirtualJoystick(&d);
    CHECK(id && SDL_IsGamepad(id));
    return id;
}
pad::Sample read(unsigned slot,unsigned wantPage,unsigned wantId) {
    pad::Sample v{};
    unsigned page=33,instance=99;
    unsigned result=CodPadRead(slot,&v,&page,&instance);
    CHECK(result==(wantId?0u:1167u));
    CHECK(instance==wantId && page==wantPage);
    CHECK((v.serial!=0)==(wantId!=0));
    return v;
}
void run() {
    CHECK(CodPadVersion()==0x43445001 && !SDL_WasInit(SDL_INIT_GAMEPAD));
    read(5,0,0);
    CHECK(!SDL_WasInit(SDL_INIT_GAMEPAD));
    read(0,0,0);
    CHECK(SDL_WasInit(SDL_INIT_GAMEPAD));
    CHECK(!SDL_WasInit(SDL_INIT_VIDEO|SDL_INIT_AUDIO));
    for(int i=0;i<17;++i) {
        const auto& m=models[i];
        CHECK(devices::identify(m.vendor,m.product,SDL_GAMEPAD_TYPE_UNKNOWN,
              SDL_GAMEPAD_TYPE_STANDARD,m.name,nullptr).page==i);
    }
    constexpr unsigned pages[]={2,6,8,14};
    SDL_JoystickID ids[4]{};
    // Exercise the real discovery interval and a full set of simultaneous pads.
    for(int i=0;i<4;++i)ids[i]=attach(pages[i]);
    SDL_Delay(275);
    unsigned slots[4]={4,4,4,4};
    for(unsigned i=0;i<4;++i) {
        pad::Sample v{};
        unsigned page=0,id=0;
        CHECK(!CodPadRead(i,&v,&page,&id));
        for(int n=0;n<4;++n)if(id==ids[n]) {
            CHECK(page==pages[n] && slots[n]==4);
            slots[n]=i;
        }
    }
    for(auto slot:slots)CHECK(slot<4);
    for(int i=0;i<4;++i) {
        auto j=SDL_GetJoystickFromID(ids[i]);
        CHECK(j && SDL_SetJoystickVirtualButton(j,i,true));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_LEFTX,12345));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_LEFTY,-32768));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_RIGHTX,-24000));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_RIGHTY,32767));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_LEFT_TRIGGER,32767));
        CHECK(SDL_SetJoystickVirtualAxis(j,SDL_GAMEPAD_AXIS_RIGHT_TRIGGER,0));
    }
    SDL_Delay(3);
    for(int i=0;i<4;++i) {
        auto v=read(slots[i],pages[i],ids[i]);
        CHECK(v.buttons==(pad::A<<i) && v.lx==12345 && v.ly==32767);
        CHECK(v.rx==-24000 && v.ry==-32767 && v.lt==255 && (v.rt==127 || v.rt==128));
        CHECK(read(slots[i],pages[i],ids[i]).serial==v.serial);
    }
    CHECK(SDL_SetJoystickVirtualButton(SDL_GetJoystickFromID(ids[1]),SDL_GAMEPAD_BUTTON_TOUCHPAD,true));
    CHECK(SDL_SetJoystickVirtualButton(SDL_GetJoystickFromID(ids[3]),SDL_GAMEPAD_BUTTON_LEFT_PADDLE1,true));
    SDL_Delay(3);
    CHECK(read(slots[1],pages[1],ids[1]).buttons==(pad::B|pad::Back));
    CHECK(read(slots[3],pages[3],ids[3]).buttons==(pad::Y|pad::LS));
    CHECK(SDL_DetachVirtualJoystick(ids[1]));
    SDL_Delay(3);
    CHECK(!read(slots[1],0,0).buttons);
    for(int i:{0,2,3})read(slots[i],pages[i],ids[i]);
    const auto replacement=attach(7);
    SDL_Delay(275);
    CHECK(replacement!=ids[1] && !read(slots[1],7,replacement).buttons);
    for(int i:{0,2,3})CHECK(SDL_DetachVirtualJoystick(ids[i]));
    CHECK(SDL_DetachVirtualJoystick(replacement));
    SDL_Delay(3);
    for(unsigned i=0;i<4;++i)read(i,0,0);
    CodPadClose();
    CodPadClose();
    CHECK(!SDL_WasInit(SDL_INIT_GAMEPAD));
}
}

int main() {
    abi();
    run();
    run(); // verify all handles and the discovery timer survive a complete restart
    std::puts("CoDGamepad: 17 model mappings, four virtual pads, hotplug and restart passed.");
}
