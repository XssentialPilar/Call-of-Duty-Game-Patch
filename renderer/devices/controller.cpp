// All calls belong to the game input thread. Starting or stopping SDL under the
// loader lock would deadlock hotplug workers, so the host owns both operations.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <initializer_list>
#include <SDL3/SDL_hints.h>
#include <SDL3/SDL_init.h>
#include <SDL3/SDL_iostream.h>
#include <SDL3/SDL_timer.h>
#include "../../src/pad.hpp"
#include "models.hpp"

extern "C" IMAGE_DOS_HEADER __ImageBase;

namespace devices {
struct Port {
    SDL_Gamepad *handle;
    SDL_JoystickID id;
    PadModel model;
    pad::Sample last;
};
static Port ports[4]{};
static bool ready,failed;
static Uint64 nextScan,lastPoll;

static bool mappings() {
    auto self=reinterpret_cast<HMODULE>(&__ImageBase);
    auto r=FindResourceW(self,MAKEINTRESOURCEW(101),MAKEINTRESOURCEW(10));
    auto data=r?LoadResource(self,r):nullptr;
    if(!data)return false;
    auto io=SDL_IOFromConstMem(LockResource(data),SizeofResource(self,r));
    return io && SDL_AddGamepadMappingsFromIO(io,true)>=0;
}

static bool init() {
    // Keep SDL's standard physical layout. Nintendo South is B and East is A.
    SDL_SetHint("SDL_GAMECONTROLLER_USE_BUTTON_LABELS","0");
    for(auto key : {
        SDL_HINT_JOYSTICK_THREAD,SDL_HINT_JOYSTICK_RAWINPUT_CORRELATE_XINPUT,
        SDL_HINT_JOYSTICK_HIDAPI_JOY_CONS,SDL_HINT_JOYSTICK_HIDAPI_SWITCH,
        SDL_HINT_JOYSTICK_HIDAPI_SWITCH2,SDL_HINT_JOYSTICK_HIDAPI_COMBINE_JOY_CONS,
        SDL_HINT_JOYSTICK_HIDAPI_WII,SDL_HINT_JOYSTICK_HIDAPI_STEAM,
        SDL_HINT_JOYSTICK_HIDAPI_STEAMDECK,SDL_HINT_JOYSTICK_HIDAPI_STEAM_HORI,
        SDL_HINT_JOYSTICK_HIDAPI_PS3,SDL_HINT_JOYSTICK_HIDAPI_PS3_SIXAXIS_DRIVER,
        SDL_HINT_JOYSTICK_HIDAPI_PS4,SDL_HINT_JOYSTICK_HIDAPI_PS5,
        SDL_HINT_JOYSTICK_ENHANCED_REPORTS
    }) SDL_SetHint(key,"1");
    if(!SDL_InitSubSystem(SDL_INIT_GAMEPAD) || !mappings()) {
        SDL_Quit();
        failed=true;
        return false;
    }
    SDL_SetJoystickEventsEnabled(false);
    SDL_SetGamepadEventsEnabled(false);
    ready=true;
    return true;
}

static void attach(SDL_JoystickID id) {
#ifdef CODPAD_TEST
    if(!SDL_IsJoystickVirtual(id))return;
#endif
    Port *hole=nullptr;
    for(auto& p:ports) {
        if(p.id==id)return;
        if(!p.handle && !hole)hole=&p;
    }
    if(!hole)return;
    auto h=SDL_OpenGamepad(id);
    if(!h)return;
    auto j=SDL_GetGamepadJoystick(h);
    const auto model=identify(SDL_GetGamepadVendor(h),SDL_GetGamepadProduct(h),
        SDL_GetRealGamepadType(h),SDL_GetGamepadType(h),j?SDL_GetJoystickName(j):nullptr,
        SDL_GetGamepadName(h),SDL_GetGamepadSteamHandle(h)!=0);
    *hole={h,id,model,{}};
}

static void update() {
    // One update per millisecond across all four reads. SDL_UpdateGamepads
    // detects hotplug without pumping or consuming the game's window messages.
    const auto now=SDL_GetTicks();
    if(lastPoll==now+1)return;
    lastPoll=now+1;
    SDL_UpdateGamepads();
    bool room=false;
    for(auto& p:ports) {
        if(p.handle && !SDL_GamepadConnected(p.handle)) {
            SDL_CloseGamepad(p.handle);
            p={};
            nextScan=0;
        }
        if(!p.handle)room=true;
    }
    if(!room || now<nextScan)return;
    nextScan=now+250;
    int count=0;
    auto ids=SDL_GetGamepads(&count);
    if(ids) {
        for(int i=0;i<count;++i)attach(ids[i]);
        SDL_free(ids);
    }
}

static pad::Sample read(Port& port) {
    using namespace pad;
    auto h=port.handle;
    Sample v{};
    static constexpr unsigned short masks[]={A,B,X,Y,Back,0,Start,LS,RS,LB,RB,Up,Down,Left,Right};
    static_assert(SDL_GAMEPAD_BUTTON_SOUTH==0 && SDL_GAMEPAD_BUTTON_DPAD_RIGHT==14);
    for(int i=0;i<15;++i)
        if(masks[i] && SDL_GetGamepadButton(h,SDL_GamepadButton(i)))v.buttons|=masks[i];
    const auto f=port.model.family;
    if((f==DS4 || f==DualSense) && SDL_GetGamepadButton(h,SDL_GAMEPAD_BUTTON_TOUCHPAD))
        v.buttons|=Back;
    if(f==SteamDeck || f==SteamController2) {
        if(SDL_GetGamepadButton(h,SDL_GAMEPAD_BUTTON_TOUCHPAD))v.buttons|=LS;
        if(SDL_GetGamepadButton(h,SDL_GAMEPAD_BUTTON_MISC2))v.buttons|=RS;
    }
    constexpr SDL_GamepadButton paddles[]={
        SDL_GAMEPAD_BUTTON_LEFT_PADDLE1,SDL_GAMEPAD_BUTTON_RIGHT_PADDLE1,
        SDL_GAMEPAD_BUTTON_LEFT_PADDLE2,SDL_GAMEPAD_BUTTON_RIGHT_PADDLE2
    };
    constexpr unsigned short aliases[]={LS,RS,A,B};
    const int rear=f==SteamDeck || f==SteamController2 || f==JoyCon || f==JoyCon2 ? 4 :
                   f==SwitchPro2 || f==SteamController ? 2 : 0;
    for(int i=0;i<rear;++i)if(SDL_GetGamepadButton(h,paddles[i]))v.buttons|=aliases[i];
    auto invert=[](int y){return static_cast<short>(y==-32768?32767:-y);};
    auto trigger=[](int x){return static_cast<unsigned char>(x>0?(x*255+16383)/32767:0);};
    v.lx=SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_LEFTX);
    v.ly=invert(SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_LEFTY));
    v.rx=SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_RIGHTX);
    v.ry=invert(SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_RIGHTY));
    v.lt=trigger(SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_LEFT_TRIGGER));
    v.rt=trigger(SDL_GetGamepadAxis(h,SDL_GAMEPAD_AXIS_RIGHT_TRIGGER));
    v.serial=port.last.serial;
    if(!v.serial || std::memcmp(&v,&port.last,sizeof v))++v.serial;
    port.last=v;
    return v;
}
}

extern "C" __declspec(dllexport) unsigned __cdecl CodPadVersion() { return 0x43445001u; }

extern "C" __declspec(dllexport) unsigned __cdecl CodPadRead(
        unsigned slot,pad::Sample *v,unsigned *page,unsigned *instance) {
    using namespace devices;
    if(v)*v={};
    if(page)*page=0;
    if(instance)*instance=0;
    if(slot>=4 || !v || !page || !instance)return ERROR_DEVICE_NOT_CONNECTED;
    if(failed || (!ready && !init()))return 0xffffffffu;
    update();
    auto& p=ports[slot];
    if(!p.handle)return ERROR_DEVICE_NOT_CONNECTED;
    *v=devices::read(p);
    *page=p.model.page;
    *instance=p.id;
    return ERROR_SUCCESS;
}

extern "C" __declspec(dllexport) void __cdecl CodPadClose() {
    using namespace devices;
    for(auto& p:ports) {
        if(p.handle)SDL_CloseGamepad(p.handle);
        p={};
    }
    if(ready)SDL_Quit();
    ready=failed=false;
    nextScan=lastPoll=0;
}
