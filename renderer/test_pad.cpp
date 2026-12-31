// Feed XInput-shaped samples directly to the shared menu and gameplay state machine.
// No game, physical controller or Windows input API is required.
#include "../src/pad_prompt.hpp"
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

namespace {
using namespace pad;
static_assert(sizeof(Sample)==16 && offsetof(Sample,buttons)==4 && offsetof(Sample,lt)==6 &&
              offsetof(Sample,rt)==7 && offsetof(Sample,lx)==8 && offsetof(Sample,ry)==14);
unsigned checks;
void check(bool ok, int line, const char* expr) {
    ++checks;
    if(!ok) {
        std::fprintf(stderr,"test_pad.cpp:%d: %s\n",line,expr);
        std::exit(1);
    }
}
#define CHECK(x) check((x),__LINE__,#x)
bool near(float a,float b) { return a-b<.0001f && b-a<.0001f; }
Sample sample(U keys=0) {
    Sample v{};
    v.buttons=static_cast<unsigned short>(keys & ~(LT|RT));
    v.lt=(keys&LT)?255:0;
    v.rt=(keys&RT)?255:0;
    return v;
}
struct Sink {
    // Positive values mean press, negative values mean release. Jump is action zero.
    std::vector<int> events,keys;
    int x=0,y=0;
    int pose=0;
    int stance() const {return pose;}
    void game(int a,bool down) {
        events.push_back(down?a+1:-a-1);
        if(!down)return;
        if(a==Crouch)pose=pose==1?0:1;
        if(a==Prone)pose=2;
        if(a==Jump)pose=0;
    }
    void key(int k) { keys.push_back(k); }
    void cursor(int dx,int dy) { x+=dx; y+=dy; }
};
struct Session : Sink {
    Settings settings;
    State state{};
    Context mode;
    Session(Settings s,Context m):settings(s),mode(m) {
        CHECK(!step(sample()));
        CHECK(state.armed);
    }
    bool step(Sample v,U ms=16) { return state.step(v,mode,ms,settings,*this); }
    bool press(U keys,U ms=16) { return step(sample(keys),ms); }
};

void analog() {
    Sample v{};
    v.buttons=LT|RT; // XInput reserves these digital bits.
    CHECK(buttons(v,0)==0);
    v.lt=54; v.rt=55;
    CHECK(buttons(v,0)==RT);
    CHECK(buttons(v,LT)==(LT|RT));
    v.lt=30; v.rt=29;
    CHECK(buttons(v,LT|RT)==LT);
    CHECK(!neutral(v,15));
    v.lt=29;
    CHECK(neutral(v,15));
    CHECK(axis(4915,0,15).x==0 && axis(4916,0,15).x>0);
    CHECK(axis(4000,4000,15).y>0); // radial dead zone
    CHECK(near(axis(16384,0,0).x,.5f));
    CHECK(near(axis(32767,0,15).x,1.f) && near(axis(-32768,0,15).x,-1.f));
    auto diagonal=axis(-32768,32767,15);
    CHECK(near(diagonal.x,-.7071f) && near(diagonal.y,.7071f));
    CHECK(add(100,.5f)==127 && add(-100,-.5f)==-127);
    CHECK(add(0,.5f)==64 && add(0,-.5f)==-64);
}

void bindings(Settings s) {
    const U mod=s.layout==2?RB:LB;
    const U stance=s.layout==1?RS:B;
    const U run=s.layout==2?RS:LS;
    const Binding expected[]={
        {A,"+gostand"},{stance,"togglecrouch",Tap},{X,"+activate",Hold},{Y,"weapnext"},
        {mod|Up,"weaponslot grenade"},{s.layout==2?RT:LT,"+speed"},
        {s.layout==2?LT:RT,"+attack"},{s.layout==1?B:s.layout==2?LS:RS,"+melee"},
        {Left,"+leanleft"},{Right,"+leanright"},{stance,"goprone",Hold},{Up,"weapalt"},
        {Back,"+scores"},{Start,"togglemenu"},
        {s.expansion||!s.mp?run:0u,s.expansion?"+sprint":s.mp?nullptr:"+cd_run"},
        {mod,"weapprev",Tap},
        {mod|Down,"weaponslot smokegrenade"},{mod|Left,"weaponslot satchel"},
        {mod|Right,"weaponslot binocular"},{X,"+reload",Tap},
        {mod|A,"weaponslot primary"},{mod|B,"weaponslot primaryb"},{Down,"weaponslot pistol"},
        {mod|run,"mp_QuickMessage"},{mod|(s.layout==2?LS:RS),"mp_quickmap"},
        {Back|A,"vote yes"},{Back|B,"vote no"},{s.layout==2?LB:RB,"weapnext"}
    };
    static_assert(sizeof expected/sizeof *expected==Count);
    for(int a=0;a<Count;++a) {
        auto b=binding(a,s);
        char prompt[24]{};
        label(prompt,a,s);
        const bool absent=(a==Run && !s.expansion && s.mp) ||
                          (a>=QuickChat && a<=VoteNo && !s.mp) || (a==Map && !s.expansion) ||
                          (a>=Smoke && a<=Binocular && !(s.expansion && s.mp));
        if(absent) {
            CHECK(!b.keys && !b.command && !*prompt);
            continue;
        }
        CHECK(b.keys==expected[a].keys && b.command && !std::strcmp(b.command,expected[a].command));
        CHECK(*prompt && std::memchr(prompt,0,sizeof prompt));
        Session t{s,Play};
        CHECK(b.gesture==expected[a].gesture);
        if(b.gesture!=Direct)continue; // exercised separately with exact timings
        if(a==VoteYes || a==VoteNo) {
            t.press(b.keys); t.press(0);
            t.press(Back); t.press(Back|A|B); t.press(Back); t.press(b.keys);
            for(int i=0;i<12;++i)t.press(b.keys);
            t.press(0);
            CHECK((t.events==std::vector<int>{Score+1,-Score-1,Score+1,a+1,-Score-1}));
            continue;
        }
        if(b.keys&mod) {
            t.press(mod);
            CHECK(t.events.empty());
        }
        CHECK(t.press(b.keys));
        CHECK(t.events==std::vector<int>{a+1});
        for(int i=0;i<25;++i)t.press(b.keys);
        CHECK(t.events.size()==1);
        if(b.keys&mod)t.press(b.keys&~mod); // dropping the modifier must not fire the base action
        t.press(0);
        if(*b.command=='+')CHECK((t.events==std::vector<int>{a+1,-a-1}));
        else CHECK(t.events.size()==1);
        CHECK(!t.state.held && t.keys.empty());
    }
    Session both{s,Play};
    both.press(LT|RT);both.press(RT|LT);both.press(0);
    CHECK((both.events==std::vector<int>{Aim+1,Attack+1,-Aim-1,-Attack-1}));
    Session pause{s,Play};
    pause.press(X);pause.press(X,250);pause.press(X|Start);
    CHECK((pause.events==std::vector<int>{Use+1,-Use-1,Pause+1}));
    CHECK(!pause.state.held && !pause.state.armed);
}

void gestures(Settings s) {
    const U stance=s.layout==1?RS:B;
    for(int initial:{0,1,2})for(bool longPress:{false,true}){
        Session t{s,Play};t.pose=initial;
        t.press(stance);
        CHECK(t.pose==1);
        t.press(stance,299);
        CHECK(t.pose==1);
        if(longPress){
            t.press(stance,1);
            CHECK(t.pose==(initial==2?0:2));
            for(int i=0;i<300;i++)t.press(stance);
        }
        t.press(0,longPress?16:0);
        CHECK(t.pose==(longPress?(initial==2?0:2):(initial==1?0:1)));
        CHECK(t.events.size()==(longPress&&initial!=1?2u:1u));
        CHECK(!t.state.held&&!t.state.waitingStance);
    }
    Session jump{s,Play};
    jump.press(stance);jump.press(stance|A);jump.press(stance,500);jump.press(0);
    CHECK((jump.events==std::vector<int>{Crouch+1,Jump+1,-Jump-1}));
    Session tap{s,Play};
    tap.press(X);tap.press(X,210);tap.press(0,39);
    CHECK(tap.events==std::vector<int>{Reload+1});
    tap.press(X);tap.press(0);tap.press(0);
    CHECK((tap.events==std::vector<int>{Reload+1,-Reload-1,Reload+1,-Reload-1}));
    Session use{s,Play};
    use.press(X);use.press(X,249);CHECK(use.events.empty());
    use.press(X,1);CHECK(use.events==std::vector<int>{Use+1});
    for(int i=0;i<500;i++)use.press(X);
    use.press(0);use.press(0);
    CHECK((use.events==std::vector<int>{Use+1,-Use-1}));
    Session slow{s,Play};
    slow.press(X);slow.press(0,250);slow.press(X);slow.press(0);slow.press(0);
    CHECK((slow.events==std::vector<int>{Use+1,-Use-1,Reload+1,-Reload-1}));
    Session together{s,Play};
    together.press(X|stance);together.press(X|stance,250);together.press(X|stance,50);
    together.press(0);together.press(0);
    CHECK((together.events==std::vector<int>{Crouch+1,Use+1,Prone+1,-Use-1}));
    for(Context mode:{Menu,Inactive}){
        Session lost{s,Play};
        lost.press(X|stance);lost.mode=mode;lost.press(X|stance,600);
        lost.mode=Play;lost.press(X|stance);lost.press(0);
        CHECK(lost.events==std::vector<int>{Crouch+1});
        CHECK(!lost.state.waitingStance&&!lost.state.waitingUse&&!lost.state.held);
        lost.press(X);lost.press(Start|X,300);
        CHECK((lost.events==std::vector<int>{Crouch+1,Pause+1}));
    }
}

void inventory(Settings s) {
    const U mod=s.layout==2?RB:LB,forward=s.layout==2?LB:RB;
    Session cycle{s,Play};
    cycle.press(mod);cycle.press(mod,500);CHECK(cycle.events.empty());
    cycle.press(0);cycle.press(0);cycle.press(mod);cycle.press(0);
    cycle.press(forward);cycle.press(forward,500);cycle.press(0);
    cycle.press(Y);cycle.press(Y,500);cycle.press(0);
    CHECK((cycle.events==std::vector<int>{Prev+1,Prev+1,NextShoulder+1,Next+1}));
    for(U last:{forward,U(Y),0u}){
        Session both{s,Play};
        both.press(forward|Y);both.press(last);both.press(0);
        CHECK(both.events==std::vector<int>{Next+1});
    }
    Session aim{s,Play};
    const U trigger=binding(Aim,s).keys;
    aim.press(trigger);aim.press(trigger|mod);aim.press(trigger);aim.press(0);
    CHECK((aim.events==std::vector<int>{Aim+1,Prev+1,-Aim-1}));
    Session other{s,Play};
    other.press(mod);other.press(mod|Y);other.press(0);
    other.press(mod|forward);other.press(mod);other.press(0);
    other.press(mod);other.press(forward);other.press(0);
    CHECK((other.events==std::vector<int>{Next+1,NextShoulder+1,NextShoulder+1}));
    Session slots{s,Play};
    slots.press(mod);slots.press(mod|Up);slots.press(mod);slots.press(mod|Down);
    slots.press(Down);slots.press(0);
    CHECK((slots.events==std::vector<int>{Grenade+1,(s.mp&&s.expansion?Smoke:Pistol)+1}));
    for(Context mode:{Menu,Inactive}){
        Session lost{s,Play};
        lost.press(mod);lost.mode=mode;lost.press(mod,300);
        lost.mode=Play;lost.press(mod);lost.press(0);
        CHECK(lost.events.empty()&&!lost.state.prevTap);
    }
    Session pause{s,Play};
    pause.press(mod);pause.press(mod|Start);pause.press(0);
    CHECK(pause.events==std::vector<int>{Pause+1});
    for(int a:{Primary,Secondary,Grenade,Smoke,QuickChat,Map,Satchel,Binocular}){
        const U key=binding(a,s).keys;
        if(!key)continue;
        for(U last:{mod,key^mod,0u}){
            Session t{s,Play};
            t.press(key);t.press(key,500);t.press(last,300);t.press(0);
            CHECK(t.events==std::vector<int>{a+1});
        }
    }
}

void glyphs(Settings s) {
    using namespace pad::prompt;
    auto key=[](int action,char* buf){std::strcpy(buf,"Space");return action==Jump;};
    Line line;
    auto text=[](const char* p){return reinterpret_cast<const unsigned char*>(p);};
    for(int i=0;i<Total;i++){
        char token[6];
        tag(token,i);
        CHECK(std::strlen(token)==5 && read(text(token),5)==i);
        for(int n=0;n<5;n++)CHECK(read(text(token),n)<0);
        Word encoded[5];
        for(int n=0;n<5;n++)encoded[n]=0x0700|token[n];
        U k=keys(i,s);
        if(!k)continue;
        CHECK(line.compose(encoded,5,s,true,key));
        Line ascii;
        CHECK(ascii.compose(text(token),0,s,true,key));
        CHECK(line.length==ascii.length && !std::memcmp(line.data,ascii.data,line.length*2));
        CHECK(line.data[line.length-1]==0x0720 && line.data[line.length]==0);
        U m=k&(LB|RB|Back);
        bool chord=m&&m!=k;
        CHECK(line.length==(chord?68:24));
        CHECK(line.data[3]==0x1029 && line.data[4]==0x1129);

        CHECK((line.data[5]>>8)==0x12 && (line.data[20]&255)=='n');
        auto button=[&](int at) {
            return ((line.data[at+21]&255)-'0')*10 + (line.data[at+22]&255)-'0';
        };
        CHECK(button(0)==column(chord?m:k));
        if(chord)CHECK(button(44)==column(k^m));
    }
    CHECK(!std::strcmp(keyboardCommand(Crouch,s,0),"togglecrouch"));
    CHECK(!std::strcmp(keyboardCommand(Crouch,s,1),"gocrouch"));
    CHECK(!std::strcmp(keyboardCommand(Aim,s,1),"toggle cl_run"));
    CHECK(!std::strcmp(keyboardCommand(Jump,s,1),"+moveup"));
    CHECK(!std::strcmp(keyboardCommand(Forward,s,0),"+forward"));
    CHECK(!keyboardCommand(ToggleOnly,s,1));
    CHECK(!std::strcmp(keyboardCommand(GoCrouch,s,0),"gocrouch"));
    CHECK(!std::strcmp(keyboardCommand(HoldProne,s,0),"+prone"));
    CHECK(!std::strcmp(keyboardCommand(MoveUp,s,0),"+moveup"));
    CHECK(keys(GoCrouch,s)==keys(Crouch,s)&&keys(MoveUp,s)==keys(Jump,s));
    CHECK(keys(HoldProne,s)==keys(Prone,s)&&keys(ToggleProne,s)==keys(Prone,s));
    for(int a:{int(Jump),int(Crouch),int(Prone),int(GoCrouch),int(ToggleProne),int(HoldProne),int(MoveUp)}){
        char token[6];tag(token,a);
        Word row[126];
        for(auto& w:row)w=0x720;
        int n=0;
        for(char c:"Pulsa [")if(c)row[n++]=0x700|c;
        for(char c:token)if(c)row[n++]=0x700|c;
        row[n++]=0x75d;
        int original=-1;
        CHECK(matchesCue(row,126,"Pulsa [%s]",actionFor(a),&original)&&original==a);
        CHECK(line.compose(row,126,s,true,key));
        CHECK(line.length==30&&line.data[6]==0xdff);
        auto typed=[a](int id,char* name){std::strcpy(name,"Ctrl");return id==a;};
        CHECK(line.compose(row,126,s,false,typed));
        CHECK(line.length==12&&line.data[6]==0x75b&&line.data[11]==0x75d);
    }
    char toggle[12];
    tag(toggle,ToggleOnly);tag(toggle+5,Crouch);
    CHECK(line.compose(text(toggle),0,s,true,key)&&line.length==24);
    CHECK(line.compose(text(toggle),0,s,false,key)&&line.length==0);
    auto toggleKey=[](int a,char* dst){std::strcpy(dst,"C");return a==ToggleOnly||a==Crouch;};
    CHECK(line.compose(text(toggle),0,s,false,toggleKey)&&line.length==1);
    CHECK(line.data[0]==0x0743);
    tag(toggle+5,Jump);
    CHECK(!line.compose(text(toggle),0,s,true,key));
    CHECK(!line.compose(text("A X L1 R1 Square [SPACE]"),0,s,true,key));
    CHECK(!line.compose(text("_P0_ _p99_ _P0z_"),0,s,true,key));
    CHECK(!line.compose(text("a_P01_"),5,s,true,key));
    CHECK(!line.compose(text("a_P01_"),0,s,false,key));
    CHECK(line.compose(text("^3[_P00_]!"),0,s,false,key));
    CHECK(line.data[0]==0x035b && line.data[1]==0x0353 && line.data[7]==0x0321 && line.length==8);
    CHECK(line.compose(text("[_P01_ o _P01_]"),0,s,true,key)&&line.length==24);
    CHECK(line.compose(text("[_P01_ oder _P01_]"),0,s,true,key)&&line.length==24);
    CHECK(line.compose(text("[_P01_ o _P00_]"),0,s,true,key)&&line.length==51);
    CHECK(line.compose(text("[_P01_] [_P01_]"),0,s,true,key)&&line.length==48);
    CHECK(line.compose(text("Hold [_P02_] to swap"),0,s,true,key));
    CHECK(line.length==36 && line.data[5]==0x0dff && line.data[28]==0x0720);
    Word padded[Max];
    for(auto& v:padded)v=0x0720;
    const char* probe="Pulsa [_P05_] para apuntar.";
    for(int i=0;probe[i];++i)padded[i]=0x700|probe[i];
    for(int width:{78,126,238,478,Max}){
        CHECK(matchesCue(padded,width,"Pulsa [%s] para apuntar.",Aim));
        CHECK(!matchesCue(padded,width,"Pulsa [%s] para apuntar.",Use));
        CHECK(!matchesCue(padded,width,"Pulsa [%s]",Aim));
        CHECK(line.compose(padded,width,s,true,key));
    }
    CHECK(!matchesCue(padded,10,"Pulsa [%s] para apuntar.",Aim));
    padded[50]=0x0758;
    CHECK(!matchesCue(padded,126,"Pulsa [%s] para apuntar.",Aim));
    Word truncated[4]={0x075f,0x0750,0x0730,0x0732};
    CHECK(!line.compose(truncated,4,s,true,key));
    CHECK(!line.compose(truncated,Max+1,s,true,key));
    char many[601];
    for(int i=0;i<120;i++)tag(many+5*i,Grenade);
    CHECK(!line.compose(text(many),0,s,true,key));
    CHECK(line.length<=Max);
    CHECK(keys(Forward,s)==LS && keys(Look,s)==RS);
    s.swap=1;CHECK(keys(Forward,s)==RS&&keys(Look,s)==LS);
}
void ownership() {
    PromptInput t{};
    bool pad=true;
    for(U key:{0x10u,0x11u,0x12u,0x2cu,0x70u,0x7bu,0xc3u,0xdau}){
        t.message(0x100,key,0,Play,pad);
        t.frame(false,200,pad); CHECK(pad);
    }
    t.message(0x104,'G',0,Play,pad);
    t.message(0x100,'F',1u<<30,Play,pad);
    t.message(0x100,0x5b,0,Play,pad);
    t.message(0x100,'G',0,Play,pad);
    t.message(0x101,0x5b,0,Play,pad);
    t.frame(false,200,pad); CHECK(pad);
    t.message(0x100,'F',0,Play,pad);
    t.frame(false,70,pad); CHECK(pad);
    t.frame(true,60,pad); t.frame(false,500,pad); CHECK(pad);
    t.message(0x100,'W',0,Play,pad);
    t.frame(false,100,pad); CHECK(!pad);
    t.frame(true,10,pad); CHECK(pad);
    t.message(0x204,0,0,Play,pad);
    t.frame(false,150,pad); CHECK(!pad);
    t.frame(true,1,pad);
    t.message(0x201,0,0,Menu,pad); CHECK(!pad);
}
void discovery() {
    Discovery scan{};
    CHECK(!scan.claim(1,true,false));
    CHECK(scan.present==1&&!scan.ready);
    CHECK(!scan.claim(2,true,true));
    CHECK(scan.present==3&&scan.ready==2);
    CHECK(!scan.claim(1,false,false));
    CHECK(!scan.claim(1,false,true));
    CHECK(scan.claim(1,false,false));
    CHECK(!scan.claim(1,true,false));
    CHECK(scan.ready==2);
    scan.forget(2);
    CHECK(scan.present==1&&!scan.ready);
    scan.clear();
    CHECK(!scan.present&&!scan.ready);
}
void handoff() {
    Handoff input{};
    CHECK(!input.accept(1,sample(X),20,true));
    CHECK(!input.accept(1,sample(0),20,true));
    CHECK(!input.accept(1,sample(X),20,false));
    CHECK(!input.accept(1,sample(X),20,true));
    CHECK(!input.accept(1,sample(0),20,true));
    auto moved=sample(0);moved.ry=-5722;
    CHECK(!input.accept(1,moved,20,true));
    moved.ry=-28000;
    CHECK(!input.accept(1,moved,20,true));
    moved.ry=0;moved.lx=13500;
    CHECK(!input.accept(1,moved,20,true));
    moved.lx=32767;
    CHECK(input.accept(1,moved,20,true));
    CHECK(!input.accept(1,moved,20,true));
    CHECK(!input.accept(1,sample(0),20,true));
    CHECK(!input.accept(1,moved,20,false));
    CHECK(!input.accept(1,moved,20,true));
    CHECK(!input.accept(2,sample(X),20,true));
    CHECK(!input.accept(1,sample(RT),20,true));
    CHECK(!input.accept(1,sample(0),20,true));
    CHECK(input.accept(1,sample(RT),20,true));
    CHECK(!input.accept(1,sample(RT),20,true));
}
void prompts() {
    const char* ps[]={"D-pad Up","D-pad Down","D-pad Left","D-pad Right","Options","Share","L3","R3",
                     "L1","R1","L2","R2","Cross","Circle","Square","Triangle"};
    for(unsigned i=0;i<16;++i)CHECK(!std::strcmp(name(1u<<i,2),ps[i]));
    for(int hud:{0,1,2}) {
        Settings s{2,hud,0,4,0,15,true,true};
        char text[24];
        label(text,Attack,s); CHECK(!std::strcmp(text,hud==2?"L2":"LT"));
        label(text,Alt,s); CHECK(!std::strcmp(text,"D-pad Up"));
        label(text,Reload,s); CHECK(!std::strcmp(text,hud==2?"Square":"X"));
        label(text,Prev,s); CHECK(!std::strcmp(text,hud==2?"R1":"RB"));
        label(text,NextShoulder,s); CHECK(!std::strcmp(text,hud==2?"L1":"LB"));
        label(text,Next,s); CHECK(!std::strcmp(text,hud==2?"Triangle":"Y"));
        label(text,Grenade,s); CHECK(!std::strcmp(text,hud==2?"R1+D-pad Up":"RB+D-pad Up"));
        label(text,Smoke,s); CHECK(!std::strcmp(text,hud==2?"R1+D-pad Down":"RB+D-pad Down"));
        label(text,Satchel,s); CHECK(!std::strcmp(text,hud==2?"R1+D-pad Left":"RB+D-pad Left"));
    }
}

void menu(Settings s) {
    Session t{s,Menu};
    for(U key:{A,B,X,Y,Start,Back}) {
        t.press(key);t.press(key,600);t.press(0);
    }
    CHECK((t.keys==std::vector<int>{200,27,13,9,27,27}));
    t.keys.clear();
    t.press(Up);t.press(Up,309);CHECK(t.keys.size()==1);
    t.press(Up,1);t.press(Up,99);CHECK(t.keys.size()==2);
    t.press(Up,1);t.press(Down);t.press(Left);t.press(Right);t.press(LB);t.press(RB);t.press(0);
    CHECK((t.keys==std::vector<int>{154,154,154,155,156,157,206,205}));
    auto v=sample();
    v.ry=32767;t.step(v);
    v.ry=-32768;t.step(v);
    CHECK(t.keys.size()==10 && t.keys[8]==206 && t.keys[9]==205);
    v={};v.lx=32767;
    for(int i=0;i<10;++i)t.step(v,1);
    CHECK(t.x==5 && t.y==0);
    v={};v.ly=32767;t.step(v,10);
    CHECK(t.x==5 && t.y==-5);
    t.press(LT|RT);t.press(LT|RT,500);
    CHECK(t.keys.size()==10 && t.events.empty());
}

void focus(Settings s) {
    Session t{s,Play};
    auto v=sample(binding(Attack,s).keys);
    v.rx=32000;t.step(v);
    t.mode=Inactive;t.step(v);t.step(v);
    CHECK((t.events==std::vector<int>{Attack+1,-Attack-1}));
    CHECK(!t.state.armed && !t.state.look.x && !t.state.move.y);
    t.mode=Menu;t.press(A);t.press(A);
    CHECK(!t.state.armed && t.keys.empty());
    t.press(0);t.press(A);
    CHECK(t.keys==std::vector<int>{200});
    t.mode=Play;t.press(A);t.step(v);
    CHECK(!t.state.armed && t.events.size()==2);
    t.press(0);t.press(A);
    CHECK(t.events.back()==Jump+1);
    t.state.reset(t);t.state.reset(t);
    CHECK(t.events.size()==4 && t.events.back()==-Jump-1);
    CHECK(!t.state.prev && !t.state.held && !t.state.armed && !t.state.repeat);
}

void motion_test(Settings s) {
    for(int swap:{0,1})for(int invert:{0,1}) {
        s.swap=swap;s.invert=invert;
        Session t{s,Play};
        auto v=sample();
        v.ly=32767;v.rx=32767;t.step(v);
        signed char cmd[32]{};
        float pitch=0,yaw=0;
        motion(t.state,s,100,cmd,pitch,yaw);
        CHECK(cmd[20]==(swap?0:127) && cmd[21]==(swap?127:0));
        CHECK(near(yaw,swap?0.f:-18.f) && near(pitch,swap?(invert?14.4f:-14.4f):0.f));
        const float p=pitch,y=yaw;
        motion(t.state,s,0,cmd,pitch,yaw);motion(t.state,s,201,cmd,pitch,yaw);
        CHECK(near(pitch,p) && near(yaw,y));
        if(s.layout==2)v.rt=255;else v.lt=255;
        t.step(v);
        motion(t.state,s,50,cmd,pitch,yaw);
        CHECK(near(pitch,p*1.275f) && near(yaw,y*1.275f));
        for(int i=0;i<32;++i)if(i!=20 && i!=21)CHECK(cmd[i]==0);
        t.mode=Menu;t.step(v);cmd[20]=cmd[21]=0;
        motion(t.state,s,100,cmd,pitch,yaw);
        CHECK(!cmd[20] && !cmd[21] && near(pitch,p*1.275f) && near(yaw,y*1.275f));
    }
}
}

int main() {
    analog();prompts();discovery();handoff();ownership();
    for(unsigned page=0;page<pad::Models;page++){
        CHECK(pad::artwork(0,page)==page);
        CHECK(pad::artwork(int(page)+1,0)==page);
        CHECK(pad::playstation(page)==(page>=3&&page<=7));
        CHECK(!std::strcmp(pad::legend(pad::A,page),page>=3&&page<=7?"Cross":page>=8&&page<=13?"B":"A"));
    }
    CHECK(pad::artwork(18,42)==0);
    CHECK(!std::strcmp(pad::legend(pad::Back,6),"Create"));
    CHECK(!std::strcmp(pad::legend(pad::Back,5),"Share"));
    CHECK(!std::strcmp(pad::legend(pad::LT,8),"ZL"));
    CHECK(!std::strcmp(pad::legend(pad::RS,15),"RP"));
    for(bool expansion:{false,true})for(bool mp:{false,true})for(int layout:{0,1,2}) {
        pad::Settings s{layout,1,0,4,0,15,expansion,mp};
        glyphs(s);bindings(s);gestures(s);inventory(s);menu(s);focus(s);motion_test(s);
    }
    std::printf("Controller tests passed: %u checks, four clients, three layouts.\n",checks);
}
