using System;
public static class CampaignBadge {
 public static void Apply(byte[] raw,int size,int offset){
  int side=size<24?9:size==32?15:(int)Math.Round(size*.41);
  int left=(int)(size*.026),bottom=(int)(size*.01),stride=((size+31)/32)*4;
  for(int y=0;y<side;y++)for(int x=0;x<side;x++){
   int px=left+x,py=bottom+y,p=offset+40+4*(py*size+px);
   double R=0,G=0,B=0,N=0;
   for(int j=0;j<6;j++)for(int i=0;i<6;i++){
    double u=(x+(i+.5)/6)/side*2-1,v=2*(y+(j+.5)/6)/side-1,a=Math.Abs(u);
    double d=Math.Min(Math.Min(.93-a,.92-v),Math.Min(v+.96-a*.54,v+1.58-a*1.4));
    if(d<0)continue;
    int c=d<.052?0x221C11:d<.095?0xE8CE94:d<.155?0xA27A3F:d<.205?0x372B1D:0x39402C;
    double h=v-.135,ang=Math.Atan2(u,h),step=2*Math.PI/5;
    double arc=Math.Abs(ang-Math.Round(ang/step)*step);
    double radius=Math.Sqrt(u*u+h*h),r=size<40?.74:.623;
    double edge=r*Math.Cos(1.19)/Math.Cos(1.19-arc);
    if(radius<edge+.041)c=0x191A11;
    if(radius<edge){
     double fold=ang/step-Math.Floor(ang/step);
     double glow=Math.Cos(ang+.6)*.35+(fold<.5?-.27:.23);
     c=radius>edge-.038?0xFFE3A3:glow>.27?0xFFEAB1:glow>0?0xEDBD65:glow>-.26?0xC89643:0x916329;
    }else if(size>=40&&a<.48&&Math.Abs(v+.585-.47*a)<.045)c=0xDFBD79;
    double k=.86+.27*(.5+.28*v-.16*u);
    R+=Math.Min(255,(c>>16)*k);G+=Math.Min(255,((c>>8)&255)*k);B+=Math.Min(255,(c&255)*k);N++;
   }
   if(N==0)continue;
   double old=(36-N)*raw[p+3]/255.0,t=N+old;
   raw[p]=(byte)((B+old*raw[p])/t);raw[p+1]=(byte)((G+old*raw[p+1])/t);raw[p+2]=(byte)((R+old*raw[p+2])/t);raw[p+3]=(byte)Math.Round(t*255/36);
   if(t>=18)raw[offset+40+4*size*size+py*stride+px/8]&=(byte)(255^(128>>(px%8)));
  }
 }
}
