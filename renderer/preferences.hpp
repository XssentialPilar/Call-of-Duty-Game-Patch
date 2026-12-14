// Included inside video. Keep the requested backend independent of the one
// Miles actually managed to initialize. Never save an unconfirmed selection.
static Str setting(Str name,int flags=0){
 return reinterpret_cast<Str>(reinterpret_cast<Get>(CVGET)(name,"",flags)[1]);
}
static bool equalText(Str a,Str b){
 while(*a && *a==*b){++a;++b;}
 return *a==*b;
}
static bool validProvider(Str name){
 return equalText(name,"Miles Fast 2D Positional Audio") ||
        equalText(name,"Creative Labs EAX (TM)") ||
        equalText(name,"Creative Labs EAX 2 (TM)") ||
        equalText(name,"Creative Labs EAX 3 (TM)");
}
static bool validRate(Str rate){
 return equalText(rate,"11") || equalText(rate,"22") || equalText(rate,"44");
}
static void restoreSound(){
 Str provider=setting("cd_provider",1),rate=setting("cd_rate",1);
 if(validProvider(provider))set("mss_3d_provider",provider);
 if(validRate(rate))set("mss_khz",rate);
}
static void soundOpen(){
 Str actual=setting("mss_3d_provider"),requested=setting("cd_provider",1);
 Str rate=setting("cd_rate",1);
 bool fallback=validProvider(requested) && !equalText(actual,requested);
 set("ui_mss_3d_provider",fallback?requested:actual);
 set("ui_mss_khz",validRate(rate)?rate:setting("mss_khz"));
 char backend[96];backend[0]='-';backend[1]='>';backend[2]=' ';
 int n=3;
 while(*actual && n<95)backend[n++]=*actual++;
 backend[n]=0;
 set("cd_backend",backend);
 set("cd_fallback",fallback?"1":"0");
}
static void keepSettings(){
 // Register live preferences for the engine's own per-edition config writer.
 // Do not archive ui_* drafts, gameplay state, or system measurements.
 static const Str keys[]={"mss_volume","mss_khz","mss_3d_provider","mss_bits","mss_stereo",
  "cg_subtitles","sensitivity","m_filter","m_pitch","cl_freelook","r_gamma",
  "r_swapInterval","r_lodbias","r_dynamiclight","r_dlightQuality","cg_marks",
  "cg_brass","cg_blood","cg_drawCrosshair","cg_drawStatus","r_nv_fogdist_mode"};
 for(unsigned i=0;i<sizeof(keys)/sizeof(keys[0]);++i){
  Str now=setting(keys[i]);
  if(*now)reinterpret_cast<Get>(CVGET)(keys[i],now,1);
 }
 // Even a binding-only change must schedule an archive flush on the next frame.
 put("cd_settings_revision",value("cd_settings_revision",1)?0:1);
}
static void soundApply(){
 Str provider=setting("ui_mss_3d_provider"),rate=setting("ui_mss_khz");
 if(validProvider(provider))set("cd_provider",provider);
 if(validRate(rate))set("cd_rate",rate);
 restoreSound();
 keepSettings();
}
static void forgetSettings(){
 set("cd_rate","");set("cd_provider","");set("cd_video_saved","0");
}
