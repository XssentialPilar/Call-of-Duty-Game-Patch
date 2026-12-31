// Called only from the four clients' existing input / binding callbacks.
#include "../src/pad_prompt.hpp"
namespace controller {
#include "pad_strings.hpp"
using namespace pad;
using namespace video;
using Read=U(__stdcall*)(U,Sample*);
using ReadDevices=U(__cdecl*)(U,Sample*,U*,U*);
using CloseDevices=void(__cdecl*)();
struct Device {
 ReadDevices readDevices;
 CloseDevices closeDevices;
 U model,detected,instance[4];
 State state;
 Settings settings;
 Read read;
 Discovery ports;
 U last,probed,slot,selected,window,language,mouse;
 Handoff alternate;
 PromptInput intent;
 bool initialized,active,focusLost,usingPad,loaded;
 const int *options[8],*page,*row,*legacy;
 char labels[prompt::Total][prompt::TagSize+1],longUse[48];
};
static Device device;
// A controller reported as keyboard/mouse by a remapper cannot be inferred
// from those events. The optional icon preference never synthesizes input.
static bool padPrompts(){
 if(!device.initialized)return false;
 int preference=device.options[0][8];
 return preference==2||(preference==1&&device.usingPad);
}
static int bounded(int n,int lo,int hi,int fallback){return n>=lo&&n<=hi?n:fallback;}
static const Str keys[]={"cd_pad","cd_padSlot","cd_padHud","cd_padLayout",
                          "cd_padSticks","cd_padLook","cd_padInvert","cd_padDead"};
static void initialize(){
 static const Str values[]={"1","0","0","0","0","5","0","20"};
 for(unsigned i=0;i<8;i++)device.options[i]=reinterpret_cast<Get>(CVGET)(keys[i],values[i],1);
 auto get=reinterpret_cast<Get>(CVGET);
 device.page=get("cd_padPage","0",0);
 device.row=get("cd_padRow","0",0);
 device.legacy=get("in_joystick","0",0);
 device.initialized=true;
}
static Read load(){
 // Resolve only the system library. Do not search the working directory.
 char path[300];
 U n=(*reinterpret_cast<U(__stdcall**)(char*,U)>(PAD_SYSTEM))(path,260);
 if(!n||n>=260)return nullptr;
 path[n++]='\\';
 static const Str dll[]={"xinput1_4.dll","xinput1_3.dll","xinput9_1_0.dll"};
 for(auto file:dll){
  char* p=path+n;
  while((*p++=*file++)){}
  auto lib=(*reinterpret_cast<void*(__stdcall**)(Str)>(PAD_LOAD))(path);
  if(!lib)continue;
  auto read=(*reinterpret_cast<Read(__stdcall**)(void*,Str)>(PAD_PROC))(lib,"XInputGetState");
  if(read)return read;
  (*reinterpret_cast<int(__stdcall**)(void*)>(PAD_FREE))(lib);
 }
 return nullptr;
}
static void loadDevices(){
 // Resolve the private x86 provider relative to the client, even when
 // launched through a shortcut with a different working directory.
 auto& d=device;
 char path[300];
 U n=(*reinterpret_cast<U(__stdcall**)(void*,char*,U)>(PAD_MODULE))(nullptr,path,260);
 if(!n||n>=260)return;
 while(n&&path[n-1]!='\\'&&path[n-1]!='/')--n;
 if(!n)return;
 for(char c:"CoDGamepad.dll")path[n++]=c;
 auto lib=(*reinterpret_cast<void*(__stdcall**)(Str)>(PAD_LOAD))(path);
 if(!lib)return;
 auto get=*reinterpret_cast<void*(__stdcall**)(void*,Str)>(PAD_PROC);
 auto version=reinterpret_cast<U(__cdecl*)()>(get(lib,"CodPadVersion"));
 auto read=reinterpret_cast<ReadDevices>(get(lib,"CodPadRead"));
 auto close=reinterpret_cast<CloseDevices>(get(lib,"CodPadClose"));
 if(version&&read&&close&&version()==0x43445001u){
  d.readDevices=read;d.closeDevices=close;
 }else (*reinterpret_cast<int(__stdcall**)(void*)>(PAD_FREE))(lib);
}
static Str hint(Str cmd);
static void messages(U hwnd,U msg,U key,U position){
 auto& d=device;
 if(msg==6){
  d.active=(key&0xffff)!=0&&!(key>>16);
  d.window=hwnd;
  if(!d.active)d.focusLost=true;
 }
 if(msg==8||msg==2){d.focusLost=true;d.active=false;}
 if(msg==2&&d.closeDevices&&(!d.window||hwnd==d.window)){
  d.closeDevices();d.slot=0;d.ports.clear();d.detected=0;d.usingPad=false;
 }
 if(msg==7){d.active=true;d.window=hwnd;}
 // Ignore duplicate position messages and the engine's recenter in play.
 if(msg==0x200&&d.mouse!=position){
  d.mouse=position;
  if(d.state.context==Menu)d.usingPad=false;
 }
 // Ignore unbound letters and keys assigned to screenshots or other
 // utility commands. Use the engine's own case-folded gameplay bindings.
 if(msg==0x100&&d.usingPad&&d.state.context==Play&&
    ((key>='A'&&key<='Z')||(key>='0'&&key<='9')||key==32||key==9)){
  auto binds=reinterpret_cast<Str*>(PAD_BINDS);
  if(!hint(binds[3*(key>='A'?key+32:key)])&&!hint(binds[3*key]))return;
 }
 d.intent.message(msg,key,position,d.state.context,d.usingPad);
}
static void queue(Str line){
 asm volatile("call *%1":"+a"(line):"r"(PAD_CMD):"ecx","edx","cc","memory");
}
struct Output {
 int stance(){return value("cl_stance");}
 void game(int action,bool down){
  if(action==Pause){if(down)uiEvent(7,2,0);return;}
  Str cmd=pad::binding(action,device.settings).command;
  if(!cmd||(!down&&*cmd!='+'))return;
  // A separate identifier for each held command lets keyboard and pad
  // release independently. Do not rewrite binds or generate desktop input.
  char line[64];char* p=line;
  for(Str t=cmd;*t;t++)*p++=*t;
  if(*cmd=='+'){
   if(!down)line[0]='-';
   *p++=' ';p=number(p,300+action);
  }
  *p++='\n';*p=0;queue(line);
 }
 void cursor(int dx,int dy){uiEvent(4,dx,dy);}
 void key(int key){
  // Escape also cancels the special CoDSP running key capture.
#if BASE_SP
  if(value("cd_capture")){if(key==27)runKey(27);return;}
#endif
  // MP rechecks hit-testing on every key event. Position the native
  // virtual cursor on the selected row for both arrow and click handling.
  int page=device.page[8];
  if(page>=1&&page<=3&&(key==154||key==155||key==9||key==206||key==205)){
   int row=bounded(device.row[8],0,10,0);
   bool up=key==154||key==206;
   int first=page==1?1:9;
   row=up?(row<=first?10:row-1):(row>=10||row<first?first:row+1);
   int y=row<=8?128+(row-1)*25+(row>=5?10:0):row==9?(page==1?360:123):(page==1?383:385);
   int x=row==9&&page!=1?(page==2?273:96):180;
   uiEvent(4,-800,-600);uiEvent(4,x,y);
   return;
  }
  if(page==1&&(key==156||key==157)){
   unsigned row=unsigned(device.row[8])-1;
   if(row<8){
    static constexpr int low[]={0,0,0,0,0,1,0,10},high[]={2,4,17,2,1,10,1,30};
    int step=row==7?5:1;
    int n=bounded(device.options[row][8],low[row],high[row],low[row]);
    n+=key==156?-step:step;
    put(keys[row],n>high[row]?low[row]:n<low[row]?high[row]:n);
    return;
   }
  }
  uiEvent(3,key,1);uiEvent(3,key,0);
 }
};
static char* append(char* p,Str text){while(*text)*p++=*text++;*p=0;return p;}
static void captions(U language){
 auto& d=device;
 for(int i=0;i<prompt::Total;i++)prompt::tag(d.labels[i],i);
 char* p=append(d.longUse,d.labels[Use]);
 p=append(p," (");p=append(p,gestures[language][1]);append(p,")");
 set("cd_padTap",gestures[language][0]);
 set("cd_padHold",gestures[language][1]);
#if !PAD_MP
 set("cd_padSelect",navigation[language][0]);
 set("cd_padBack",navigation[language][1]);
#endif
}
static void refresh(Output& sink){
 auto& d=device;
 U slot=bounded(d.options[1][8],0,4,0);
 if(slot!=d.selected)d.detected=0;
 U model=artwork(d.options[2][8],d.detected);
 Settings s={bounded(d.options[3][8],0,2,0),playstation(model)?2:1,
             d.options[4][8]==1,bounded(d.options[5][8],1,10,5),
             d.options[6][8]==1,bounded(d.options[7][8],10,30,20),EXPANSION,PAD_MP};
 const bool changed=d.settings.layout!=s.layout||!d.settings.dead;
 if(changed||slot!=d.selected||s.swap!=d.settings.swap){
  d.state.reset(sink);
  if(slot!=d.selected||!d.settings.dead){
   d.intent.reset();d.usingPad=false;d.slot=0;d.ports.clear();d.probed-=1000;
  }
 }
 auto lang=*reinterpret_cast<const int**>(PAD_LANG);
 const U language=lang&&unsigned(lang[8])<13?lang[8]:0;
 if(changed||model!=d.model||d.language!=language||d.settings.swap!=s.swap){
  d.model=model;captions(language);
 }
 d.selected=slot;d.settings=s;d.language=language;
 if(changed)put("cd_padSkin",s.layout);
}
static Context context(){
 U catcher=*reinterpret_cast<volatile U*>(CLIENT_STATE+4);
 if(catcher&1)return Inactive;
 if((catcher&2)&&*reinterpret_cast<volatile U*>(UI_VM))return Menu;
 if(catcher||*reinterpret_cast<volatile U*>(CLIENT_STATE)!=(PAD_MP?6u:2u))return Inactive;
#if PAD_MP
 if(*reinterpret_cast<volatile U*>(PAD_DEMO))return Inactive;
#endif
 return Play;
}
// A working SDL provider owns all slots. Never duplicate an idle or
// disconnected pad through XInput. A provider failure re-arms at neutral.
static bool sample(U port,Sample& v,U& model,U& id){
 auto& d=device;
 if(d.readDevices){
  U result=d.readDevices(port,&v,&model,&id);
  if(result!=~0u)return result==0&&id!=0&&model<Models;
  d.closeDevices();d.readDevices=nullptr;d.closeDevices=nullptr;
  d.read=load();d.ports.clear();d.probed-=1000;
  return false;
 }
 model=0;id=port+1;
 return d.read&&!d.read(port,&v);
}
static void poll(){
 auto& d=device;Output sink;
 if(!d.initialized)return;
 refresh(sink);
 if(d.focusLost){
  d.state.reset(sink);d.intent.reset();d.focusLost=false;d.probed-=1000;
  d.ports.ready=d.alternate.ready=0;
 }
 // Explicitly configured legacy WinMM keeps priority, avoiding two events.
 if(d.legacy[8]||!d.options[0][8]||!d.active||
    (*reinterpret_cast<U(__stdcall**)()>(PAD_FOREGROUND))()!=d.window){
  // Release commands immediately but keep the last device across an
  // overlay. On return the same instance must still exist and rearm.
  d.state.reset(sink);d.intent.reset();
  if(d.legacy[8]||!d.options[0][8]){d.usingPad=false;d.slot=0;d.ports.clear();}
  return;
 }
 if(!d.loaded){loadDevices();if(!d.readDevices)d.read=load();d.loaded=true;}
 if(!d.readDevices&&!d.read)return;
 const U now=(*reinterpret_cast<U(__stdcall**)()>(PAD_TIME))();
 U elapsed=now-d.last;d.last=now;
 bool scan=now-d.probed>=750;
 if(scan)d.probed=now;
 Sample v;U page=0,id=0;
 if(d.slot){
  if(!sample(d.slot-1,v,page,id)||id!=d.instance[d.slot-1]){
   d.probed-=1000;d.detected=0;
   d.state.reset(sink);d.intent.reset();d.usingPad=false;d.slot=0;d.ports.clear();return;
  }
  if(!d.selected){
   // Do not lose a pending L1 tap, reload pulse, or release on the old pad.
   const bool idle=d.state.armed&&!d.state.prev&&!d.state.held&&neutral(v,d.settings.dead);
   for(U i=0;i<4;i++){
    U bit=1u<<i;
    if(i+1==d.slot||(!scan&&!(d.ports.present&bit)))continue;
    Sample other;U model,instance;
    if(!sample(i,other,model,instance)){
     d.ports.forget(bit);d.alternate.ready&=~bit;continue;
    }
    if(instance!=d.instance[i]){
     d.instance[i]=instance;d.alternate.ready&=~bit;
    }
    d.ports.present|=bit;
    if(!d.alternate.accept(i,other,d.settings.dead,idle))continue;
    d.state.reset(sink);
    d.state.context=context();d.state.armed=d.state.context!=Inactive;
    v=other;page=model;d.slot=i+1;d.usingPad=true;d.alternate.ready=0;
    break;
   }
  }
 }else{
  d.alternate.ready=0;
  // In automatic mode idle ports do not claim ownership. Remember neutral
  // samples so the first deliberate press survives automatic selection.
  bool found=false;
  for(U i=0;i<4;i++){
   if(d.selected&&d.selected!=i+1)continue;
   U bit=1u<<i;
   if(!scan&&!(d.ports.present&bit))continue;
   if(!sample(i,v,page,id)){d.ports.forget(bit);continue;}
   const bool replaced=d.instance[i]!=id;d.instance[i]=id;
   if(!found){d.detected=page;found=true;}
   if(!d.ports.claim(bit,replaced,neutral(v,d.settings.dead)))continue;
   d.slot=i+1;d.usingPad=true;d.state.context=context();d.state.armed=d.state.context!=Inactive;break;
  }
  if(!d.slot){
   if(!found)d.detected=0;
   if(d.model!=artwork(d.options[2][8],d.detected))refresh(sink);
   return;
  }
 }
 d.detected=page;
 if(d.model!=artwork(d.options[2][8],page))refresh(sink);
 auto mode=context();
 // Limit cursor movement after a hitch, but measure real time for holds.
 if(mode==Menu&&elapsed>50)elapsed=50;
 bool input=d.state.step(v,mode,elapsed,d.settings,sink);
 d.intent.frame(input||d.state.prev,elapsed,d.usingPad);
}
static bool sameCommand(Str a,Str b){
 while(*a&&(*a==*b||((*a|32)==(*b|32)&&(*a|32)>='a'&&(*a|32)<='z'))){a++;b++;}
 return *a==*b;
}
static Str hint(Str cmd){
 auto& d=device;
 if(!cmd||!*cmd)return nullptr;
 if(sameCommand(cmd,"gocrouch"))return d.labels[Crouch];
 if(sameCommand(cmd,"toggleprone")||sameCommand(cmd,"goprone")||sameCommand(cmd,"+prone"))return d.labels[Prone];
 if(sameCommand(cmd,"+activate"))return d.labels[Use];
 for(int i=0;i<Count;i++){
  Str a=pad::binding(i,d.settings).command;
  if(a&&sameCommand(cmd,a))return d.labels[i];
 }
 if(sameCommand(cmd,"toggle cl_run"))return d.labels[Aim];
 static const Str walk[]={"+forward","+back","+moveleft","+moveright"};
 for(int i=0;i<4;i++)if(sameCommand(cmd,walk[i]))return d.labels[prompt::Forward+i];
 return nullptr;
}
}
namespace controller { static void updateCaption(); }
API void __cdecl PadFrame(){
 reinterpret_cast<void(__cdecl*)()>(PAD_ORIG_FRAME)();
 controller::poll();
 controller::updateCaption();
}
API void __fastcall PadMove(void* input){
#if BASE_SP
 RunInput(input);
#else
 reinterpret_cast<void(__fastcall*)(void*)>(PAD_ORIG_MOVE)(input);
#endif
 auto& d=controller::device;
 if(!input||!d.state.armed||controller::context()!=pad::Play||d.focusLost)return;
 pad::motion(d.state,d.settings,*reinterpret_cast<int*>(PAD_MSEC),static_cast<signed char*>(input),
             *reinterpret_cast<float*>(PAD_YAW-4),*reinterpret_cast<float*>(PAD_YAW));
}
// Both VMs pass the key in EAX, destination in EBX and its size in ESI.
// Only override the cgame call. UI key capture always shows real keyboard keys.
extern "C" __attribute__((used)) int PadHint(int key,char* out,int size){
 if(!controller::padPrompts()||key<0||key>255||!out||size<=pad::prompt::TagSize)return 0;
 auto label=controller::hint(reinterpret_cast<video::Str*>(PAD_BINDS)[3*key]);
 if(!label)return 0;
 int i=0;while(i<size-1&&label[i]){out[i]=label[i];i++;}out[i]=0;
 return 1;
}
API __attribute__((naked)) void __cdecl PadKey(){
 asm volatile("pushl %%eax; pushl %%esi; pushl %%ebx; pushl %%eax; call _PadHint; addl $12, %%esp;"
              "testl %%eax,%%eax; popl %%eax; jnz 1f; movl %0,%%edx; jmp *%%edx; 1: ret"::"i"(PAD_ORIG_KEY));
}
#if !PAD_MP
extern "C" __attribute__((used)) int CampaignHint(video::Str cmd,video::Str* first,video::Str* second){
#if BASE_SP
 // Let training choose togglecrouch (including its second-press hint)
 // and hold-to-aim instead of claiming PC-only shortcuts.
 if(controller::padPrompts()&&cmd&&first&&second&&
    (controller::sameCommand(cmd,"toggle cl_run")||controller::sameCommand(cmd,"gocrouch"))){
  *first=*second="";return -1;
 }
#endif
 auto& d=controller::device;
 if(!first||!second||!cmd||!d.initialized||!d.options[0][8])return 0;
 auto label=controller::hint(cmd);
 if(!controller::padPrompts()){
  // keyHintPrint stores key1 before any device is necessarily attached.
  // Preserve the script's bound/unbound branch and the actual PC command.
  // The line can now follow a controller connected long after this call.
  for(int a=pad::prompt::GoCrouch;a<pad::prompt::Total;a++)
   if(controller::sameCommand(cmd,pad::prompt::alias(a))){label=d.labels[a];break;}
  if(!label)return 0;
  auto binds=reinterpret_cast<video::Str*>(PAD_BINDS);
  int i=0;
  for(;i<256;i++)if(binds[3*i]&&controller::sameCommand(cmd,binds[3*i]))break;
  if(i==256)return 0;
 }
 if(!label||!*label)return 0;
 *first=label;*second="";return 1;
}
// Script getKeyBinding passes key1 in EDX, key2 in ECX, command on stack.
API __attribute__((naked)) void __cdecl PadScript(){
 asm volatile("pushl %%ecx; pushl %%edx; pushl 12(%%esp); call _CampaignHint; addl $4,%%esp;"
              "popl %%edx; popl %%ecx; testl %%eax,%%eax; jg 1f; jz 2f; xorl %%eax,%%eax; ret; 2: movl %0,%%eax; jmp *%%eax; 1: ret"::"i"(PAD_ORIG_SCRIPT));
}
#endif

