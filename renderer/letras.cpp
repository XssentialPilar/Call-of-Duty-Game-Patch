// Build coverage maps for the fixed-function renderer. Keep texture coordinates
// and metrics in the original virtual units. No change to the icon font.
#include <array>
#include <algorithm>
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fcntl.h>
#include <io.h>
using namespace std;
using Byte=unsigned char;
constexpr int N=256,S=4;
static Byte dds[128+N*N];
static float mask[N][N];
static uint32_t out[N*S][N*S];
float cubic(float a,float b,float c,float d,float t){
    return b+.5f*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));
}
int main(){
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
    if(fread(dds,1,sizeof dds,stdin)!=sizeof dds || memcmp(dds+84,"DXT5",4))return 1;
    const Byte* p=dds+128;
    for(int y=0;y<N;y+=4)for(int x=0;x<N;x+=4,p+=16){
        float alpha[8]={float(p[0]),float(p[1]),0,0,0,0,0,255};
        int n=p[0]>p[1]?7:5;
        for(int i=1;i<n;i++)alpha[i+1]=((n-i)*alpha[0]+i*alpha[1])/n;
        uint64_t bits=0;
        memcpy(&bits,p+2,6);
        for(int j=0;j<16;j++,bits>>=3)mask[y+j/4][x+j%4]=alpha[bits&7]/255.f;
    }
    const auto limit=[](int a){return clamp(a,0,N-1);};
    for(int y=0;y<N*S;y++)for(int x=0;x<N*S;x++){
        float u=(x+.5f)/S-.5f,v=(y+.5f)/S-.5f;
        int a=int(floorf(u)),b=int(floorf(v));
        float row[4];
        for(int j=0;j<4;j++){
            auto r=mask[limit(b+j-1)];
            row[j]=cubic(r[limit(a-1)],r[limit(a)],r[limit(a+1)],r[limit(a+2)],u-a);
        }
        float m=clamp(cubic(row[0],row[1],row[2],row[3],v-b),0.f,1.f);
        // Bring the transition closer to the half-coverage contour without
        // hard thresholding hairlines or producing ringing on empty texels.
        m+=.68f*m*(1-m)*(2*m-1);
        out[N*S-1-y][x]=0xffffffu|(uint32_t(roundf(255*m))<<24);
    }
    Byte hdr[18]={0,0,2};hdr[13]=hdr[15]=S;hdr[16]=32;hdr[17]=8;
    return fwrite(hdr,1,18,stdout)!=18 || fwrite(out,1,sizeof out,stdout)!=sizeof out;
}
