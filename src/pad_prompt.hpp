#pragma once
#include "pad.hpp"

namespace pad::prompt {
// Keep the action, not a translated key name, in the game's cached text.
// Markers are short enough for the stock binding buffers. No material path
// is ever accepted from a translation, a script, a player name or chat.
enum Extra { Forward=Count,Backward,StrafeLeft,StrafeRight,Move,Look,ToggleOnly,
             GoCrouch,HoldCrouch,Lower,Raise,MoveUp,HoldProne,ToggleProne,Total };
// Keep alternate PC bindings distinct until the controller is actually used.
// A keyboard can have both C (gocrouch) and Up (togglecrouch) bound.
inline int actionFor(int a){
 switch(a){
 case GoCrouch:case HoldCrouch:case Lower:return Crouch;
 case Raise:case MoveUp:return Jump;
 case HoldProne:case ToggleProne:return Prone;
 default:return a;
 }
}
inline const char* alias(int action){
 constexpr const char* names[]={"gocrouch","+movedown","lowerstance","raisestance",
                               "+moveup","+prone","toggleprone"};
 return action>=GoCrouch&&action<Total?names[action-GoCrouch]:nullptr;
}
using Word=unsigned short;
constexpr int Max=1023, TagSize=5;
inline void tag(char* dst,int action){
 dst[0]='_';dst[1]='P';dst[2]=char('0'+action/10);dst[3]=char('0'+action%10);dst[4]='_';dst[5]=0;
}
template<typename T> inline int read(const T* p,int available){
 if(available<TagSize)return -1;
 for(int i=0;i<TagSize;i++)if(unsigned(p[i])>0x9ff)return -1;
 if((p[0]&255)!='_'||((p[1]&255)|32)!='p'||(p[4]&255)!='_')return -1;
 const unsigned tens=(p[2]&255)-'0',units=(p[3]&255)-'0';
 if(tens>9||units>9||10*tens+units>=Total)return -1;
 return 10*tens+units;
}
// Console lines are padded to the window width. Only switch the verb of
// an exact tagged instruction, never a substring of a normal message.
inline bool matchesCue(const Word* p,int count,const char* pattern,int action,int* original=nullptr){
 if(!p||!pattern||count<TagSize||count>Max)return false;
 int at=0;
 bool tagged=false;
 while(*pattern){
  if(at>=count)return false;
  if(*pattern=='%'){
   const int id=read(p+at,count-at);
   if(tagged||pattern[1]!='s'||actionFor(id)!=action)return false;
   if(original)*original=id;
   tagged=true;pattern+=2;at+=TagSize;
  }else if((p[at]&255)==static_cast<unsigned char>(*pattern)){++pattern;++at;}
  else return false;
 }
 while(at<count&&((p[at]&255)==' '||!(p[at]&255)))++at;
 return tagged&&at==count;
}
// A campaign script may still be showing a controller hint after the
// player goes back to the keyboard. Respect the actual bound command first.
inline const char* keyboardCommand(int action,const Settings& s,int choice){
 if(!choice){
  if(action==ToggleOnly)return "togglecrouch";
  if(auto command=alias(action))return command;
  constexpr const char* walk[]={"+forward","+back","+moveleft","+moveright"};
  if(action>=Forward&&action<Move)return walk[action-Forward];
  return binding(action,s).command;
 }
 switch(action){
 case Crouch:return choice==1?"gocrouch":choice==2?"+movedown":choice==3?"lowerstance":nullptr;
 case Aim:return choice==1?"toggle cl_run":nullptr;
 case Jump:return choice==1?"+moveup":choice==2?"raisestance":nullptr;
 case Prone:return choice==1?"toggleprone":choice==2?"+prone":nullptr;
 default:return nullptr;
 }
}
inline U keys(int action,const Settings& s){
 action=actionFor(action);
 if(action==ToggleOnly)return 0;
 if(action==Look)return s.swap?LS:RS;
 if(action>=Forward)return s.swap?RS:LS;
 return binding(action,s).keys;
}
inline int column(U k){
 constexpr U order[]={A,B,X,Y,Back,Start,LB,RB,LT,RT,LS,RS,Up,Down,Left,Right};
 for(int i=0;i<16;i++)if(k==order[i])return i;
 return -1;
}
struct Line {
 Word data[Max+1];
 int length;
 bool add(Word w){
  if(length==Max)return false;
  data[length++]=w;return true;
 }
 // The native notification parser accepts RGB, size (32 = one em),
 // then contiguous 0x12xx bytes. A non-image word must end every name.
 bool image(int id){
  const bool plus=id==16;
  if(id<0||id>16||Max-length<24)return false;
  add(0x0dff);add(0x0eff);add(0x0fff);
  // The Adobe sheet has a transparent safety border. Reserve the full
  // advance for the larger quad, including both halves of a chord.
  const unsigned side=plus?32:41;
  add(0x1000|side);add(0x1100|side);
  for(auto p=plus?"gfx/cdpad/cdplus":"gfx/cdpad/cd1btn";*p;++p)add(0x1200|*p);
  if(!plus){add(0x1230+id/10);add(0x1230+id%10);}
  return true;
 }
 bool icon(U k){
  U mod=k&(LB|RB|Back);
  if(mod&&mod!=k){
   if(!image(column(mod))||!image(16))return false;
   k^=mod;
  }
  return image(column(k));
 }
 // Notices are counted color/glyph pairs (not UTF-16 or NUL-terminated).
 // Plain labels are C strings with optional Quake color escapes.
 template<class T,class Keyboard>
 bool compose(const T* p,int limit,const Settings& s,bool active,Keyboard key){
  constexpr bool plain=sizeof(T)==1;
  if(!p||(!plain&&(limit<TagSize||limit>Max)))return false;
  int n=0;
  if(plain){
   const int cap=limit>0&&limit<Max?limit:Max;
   while(n<cap&&p[n])n++;
   if(n==Max&&limit!=Max)return false;
  }else{
   n=limit;
   // Don't let a wide console's space padding consume the icon budget.
   while(n>0&&unsigned(p[n-1])<=0x9ff&&(p[n-1]&255)==' ')--n;
  }
  int first=0;
  while(first<=n-TagSize&&((p[first]&255)!='_'||read(p+first,n-first)<0))++first;
  if(first>n-TagSize)return false;
  length=0;
  unsigned color=7;
  for(int i=0;i<n;){
   const int c=p[i]&255;
   if(plain&&c=='^'&&i+1<n&&p[i+1]>='0'&&p[i+1]<='7'){
    color=p[i+1]-'0';i+=2;continue;
   }
   int a=c=='_'?read(p+i,n-i):-1;
   if(a<0){
    if(!add(plain?Word((color<<8)|c):Word(p[i])))return false;
    ++i;continue;
   }
   i+=TagSize;
   // "Press again to stand" is only true for a toggle. Suppress this
   // cached row if the keyboard uses separate crouch and stand commands.
   if(a==ToggleOnly){
    if(read(p+i,n-i)!=Crouch)return false;
    char ignored[64];
    if(!active&&!key(a,ignored)){length=0;data[0]=0;return true;}
    continue;
   }
   // Keep the PC's [%s] template intact up to formatting. Only remove
   // matched key brackets, never punctuation belonging to the message.
   if(length&&(data[length-1]&255)=='['){
    // cgame joins two keyboard bindings with localized KEY_OR. Both
    // can resolve to the same controller button (C and Alt, for example).
    // Collapse only a bracketed pair of identical action tags.
    if(active&&i<n&&(p[i]&255)!=']'){
     for(int j=i;j<=n-TagSize-1&&j<=i+16;j++){
      int ch=p[j]&255;
      if(ch=='['||ch==']'||ch<' ')break;
      if(ch!='_')continue;
      if(read(p+j,n-j)==a&&(p[j+TagSize]&255)==']')i=j+TagSize;
      break;
     }
    }
    if(i<n&&(p[i]&255)==']'&&active){--length;++i;}
   }
   if(active){
    if(!icon(keys(a,s)))return false;
   }else{
    char buf[64];
    if(!key(a,buf))return false;
    bool wrap=!plain&&(actionFor(a)<Count||a==Forward)&&(!length||(data[length-1]&255)!='[');
    if(wrap&&!add((color<<8)|'['))return false;
    for(auto q=buf;*q;q++)if(!add((color<<8)|static_cast<unsigned char>(*q)))return false;
    if(wrap&&!add((color<<8)|']'))return false;
   }
  }
  if(length&&(data[length-1]>>8)==0x12&&!add(0x0720))return false;
  data[length]=0;
  return length>0;
 }
};
} // namespace pad::prompt
