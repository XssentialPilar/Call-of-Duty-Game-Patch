// Campaign only. Use the game's binding store and config writer. The stock
// UI table has no spare run commands, so use two independent menu buttons.
static Str binding(int key){
 return reinterpret_cast<Str*>(0x1423dc8)[3*key];
}
static void assignRun(int key,Str action){
 asm volatile("call *%2":"+a"(key):"D"(action),"r"(0x40ca70):"ecx","edx","cc","memory");
}
static Str runCommand(int slot){return slot==1?"+cd_run":"cd_toggleRun";}
static void runLabels(){
 put("cd_runLang",value("cl_language"));
 int pending=value("cd_capture");
 for(int slot=1;slot<=2;slot++){
  Str label="---";
  char ch[2]={0,0};
  for(int key=1;key<256;key++){
   Str cmd=binding(key);
   if(!cmd || !equalText(cmd,runCommand(slot)))continue;
   if(key>32 && key<127){
    ch[0]=char(key>=97 && key<=122?key-32:key);label=ch;
   }else{
    struct KeyName{Str name;int code;};
    for(auto p=reinterpret_cast<const KeyName*>(0x56e600);p->name;++p)
      if(p->code==key){label=p->name;break;}
   }
   break;
  }
  set(slot==1?"cd_key1":"cd_key2",pending==slot?"[ ... ]":label);
 }
}
static void runDown(){set("cd_running","1");}
static void runUp(){set("cd_running","0");}
static void runToggle(){put("cd_latched",!value("cd_latched"));}
static bool runKey(int key){
 if(key<1 || key>255)return false;
 int slot=value("cd_capture");
 if(!slot && key==162)slot=value("cd_hover")-1;
 if(slot<1 || slot>2)return false;
 set("cd_capture","0");
 if(key!=27 && key!=96 && key!=126){
  Str action=runCommand(slot);
  for(int k=1;k<256;k++){
   Str current=binding(k);
   if(current && equalText(current,action))assignRun(k,"");
  }
  if(key!=162 && key!=127)assignRun(key,action);
  set(slot==1?"cd_running":"cd_latched","0");
 }
 runLabels();
 return true;
}
static void initRunning(Command cmd){
 cmd("+cd_run",runDown);cmd("-cd_run",runUp);cmd("cd_toggleRun",runToggle);
 cmd("cd_keys",runLabels);
 set("cd_capture","0");runUp();set("cd_latched","0");
 if(!value("cd_runInit",1)){
  bool found=false;
  for(int k=1;k<256;k++)if(binding(k) && equalText(binding(k),"+cd_run"))found=true;
  if(!found && (!binding(160)||!*binding(160)))assignRun(160,"+cd_run");
  set("cd_runInit","1");
 }
 runLabels();
}
