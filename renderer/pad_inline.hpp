// Reuse the renderer's own scrolling, alpha, font shadow and material lookup.
// Both text exports must measure exactly the same run as the one they submit.
namespace controller {
using Metric=int(__cdecl*)(I,I,I,I,I);
static int boundKey(int action){
 auto binds=reinterpret_cast<Str*>(PAD_BINDS);
 for(int rank=0;;++rank){
  Str cmd=prompt::keyboardCommand(action,device.settings,rank);
  if(!cmd)return -1;
  for(int i=0;i<256;++i){
   Str bind=binds[3*i];
   if(bind&&*bind&&sameCommand(cmd,bind))return i;
  }
 }
}
static bool boundName(int action,char* dst){
 auto k=boundKey(action);
 if(k<0)return false;
 if(k==32&&device.language==4){append(dst,"Espacio");return true;}
 // Only the game's trusted key callback can supply a localization key.
 char raw[64];raw[0]=0;
 asm volatile("call *%3":"+a"(k):"b"(raw),"S"(64),"r"(PAD_ORIG_KEY):"ecx","edx","cc","memory");
 raw[63]=0;
 Str name=raw;
 if(prompt_formats::starts(raw,"KEY_")){
  auto translated=PadText(0,raw);
  name=translated&&*translated&&!prompt_formats::starts(translated,"KEY_")?translated:raw+4;
 }
 int n=0;while(name[n]&&n<63){dst[n]=name[n];++n;}
 dst[n]=0;return n!=0;
}
static bool keyboard(int action,char* dst){
 if(action==prompt::ToggleOnly)return boundKey(action)>=0;
 if(action==prompt::Look){append(dst,device.language==4?"el rat\363n":"Mouse");return true;}
 if(action==prompt::Move){
  int length=0;
  for(int a=prompt::Forward;a<prompt::Move;++a){
   char name[64];
   if(!boundName(a,name))continue;
   int n=0;while(name[n])++n;
   if(length+n+(length!=0)>63)break;
   if(length)dst[length++]='/';
   append(dst+length,name);length+=n;
  }
  if(length)return true;
 }else if(boundName(action,dst))return true;
 append(dst,"-");return true;
}
// The stock notice routine passes the *remaining* count to its glyph
// width routine. A button near the end of a long line therefore jumps
// back over the last words. Measure each complete text run separately.
// The renderer still owns font metrics, bitmap registration and fading.
static int layout(prompt::Line& run,I font,I scale,I fixed,float x=0,float y=0,I colour=0,I style=0){
 auto measure=reinterpret_cast<Metric>(STOCK_MeasureNotice);
 auto draw=reinterpret_cast<TextRun>(STOCK_DrawNotice);
 int advance=0;
 for(int i=0;i<run.length;){
  int start=i;
  auto image=[](unsigned code){return code>=13&&code<=18;};
  const bool graphic=image(run.data[i]>>8);
  while(i<run.length&&image(run.data[i]>>8)==graphic)++i;
  auto ptr=I(run.data+start);
  int n=i-start;
  // A material must have a following non-name word, even at end of line.
  auto saved=run.data[i];
  if(graphic){
   // Bold training rows have extra leading. Use it for larger symbols,
   // keeping the smaller stance text at its own native line spacing.
   if(font==4){
    for(int j=start;j<i;j++){
     unsigned field=run.data[j]>>8;
     if(field==16||field==17)run.data[j]+=3;
    }
   }
   run.data[i]=0x0720;++n;
  }
  int w=measure(ptr,font,scale,fixed,n);
  if(colour){
   // Keep the engine shadow. Add a fine dark edge on the sunlit side
   // of bold tutorial lettering, never under the button artwork.
   if(!graphic&&font==4&&style==3){
    prompt::Word edge[128];
    int used=0;
    while(used<n&&used<127&&(run.data[start+used]&255)){
     edge[used]=run.data[start+used]&255;++used;
    }
    edge[used]=0;
    float ink[4];ink[0]=ink[1]=ink[2]=0;ink[3]=reinterpret_cast<const float*>(colour)[3]*.72f;
    if(used){
     draw(x+advance-.6f,y,font,scale,I(ink),I(edge),fixed,used,0);
     draw(x+advance,y-.6f,font,scale,I(ink),I(edge),fixed,used,0);
    }
   }
   draw(x+advance,y,font,scale,colour,ptr,fixed,n,style);
  }
  run.data[i]=saved;
  advance+=w;
  if(!graphic&&i<run.length&&(run.data[i-1]&255)==' ')
   advance+=int(8.f*__builtin_bit_cast(float,scale)+.5f);
 }
 return advance;
}
// Only rewrite a complete, internally tagged training cue. This also
// avoids treating player names, other script messages or fragments of
// wrapped subtitles as controls.
template<class T>
static bool compose(prompt::Line& run,I text,I count){
 auto p=reinterpret_cast<const T*>(text);
 if(!device.initialized||!p)return false;
#if !PAD_MP
 if constexpr(sizeof(T)==2){
  if(device.language==4&&count>=prompt::TagSize&&count<=prompt::Max){
   for(auto& cue:pad_tutorial::spanishCues){
    int action=cue.action;
    Str pattern=padPrompts()?cue.desktop:cue.button;
    if(!prompt::matchesCue(p,count,pattern,cue.action,&action))continue;
    Str target=padPrompts()?cue.button:cue.desktop;
    if(!padPrompts()&&cue.action==Prone){
     int k=boundKey(action);
     if(k>=0&&sameCommand(reinterpret_cast<Str*>(PAD_BINDS)[3*k],"+prone"))
      target="Mant\351n [%s] para tumbarte.";
    }
    if(!padPrompts()&&cue.toggle){
     int k=boundKey(Aim);
     if(k>=0&&!sameCommand(reinterpret_cast<Str*>(PAD_BINDS)[3*k],"toggle cl_run"))
      target=cue.button;
    }
    char result[128];auto dst=result;
    while(*target&&dst<result+120){
     if(*target=='%'){dst=append(dst,device.labels[action]);target+=2;}
     else *dst++=*target++;
    }
    if(*target)break;
    *dst=0;
    return run.compose(reinterpret_cast<unsigned char*>(result),0,device.settings,padPrompts(),keyboard);
   }
  }
 }
#endif
 return run.compose(p,int(count),device.settings,padPrompts(),keyboard);
}
template<class T>
static int width(I text,I font,I scale,I fixed,I count){
 prompt::Line run;
 if(compose<T>(run,text,count))
  return layout(run,font,scale,fixed);
 return reinterpret_cast<Metric>(sizeof(T)==1?STOCK_MeasureLabel:STOCK_MeasureNotice)(text,font,scale,fixed,count);
}
template<class T>
static I submit(float x,float y,I font,I scale,I colour,I text,I fixed,I count,I style){
 prompt::Line run;
 if(colour&&compose<T>(run,text,count))
  return layout(run,font,scale,fixed,x,y,colour,style);
 return reinterpret_cast<TextRun>(sizeof(T)==1?STOCK_DrawLabel:STOCK_DrawNotice)(x,y,font,scale,colour,text,fixed,count,style);
}
}
API int __cdecl MeasureLabel(I t,I f,I s,I a,I n){
 return controller::width<unsigned char>(t,f,s,a,n);
}
API int __cdecl MeasureNotice(I t,I f,I s,I a,I n){
 return controller::width<pad::prompt::Word>(t,f,s,a,n);
}
API I __cdecl DrawLabel(float x,float y,I f,I s,I colour,I t,I a,I n,I style){
 return controller::submit<unsigned char>(x,y,f,s,colour,t,a,n,style);
}
API I __cdecl DrawNotice(float x,float y,I f,I s,I colour,I t,I a,I n,I style){
 return controller::submit<pad::prompt::Word>(x,y,f,s,colour,t,a,n,style);
}
