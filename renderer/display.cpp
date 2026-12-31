// Local CoD 1.5 / UO 1.51 graphics adapter. Linked separately for each fixed build.
// The game draws the cursor through the same 640x480 canvas as its menu items.
#include "../src/aspect.hpp"
#include "../src/hud.hpp"
#include "edition.h"
using namespace display;
using I=unsigned;
struct Screen {int w,h;};
static Screen size(){return *reinterpret_cast<const Screen*>(SCREEN);}
struct Ref {int x,y,w,h; float fovX,fovY;};
static inline float tangent(float a){
    float t;
    asm volatile("flds %1; fptan; fstp %%st(0); fstps %0":"=m"(t):"m"(a):"st","st(1)");
    return t;
}
static inline float angle(float t){
    float a;
    asm volatile("flds %1; fld1; fpatan; fstps %0":"=m"(a):"m"(t):"st","st(1)");
    return a;
}
#define API extern "C" __declspec(dllexport)
namespace controller {static void initialize();}
#include "video.hpp"
#if BASE_SP
#include "run.hpp"
#endif
#include "pad_native.hpp"
// Preserve the engine's exclusive display mode and its activation path.
// Pass system Tab directly to Windows, without queuing a gameplay key.
API int __stdcall GameWindow(void* window,unsigned msg,unsigned wp,int lp){
    controller::messages(I(window),msg,wp,lp);
    using Proc=int(__stdcall*)(void*,unsigned,unsigned,int);
    if((msg==0x104 || msg==0x105) && wp==9 && (lp & (1<<29)))
        return (*reinterpret_cast<Proc*>(WIN_DEFAULT))(window,msg,wp,lp);
    int result=(*reinterpret_cast<Proc*>(GAME_PROC))(window,msg,wp,lp);
    if(msg==6 && wp==0){ // WM_ACTIVATE, WA_INACTIVE, not already minimized
        using WindowFn=int(__stdcall*)(void*,int);
        unsigned style=(*reinterpret_cast<WindowFn*>(WIN_STYLE))(window,-16);
        // WS_VISIBLE + WS_SYSMENU are specific to the exclusive window.
        if((style & 0x30080000u)==0x10080000u)
            (*reinterpret_cast<WindowFn*>(WIN_SHOW))(window,7); // SW_SHOWMINNOACTIVE
    }
    return result;
}
using Scene=void(__cdecl*)(Ref*);
API void __cdecl ViewScene(Ref* r){
    const auto orig=reinterpret_cast<Scene>(SCENE);
    const auto d=size();
    if(!r || r->w<2 || r->h<2 || !(r->fovX>0 && r->fovX<179.f) ||
       r->w<d.w-2 || r->h<d.h-2 || 3*r->w==4*r->h){
        orig(r);return;
    }
    const float oldX=r->fovX,oldY=r->fovY,rad=.008726646259971648f;
    auto half=frustum(float(r->w)/r->h,tangent(oldX*rad));
    r->fovX=angle(half.x)/rad;
    r->fovY=angle(half.y)/rad;
    orig(r);
    r->fovX=oldX;r->fovY=oldY;
}
using Pic=void(__cdecl*)(float,float,float,float,float,float,float,float,I);
using Tint=void(__cdecl*)(const float*);
API void __cdecl ViewMovie(int x,int y,int w,int h,int cols,int rows,I data,int client,int dirty){
    const auto d=size();
    const bool movie=*reinterpret_cast<const int*>(CLIENT_STATE)==MOVIE_STATE;
    const auto f=movie?Fit::forSize(d.w,d.h):Fit{1,1,0,0};
    if(f.dy>0){
        const float black[]={0,0,0,1};
        auto tint=reinterpret_cast<Tint>(TINT);
        auto pic=reinterpret_cast<Pic>(PICTURE);
        I white=*reinterpret_cast<const I*>(WHITE);
        tint(black);
        pic(0,0,d.w,f.dy,0,0,0,0,white);
        pic(0,d.h-f.dy,d.w,f.dy,0,0,0,0,white);
        tint(nullptr);
    }
    reinterpret_cast<decltype(&ViewMovie)>(MOVIE)(int(x*f.sx+f.dx+.5f),int(y*f.sy+f.dy+.5f),int(w*f.sx+.5f),int(h*f.sy+.5f),cols,rows,data,client,dirty);
}
// Add only to the margins. Mirror at 1:1, then fade the reflection to a
// dark slate tone. A capped tile count avoids flooding the renderer queue.
static void extend(Rect a,float s,float t,float u,float v,I shader,float gap,bool horiz,bool left,bool right){
    auto pic=reinterpret_cast<Pic>(PICTURE);
    auto tint=reinterpret_cast<Tint>(TINT);
    I paper=*reinterpret_cast<const I*>(WHITE);
    float full=horiz?a.w:a.h;
    if(gap<.01f || full<=0 || !paper)return;
    for(int i=0;i<2;++i){
        if(i?!right:!left)continue;
        // Limit the decorative reflection to the outer margin, keeping logos out.
        float span=full*((horiz && !i)?.125f:.035f);
        if(span<gap/64.f)span=gap/64.f;
        float edge=horiz?a.x+i*a.w:a.y+i*a.h;
        for(int j=0;j<64 && j*span<gap;j++){
            float width=gap-j*span;
            if(width>span)width=span;
            float pos=i?edge+j*span:edge-j*span-width;
            bool reverse=bool(i) != bool(j&1);
            float start=(i?1.f-span/full:0.f)+(reverse?span/full:0.f);
            float end=start+(reverse?-1.f:1.f)*width/full;
            float p=i?start:end,q=i?end:start;
            if(horiz)pic(pos,a.y,width,a.h,s+p*(u-s),t,s+q*(u-s),v,shader);
            else pic(a.x,pos,a.w,width,s,t+p*(v-t),u,t+q*(v-t),shader);
        }
    }
    const float feather=a.w*.075f;
    const float fade=gap<feather?gap:feather;
    const int steps=fade>=192.f?48:1+int(fade*.25f);
    const float pitch=fade/steps;
    for(int j=0;j<=steps;j++){
        float lo=pitch*j,hi=j==steps?gap:pitch*(j+1);
        if(hi<=lo)continue;
        float r=(j+.5f)/steps;
        float rgba[]={.045f,.055f,.063f,j==steps?.865f:.865f*r*(2.f-r)};
        tint(rgba);
        if(horiz){
            if(left)pic(a.x-hi,a.y,hi-lo,a.h,0,0,0,0,paper);
            if(right)pic(a.x+a.w+lo,a.y,hi-lo,a.h,0,0,0,0,paper);
        }else{
            if(left)pic(a.x,a.y-hi,a.w,hi-lo,0,0,0,0,paper);
            if(right)pic(a.x,a.y+a.h+lo,a.w,hi-lo,0,0,0,0,paper);
        }
    }
    tint(nullptr);
}
static const char* materialName(I shader){
    auto table=reinterpret_cast<const I*>(MATERIALS);
    if(shader>=table[0] || shader>=16384)return nullptr;
    return reinterpret_cast<const char*>(table[1+shader]);
}
// Renderer names may omit the extension and the material type before '@'.
static bool named(const char* p,const char* key){
    if(!p)return false;
    for(;*key;++key,++p){
        char c=*p;
        if(c>='A' && c<='Z')c+='a'-'A';
        if(c=='\\')c='/';
        if(c!=*key)return false;
    }
    return !*p || *p=='.';
}
// Only sample our own button art. Other 2D materials retain their UVs.
// Recognize only these reserved material names, including a UI prefix.
static int promptBank(I shader){
    auto p=materialName(shader);
    if(!p)return false;
    for(int i=0;i<64&&p[i];++i)if(p[i]=='@'){p+=i+1;break;}
    if(named(p,"gfx/cdpad/cdplus"))return 2;
    for(const char* key="gfx/cdpad/cd1btn";*key;++key,++p){
        char c=*p;
        if(c>='A'&&c<='Z')c+='a'-'A';
        if(c=='\\')c='/';
        if(c!=*key)return false;
    }
    return (p[0]=='0'||p[0]=='1')&&p[1]>='0'&&p[1]<=(p[0]=='0'?'9':'5')&&
           (!p[2]||named(p+2,".tga"));
}
static bool solid(I shader){
    if(shader==*reinterpret_cast<const I*>(WHITE))return true;
    const char* n=materialName(shader);
    return named(n,"white") || named(n,"black") || named(n,"ui/assets/fadebox");
}
static int maskPieces(I shader){
    const char* n=materialName(shader);
    if(!n)return 0;
    const char* file=n;
    for(int j=0;j<64 && n[j];++j)
        if(n[j]=='/' || n[j]=='\\' || n[j]=='@')file=n+j+1;
    if(named(file,"reticle_circle_quarter"))return 4;
    return named(file,"fieldglasses_overlay") ||
           named(file,"overlay_binoculars") || named(file,"scope_overlay_us") ||
           named(file,"scope_overlay_ge") || named(file,"scope_overlay_rs");
}
// The base game reflects a quarter around the moving centre. UO submits one
// whole image. Fill only the complement with a sample from the opaque corner.
static void matte(Rect a,Screen d,I shader){
    float l=a.x>0?a.x:0, t=a.y>0?a.y:0;
    float r=a.x+a.w, b=a.y+a.h;
    if(r>d.w)r=d.w;
    if(b>d.h)b=d.h;
    if(r<=l || b<=t)return;
    auto strip=[shader](float x,float y,float w,float h){
        if(w>0 && h>0)reinterpret_cast<Pic>(PICTURE)(x,y,w,h,.02f,.02f,.02f,.02f,shader);
    };
    strip(0,0,l,d.h);
    strip(r,0,d.w-r,d.h);
    strip(l,0,r-l,t);
    strip(l,b,r-l,d.h-b);
}
API void __cdecl ViewPic(float x,float y,float w,float h,float s,float t,float u,float v,I shader){
    // The queued widescreen clear lands after the immediate movie draw.
    if(I(__builtin_return_address(0))==CLEAR_PC && *reinterpret_cast<const int*>(CLIENT_STATE)==MOVIE_STATE){
        const auto d=size();
        const float edge=Fit::forSize(d.w,d.h).dx;
        auto pic=reinterpret_cast<Pic>(PICTURE);
        pic(0,0,edge,d.h,s,t,u,v,shader);
        pic(d.w-edge,0,edge,d.h,s,t,u,v,shader);
        return;
    }
    const auto orig=reinterpret_cast<Pic>(PICTURE);
    const auto d=size();
    const auto hud=Hud::forSize(d.w,d.h);
    const auto f=hud.fit;
    auto a=hud.map({x,y,w,h});
    const auto approx=[](float x,float y){return x-y<.6f && y-x<.6f;};
    // Native inline images can be non-square after scaling or rounding.
    // A reserved prompt must never sample an entire page of the atlas.
    float rw=w*640.f/d.w,rh=h*480.f/d.h;
    if(rw>0 && rh>0 && s==0 && t==0 && u==1 && v==1){
        if(int kind=promptBank(shader)){
            struct Bank {unsigned edge,x,y,columns,plusX,plusY;};
            #include "pad_banks.hpp"
            // Native UI shaders lack mipmaps. Pick an Adobe-filtered level
            // for the real pixel size, then align all quads at pixel edges.
            const float side=int(a.h+.5f);
            if(side<1)return;
            const auto* bank=banks;
            for(unsigned i=1;i<sizeof(banks)/sizeof(*banks);i++){
                if(side*side<bank->edge*banks[i].edge)break;
                bank=&banks[i];
            }
            const unsigned page=controller::device.model,edge=bank->edge;
            const unsigned l=kind==2?bank->plusX:bank->x+(page%bank->columns)*edge;
            const unsigned y0=kind==2?bank->plusY:bank->y+(page/bank->columns)*edge;
            const float sx=kind==2?1.f/128:1.f/512,sy=sx*.5f;
            orig(float(int(a.x+(a.w-side)*.5f+.5f)),float(int(a.y+(a.h-side)*.5f+.5f)),side,side,
                 l*sx,y0*sy,(l+edge)*sx,(y0+edge)*sy,shader);
            return;
        }
    }
    if(s==0 && t==0 && u==1 && v==1 && rw>=80 && rh>=80){
        int pieces=maskPieces(shader);
        if(pieces){
            Rect box=a;
            if(pieces==4){box.w*=2;box.h*=2;}
            matte(box,d,shader);
            orig(a.x,a.y,a.w,a.h,s,t,u,v,shader);return;
        }
    }
    if(approx(x,0) && approx(y,0) && approx(rw,636) && approx(rh,476)){
        // Center-crop only the blurred backing layer, at uniform cover scale.
        float du=.5f*(1.f-f.sy),dv=.5f*(1.f-f.sx);
        orig(0,0,d.w,d.h,du,dv,1-du,1-dv,shader);return;
    }
    if(approx(x,0) && approx(y,0) && approx(rw,635) && approx(rh,475)){
        orig(0,0,d.w,d.h,0,0,1,1,shader);return;
    }
    if(approx(x,0) && approx(rw,639) && (approx(rh,320)||approx(rh,160))){
        const int split=int((d.h-2*f.dy)*2.f/3+.5f);
        int left=int(f.dx+.5f),top=int(f.dy+.5f),bottom=d.h-top;
        int y0=approx(rh,320)?top:top+split;
        int y1=approx(rh,320)?top+split:bottom;
        orig(left,y0,d.w-left*2,y1-y0,s,t,u,v,shader);return;
    }
    // Some effects deliberately extend beyond the canvas (-10,-10,650,490).
    // Include dialog scrims with a one-pixel bleed, but never resize artwork.
    const bool spans=x<=.6f && x+w>=d.w-.6f;
    const bool covers=spans && y<=.6f && y+h>=d.h-.6f;
    if(spans && ((s==u && t==v) || solid(shader))){
        if(covers){orig(0,0,d.w,d.h,s,t,u,v,shader);return;}
        // Horizontal panels keep their height and baseline next to their text.
        orig(0,a.y,d.w,a.h,s,t,u,v,shader);return;
    }
    const char* name=covers?materialName(shader):nullptr;
    if(named(name,"ui/assets/menu@bloodfade") || named(name,"ui/assets/bloodfade")){
        // Vertical alpha ramp. Preserve the centre, clamp the ends on tall displays.
        if(a.y>0)orig(0,0,d.w,a.y,s,.005f,u,.005f,shader);
        if(a.y+a.h<d.h)orig(0,a.y+a.h,d.w,d.h-a.y-a.h,s,.995f,u,.995f,shader);
        orig(0,a.y,d.w,a.h,s,t,u,v,shader);return;
    }
    const bool top=approx(y,0),bottom=approx(y+h,d.h);
    const bool partial=(top && approx(h,d.h*2.f/3)) || (bottom && approx(h,d.h/3.f));
    const bool banner=approx(rh,240) && approx(y,d.h*.25f);
    if(approx(x,0) && approx(w,d.w) && ((top && bottom) || partial || banner)){
        // Draw the source while its original blend colour is still active.
        orig(a.x,a.y,a.w,a.h,s,t,u,v,shader);
        if(f.dx>0)extend(a,s,t,u,v,shader,f.dx,true,true,true);
        if(f.dy>0 && !banner)extend(a,s,t,u,v,shader,f.dy,false,top,bottom);
        return;
    }
    orig(a.x,a.y,a.w,a.h,s,t,u,v,shader);
}
API void __cdecl ViewGlyph(float* x,float* y,float* w,float* h){
    const auto d=size();
    const auto f=Fit::forSize(d.w,d.h);
    float z=(d.w*3>d.h*4)?d.h/480.f:d.w/640.f;
    float vx=x?*x:0,vy=y?*y:0;
    if(x)*x=vx*z+f.dx;
    if(y)*y=vy*z+f.dy;
    if(x && y)Hud::forSize(d.w,d.h).place(*x,*y,vx,vy);
    if(w)*w*=z;
    if(h)*h*=z;
}
using Gradient=void(__cdecl*)(float,float,float,float,I,I,I,I,I,I,I);
// Move the entire text run before the engine queues its shadow, icons and
// glyphs. Neither entry point is used by the interactive menu.
using TextRun=I(__cdecl*)(float,float,I,I,I,I,I,I,I);
#include "pad_inline.hpp"
API I __cdecl ViewNotice(float x,float y,I font,I scale,I colour,I text,I a,I b,I c){
    auto d=size();
    auto h=Hud::forSize(d.w,d.h);
    if(font==0 && ((x>=0 && x<=8) || x==135)){
        const bool top=x<=4 && y<150;
        if(x==135 && text && b>0 && b<=pad::prompt::Max){
            // Captions wrap by character count. Check the advance in
            // the actual font before moving the already wrapped line.
            const float room=(d.w-2*h.insetX())/h.z-x-16;
            const int width=MeasureNotice(text,font,scale,a,b);
            if(room>0 && width>room)
                scale=__builtin_bit_cast(I,__builtin_bit_cast(float,scale)*((room-1)/width));
        }
        x+=((x<=8?8-x:0)+(h.insetX()-h.fit.dx)/h.z);
        y+=(top?1:-1)*(h.insetY()-h.fit.dy)/h.z;
    }
    // The campaign stacks bold instructions upward at a 16-unit pitch.
    // Space the whole stack (including ordinary objective lines) so two
    // consecutive icons at the same x never sit on each other's edges.
#if !PAD_MP
    if(font==4 && c==3 && scale==0x3eaaaaab && y>=80 && y<=176 && b>0 && b<=pad::prompt::Max){
        y-=(176-y)*.25f;
        // The caller centers the line before dispatch. Only a line wider
        // than the safe area needs measuring again after a device change.
        if(x<26 && text){
            const int width=MeasureNotice(text,font,scale,a,b);
            if(width>588){
                scale=__builtin_bit_cast(I,__builtin_bit_cast(float,scale)*(586.f/width));
                x=(640.f-MeasureNotice(text,font,scale,a,b))*.5f;
            }
        }
    }
#endif
    return (*reinterpret_cast<TextRun*>(NOTICES))(x,y,font,scale,colour,text,a,b,c);
}
API I __cdecl ViewLabel(float x,float y,I font,I scale,I colour,I text,I a,I b,I c){
    // The timer and the spectator title used to get the safe-zone delta
    // independently of the follow hints. Keep the whole stack together.
    bool anchor=y>=450 && y<=480 && x>=200 && x<=440;
#if PAD_MP
    if(!a && !b && c==3){
        constexpr int first=EXPANSION?416:426;
        if(font==0 && scale==0x3e555555 && x==240 &&
           (y==first || y==first+10 || y==first+20)){
            // Measure the actual localized text, including current binds.
            using Measure=int(__cdecl*)(I,I,I,I,I);
            auto measure=*reinterpret_cast<Measure*>(LABELS-8);
            if(text && measure){
                int width=measure(text,font,scale,0,0);
                if(width>0 && width<=604)x=(640-width)*.5f;
                else if(width>604 && width<=4096){
                    scale=__builtin_bit_cast(I,__builtin_bit_cast(float,scale)*(604.f/width));
                    x=18;
                }
            }
            y=410+(y-first)*1.2f;anchor=true;
        }else if(font==0 && scale==0x3eaaaaab && y==first-12){
            y=396;anchor=true;
        }else if(font==4 && scale==0x3eaaaaab && y==first+27){
            y=453;anchor=true;
        }
    }
#endif
    if(anchor){
        auto d=size();
        auto h=Hud::forSize(d.w,d.h);
        y+=(h.fit.dy-h.insetY())/h.z;
    }
    return (*reinterpret_cast<TextRun*>(LABELS))(x,y,font,scale,colour,text,a,b,c);
}
API void __cdecl ViewGradient(float x,float y,float w,float h,I s,I t,I u,I v,I shader,I color,I kind){
    const auto d=size();
    auto a=Hud::forSize(d.w,d.h).map({x,y,w,h});
    if(x<=.6f && x+w>=d.w-.6f && solid(shader)){
        a.x=0;a.w=d.w;
        if(y<=.6f && y+h>=d.h-.6f){a.y=0;a.h=d.h;}
    }
    reinterpret_cast<Gradient>(GRADIENT)(a.x,a.y,a.w,a.h,s,t,u,v,shader,color,kind);
}
using Rotated=void(__cdecl*)(float,float,float,float,I,I,I,I,I,I);
using Quad=void(__cdecl*)(const float*,const float*,I);
API void __cdecl ViewQuad(const float* vertices,const float* tex,I shader){
    const auto d=size();
    auto hud=Hud::forSize(d.w,d.h);
    float cx=0,cy=0;
    for(int j=0;j<8;j+=2){cx+=vertices[j]*.25f;cy+=vertices[j+1]*.25f;}
    auto fit=hud.fit;
    hud.place(fit.dx,fit.dy,cx*640/d.w,cy*480/d.h);
    float screen[8];
    for(int i=0;i<8;i+=2){
        screen[i]=fit.dx+vertices[i]*fit.sx;
        screen[i+1]=fit.dy+vertices[i+1]*fit.sy;
    }
    reinterpret_cast<Quad>(QUAD)(screen,tex,shader);
}
API void __cdecl ViewRotated(float x,float y,float w,float h,I s,I t,I u,I v,I rot,I shader){
    const auto d=size();
    auto a=Hud::forSize(d.w,d.h).map({x,y,w,h});
    reinterpret_cast<Rotated>(ROTATED)(a.x,a.y,a.w,a.h,s,t,u,v,rot,shader);
}
