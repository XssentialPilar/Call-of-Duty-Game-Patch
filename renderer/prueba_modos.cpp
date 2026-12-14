// Native list regression test with simulated driver output. Does not set a display mode.
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <cstring>
static std::map<std::string,std::string> vars;
static int maximum;
static int* get(const char* name,const char*,int){
 static int fields[9];fields[8]=std::atoi(vars[name].c_str());return fields;
}
static void assign(const char* key,const char* value,int){vars[key]=value;}
static int __stdcall enumerate(const char*,int i,void* dm){
 if(i>4)return 0;
 int w=i==0?640:i==1?1920:i==2?3840:maximum;
 int h=i==0?480:i==1?1200:i==2?2160:maximum*10/16;
 std::memcpy((char*)dm+108,&w,4);std::memcpy((char*)dm+112,&h,4);return 1;
}
static auto api=enumerate;
#define CVGET ::get
#define CVSET assign
#define ENUMMODE &api
#define FINDPK &api
#define CLOSEPK &api
#define EXPANSION 0
#define API
#define ADDCMD 0
#define STARTVARS 0
#include "video.hpp"
int main(){
 for(int limit:{1920,7680,8192,15360,16384}){
  maximum=limit;vars.clear();video::put("cd_deskw",1920);video::put("cd_deskh",1200);
  video::open();
  int prev=limit+1,n=0;
  do{
   for(int i=0;i<10;i++){
    auto row=vars["cd_row"+std::to_string(i)];
    if(row.empty())continue;
    int w,h;assert(std::sscanf(row.c_str(),"%d x %d",&w,&h)==2);
    if(!n)assert(w==limit);
    assert(w<prev && video::ratio({w,h},{16,10}));
    prev=w;n++;
   }
   video::next();
  }while(video::value("cd_page"));
  assert(prev==768);
  std::printf("%d x %d: %d options, minimum width %d\n",limit,limit*10/16,n,prev);
 }
}
