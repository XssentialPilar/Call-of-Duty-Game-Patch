#pragma once
// The action table drives input, the bindings page and gameplay key hints.
// No Win32 or game addresses in this layer.
namespace pad {
using U=unsigned;
enum Button:U {
 Up=1,Down=2,Left=4,Right=8,Start=16,Back=32,LS=64,RS=128,LB=256,RB=512,
 LT=1024,RT=2048,A=4096,B=8192,X=16384,Y=32768
};
struct Sample { U serial; unsigned short buttons; unsigned char lt,rt; short lx,ly,rx,ry; };
static_assert(sizeof(Sample)==16);
struct Axis {float x,y;};
inline float root(float v){
#if defined(__i386__)
 float r;asm("flds %1; fsqrt; fstps %0":"=m"(r):"m"(v):"st");return r;
#else
 return __builtin_sqrtf(v);
#endif
}
inline Axis axis(int x,int y,int percent){
 const float d=32767.f*percent*.01f;
 const float sq=float(x)*x+float(y)*y;
 if(sq<=d*d)return {0,0};
 const float len=root(sq);
 const float scale=(len>=32767.f?1.f:(len-d)/(32767.f-d))/len;
 return {x*scale,y*scale};
}
struct Settings {int layout,hud,swap,look,invert,dead;bool expansion,mp;};
enum Action { Jump,Crouch,Use,Next,Grenade,Aim,Attack,Melee,LeanL,LeanR,Prone,Alt,
 Score,Pause,Run,Prev,Smoke,Satchel,Binocular,Reload,Primary,Secondary,Pistol,
 QuickChat,Map,VoteYes,VoteNo,NextShoulder,Count };
static_assert(Count<=32); // held and pulse store one bit per action
enum Gesture { Direct, Tap, Hold };
struct Binding {U keys;const char* command;Gesture gesture=Direct;};
constexpr U StanceMs=300, UseMs=250;
inline U modifier(const Settings& s){return s.layout==2?RB:LB;}
inline Binding binding(int action,const Settings& s){
 const U mod=modifier(s);
 const U pair=s.layout==2?LB:RB;
 const U stance=s.layout==1?RS:B;
 const U sprint=s.layout==2?RS:LS;
 switch(action){
 case Jump:return {A,"+gostand"};
 case Crouch:return {stance,"togglecrouch",Tap};
 case Use:return {X,"+activate",Hold};
 case Next:return {Y,"weapnext"};
 case NextShoulder:return {pair,"weapnext"};
 case Grenade:return {mod|Up,"weaponslot grenade"};
 case Aim:return {s.layout==2?RT:LT,"+speed"};
 case Attack:return {s.layout==2?LT:RT,"+attack"};
 case Melee:return {s.layout==1?B:s.layout==2?LS:RS,"+melee"};
 case LeanL:return {Left,"+leanleft"};
 case LeanR:return {Right,"+leanright"};
 case Prone:return {stance,"goprone",Hold};
 case Alt:return {Up,"weapalt"};
 case Score:return {Back,"+scores"};
 case Pause:return {Start,"togglemenu"};
 case Run:if(s.expansion)return {sprint,"+sprint"};
          if(!s.mp)return {sprint,"+cd_run"};
          break;
 case Prev:return {mod,"weapprev",Tap};
 case Smoke:if(s.expansion&&s.mp)return {mod|Down,"weaponslot smokegrenade"};break;
 case Satchel:if(s.expansion&&s.mp)return {mod|Left,"weaponslot satchel"};break;
 case Binocular:if(s.expansion&&s.mp)return {mod|Right,"weaponslot binocular"};break;
 case Reload:return {X,"+reload",Tap};
 case Primary:return {mod|A,"weaponslot primary"};
 case Secondary:return {mod|B,"weaponslot primaryb"};
 case Pistol:return {Down,"weaponslot pistol"};
 case QuickChat:if(s.mp)return {mod|sprint,"mp_QuickMessage"};break;
 case Map:if(s.mp&&s.expansion)return {mod|(s.layout==2?LS:RS),"mp_quickmap"};break;
 case VoteYes:if(s.mp)return {Back|A,"vote yes"};break;
 case VoteNo:if(s.mp)return {Back|B,"vote no"};break;
 }
 return {0,nullptr};
}
inline const char* name(U b,int hud){
 bool ps=hud==2;
 switch(b){
 case A:return ps?"Cross":"A";case B:return ps?"Circle":"B";
 case X:return ps?"Square":"X";case Y:return ps?"Triangle":"Y";
 case LT:return ps?"L2":"LT";case RT:return ps?"R2":"RT";
 case LB:return ps?"L1":"LB";case RB:return ps?"R1":"RB";
 case LS:return ps?"L3":"LS";case RS:return ps?"R3":"RS";
 case Start:return ps?"Options":"Start";case Back:return ps?"Share":"Back";
 case Up:return "D-pad Up";case Down:return "D-pad Down";
 case Left:return "D-pad Left";case Right:return "D-pad Right";
 default:return "";
 }
}
// Column identities are physical. Only the legend changes on Nintendo.
constexpr U Models=17;
inline U artwork(int selected,U detected) {
 return selected>0 && selected<=int(Models) ? U(selected-1) : detected<Models ? detected : 0;
}
inline bool playstation(U m){return m>=3&&m<=7;}
inline const char* legend(U b,U m){
 if(m>=8&&m<=13){
  switch(b){
  case A:return "B";case B:return "A";case X:return "Y";case Y:return "X";
  case LB:case LS:return "L";case RB:case RS:return "R";
  case LT:return "ZL";case RT:return "ZR";
  case Back:return "-";case Start:return "+";
  }
 }
 if(m==3){if(b==Back)return "Select";if(b==Start)return "Start";}
 if(m==6||m==7){if(b==Back)return "Create";}
 if(m==14||m==16){
  if(b==LS)return "L";
  if(b==RS)return "R";
  if(b==LB||b==RB||b==LT||b==RT)return name(b,2);
 }
 if(m==15&&b==RS)return "RP";
 return name(b,playstation(m)?2:1);
}
inline void label(char (&out)[24],int a,const Settings& s){
 U k=binding(a,s).keys;
 char* p=out;
 U m=k&(LB|RB|Back);
 if(m && k!=m){
  for(auto c=name(m,s.hud);*c;c++)*p++=*c;
  *p++='+';k^=m;
 }
 for(auto c=name(k,s.hud);*c && p<out+23;c++)*p++=*c;
 *p=0;
}
inline U buttons(const Sample& v,U old){
 return (v.buttons&~(LT|RT))|(v.lt>=(old&LT?30:55)?LT:0u)|(v.rt>=(old&RT?30:55)?RT:0u);
}
inline bool neutral(const Sample& v,int dead){
 const auto l=axis(v.lx,v.ly,dead),r=axis(v.rx,v.ry,dead);
 return !buttons(v,LT|RT)&&!l.x&&!l.y&&!r.x&&!r.y;
}
// A second pad can claim automatic mode on a fresh press or a deliberate
// left-stick movement after neutral. A drifting stick or a held button
// during a reconnect must not take ownership.
struct Handoff {
 U ready;
 bool accept(U port,const Sample& other,int dead,bool idle){
  U bit=1u<<port;
  if(neutral(other,dead)){ready|=bit;return false;}
  const bool fresh=(ready&bit)!=0;
  // Require over 60% travel. Right-stick drift on generic adapters must
  // not steal focus from the controller the player is actually using.
  if(!buttons(other,0)&&float(other.lx)*other.lx+float(other.ly)*other.ly<=19660.f*19660.f)return false;
  ready&=~bit;
  return fresh&&idle;
 }
};
// Poll a newly seen port every frame until it has rested. Presence alone
// never dispatches an action (a controller can reconnect with buttons down).
struct Discovery {
 U present,ready;
 void clear(){present=ready=0;}
 void forget(U bit){present&=~bit;ready&=~bit;}
 bool claim(U bit,bool replaced,bool resting){
  present|=bit;
  if(replaced)ready&=~bit;
  if(resting){ready|=bit;return false;}
  return (ready&bit)!=0;
 }
};
enum Context { Inactive,Menu,Play };

// Input ownership is separate from command dispatch. A screenshot, a held
// modifier or an OS-generated gamepad key must not change the tutorial.
struct PromptInput {
 U delay,windows;
 void reset(){delay=windows=0;}
 void message(U msg,U key,U flags,Context mode,bool& usingPad){
  if(msg>=0x100&&msg<=0x105&&(key==0x5b||key==0x5c)){
   U bit=1u<<(key-0x5b);
   if(msg==0x100||msg==0x104)windows|=bit;
   if(msg==0x101||msg==0x105)windows&=~bit;
   return;
  }
  if(!usingPad||mode==Inactive)return;
  if(msg==0x100){
   if(windows||(flags&0x60000000u)||key==0x2c||key==0x2a||
      (key>=0x10&&key<=0x12)||(key>=0xa0&&key<=0xa5)||
      (key>=0x70&&key<=0x87)||(key>=0xc3&&key<=0xda))return;
  }else if(msg!=0x201&&msg!=0x204&&msg!=0x207&&msg!=0x20a&&msg!=0x20b)return;
  if(mode==Menu){usingPad=false;delay=0;}
  else if(!delay)delay=100;
 }
 void frame(bool input,U ms,bool& usingPad){
  // Coalesce simultaneous desktop/controller events from hybrid devices.
  // A held trigger keeps the icon without firing its command again.
  if(input){usingPad=true;delay=0;}
  else if(delay){
   if(delay<=ms){usingPad=false;delay=0;}
   else delay-=ms;
  }
 }
};
struct State {
 U prev,held,repeat,timer;
 U useTime,stanceTime,pulse;
 int initialStance;
 bool waitingUse,waitingStance,prevTap;
 Context context;
 bool armed;
 Axis move,look,carry;
 template<class Sink> void reset(Sink& sink){
  for(int a=0;a<Count;a++)if(held&(1u<<a))sink.game(a,false);
  held=prev=repeat=timer=pulse=0;armed=false;context=Inactive;
  waitingUse=waitingStance=prevTap=false;
  move={0,0};look={0,0};carry={0,0};
 }
 template<class Sink> bool step(const Sample& v,Context mode,U ms,const Settings& s,Sink& sink){
  if(mode!=context){reset(sink);context=mode;}
  if(mode==Inactive)return false;
  if(!armed){armed=neutral(v,s.dead);return false;}
  const U old=prev,k=buttons(v,old),press=k&~old;
  prev=k;
  auto left=axis(v.lx,v.ly,s.dead),right=axis(v.rx,v.ry,s.dead);
  if(s.swap){auto x=left;left=right;right=x;}
  bool active=press||left.x||left.y||right.x||right.y;
  if(mode==Menu){
   // Stick drives the native cursor. D-pad and wheel repeat, click and
   // cancel never do. Do not forward the same press to a newly opened menu.
   if(press&(B|Back|Start)){sink.key(27);return true;}
   if(press&A){sink.key(200);return true;}
   if(press&X){sink.key(13);return true;}
   if(press&Y){sink.key(9);return true;}
   carry.x+=left.x*ms*.56f;carry.y-=left.y*ms*.56f;
   const int dx=int(carry.x),dy=int(carry.y);
   if(dx||dy){sink.cursor(dx,dy);carry.x-=dx;carry.y-=dy;}
   const U nav=k&Up?154:k&Down?155:k&Left?156:k&Right?157:
       (k&LB||right.y>.55f)?206:(k&RB||right.y<-.55f)?205:0;
   if(nav!=repeat){repeat=nav;timer=310;if(nav)sink.key(nav);}
   else if(nav&&timer<=ms){timer=100;sink.key(nav);}
   else if(nav)timer-=ms;
   return active;
  }
  move=left;look=right;
  if(press&Start){reset(sink);sink.game(Pause,true);return true;}
  const U mod=modifier(s);
  U chords=0;
  for(int a=0;a<Count;a++){
   const U flag=1u<<a;
   U key=binding(a,s).keys;
   if(key&mod)chords|=key&~mod;
   if(!(held&flag))continue;
   // A reload tap must span a command frame, even on a rapid second press.
   if((pulse&flag)||(k&key)!=key){held&=~flag;sink.game(a,false);}
  }
  pulse=0;
  // Wait for the modifier's release before stepping back. A chord consumes
  // the tap in either release order. Aiming and firing can stay held.
  if(press&mod)prevTap=true;
  if(k&~(mod|LT|RT))prevTap=false;
  if(!(k&mod)&&prevTap){prevTap=false;sink.game(Prev,true);}
  // Resolve each shared button independently. Never synthesize the short
  // action on a reset or on release after the long action has fired.
  if(waitingUse){
   if(ms>=UseMs-useTime){
    waitingUse=false;held|=1u<<Use;if(!(k&X))pulse|=1u<<Use;
    sink.game(Use,true);
   }else if(!(k&X)){
    waitingUse=false;held|=1u<<Reload;pulse|=1u<<Reload;sink.game(Reload,true);
   }else useTime+=ms;
  }
  const U stance=binding(Crouch,s).keys;
  const bool standing=(k&A)&&!(k&mod)&&!(s.mp&&(k&Back));
  if(standing)waitingStance=false;
  if(waitingStance){
   // BO1 goes through crouch on press. From prone a hold returns to
   // standing without a jump. Read native stance, never assume it from
   // previous pad input (a map change or keyboard can also change it).
   if(ms>=StanceMs-stanceTime){
    waitingStance=false;
    if(initialStance!=2)sink.game(Prone,true);
    else if(sink.stance()==1)sink.game(Crouch,true);
   }else if(!(k&stance)){
    waitingStance=false;
    if(initialStance==1&&sink.stance()==1)sink.game(Crouch,true);
   }else stanceTime+=ms;
  }
  for(int a=0;a<Count;a++){
   auto b=binding(a,s);
   if(!b.keys||!(press&b.keys&~mod)||(k&b.keys)!=b.keys)continue;
   // Two ways to step forward, but only one inventory step per sample.
   if(a==NextShoulder&&(press&binding(Next,s).keys))continue;
   // Only deliberately pressing a face button while already viewing
   // the scoreboard can vote. Never queue both votes or vote on release.
   if(s.mp&&(k&Back)&&(b.keys&(A|B))){
    if(!(b.keys&Back)||!(old&Back)||(k&mod)||(k&(A|B))==(A|B))continue;
   }
   if(k&mod && !(b.keys&mod) && (b.keys&chords))continue;
   if(a==Use){waitingUse=true;useTime=0;continue;}
   if(a==Crouch&&!standing){
    waitingStance=true;stanceTime=0;initialStance=sink.stance();
    if(initialStance!=1)sink.game(Crouch,true);
   }
   if(b.gesture!=Direct)continue;
   if(*b.command=='+')held|=1u<<a;
   sink.game(a,true);
  }
  return active;
 }
};
inline signed char add(signed char current,float v){
 int n=current+int(v*127+(v>=0?.5f:-.5f));
 return static_cast<signed char>(n<-127?-127:n>127?127:n);
}
inline void motion(const State& input,const Settings& s,int ms,signed char* cmd,float& pitch,float& yaw){
 if(!input.armed||input.context!=Play)return;
 if(input.move.y)cmd[20]=add(cmd[20],input.move.y);
 if(input.move.x)cmd[21]=add(cmd[21],input.move.x);
 if(ms<1||ms>200)return;
 const float turn=(60+30*s.look)*(.001f*ms)*(input.held&(1u<<Aim)?.55f:1.f);
 if(input.look.x)yaw-=input.look.x*turn;
 if(input.look.y)pitch+=input.look.y*turn*(s.invert?.8f:-.8f);
}
}
