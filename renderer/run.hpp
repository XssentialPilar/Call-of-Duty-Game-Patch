// CoDSP only. The original +speed and cl_run exclusively control aiming.
API void __fastcall RunInput(void* input){
    using namespace video;
    reinterpret_cast<void(__fastcall*)(void*)>(0x40a900)(input);
    bool active=value("cd_running") || value("cd_latched");
    int saved=value("cd_runBase");
    if(!active && !saved)return;
    if(!value("sv_running"))return;
    int speed=reinterpret_cast<Get>(CVGET)("g_speed","190",0)[8];
    if(!saved && active && speed>=3 && speed<=1000){
        put("cd_runBase",speed);
        put("g_speed",speed+2*speed/5);
    }else if(saved && !active){
        // Respect changes made by the mission while running.
        if(saved>=3 && saved<=1000 && speed==saved+2*saved/5)put("g_speed",saved);
        put("cd_runBase",0);
    }
}
