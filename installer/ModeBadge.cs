using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class ModeBadge {
 public static Bitmap Edit(byte[] ico,int offset,int n,string mode,bool expansion){
  if(BitConverter.ToInt32(ico,offset)!=40 || BitConverter.ToUInt16(ico,offset+14)!=32 ||
     BitConverter.ToInt32(ico,offset+4)!=n || BitConverter.ToInt32(ico,offset+8)!=2*n)
   throw new ArgumentException("Unsupported icon frame");
  Bitmap b=new Bitmap(n,n,PixelFormat.Format32bppArgb);
  for(int pass=0;pass<2;pass++){
   var bits=b.LockBits(new Rectangle(0,0,n,n),ImageLockMode.ReadWrite,b.PixelFormat);
   for(int y=0;y<n;y++){
    int p=offset+40+4*n*(n-y-1);
    IntPtr q=IntPtr.Add(bits.Scan0,y*bits.Stride);
    if(pass==0) Marshal.Copy(ico,p,q,n*4);
    else Marshal.Copy(q,ico,p,n*4);
   }
   b.UnlockBits(bits);
   if(pass==0) using(Graphics g=Graphics.FromImage(b)) Draw(g,n,mode,expansion);
  }
  return b;
 }
 static void Draw(Graphics g,int n,string mode,bool expansion){
  bool sp=mode=="SP";
  Color ink=sp?Color.FromArgb(255,234,180):Color.FromArgb(222,244,255);
  if(n<=24){
   int y=n-8;
   g.FillRectangle(Brushes.Black,(n-12)/2,y,12,7);
   int[] glyphs=sp?new[]{15,8,15,1,15}:new[]{17,27,21,17,17};
   int[] p={15,9,15,8,8};
   using(var brush=new SolidBrush(ink))
    for(int j=0;j<5;j++) for(int k=0;k<5;k++){
     if((glyphs[j]&(1<<k))!=0)g.FillRectangle(brush,n/2-1-k,y+j+1,1,1);
     if((p[j]&(1<<k))!=0)g.FillRectangle(brush,n/2+4-k,y+j+1,1,1);
    }
   return;
  }
  g.SmoothingMode=SmoothingMode.AntiAlias;
  g.ScaleTransform(n/256f,n/256f);
  // Lock the cap line and baseline across both editions. Reuse the
  // engraved title's cold highlights and warm reflected light.
  if(n<64){g.TranslateTransform(128,230);g.ScaleTransform(1.48f,1.45f);g.TranslateTransform(-128,-230);}
  using(var path=new GraphicsPath())
  using(var font=new FontFamily("Impact"))
  using(var rim=new Pen(Color.FromArgb(26,17,11),7))
  using(var bevel=new Pen(Color.FromArgb(255,230,169),3))
  using(var face=new LinearGradientBrush(new Point(0,158),new Point(0,228),Color.White,Color.Black)){
   path.AddString(mode,font,0,82,Point.Empty,StringFormat.GenericTypographic);
   var box=path.GetBounds();
   float sy=61/box.Height, sx=sy*.87f;
   using(var matrix=new Matrix(sx,0,0,sy,128-(box.Left+box.Width/2)*sx,193-(box.Top+box.Height/2)*sy))
    path.Transform(matrix);
   var ramp=new ColorBlend(6);
   ramp.Positions=new float[]{0,.18f,.48f,.54f,.83f,1};
   ramp.Colors=sp?new Color[]{Color.White,Color.FromArgb(245,228,181),Color.FromArgb(182,134,65),Color.FromArgb(239,200,119),Color.FromArgb(255,242,193),Color.FromArgb(154,92,35)}
     :new Color[]{Color.White,Color.FromArgb(197,212,220),Color.FromArgb(85,102,119),Color.FromArgb(153,170,182),Color.White,Color.FromArgb(102,119,135)};
   face.InterpolationColors=ramp;
   rim.LineJoin=bevel.LineJoin=LineJoin.Round;
   if(n>=64){
    for(int i=-1;i<=1;i+=2)for(int rank=0;rank<(expansion?2:1);rank++){
     PointF[] star=new PointF[10];
     for(int j=0;j<10;j++){
      double angle=Math.PI*j/5, radius=(j%2==0?12:5);
      star[j]=new PointF(128+i*(expansion?60+rank*29:65)+(float)(radius*Math.Sin(angle)),193-(float)(radius*Math.Cos(angle)));
     }
     path.AddPolygon(star);
    }
   }
   g.TranslateTransform(2,4);
   g.DrawPath(rim,path);
   g.TranslateTransform(-2,-4);
   g.DrawPath(rim,path);
   if(n>=64)g.DrawPath(bevel,path);
   g.FillPath(face,path);
   if(n>=96){
    g.SetClip(path);
    Random wear=new Random(1943);
    using(var dark=new SolidBrush(Color.FromArgb(72,34,26,20)))
    using(var light=new SolidBrush(Color.FromArgb(86,255,247,212)))
     for(int j=0;j<3000;j++)g.FillRectangle((j%3)==0?light:dark,wear.Next(49,207),wear.Next(158,228),1,wear.Next(1,4));
    g.ResetClip();
   }
  }
 }
}
