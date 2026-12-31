#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0501
#include <windows.h>
#include <shlobj.h>
#include <commctrl.h>
#include <initializer_list>
#include "inflate.h"
extern "C" void* memcpy(void*d,const void*s,size_t n){return cod1_memcpy(d,s,n);}
extern "C" void* memset(void*d,int v,size_t n){return cod1_memset(d,v,n);}
using S=const wchar_t*;
struct Build{S name;DWORD before,after;BYTE old[32],now[32];};
struct Text{int id;S name,install,cancel,browse,desc,folder,restore,need,ok,error,confirm;};
#include "data.h"
using Path=wchar_t[ MAX_PATH ];
static Path root,problem;
static HINSTANCE app;
static bool exists(S p){return GetFileAttributes(p)!=INVALID_FILE_ATTRIBUTES;}
static bool plain(S p,bool dir=false){
 DWORD a=GetFileAttributes(p);
 return a!=INVALID_FILE_ATTRIBUTES && !(a&FILE_ATTRIBUTE_REPARSE_POINT) && !!(a&FILE_ATTRIBUTE_DIRECTORY)==dir;
}
static void path(wchar_t*p,S file){wsprintf(p,L"%s\\%s",root,file);}
struct Buf{
 BYTE* b=nullptr;DWORD n=0;
 ~Buf(){if(b)HeapFree(GetProcessHeap(),0,b);}
 bool alloc(DWORD len){n=len;b=(BYTE*)HeapAlloc(GetProcessHeap(),0,n+1);return b!=nullptr;}
 bool read(S file){
  if(!plain(file))return false;
  HANDLE h=CreateFile(file,GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,0,nullptr);
  if(h==INVALID_HANDLE_VALUE)return false;
  DWORD hi=0,len=GetFileSize(h,&hi),got;
  bool ok=!hi && len<=32*1024*1024 && alloc(len)&&ReadFile(h,b,n,&got,nullptr)&&got==n;
  CloseHandle(h);return ok;
 }
 bool match(const BYTE* hash){BYTE x[32];sha256_compute(b,n,x);return mem_eq(x,hash,32);}
 bool matchesPriorPad(int i){
  BYTE hash[32];sha256_compute(b,n,hash);
  for(auto version:padHistory)if(mem_eq(hash,version[i],32))return true;
  return false;
 }
};
static bool save(S file,const BYTE* b,DWORD n){
 HANDLE h=CreateFile(file,GENERIC_WRITE,0,nullptr,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,nullptr);
 if(h==INVALID_HANDLE_VALUE)return false;
 DWORD done;bool ok=WriteFile(h,b,n,&done,nullptr)&&done==n&&FlushFileBuffers(h);
 CloseHandle(h);if(!ok)DeleteFile(file);return ok;
}
static const BYTE* data(int id,DWORD& n){
 HRSRC r=FindResource(app,MAKEINTRESOURCE(id),RT_RCDATA);
 if(!r)return nullptr;
 n=SizeofResource(app,r);return (BYTE*)LockResource(LoadResource(app,r));
}
static constexpr int priorPad=1<<12; // a previous client still owns the shared DLL
static int detect(){
 if(!root[0]||lstrlen(root)>194||!plain(root,true))return 0;
 int flags=0;
 for(int i=0;i<4;i++){
  Path p;path(p,i<2?L"main":L"uo");
  if(!plain(p,true))continue;
  auto& k=builds[i];path(p,k.name);Buf a;
  if(!a.read(p))continue;
  if((a.n==k.before&&a.match(k.old))||a.match(v16[i])||a.match(v15[i])||a.match(v14[i])||a.match(v13[i])||a.match(previous[i])||a.match(prior[i]))flags|=1<<i;
  else if(a.n==k.after&&a.match(k.now))flags|=16<<i;
  else if(a.matchesPriorPad(i))flags|=priorPad|(1<<i);
  else flags|=256<<i;
 }
 return flags;
}
struct Entry{
 Path file,bak,tmp,hold;
 bool was,staged,moved,published,remove,keep,verifyHeld;
 BYTE sum[32],heldHash[32];
 bool plan(S rel,bool undo,const BYTE* before=nullptr,const BYTE* after=nullptr,bool reuse=false,bool organized=false){
  path(file,rel);lstrcpy(problem,file);
  wsprintf(bak,L"%s.cod1-original",file);
  if(before&&(!reuse||organized)){
   if(!undo && exists(bak))return false;
   wsprintf(bak,L"%s\\backup-og-exe\\%s",root,rel);
  }
  wsprintf(tmp,L"%s.cod1-new",file);
  wsprintf(hold,L"%s.cod1-hold",file);
  was=exists(file);
  if(exists(tmp)||exists(hold)||(was&&!plain(file)))return false;
  if(undo){
   if(!was||!plain(bak))return false;
   Buf old,current;
   if(!old.read(bak)||!current.read(file))return false;
   if(after&&!current.match(after))return false;
   if(before&&!old.match(before))return false;
   if(!before){
    if(old.n<65||old.b[0]>1||!current.match(old.b+1))return false;
    remove=!old.b[0];
    BYTE digest[32];sha256_compute(old.b+65,old.n-65,digest);
    if(!mem_eq(digest,old.b+33,32))return false;
    return remove||stage(old.b+65,old.n-65);
   }
   return stage(old.b,old.n);
  }
  return reuse?plain(bak):!exists(bak);
 }
 bool stage(const BYTE* b,DWORD n){
  sha256_compute(b,n,sum);
  staged=save(tmp,b,n);Buf ck;
  return staged&&ck.read(tmp)&&ck.match(sum);
 }
};
// Backups for configuration and UI include existence and both SHA-256 values.
static Entry jobs[24];static int count;
static bool extra(S rel,bool undo,int pkg,bool upgrade){
 Entry& e=jobs[count++];
 if(!e.plan(rel,undo,nullptr,nullptr,upgrade))return false;
 if(undo)return true;
 Buf orig,record;
 if(e.was&&!orig.read(e.file))return false;
 DWORD n=0;auto b=data(110+pkg,n);
 if(!b||!e.stage(b,n)||!mem_eq(e.sum,pk[pkg],32))return false;
 if(upgrade){
  if(!record.read(e.bak)||record.n<65||record.b[0]>1||!orig.match(record.b+1))return false;
  BYTE digest[32];sha256_compute(record.b+65,record.n-65,digest);
  if(!mem_eq(digest,record.b+33,32))return false;
 }else{
  if(!record.alloc(orig.n+65))return false;
  record.b[0]=e.was;sha256_compute(orig.b,orig.n,record.b+33);
  if(orig.n)memcpy(record.b+65,orig.b,orig.n);
 }
 memcpy(record.b+1,e.sum,32);
 Entry& backup=jobs[count++];lstrcpy(backup.file,e.bak);
 wsprintf(backup.tmp,L"%s.cod1-new",e.bak);
 wsprintf(backup.hold,L"%s.cod1-hold",e.bak);
 backup.was=upgrade;
 return !exists(backup.hold)&&backup.stage(record.b,record.n);
}
static constexpr S padFile=L"CoDGamepad.dll";
static constexpr S padState=L"backup-og-exe\\CoDGamepad.dll.state";
static bool padMissing(){
 Path p;path(p,padFile);
 return !exists(p)&&GetLastError()==ERROR_FILE_NOT_FOUND;
}
static bool padValid(S file){
 Buf b;return b.read(file)&&b.n==padSize&&b.match(padHash);
}
// The module is shared by all four clients. Record only ownership and the
// expected hash. Never store or restore arbitrary executable content.
static bool preparePad(bool undo,bool installed){
 Entry& dll=jobs[count++];
 Entry& meta=jobs[count++];
 if(!dll.plan(padFile,false)||!meta.plan(padState,false))return false;
 dll.bak[0]=meta.bak[0]=0; // these jobs never create a .cod1-original
 lstrcpy(problem,dll.file);
 if(dll.was&&!padValid(dll.file))return false;
 BYTE record[33],tag[2][32];memcpy(record+1,padHash,32);
 for(int owner=0;owner<2;owner++){
  record[0]=BYTE(owner);sha256_compute(record,sizeof record,tag[owner]);
 }
 if(installed){
  lstrcpy(problem,meta.file);
  Buf old;
  if(!old.read(meta.file)||old.n!=32)return false;
  bool borrowed=mem_eq(old.b,tag[1],32);
  if(!borrowed&&!mem_eq(old.b,tag[0],32))return false;
  meta.verifyHeld=true;sha256_compute(old.b,old.n,meta.heldHash);
  if(undo){
   meta.remove=true;
   // An identical copy present before setup belongs to the user.
   if(!dll.was||borrowed)dll.keep=true;
   else{dll.remove=dll.verifyHeld=true;memcpy(dll.heldHash,padHash,32);}
   return true;
  }
  if(dll.was){meta.keep=dll.keep=true;return true;}
  // Repairing a missing library creates a new installer-owned copy.
  if(!borrowed)meta.keep=true;
 }else if(meta.was||undo){lstrcpy(problem,meta.file);return false;}
 if(dll.was)dll.keep=true;
 else{
  lstrcpy(problem,dll.file);
  DWORD n=0;auto bytes=data(112,n);
  if(!bytes||n!=padSize||!dll.stage(bytes,n)||!mem_eq(dll.sum,padHash,32))return false;
 }
 lstrcpy(problem,meta.file);
 return meta.keep||meta.stage(tag[dll.was],32);
}
static bool prepare(int bits,bool undo,int installed,bool upgradingPad){
 // Install before the first patched executable. Remove after restoring all
 // executables, so a failed removal rolls back the other files too.
 if(!undo&&!preparePad(false,installed!=0||upgradingPad))return false;
 int organized=0,legacy=0,oldLaunch=0;
 for(int i=0;i<4;i++)if(!undo&&(bits&(1<<i))){
  Path p;path(p,builds[i].name);Buf current;
  if(!current.read(p))return false;
  if(current.matchesPriorPad(i)||current.match(v16[i])||current.match(v15[i])||current.match(v14[i])||current.match(v13[i]))organized|=1<<i;
  else if(current.match(prior[i]))oldLaunch|=1<<i;
  else if(!current.match(previous[i]))continue;
  legacy|=1<<i;
  Path rel;wsprintf(rel,L"Display - %s",builds[i].name);path(p,rel);
  if(exists(p)){
   Buf b;if(!b.read(p)||!b.match(launch[i]))continue;
   Entry& e=jobs[count++];
   if(!e.plan(rel,false))return false;
   e.remove=true;
  }
 }
 for(int i=0;i<4;i++)if(bits&(1<<i)){
  const auto& k=builds[i];Entry& e=jobs[count++];
  bool upgrade=(legacy&(1<<i))!=0;
  if(!e.plan(k.name,undo,k.old,k.now,upgrade,(organized&(1<<i))!=0))return false;
  if(undo)continue;
  Buf orig,out;
  if(!orig.read(upgrade?e.bak:e.file)||orig.n!=k.before||!orig.match(k.old)||!out.alloc(k.after))return false;
  memcpy(out.b,orig.b,orig.n);
  DWORD len=0;const BYTE* p=data(100+i,len);
  if(!p)return false;
  while(len){
   if(len<8)return false;
   DWORD pos,n;memcpy(&pos,p,4);memcpy(&n,p+4,4);
   if(pos>out.n||n>out.n-pos||n>len-8)return false;
   memcpy(out.b+pos,p+8,n);p+=8+n;len-=8+n;
  }
  if(!out.match(k.now)||!e.stage(out.b,out.n))return false;
  if(!upgrade)lstrcpy(e.hold,e.bak);
  else if(!(organized&(1<<i))){
   // Migrate verified originals with the same rollback journal as the patch.
   Entry& move=jobs[count++];
   lstrcpy(move.file,e.bak);
   wsprintf(move.hold,L"%s\\backup-og-exe\\%s",root,k.name);
   if(exists(move.hold))return false;
   lstrcpy(move.bak,move.hold);
   move.was=move.remove=true;
  }
 }
 for(int i=0;i<2;i++)if(bits&(3<<(2*i))){
  bool upgrade=((legacy|installed)&(3<<(2*i)))!=0;
  if(!extra(i?L"uo\\zzzz_display.pk3":L"main\\zzzz_display.pk3",undo,i,upgrade))return false;
  if(oldLaunch&(3<<(2*i))){
   // Retire only the unchanged autoexec created by v1.1.
   Entry& cfg=jobs[count++];
   if(!cfg.plan(i?L"uo\\autoexec.cfg":L"main\\autoexec.cfg",true))return false;
   Entry& meta=jobs[count++];lstrcpy(meta.file,cfg.bak);
   wsprintf(meta.hold,L"%s.cod1-hold",cfg.bak);meta.was=meta.remove=true;
   if(exists(meta.hold))return false;
  }
 }
 return !undo||preparePad(true,installed!=0);
}
static bool apply(int bits,bool undo){
 count=0;memset(jobs,0,sizeof jobs);problem[0]=0;
 const int flags=detect(),installed=(flags>>4)&15;
 const bool repair=!undo&&installed&&padMissing();
 // In a mixed installation upgrade all known clients before removing shared files.
 if(undo&&(flags&priorPad))return false;
 if((!bits&&!repair)||bits!=((flags>>(undo?4:0))&15))return false;
 Path folder;path(folder,L"backup-og-exe");
 bool created=false;
 if(!undo&&!exists(folder))created=!!CreateDirectory(folder,nullptr);
 if(!plain(folder,true))return false;
 bool ok=prepare(bits,undo,installed,(flags&priorPad)!=0);
 for(int i=0;ok&&i<count;i++){
  Entry& e=jobs[i];lstrcpy(problem,e.file);
  if(e.keep)continue;
  if(e.was)ok=e.moved=!!MoveFile(e.file,e.hold);
  if(ok&&e.moved&&e.verifyHeld){Buf b;ok=b.read(e.hold)&&b.match(e.heldHash);}
  if(ok&&!e.remove){
   ok=e.published=!!MoveFile(e.tmp,e.file);
   if(ok){e.staged=false;Buf b;ok=b.read(e.file)&&b.match(e.sum);}
  }
 }
 if(ok&&!undo){Path p;path(p,padFile);lstrcpy(problem,p);ok=padValid(p);}
 for(int i=count-1;i>=0;i--){
  Entry& e=jobs[i];
  if(!ok){
   if(e.published)DeleteFile(e.file);
   if(e.moved)MoveFile(e.hold,e.file);
   if(e.staged)DeleteFile(e.tmp);
  }else{
   if(e.moved&&lstrcmpi(e.hold,e.bak))DeleteFile(e.hold);
   if(undo&&e.bak[0])DeleteFile(e.bak);
  }
 }
 if((created&&!ok)||(undo&&ok))RemoveDirectory(folder);
 return ok;
}

