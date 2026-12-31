// Native system options. Rebuild the list on open, never while painting frames.
namespace video {
using Str=const char*;
using Set=void(__cdecl*)(Str,Str,int);
using Get=const int*(__cdecl*)(Str,Str,int);
using Command=void(__cdecl*)(Str,void(__cdecl*)());
static void set(Str k,Str v){reinterpret_cast<Set>(CVSET)(k,v,1);}
static int value(Str k,int flags=0){return reinterpret_cast<Get>(CVGET)(k,"0",flags)[8];}
#ifdef UI_VM
// Dispatch only within the game UI. No desktop input or system shortcuts.
static void uiEvent(int event,int first,int second){
 int vm=*reinterpret_cast<volatile int*>(UI_VM);
 if(!vm)return;
 asm volatile("pushl %3; pushl %2; pushl %1; movl %4, %%ecx; call *%%ecx; addl $12, %%esp"
    :"+a"(vm):"ir"(event),"ir"(first),"ir"(second),"i"(UI_DISPATCH):"memory","cc","ecx","edx");
}
#if BASE_SP
static bool runKey(int key);
#endif
static void unassign(){
 if(value("cd_hover")!=1)return;
 uiEvent(3,13,1);uiEvent(3,13,0);
 uiEvent(3,127,1);uiEvent(3,127,0);
}
API void __cdecl ControlKey(int event,int key,int down){
#if BASE_SP
 if(event==3 && down && runKey(key))return;
#endif
 if(event==3 && key==162 && down && value("cd_hover")==1){
  unassign();
  return;
 }
 uiEvent(event,key,down);
}
#endif
static char* number(char* p,int v){
 if(v>=10)p=number(p,v/10);
 *p++=char('0'+v%10);*p=0;return p;
}
static void put(Str k,int v){char buf[16];number(buf,v);set(k,buf);}
struct Mode{int w,h;};
static bool valid(Mode m){return m.w>=640&&m.h>=480&&m.w<=32768&&m.h<=32768&&m.w*m.h<=167772160;}
static Mode mode(int id){
 unsigned char dm[156];
 dm[36]=156;dm[37]=0;dm[38]=dm[39]=0;
 if(!(*reinterpret_cast<int(__stdcall**)(Str,int,void*)>(ENUMMODE))(nullptr,id,dm))return {0,0};
 return {*reinterpret_cast<int*>(dm+108),*reinterpret_cast<int*>(dm+112)};
}
static Mode desktop(){
 Mode d={value("cd_deskw"),value("cd_deskh")};
 return valid(d)?d:Mode{1024,768};
}
static void dimensions(Mode m){
 put("r_customwidth",m.w);put("r_customheight",m.h);
 char txt[24];char* p=number(txt,m.w/m.h);*p++='.';
 int rem=m.w%m.h;
 for(int i=0;i<8;i++){rem*=10;*p++=char('0'+rem/m.h);rem%=m.h;}
 *p=0;set("r_customaspect",txt);set("r_mode","-1");
}
static bool same(Mode a,Mode b){return a.w==b.w&&a.h==b.h;}
static bool ratio(Mode a,Mode b){
 int delta=a.w*b.h-a.h*b.w;
 return (delta<0?-delta:delta)<=a.h*b.w/800;
}
static void label(Str key,Mode m){
 char buf[32];char* q=number(buf,m.w);*q++=' ';*q++='x';*q++=' ';number(q,m.h);set(key,buf);
}
static Mode target(int group){
 if(group==1)return {4,3};
 if(group==2)return {16,9};
 if(group==3)return {16,10};
 return desktop();
}
static void list(){
 int group=value("cd_ratio"),pick=value("cd_pick"),page=value("cd_page");
 Mode modes[96];int n=0;
 Mode want=target(group),desk=desktop();
 auto add=[&](Mode m){
  if(!valid(m)||!ratio(m,want))return;
  int j=0;
  while(j<n&&modes[j].w>m.w)j++;
  if(j<n&&modes[j].w==m.w)return;
  if(j==96)return;
  if(n==96)--n;
  for(int k=n;k>j;k--)modes[k]=modes[k-1];
  modes[j]=m;n++;
 };
 add(desk);
 for(int j=0;j<2048;j++){auto m=mode(j);if(!m.w)break;add(m);}
 // Use the highest matching driver mode as the ceiling, even on a downscaled desktop.
 Mode limit=n?modes[0]:desk;
 const int widths[]={640,720,768,800,848,854,864,896,960,1024,1152,1200,1280,1360,1366,1400,1440,1536,1600,1680,1760,1792,1856,1920,2048,2160,2304,2400,2560,2880,3072,3200,3440,3600,3840,4096,4480,4800,5120,5760,6144,6400,7040,7680,8192,9600,10240,11520,12288,12800,14400,15360,16384};
 for(int w:widths){
  int h=(w*want.h+want.w/2)/want.w;
  if(w<=limit.w && h<=limit.h && !(h&1))add({w,h});
 }
 if(n==0){
  int w=desk.w,v=desk.h;
  if(w*want.h>v*want.w)w=v*want.w/want.h;else v=w*want.h/want.w;
  add({w,v});
 }
 if(!n){set("cd_ratio","0");modes[n++]=desk;}
 if(page<0||page>9||page*10>=n)page=0;
 put("cd_page",page);put("cd_pages",(n+9)/10);
 Mode chosen={value("cd_w"),value("cd_h")};
 int found=-1;
 for(int j=0;j<n;j++)if(same(modes[j],chosen))found=j;
 if(pick>=1&&pick<=10&&page*10+pick<=n)found=page*10+pick-1;
 if(found<0){
  found=0;
  while(found+1<n&&(modes[found].w>desk.w||modes[found].h>desk.h))found++;
  if(!group)for(int j=0;j<n;j++)if(same(modes[j],desk))found=j;
 }
 chosen=modes[found];put("cd_w",chosen.w);put("cd_h",chosen.h);
 label("cd_resolution",chosen);
 for(int j=0;j<10;j++){
  char key[]="cd_row0";key[6]+=j;
  if(page*10+j<n)label(key,modes[page*10+j]);else set(key,"");
  char show[]="cd_has0";show[6]+=j;put(show,page*10+j<n?1:0);
 }
 set("cd_pick","0");
}
static void next(){int p=value("cd_page");put("cd_page",p>=0&&p<9?p+1:0);list();}
static void changed(){set("cd_page","0");set("cd_w","0");set("cd_pick","0");list();}
static void open(){
 put("cd_ratio",value("cd_aspect",1));put("cd_w",value("cd_width",1));put("cd_h",value("cd_height",1));
 set("cd_pick","0");set("cd_page","0");list();
}
// Preserve independent settings across the engine's hardware defaults and autoexec.
static void options(bool save){
 static const Str keys[]={"r_picmip","r_picmip2","r_texturemode","r_texturebits","r_nv_fog_dist"};
 if(!save && value("cd_video_saved",1)!=1)return;
 for(int i=0;i<5;i++){
  char key[]="cd_opt0";key[6]+=i;
  char ui[32];ui[0]='u';ui[1]='i';ui[2]='_';char* dst=ui+3;for(Str p=keys[i];*p;)*dst++=*p++;*dst=0;
  auto get=reinterpret_cast<Get>(CVGET);
  Str v=reinterpret_cast<Str>(get(save?ui:key,"",save?0:1)[1]);
  if(v && *v){
   if(save)get(key,"",1);
   set(save?key:keys[i],v);
  }
 }
 if(save)set("cd_video_saved","1");
}
static void apply(){
 Mode m={value("cd_w"),value("cd_h")};if(!valid(m))return;
 put("cd_width",m.w);put("cd_height",m.h);put("cd_aspect",value("cd_ratio"));
 put("cd_full",value("ui_r_fullscreen")?1:0);
 dimensions(m);
 options(true);
}
#ifdef UI_VM
#include "preferences.hpp"
#if BASE_SP
#include "run_keys.hpp"
#endif
#endif
static void languages(){
 static const Str ids[]={"english","french","german","italian","spanish","british","russian","polish","korean","taiwanese","japanese","chinese","thai"};
 for(int i=0;i<13;i++){
  bool ok=true;
  for(int sub=0;sub<=EXPANSION;sub++){
   char pattern[96];char* q=pattern;
   for(Str p=sub?"uo\\localized_":"main\\localized_";*p;)*q++=*p++;
   for(Str p=ids[i];*p;)*q++=*p++;
   // Translation updates alone do not constitute an installed language.
   for(Str p=sub?"_pakuo00.pk3":"_pak0.pk3";*p;)*q++=*p++;
   *q=0;
   unsigned info[84];
   auto handle=(*reinterpret_cast<int(__stdcall**)(Str,void*)>(FINDPK))(pattern,info);
   if(handle==-1){ok=false;break;}
   (*reinterpret_cast<int(__stdcall**)(int)>(CLOSEPK))(handle);
   if((info[0]&16)||(!info[7]&&info[8]<22))ok=false;
  }
  char key[]="cd_lang00";number(key+7,i);put(key,ok?1:0);
 }
}
}
API void __cdecl DisplayStart(int arg){
 using namespace video;
 Mode desk=mode(-1);if(!valid(desk))desk={1024,768};
 put("cd_deskw",desk.w);put("cd_deskh",desk.h);
 int group=value("cd_aspect",1);
 if(group<0||group>3)put("cd_aspect",group=0);
 video::open();
 Mode selected={value("cd_w"),value("cd_h")};
 dimensions(selected);
 int full=reinterpret_cast<Get>(CVGET)("cd_full",value("r_fullscreen")?"1":"0",1)[8];
 set("r_fullscreen",full?"1":"0");
 options(false);
 set("r_ignorehwgamma","1");set("r_overBrightBits","0");set("r_colorbits","32");
 set("vid_xpos","0");set("vid_ypos","0");set("cg_letterbox","0");
 int pixels=selected.w*selected.h;
 if(desk.w*desk.h>pixels)pixels=desk.w*desk.h;
 int arena=128+32*((pixels+4194303)/4194304);
 if(arena>768)arena=768; // Keep room for assets and the GL driver in the 32-bit process.
 if(value("com_hunkMegs")<arena)put("com_hunkMegs",arena);
 auto cmd=reinterpret_cast<Command>(ADDCMD);
#ifdef UI_VM
#if BASE_SP
 initRunning(cmd);
#else
 set("cd_runLang","-1");
 cmd("cd_keys",+[](){});
#endif
 cmd("cd_unassign",unassign);
 cmd("cd_keep",keepSettings);cmd("cd_sound_open",soundOpen);
 cmd("cd_sound_apply",soundApply);cmd("cd_forget",forgetSettings);
 restoreSound();
 controller::initialize();
#if EXPANSION
 set("win_allowalttab","1");
#endif
#endif
 cmd("cd_open",video::open);cmd("cd_changed",changed);cmd("cd_list",list);cmd("cd_next",next);
 cmd("cd_apply",apply);cmd("cd_languages",languages);
 // Explicit command-line overrides retain priority over the recommended defaults.
 reinterpret_cast<void(__cdecl*)(int)>(STARTVARS)(arg);
 video::languages();
}