#include "prompt_formats.hpp"
#include "pad_tutorial.hpp"
namespace controller {
static Str tutorial(int lang,Str key){
 unsigned slot=0;
 auto line=pad_tutorial::lookup(lang,key,&slot);
 if(!line||slot>=pad_tutorial::dynamicCount)return line;
 struct Token {Str name;int action;};
 static constexpr Token tokens[]={
  {"{LOOK}",prompt::Look},{"{MOVE}",prompt::Move},{"{PREV}",Prev},
  {"{NEXT}",NextShoulder},{"{CYCLE}",Next},{"{USE}",Use},{"{FIRE}",Attack},{"{TOGGLE}",prompt::ToggleOnly}
 };
 static char storage[pad_tutorial::dynamicCount][128];
 auto start=storage[slot],out=start;
 for(auto p=line;*p;){
  if(out>=start+127)return nullptr;
  if(*p=='{'){
   bool found=false;
   for(auto& t:tokens)if(prompt_formats::starts(p,t.name)){
    if(out-start>=128-prompt::TagSize)return nullptr;
    const bool climb=t.action==prompt::Move&&prompt_formats::matches(key,"TRAINING_CLIMBLADDER");
    out=append(out,device.labels[climb?int(prompt::Forward):t.action]);
    for(auto q=t.name;*q;q++)++p;
    found=true;break;
   }
   if(!found)return nullptr;
  }else *out++=*p++;
 }
 *out=0;return start;
}
static Str instruction(int lang,Str key){
 if(unsigned(lang)>=13||!padPrompts())return nullptr;
 struct Instruction {Str key;int line,action;};
 static constexpr Instruction list[]={
  {"MENU_CLICK_TO_START_THE_MISSION",0,Jump},{"MPMENU_CLICK_TO_CONTINUE",1,Jump},
  {"SCRIPT_FIRE_TO_SKIP",2,Attack},{"GMI_SCRIPT_FIRE_TO_SKIP",2,Attack},
  {"MPSCRIPT_PRESS_ATTACK_TO_SKIP",2,Attack},{"MPSCRIPT_PRESS_USE_TO_SKIP",2,Use},
  {"MPSCRIPT_PRESS_ACTIVATE_TO_RESPAWN",3,Use},{"MPSCRIPT_PRESS_ACTIVATE_TO_SKIP",2,Use},
  {"HQ_PRESS_ACTIVATE_TO_SKIP",2,Use},{"MPSCRIPT_PRESS_ATTACK_TO_RESPAWN",3,Attack},{"MPSCRIPT_PRESS_USE_TO_RESPAWN",3,Use}
 };
 static char lines[sizeof(list)/sizeof(*list)][128];
 for(unsigned i=0;i<sizeof(list)/sizeof(*list);i++){
  auto& e=list[i];
  if(!prompt_formats::matches(key,e.key))continue;
  char* q=lines[i];
  // Menu accept is always the physical south button, even for left-handed layouts.
  Str button=e.line<2?device.labels[Jump]:device.labels[e.action];
  Str text=e.action==Use?gestures[lang][e.line]:instructions[lang][e.line];
  for(Str p=text;*p;p++){
   if(*p=='%'){for(Str b=button;*b;b++)*q++=*b;}
   else *q++=*p;
  }
  *q=0;return lines[i];
 }
 return nullptr;
}
// Native MP token expansion consults the keyboard bindings and may find
// zero or two matches. Resolve only actual activation tokens for the pad.
static Str actions(Str key,Str value,int lang){
 using namespace prompt_formats;
 if(!padPrompts()||!value)return value;
 struct Edit {Str token;int action;};
 Edit first={"[{+ACTIVATE}]",Use},second={nullptr,0};
 const bool spanish=lang==4;
 unsigned slot=0;
 if(matches(key,"GMI_SICILY1_GET_ON_BIKE")){
  slot=1;first.token=spanish?"[USAR]":"[USE]";
 }else if(matches(key,"GMI_MP_TANK_ACTIVATE_HELP")){
  slot=2;first={spanish?"SALTAR":"JUMP",Jump};second={spanish?"ACTIVAR":"ACTIVATE",Use};
 }else if(!matches(key,"RE_PRESS_TO_PICKUP")){
  for(const auto& rule:rules){
   if(matches(key,rule.key)){slot=3+unsigned(&rule-rules);break;}
  }
  if(!slot)return value;
 }
 // Give simultaneous UI lookups distinct buffers. Keep unknown and oversized
 // substitutions untouched, and never alter user-defined keys or chat.
 static char storage[3+sizeof(rules)/sizeof(*rules)][1024];
 char* start=storage[slot];char* out=start;
 int count=0;
 Str p=value;
 bool explicitHold=false;
 if(first.action==Use){
  if(spanish&&starts(p,"PULSA ")){
   out=append(out,"Mant\351n ");p+=6;explicitHold=true;
  }else if((lang==0||lang==5)&&starts(p,"PRESS ")){
   out=append(out,"Hold ");p+=6;explicitHold=true;
  }
 }
 for(;*p;){
  if(out-start>=973)return value;
  if(count<2&&first.token&&starts(p,first.token)){
   out=append(out,first.action==Use&&!explicitHold?device.longUse:device.labels[first.action]);
   for(Str t=first.token;*t;t++)++p;
   first=second;second.token=nullptr;count++;
  }else *out++=*p++;
 }
 if(!count||first.token)return value;
 *out=0;return start;
}
static void updateCaption(){
 static int previous;
 auto language=*reinterpret_cast<const int**>(PAD_LANG);
 if(!device.initialized||!language)return;
 const int lang=language[8];
 const int state=(padPrompts()&&unsigned(lang)<13)?2+lang:1;
#if !PAD_MP
 // The map and film can change without a language or input change. Only
 // the standard victory page has room for the prompt beside Next Level.
 static int previousVictory;
 bool victory=state>1&&device.state.context==Menu&&!sameCommand(setting("mapname"),"credits");
#if EXPANSION
 victory=victory&&equalText(setting("cl_movieplaying"),"0")&&sameCommand(setting("cg_victoryscreen_menu"),"off");
#endif
 if(previousVictory!=1+int(victory)){
  previousVictory=1+int(victory);
  put("cd_padVictory",victory);
 }
#endif
 if(previous==state)return;
 previous=state;
 if(state>1)set("cd_padAccept",verbs[lang][PAD_MP]);
 put("cd_padActive",state>1);
}
}
// All selected call sites request the current language with flags 0.
// The original caller pops that flag. ECX is unused and EDX holds the key.
API video::Str __fastcall PadText(unsigned,video::Str key){
 using namespace prompt_formats;
 auto& d=controller::device;
 if(d.initialized&&key&&*key=='_'&&key[1]=='P'){
  for(int i=0;i<pad::prompt::Total;i++)
   if(*d.labels[i]==*key && video::equalText(key,d.labels[i]))return d.labels[i];
 }
 video::Str result;
 auto request=key;
 asm volatile("pushl $0; call *%2; addl $4, %%esp":"=a"(result),"+d"(request):"r"(PAD_STRING):"ecx","memory","cc");
 if(!key||!result)return result;
 const char* raw=(*key=='@')?key+1:key;
 auto language=*reinterpret_cast<const int**>(PAD_LANG);
 if(!language)return result;
 const char initial=upper(*raw);
 // The UI caches the original click text on load. Switch the alternative
 // item separately so a real mouse click can restore the native label.
 if(controller::padPrompts()&&(matches(raw,"MENU_CLICK_TO_START_THE_MISSION")||matches(raw,"MPMENU_CLICK_TO_CONTINUE")))return result;
#if !PAD_MP
 if(language[8]==4){
  // Stance labels are formatted again each frame by cgame. Training
  // messages, in contrast, are captured by the script only once.
  if(!controller::padPrompts()&&matches(raw,"CGAME_STANCEHINT_PRONE"))
   return "Pulsa [%s] para tumbarte.";
  if(matches(raw,"KEY_SPACE")&&controller::context()==pad::Play)return "Espacio";
  if(matches(raw,"TRAINING_CLIMBLADDER")&&d.initialized&&d.options[0][8]&&*d.labels[pad::Jump])
   return controller::tutorial(4,raw);
 }
 if(language[8]==4 && (initial=='S'||initial=='G')){
  auto name=starts(raw,"GMI_")?raw+4:raw;
  if(matches(name,"SCRIPT_HINT_RAISEFROMPRONETOCROUCH"))
   return "Pulsa [%s] para pasar de tumbado a agachado.";
  for(auto& cue:pad_tutorial::spanishCues)
   if(matches(name,cue.key))return controller::padPrompts()?cue.button:cue.desktop;
 }
#endif
 if(controller::padPrompts())if(auto label=controller::tutorial(language[8],raw))return label;
 if(controller::padPrompts()&&(initial=='M'||initial=='G'||initial=='S'||initial=='H'))
  if(auto label=controller::instruction(language[8],raw))return label;
 if(initial!='R'&&initial!='G')return result;
 // Distinct backing per rule, so two lookups in a formatted string cannot
 // overwrite each other. Never change the game's localization storage.
 static char text[sizeof(rules)/sizeof(*rules)][1040];
 if(language[8]==4)for(unsigned i=0;i<sizeof(rules)/sizeof(*rules);i++)
  if(matches(raw,rules[i].key)){result=repair(4,raw,result,text[i],sizeof(text[i]));break;}
 return controller::actions(raw,result,language[8]);
}