static HWND win,lang,edit,go,restore,cancel,browse,desc,folder,info;
static HFONT font,title,bold;
static HBITMAP map;
static int idx=0,flags;
static HBRUSH paper;
static HWND ctrl(S cls,S label,int x,int y,int w,int h,int id,DWORD style,HFONT f){
 HWND a=CreateWindowEx(0,cls,label,WS_CHILD|WS_VISIBLE|style,x,y,w,h,win,(HMENU)(INT_PTR)id,app,nullptr);
 SendMessage(a,WM_SETFONT,(WPARAM)f,TRUE);return a;
}
static void refresh(){
 const Text& t=msg[idx];
 GetWindowText(edit,root,MAX_PATH);
 int n=lstrlen(root);
 while(n>3&&root[n-1]=='\\')root[--n]=0;
 flags=detect();
 wchar_t language[96];wsprintf(language,L"%s      ▾",t.name);SetWindowText(lang,language);
 SetWindowText(go,t.install);SetWindowText(cancel,t.cancel);SetWindowText(browse,t.browse);
 SetWindowText(restore,t.restore);SetWindowText(desc,t.desc);SetWindowText(folder,t.folder);
 bool repair=(flags&240)&&padMissing();
 EnableWindow(go,(flags&15)!=0||repair);EnableWindow(restore,(flags&240)!=0&&!(flags&priorPad));
 wchar_t buf[512]={};
 if(flags&255){
  for(int i=0;i<4;i++){
   wchar_t s[80];wsprintf(s,L"%s %s     ",(flags&(1<<i))?L"+":(flags&(16<<i))?L"[OK]":(flags&(256<<i))?L"[?]":L"–",builds[i].name);
   lstrcat(buf,s);
  }
  if(repair)lstrcat(buf,L"\n+ CoDGamepad.dll");
 }else lstrcpy(buf,t.need);
 SetWindowText(info,buf);
}
static void discover(){
 Path p;GetModuleFileName(nullptr,p,MAX_PATH);
 int i=lstrlen(p);while(i&&p[i]!='\\')--i;p[i]=0;
 if(i&&i<190){lstrcpy(root,p);if(detect()&255)return;}
 if(SHGetFolderPath(nullptr,CSIDL_PROGRAM_FILES,nullptr,0,p)==S_OK&&lstrlen(p)<130){
  for(auto suffix:{L"Call of Duty Deluxe Edition",L"Activision\\Call of Duty",L"Steam\\steamapps\\common\\Call of Duty",L"Call of Duty"}){
   wsprintf(root,L"%s\\%s",p,suffix);if(detect()&255)return;
  }
 }
 root[0]=0;
}
static LRESULT CALLBACK proc(HWND h,UINT m,WPARAM w,LPARAM l){
 if(m==WM_CTLCOLORSTATIC){
  HDC dc=(HDC)w;SetBkMode(dc,TRANSPARENT);
  SetTextColor(dc,(HWND)l==info?RGB(65,83,50):RGB(39,42,32));return (LRESULT)paper;
 }
 if(m==WM_PAINT||m==WM_PRINTCLIENT){
  PAINTSTRUCT ps;GetClientRect(h,&ps.rcPaint);HDC dc=m==WM_PAINT?BeginPaint(h,&ps):(HDC)w;FillRect(dc,&ps.rcPaint,paper);
  HDC mem=CreateCompatibleDC(dc);auto old=SelectObject(mem,map);
  SetStretchBltMode(dc,HALFTONE);SetBrushOrgEx(dc,0,0,nullptr);
  StretchBlt(dc,0,0,740,180,mem,0,53,1016,247,SRCCOPY);
  SelectObject(mem,old);DeleteDC(mem);
  SetBkMode(dc,TRANSPARENT);SetTextColor(dc,RGB(31,32,24));SelectObject(dc,title);
  TextOut(dc,28,24,L"CALL OF DUTY",12);SelectObject(dc,bold);
  S line=L"GAME PATCH    /    2003   +   UNITED OFFENSIVE";TextOut(dc,31,79,line,lstrlen(line));
  RECT r={0,180,740,184};auto brass=CreateSolidBrush(RGB(167,135,72));FillRect(dc,&r,brass);DeleteObject(brass);
  DrawIconEx(dc,29,202,LoadIcon(app,MAKEINTRESOURCE(1)),32,32,0,nullptr,DI_NORMAL);
  DrawIconEx(dc,71,202,LoadIcon(app,MAKEINTRESOURCE(2)),32,32,0,nullptr,DI_NORMAL);
  line=L"CoD  1.5     /     UO  1.51";TextOut(dc,119,210,line,lstrlen(line));
  r={30,399,710,401};DrawEdge(dc,&r,EDGE_ETCHED,BF_TOP);
  if(m==WM_PAINT)EndPaint(h,&ps);return 0;
 }
 if(m==WM_COMMAND&&info){
  auto& t=msg[idx];
  switch(LOWORD(w)){
   case 1:{
    if((HWND)l!=lang)break;
    HMENU menu=CreatePopupMenu();RECT box;GetWindowRect(lang,&box);
    for(int i=0;i<12;i++)AppendMenu(menu,MF_STRING|(i==idx?MF_CHECKED:0),i+1,msg[i].name);
    int picked=TrackPopupMenu(menu,TPM_RETURNCMD|TPM_NONOTIFY|TPM_RIGHTALIGN,box.right,box.bottom,0,h,nullptr);
    DestroyMenu(menu);
    if(picked>0&&picked<=12){idx=picked-1;refresh();}
    break;
   }
   case 2:if(HIWORD(w)==EN_CHANGE){KillTimer(h,1);EnableWindow(go,FALSE);EnableWindow(restore,FALSE);SetTimer(h,1,350,nullptr);}break;
   case 3:{
    BROWSEINFO bi={};bi.hwndOwner=h;bi.lpszTitle=t.folder;bi.ulFlags=BIF_RETURNONLYFSDIRS|BIF_NEWDIALOGSTYLE;
    auto pid=SHBrowseForFolder(&bi);Path p;
    if(pid){if(SHGetPathFromIDList(pid,p))SetWindowText(edit,p);CoTaskMemFree(pid);}break;
   }
   case 4:case 5:{
    bool undo=LOWORD(w)==5;
    refresh();int bits=(flags>>(undo?4:0))&15;
    wchar_t text[1024];lstrcpy(text,t.confirm);lstrcat(text,L"\n\n");lstrcat(text,root);
    for(int i=0;i<4;i++)if(bits&(1<<i)){lstrcat(text,L"\n+ ");lstrcat(text,builds[i].name);}
    bool repair=!undo&&(flags&240)&&padMissing();
    if(!undo)lstrcat(text,L"\n+ CoDGamepad.dll");
    if((bits||repair)&&MessageBox(h,text,undo?t.restore:t.install,MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2)==IDYES){
     SetCursor(LoadCursor(nullptr,IDC_WAIT));
     bool success=apply(bits,undo);refresh();
     if(success){
      for(int i=0;i<4;i++)if(bits&(1<<i)){
       Path file;path(file,builds[i].name);
       SHChangeNotify(SHCNE_UPDATEITEM,SHCNF_PATHW|SHCNF_FLUSHNOWAIT,file,nullptr);
      }
      SHChangeNotify(SHCNE_UPDATEDIR,SHCNF_PATHW|SHCNF_FLUSHNOWAIT,root,nullptr);
     }
     SetCursor(LoadCursor(nullptr,IDC_ARROW));
     lstrcpy(text,success?t.ok:t.error);
     if(success&&!undo)for(int i=0;i<4;i++)if(bits&(1<<i)){
      lstrcat(text,L"\n\n   >   ");lstrcat(text,builds[i].name);
     }
     if(!success){lstrcat(text,L"\n\n");lstrcat(text,problem);}
     MessageBox(h,text,L"Call of Duty Game Patch",success?MB_ICONINFORMATION:MB_ICONERROR);
    }break;
   }
   case 6:DestroyWindow(h);break;
  }
  return 0;
 }
 if(m==WM_TIMER){KillTimer(h,1);refresh();return 0;}
 if(m==WM_DESTROY){PostQuitMessage(0);return 0;}
 return DefWindowProc(h,m,w,l);
}
static HFONT face(int height,int weight,S name){
 return CreateFont(-height,0,0,0,weight,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,0,name);
}
extern "C" void WINAPI WinMainCRTStartup(){
 app=GetModuleHandle(nullptr);CoInitialize(nullptr);InitCommonControls();
#ifdef TEST
 if(GetEnvironmentVariable(L"COD1_CASE",root,190)){
  wchar_t op[12];GetEnvironmentVariable(L"COD1_OP",op,12);
  bool undo=op[0]=='u';int bits=(detect()>>(undo?4:0))&15;
  ExitProcess(apply(bits,undo)?0:1);
 }
#endif
 paper=CreateSolidBrush(RGB(245,243,235));map=LoadBitmap(app,MAKEINTRESOURCE(10));
 WNDCLASS wc={};wc.hInstance=app;wc.lpfnWndProc=proc;wc.lpszClassName=L"CoDGamePatchSetup";wc.hIcon=LoadIcon(app,MAKEINTRESOURCE(1));wc.hCursor=LoadCursor(nullptr,IDC_ARROW);
 RegisterClass(&wc);DWORD style=WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX|WS_CLIPCHILDREN;
 RECT r={0,0,740,474};AdjustWindowRect(&r,style,FALSE);
 int width=r.right-r.left,height=r.bottom-r.top;
 win=CreateWindow(wc.lpszClassName,L"Call of Duty   •   Game Patch  1.7.0",style,(GetSystemMetrics(0)-width)/2,(GetSystemMetrics(1)-height)/2,width,height,nullptr,nullptr,app,nullptr);
 font=face(15,400,L"Tahoma");bold=face(15,700,L"Tahoma");title=face(43,800,L"Georgia");
 lang=ctrl(L"BUTTON",L"",503,202,207,32,1,WS_TABSTOP,font);
 idx=1;
 for(int i=0;i<12;i++){if(msg[i].id==PRIMARYLANGID(GetUserDefaultUILanguage()))idx=i;}

 desc=ctrl(L"STATIC",L"",30,246,680,43,0,0,font);
 folder=ctrl(L"STATIC",L"",30,292,675,21,0,0,bold);
 discover();
 edit=ctrl(L"EDIT",root,30,318,532,26,2,WS_TABSTOP|ES_AUTOHSCROLL|WS_BORDER,font);
 SendMessage(edit,EM_SETLIMITTEXT,240,0);
 browse=ctrl(L"BUTTON",L"",573,315,137,32,3,WS_TABSTOP,font);
 go=ctrl(L"BUTTON",L"",510,418,200,36,4,WS_TABSTOP|BS_DEFPUSHBUTTON,bold);
 restore=ctrl(L"BUTTON",L"",30,418,260,36,5,WS_TABSTOP,font);
 cancel=ctrl(L"BUTTON",L"",355,418,145,36,6,WS_TABSTOP,font);
 info=ctrl(L"STATIC",L"",30,356,680,40,0,0,font);
 refresh();
#ifdef TEST
 if(!map||!win||!lang||!edit||!go||!info||!wc.hIcon)ExitProcess(2);
 HDC screen=GetDC(win),dc=CreateCompatibleDC(screen);
 BITMAPINFO bi={};auto& bh=bi.bmiHeader;
 bh.biSize=sizeof(bh);bh.biWidth=740;bh.biHeight=474;bh.biPlanes=1;bh.biBitCount=32;
 void* pixels=nullptr;
 auto dib=CreateDIBSection(screen,&bi,DIB_RGB_COLORS,&pixels,nullptr,0);
 SelectObject(dc,dib);
 for(idx=0;idx<12;idx++){
  refresh();
  if(GetWindowTextLength(lang)<lstrlen(msg[idx].name))ExitProcess(3);
  SendMessage(win,WM_PRINTCLIENT,(WPARAM)dc,PRF_CLIENT);
  for(HWND c:{lang,edit,go,restore,cancel,browse,desc,folder,info}){
   RECT box;GetWindowRect(c,&box);MapWindowPoints(nullptr,win,(LPPOINT)&box,2);
   int mark=SaveDC(dc);SetViewportOrgEx(dc,box.left,box.top,nullptr);
   SendMessage(c,WM_PRINT,(WPARAM)dc,PRF_CLIENT|PRF_NONCLIENT|PRF_CHILDREN|PRF_ERASEBKGND);
   RestoreDC(dc,mark);
  }
  if(idx==1){
   BITMAPFILEHEADER fh={};fh.bfType=0x4d42;fh.bfOffBits=sizeof(fh)+sizeof(bh);fh.bfSize=fh.bfOffBits+740*474*4;
   Buf img;img.alloc(fh.bfSize);memcpy(img.b,&fh,sizeof(fh));memcpy(img.b+sizeof(fh),&bh,sizeof(bh));
   GdiFlush();memcpy(img.b+fh.bfOffBits,pixels,740*474*4);save(L"final.bmp",img.b,img.n);
  }
 }
 ExitProcess(0);
#endif
 ShowWindow(win,SW_SHOW);SetFocus(lang);MSG m;
 while(GetMessage(&m,nullptr,0,0)>0){
  if(m.message==WM_KEYDOWN&&m.wParam==VK_ESCAPE){DestroyWindow(win);continue;}
  if(!IsDialogMessage(win,&m)){TranslateMessage(&m);DispatchMessage(&m);}
 }
 CoUninitialize();ExitProcess(0);
}
