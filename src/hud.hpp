#pragma once
#include "aspect.hpp"
namespace display {
struct Hud {
    float width,height,z;
    Fit fit;
    static Hud forSize(float w,float h){
        return {w,h,w*3>h*4?h/480.f:w/640.f,Fit::forSize(w,h)};
    }
    // Eight virtual units are already inside the artwork. Keep group
    // offsets intact, including transparent padding around the compass.
    float insetX() const {return width*.04f-8*z;}
    float insetY() const {return height*.04f-8*z;}
    void place(float& x,float& y,float vx,float vy) const {
        if(vy<295 || vy>535)return;
        // The stance panel submits one tagged coordinate per glyph. The
        // end of a sentence can extend well beyond the parent panel.
        if(vx>900 && vx<1024+640){
            x+=(insetX()-fit.dx)-1024*z;
        }else if(vx>2250 && vx<2730){
            x+=(fit.dx-insetX())-2048*z;
        }else return;
        y+=fit.dy-insetY();
    }
    Rect map(Rect r) const {
        auto a=fit.map(r);
        place(a.x,a.y,r.x*640/width,r.y*480/height);
        return a;
    }
};
}
