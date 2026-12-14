// Offline texture cache for the local renderer. No external image dependencies.
#include <array>
#include <vector>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fcntl.h>
#include <io.h>
using namespace std;
using Color=array<float,3>;
using Byte=unsigned char;
using Pixel=array<Byte,3>;
static void check(bool x){if(!x)exit(3);}
static vector<Pixel> source(1024*768);
static Pixel rgb565(int c){return {Byte((c&31)*255/31),Byte(((c>>5)&63)*255/63),Byte((c>>11)*255/31)};}
static void readtile(int offset,int h){
    uint32_t n;
    check(fread(&n,4,1,stdin)==1 && n>128 && n<3000000);
    vector<Byte> a(n);
    check(fread(a.data(),1,n,stdin)==n);
    auto word=[&](int i){return a[i]+256*a[i+1];};
    if(a[0]=='D'){
        check(word(12)==h && word(16)==1024 && a[87]=='1' && n>=128u+512u*h);
        int pos=128;
        for(int y=0;y<h;y+=4)for(int x=0;x<1024;x+=4,pos+=8){
            int p=word(pos),q=word(pos+2);
            Pixel map[]={rgb565(p),rgb565(q),{},{}};
            for(int k=0;k<3;k++){
                int v=map[0][k],u=map[1][k];
                map[2][k]=(p>q)?(2*v+u)/3:(v+u)/2;
                map[3][k]=(p>q)?(v+2*u)/3:0;
            }
            for(int j=0;j<4;j++)for(int i=0;i<4;i++)
                source[(offset+y+j)*1024+x+i]=map[(a[pos+4+j]>>(2*i))&3];
        }
    }else{
        int bpp=a[16]/8;
        check(a[2]==2 && word(12)==1024 && word(14)==h && (bpp==3||bpp==4) && n>=18u+a[0]+1024*h*bpp);
        for(int y=0;y<h;y++)for(int x=0;x<1024;x++){
            int i=18+a[0]+(((a[17]&32)?y:h-1-y)*1024+x)*bpp;
            source[(offset+y)*1024+x]={a[i],a[i+1],a[i+2]};
        }
    }
}
constexpr int W=512,H=W*3/4;
using Buffer=vector<Color>;
static void gaussian(const Buffer& data,Buffer& result,bool vertical){
    constexpr int R=7;
    constexpr double sigma=2.25; // 4.5 texels on the original 1024 x 768 canvas
    float tap[2*R+1];double total=0;
    for(int i=-R;i<=R;i++)total+=(tap[R+i]=float(exp(-.5*i*i/(sigma*sigma))));
    for(float& t:tap)t/=total;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        Color value{};
        for(int i=-R;i<=R;i++){
            int j=vertical?clamp(y+i,0,H-1)*W+x:y*W+clamp(x+i,0,W-1);
            for(int c=0;c<3;c++)value[c]+=tap[i+R]*data[j][c];
        }
        result[y*W+x]=value;
    }
}
static void header(){
    Byte hdr[18]={0,0,2};hdr[13]=hdr[15]=W/256;hdr[16]=32;hdr[17]=8;
    fwrite(hdr,1,18,stdout);
}
int main(int argc,char**){
    _setmode(_fileno(stdin),_O_BINARY);_setmode(_fileno(stdout),_O_BINARY);
    if(argc>1){
        header();
        for(int y=0;y<W;y++)for(int x=0;x<W;x++){
            double a=(2.*x+1-W)/(W-1),b=(2.*y+1-W)/(W-1);
            double r=clamp((sqrt(a*a+b*b)-.36)/1.04,0.,1.);
            Byte shade[]={14,10,8,Byte(round(255*(.04+.32*r*r*(3-2*r))))};
            fwrite(shade,1,4,stdout);
        }
        return 0;
    }
    readtile(0,512);readtile(512,256);
    Buffer color(W*H),work(W*H);
    float linear[256];
    for(int v=0;v<256;v++)linear[v]=powf(v/255.f,2.2f);
    for(int y=0;y<768;y++)for(int x=0;x<1024;x++)
        for(int k=0;k<3;k++)color[(y/2)*W+x/2][k]+=linear[source[y*1024+x][k]]/4;
    // Only the duplicate layer: continue the local colours across the title.
    // This keeps a second partial wordmark out of wide and portrait margins.
    constexpr int l=282,r=501,t=34,b=131;
    for(int y=t+1;y<b;y++)for(int x=l+1;x<r;x++){
        float u=float(x-l)/(r-l),v=float(y-t)/(b-t);
        float a=u*(1-u)*(r-l),d=v*(1-v)*(b-t);
        for(int k=0;k<3;k++){
            float row=(1-u)*color[y*W+l][k]+u*color[y*W+r][k];
            float col=(1-v)*color[t*W+x][k]+v*color[b*W+x][k];
            color[y*W+x][k]=(row*d+col*a)/(a+d);
        }
    }
    gaussian(color,work,false);gaussian(work,color,true);
    // The original renderer requires power-of-two dimensions. The 4:3
    // virtual surface restores the isotropic filter at composition time.
    header();
    for(int y=W-1;y>=0;y--)for(int x=0;x<W;x++){
        float pos=clamp((y+.5f)*.75f-.5f,0.f,float(H-1));
        int j=int(pos);
        Byte b[4]={0,0,0,255};
        for(int k=0;k<3;k++){
            float v=color[j*W+x][k],u=color[min(H-1,j+1)*W+x][k];
            b[k]=Byte(roundf(255.f*powf(clamp((v+(u-v)*(pos-j))*.78f,0.f,1.f),1.f/2.2f)));
        }
        fwrite(b,1,4,stdout);
    }
    return 0;
}
