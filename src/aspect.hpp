#pragma once
// The screen origin is local to each view. Preserve the entire 640x480 design.
namespace display {
struct Rect {float x,y,w,h;};
struct Fit {
    float sx,sy,dx,dy;
    static Fit forSize(float w,float h){
        if(!(w>0 && h>0))return {1,1,0,0};
        if(3*w>4*h)return {4*h/(3*w),1,(w-4*h/3)*.5f,0};
        return {1,3*w/(4*h),0,(h-3*w/4)*.5f};
    }
    Rect map(Rect r) const {
        return {dx+r.x*sx,dy+r.y*sy,r.w*sx,r.h*sy};
    }
};
struct Half {float x,y;};
inline Half frustum(float ratio,float originalHalfWidth){
    float y=originalHalfWidth*.75f;
    return ratio>4.f/3 ? Half{ratio*y,y}:Half{originalHalfWidth,originalHalfWidth/ratio};
}
}
