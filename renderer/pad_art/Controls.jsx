// Run in Illustrator. Each 128 pt cell is a gamepad control in physical order.
// The PlayStation 5 rows use etched neutral markings and the native side keys.
(function(base){
var old=app.userInteractionLevel,doc=null;
app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
var W=2048,H=2304;
try {
doc=app.documents.add(DocumentColorSpace.RGB,W,H);
doc.artboards[0].artboardRect=[0,H,W,0];
var cx,cy,g,cache={},gradients={},ink='0C1011',chalk='FFF5DD',brass='F1CD75';
var font=app.textFonts.getByName('Arial-BoldMT'),narrow=app.textFonts.getByName('FranklinGothic-DemiCond');
function rgb(hex){
 if(cache[hex])return cache[hex];
 var c=new RGBColor();
 c.red=parseInt(hex.substr(0,2),16); c.green=parseInt(hex.substr(2,2),16); c.blue=parseInt(hex.substr(4,2),16);
 return cache[hex]=c;
}
function paint(item,col){
 item.stroked=false;item.filled=true;
 if(typeof col==='string'){item.fillColor=rgb(col);return item;}
 var k=col.join(''),gradient=gradients[k];
 if(!gradient){
  gradient=doc.gradients.add();gradient.name='Field '+k;gradient.type=GradientType.LINEAR;
  for(var i=0;i<col.length;i++){
   var s=i<2?gradient.gradientStops[i]:gradient.gradientStops.add();
   s.rampPoint=Math.round(i*100/(col.length-1));s.color=rgb(col[i]);
  }
  gradients[k]=gradient;
 }
 var gc=new GradientColor();gc.gradient=gradient;
 item.fillColor=gc;
 item.rotate(-90,false,false,true,true,Transformation.CENTER);
 return item;
}
function oval(x,y,w,h,c){
 return paint(g.pathItems.ellipse(cy-y+h/2,cx+x-w/2,w,h),c);
}
function box(x,y,w,h,r,c){
 return paint(g.pathItems.roundedRectangle(cy-y+h/2,cx+x-w/2,w,h,r,r),c);
}
function path(points,colour,weight,closed){
 var pts=[];for(var i=0;i<points.length;i++)pts.push([cx+points[i][0],cy-points[i][1]]);
 var p=g.pathItems.add();p.setEntirePath(pts);p.closed=!!closed;
 if(!weight)return paint(p,colour);
 p.filled=false;p.stroked=true;p.strokeColor=rgb(colour);p.strokeWidth=weight;
 p.strokeCap=StrokeCap.ROUNDENDCAP;p.strokeJoin=StrokeJoin.ROUNDENDJOIN;return p;
}
function line(x,y,u,v,c,w){return path([[x,y],[u,v]],c,w,false);}
function legend(word,x,y,h,c,maxW,cond){
 var text=g.textFrames.add();text.contents=word;
 var style=text.textRange.characterAttributes; style.textFont=cond?narrow:font;style.size=h*1.43;style.fillColor=rgb(c);style.strokeColor=new NoColor();style.strokeWeight=0;
 var b=text.createOutline(),w=b.width;var sy=h/b.height;
 var sx=Math.min(cond?sy*1.14:sy,maxW/w);b.resize(sx*100,sy*100);
 var geo=b.geometricBounds;b.translate(cx+x-(geo[0]+geo[2])/2,cy-y-(geo[1]+geo[3])/2);
}
var rim=['EBE1C7','7D7D72','393831'],dark=['484D49','222624','141818'],steel=['FFFBEA','DCD6C5','A7A797'],pearl=['FEFEFF','E3E4E1','BAC0C1'];
function cap(x,y,w,h,r,light){
 box(x,y+1,w,h,r,ink);box(x,y-1,w-5,h-6,r-2,rim);
 box(x,y+1,w-10,h-10,r-4,ink);box(x,y,w-14,h-15,r-6,light?steel:dark);
}
function roundCap(light,col){
 oval(0,1,120,120,ink);oval(0,-1,114,114,rim);oval(0,0,108,108,'111517');
 oval(0,-1,102,102,col||(light?steel:dark));
}
function gloss(){
 var p=oval(0,-23,85,49,'FFFFFF'); p.opacity=13;
 var glint=oval(-11,-39,44,9,'FFFFFF');glint.opacity=15;
}
function shape(id,c){
 var weight=10;
 if(id==0){line(-26,-26,26,26,c,weight);line(-26,26,26,-26,c,weight);}
 if(id==1){var ring=oval(0,0,66,66,c);ring.filled=false;ring.stroked=true;ring.strokeColor=rgb(c);ring.strokeWidth=weight;}
 if(id==2)path([[-28,-28],[28,-28],[28,28],[-28,28]],c,weight,true);
 if(id==3)path([[0,-31],[-34,29],[34,29]],c,weight,true);
}
// Graphite DualShock shells. Work in the 128 pt cell throughout. At HUD
// size the outside keyline and the inside bevel have different jobs:
// the former survives sky, the latter separates black caps from shadow.
function dualShock(m,k){
 var three=m===3,outer='08090B',white='F6F7F9';
 var edge=three?['A6A8AC','696B70','3B3E44']:['93979E','474B52','303439'];
 var key=three?['424448','303135','242528']:['282B30','16181C','0C0E12'];
 var bevel=three?['5E6064','2D3034','414349']:['42474F','16191E','2F333A'];
 var label=k%2?'R':'L';
 if(k<4){
  // Lightly domed PS3 plastic and a tighter, deeper PS4 moulding.
  oval(0,1,122,122,outer);
  oval(0,-1,116,116,edge);
  oval(0,0,110,110,'0E1013');
  oval(0,-1,106,106,bevel);
  oval(0,0,100,100,key);
  if(!three){
   var lens=oval(0,-24,83,47,['ECEFF6','46494F']);lens.opacity=6;
  }
  var color=(three?['A6B5EA','F38B7D','E29ACA','6BCDA8']:['80B6FF','FF736C','F49ACA','53DBAD'])[k];
  var thick=three?8:9;
  if(k===0){
   var stroke=line(-27,-27,27,27,color,thick);stroke.strokeCap=StrokeCap.BUTTENDCAP;
   stroke=line(-27,27,27,-27,color,thick);stroke.strokeCap=StrokeCap.BUTTENDCAP;
  }else if(k===1){
   var ring=oval(0,0,69,69,color);ring.filled=false;ring.stroked=true;
   ring.strokeColor=rgb(color);ring.strokeWidth=thick;
  }else{
   var contour=k===2?[[-29,-29],[29,-29],[29,29],[-29,29]]:[[0,-34],[-35,27],[35,27]];
   var outline=path(contour,color,thick,true);outline.strokeJoin=StrokeJoin.MITERENDJOIN;
  }
  return;
 }
 if(k<6){
  if(three){
   // Original Select and Start are a rectangle and a right-facing wedge.
   if(k===4){
    box(0,1,118,75,9,outer);box(0,0,112,69,7,edge);
    box(0,0,104,61,5,'18191C');box(0,-1,98,55,4,['55575D','34363A']);
   }else{
    path([[-53,-47],[58,0],[-53,47]],outer);
    path([[-49,-41],[50,0],[-49,41]],edge);
    path([[-45,-35],[39,0],[-45,35]],'17181B');
    path([[-42,-30],[30,0],[-42,30]],['57595E','35373C']);
   }
  }else{
   // DS4 uses SHARE and OPTIONS beside the touchpad.
   // DualSense has separate artwork for its Create and Options symbols.
   var part=g.groupItems.add(),pieces=[
    box(0,19,53,80,25,outer),box(0,18,47,74,23,['BBC0C9','6F747C','393E44']),
    box(0,19,39,66,19,key),box(0,17,33,60,16,['30343A','131519'])];
   for(var a=0;a<pieces.length;a++)pieces[a].move(part,ElementPlacement.PLACEATBEGINNING);
   part.rotate(k===4?-15:15);
   var caption=k===4?'SHARE':'OPTIONS';
   box(0,-42,k===4?101:124,34,8,outer);
   legend(caption,0,-42,22,white,k===4?90:114,true);
  }
  return;
 }
 if(k<10){
  var trigger=k>=8;
  if(!trigger){
   var rad=three?12:18;
   box(0,1,124,79,rad,outer);box(0,0,118,73,rad-2,edge);
   box(0,1,112,67,rad-4,'141519');
   box(0,0,107,62,rad-5,three?['383A40','44454A','595C62']:['262A30','171A1F','30333B']);
  }else{
   // Flat shoulder, taper and radiused lower nose of the analogue trigger.
   function shell(size,offset,fill){
    var s=size,t=three?46:41;
    var pts=[[-46,-52],[46,-52],[55,-43],[t,35],[t-19,53],[19-t,53],[-t,35],[-55,-43]];
    function at(x,y){return [cx+x*s,cy-offset-y*s];}
    var poly=[];for(var i=0;i<pts.length;i++)poly.push(at(pts[i][0],pts[i][1]));
    var curve=g.pathItems.add();curve.setEntirePath(poly);curve.closed=true;
    var p=curve.pathPoints;
    p[1].rightDirection=at(52,-52);p[2].leftDirection=at(56,-49);
    p[3].rightDirection=at(t-2,47);p[4].leftDirection=at(t-6,53);
    p[5].rightDirection=at(6-t,53);p[6].leftDirection=at(2-t,47);
    p[7].rightDirection=at(-56,-49);p[0].leftDirection=at(-52,-52);
    paint(curve,fill);
   }
   shell(1,1,outer);shell(.944,0,edge);shell(.886,1,'15171A');
   shell(.845,0,three?['33353A','404247','57595F']:['252830','16191E','2D3036']);
   line(-37,-36,37,-36,three?'585A60':'3C4046',3);
  }
  label+=trigger?'2':'1';
  var h=trigger?43:44;
  legend(label,0,trigger?4:3,h,'090A0C',trigger?75:90,true);
  legend(label,0,trigger?1:0,h,white,trigger?75:90,true);
  return;
 }
 if(k<12){
  // Convex rubber on DS3, concave top with a raised thumb rim on DS4.
  oval(0,1,122,122,outer);oval(0,0,115,115,edge);
  oval(0,1,108,108,three?['505257','35373B','202226']:['3F434A','191C21','0C0D10']);
  if(three){
   oval(0,-3,100,100,['484A4E','333539','27292D']);
  }else{
   oval(0,0,92,92,['0C0D11','262931','45484E']);
   oval(0,0,85,85,['121318','1E2025','272A30']);
  }
  legend(label+'3',0,3,41,outer,74,true);legend(label+'3',0,0,41,white,74,true);return;
 }
 // Four independent directional keys. Keep pressed direction white,
 // with a narrow light lip around the other three keys.
 for(var j=0;j<4;j++){
  function rot(x,y){if(j===0)return [x,y];if(j===1)return [-x,-y];if(j===2)return [y,-x];return [-y,x];}
  var hit=j===k-12;
  function petal(w,top,mid,tip,c){
   path([rot(-w+5,-top),rot(w-5,-top),rot(w,5-top),rot(w,-mid),
         rot(0,-tip),rot(-w,-mid),rot(-w,5-top)],c);
  }
  petal(25,62,29,3,outer);
  petal(22,59,30,7,hit?'D1D3D7':(three?'74777D':'62666B'));
  petal(19,56,31,11,hit?(three?'73767C':'585D66'):(three?'34363B':'191B20'));
  path([rot(0,-53),rot(-15,-30),rot(15,-30)],hit?'FFFFFF':(three?'595C60':'393D42'));
 }
}
function faces(m,k){
 var ds=m==6||m==7,nin=m>=8&&m<=13;
 var jewel=[['B1DD65','669D2A','345F19'],['FF7866','C12E25','791B15'],['84C2FC','2A6ACA','19447D'],['FFDF6C','ECA514','9B5A04']];
 if(m==1||m==2){
  oval(0,1,122,122,'0F1016');
  oval(0,-1,116,116,['9BA1A6','26282C','44464C']);
  oval(0,0,108,108,'181A1E');
  oval(0,-1,102,102,['34373F','212328','111318']);
 }else roundCap(m==6,m==0?jewel[k]:(m==6?pearl:null));
 if(m==0||m==15)gloss();
 if(ds){shape(k,m==6?'2B3134':'F1F1EB');return;}
 if(m==1||m==2){
  legend('ABXY'.charAt(k),0,0,65,['92DA44','FF5349','57B8FF','FDD642'][k],72,false);return;
 }
 var letter=(nin?'BAYX':'ABXY').charAt(k),colour=m==15?['ACE566','FF685A','76D4FF','FFD863'][k]:chalk;
 legend(letter,0,3,61,ink,69,false);legend(letter,0,0,61,colour,69,false);
}
function options(m,r){
 if(m==6||m==7){
   var theta=r?15:-15;var part=g.groupItems.add();
   var bb=box(0,21,46,75,22,ink);bb.move(part,ElementPlacement.PLACEATBEGINNING);
   bb=box(0,20,39,68,19,m==6?pearl:dark);bb.move(part,ElementPlacement.PLACEATBEGINNING);
   part.rotate(theta);
   for(var a=0;a<2;a++){
    var pen=a?chalk:ink,sz=a?7:12;
    if(r)for(var l=0;l<3;l++)line(-20,-52+l*13,20,-52+l*13,pen,sz);
    else {line(-18,-29,-29,-50,pen,sz);line(0,-33,0,-56,pen,sz);line(18,-29,29,-50,pen,sz);}
   }
   return;
 }
 if(m==0||m==15){
  cap(0,0,120,78,34,m<3);
  path(r?[[-11,-22],[17,0],[-11,22]]:[[11,-22],[-17,0],[11,22]],m<3?ink:chalk);
 }else if(m>=8&&m<=13){
  if(m==9||m==11){
   line(-44,0,44,0,ink,31);if(r)line(0,-44,0,44,ink,31);
   line(-42,0,42,0,chalk,14);if(r)line(0,-42,0,42,chalk,14);
  }else{
   roundCap(false);line(-29,0,29,0,chalk,11);if(r)line(0,-29,0,29,chalk,11);
  }
 }else{
  cap(0,0,120,86,38,false);
  if(r)for(var j=-1;j<=1;j++)line(-25,j*15,25,j*15,chalk,7);
  else {box(-10,-6,49,37,5,chalk);box(-10,-6,36,24,2,'282D2E');box(10,8,49,37,5,chalk);box(10,8,36,24,2,'282D2E');}
 }
}
function shoulders(m,k){
 var r=k%2,side=r?'R':'L',sony=m==6||m==7,nin=m>=8&&m<=13,deck=m==14||m==16;
 var style=sony||deck,mark=side,h=44;
 if(k<8){h=42;if(!nin)mark+=style?'1':'B';}
 else if(k<10){h=46;if(nin)mark='Z'+side;else mark+=style?'2':'T';}
 else if(sony)mark+='3';
 else if(m==15&&r)mark='RP';
 else if(!nin&&!deck)mark+='S';
 var sense=m==6||m==7;
 if(m==1||m==2)sense=true;
 if(k<8)cap(0,0,122,84,19,!sense);
 else if(k<10){
  cap(0,0,112,116,25,!sense);
  var notch=r?-1:1;
  path([[notch*55,29],[notch*55,55],[notch*28,55]],ink);
 }else{
  roundCap(m==0);
  if(nin||deck){oval(0,0,94,94,ink);oval(0,-1,87,87,dark);}
  if(m==11){var ring=oval(0,0,99,99,ink);ring.filled=false;ring.stroked=true;ring.strokeColor=rgb(r?'F77B4F':'6ECCDF');ring.strokeWidth=6;}
 }
 var color=k<10||sony||m<3?ink:chalk;
 if(sense)color='F7F8F4';
 legend(mark,0,-1,h,color,k<8?91:82,false);
}
function compass(m,k){
 var sony=m==6||m==7,pale=m==6,joy=m==9||m==11;
 if(!sony&&!joy){
  if(m==0){oval(0,0,122,122,ink);oval(0,0,116,116,'62665F');oval(0,0,111,111,'1B2021');}
  else if(m==2){
   path([[-25,-61],[25,-61],[61,-25],[61,25],[25,61],[-25,61],[-61,25],[-61,-25]],ink);
   path([[-23,-56],[23,-56],[56,-23],[56,23],[23,56],[-23,56],[-56,23],[-56,-23]],'30363B');
   for(var f=0;f<4;f++){
    var a=f&1?-1:1,b=f&2?-1:1;
    path([[a*25,b*25],[a*25,b*53],[a*53,b*25]],b<0?'66717C':'515960');
   }
  }
  else {box(0,0,49,123,7,ink);box(0,0,123,49,7,ink);}
  box(0,0,45,115,7,'404747');box(0,0,115,45,7,'404747');
 }
 for(var j=0;j<4;j++){
  function rot(x,y){if(j==0)return [x,y];if(j==1)return [-x,-y];if(j==2)return [y,-x];return [-y,x];}
  var center=rot(0,-38),hit=j==k-12;
  if(joy){
   oval(center[0],center[1],49,49,ink);oval(center[0],center[1],43,43,hit?brass:dark);
  }else if(sony){
   path([rot(-24,-60),rot(24,-60),rot(24,-28),rot(0,-4),rot(-24,-28)],ink);
   path([rot(-20,-56),rot(20,-56),rot(20,-30),rot(0,-10),rot(-20,-30)],hit?(pale?'FFFFFF':'B2B6BF'):(pale?'6A7076':'48484F'));
  }
  if(hit){
   if(!sony&&!joy){
    path([rot(-20,-54),rot(20,-54),rot(20,-28),rot(0,-15),rot(-20,-28)],brass);
   }
   if(sony){
    path([rot(0,-54),rot(-19,-27),rot(19,-27)],pale?'111418':'FFFFFF');
   }else path([rot(0,-50),rot(-13,-31),rot(13,-31)],ink);
  }else if(!joy)path([rot(0,-48),rot(-11,-32),rot(11,-32)],sony?(pale?'8F949A':'696B73'):'8E9690');
 }
}
var models=['Xbox 360','Xbox One','Xbox Series','DualShock 3','DualShock 4','DualShock 4 V2','DualSense','DualSense Edge','Switch Pro','Joy-Con','Switch 2 Pro','Joy-Con 2','Wii U Pro','Wii U GamePad','Steam Deck','Steam Controller','Steam Controller 2','Chord'];
var names=['A','B','X','Y','Back','Start','LB','RB','LT','RT','LS','RS','Up','Down','Left','Right'];
for(var m=0;m<18;m++){
 var layer=m===0?doc.layers[0]:doc.layers.add();layer.name=models[m];
 for(var k=0;k<(m==17?1:16);k++){
  cx=k*128+64;cy=H-m*128-64;g=layer.groupItems.add();g.name=m==17?'Plus':names[k];
  if(m==17){line(-22,0,22,0,ink,16);line(0,-22,0,22,ink,16);line(-22,0,22,0,chalk,9);line(0,-22,0,22,chalk,9);}
  else if(m>=3&&m<=5)dualShock(m,k);
  else if(k<4)faces(m,k);else if(k<6)options(m,k%2);else if(k<12)shoulders(m,k);else compass(m,k);
  // Centre the painted bounds, including all outline weights. Share a
  // single reduction across models to preserve relative cap sizes.
  var f=86;
  g.resize(f,f,true,true,true,true,f,Transformation.CENTER);
  var bounds=g.visibleBounds;
  g.translate(cx-(bounds[0]+bounds[2])/2,cy-(bounds[1]+bounds[3])/2);
  bounds=g.visibleBounds;
  if(bounds[0]<cx-55||bounds[2]>cx+55||bounds[1]>cy+55||bounds[3]<cy-55)
    throw new Error('Guard band '+m+':'+k+' '+bounds);
 }
}
var a=new IllustratorSaveOptions();a.pdfCompatible=true;a.compressed=true;
doc.saveAs(new File(base+'/Controls.ai'),a);
var o=new ExportOptionsPNG24();o.artBoardClipping=true;o.transparency=true;o.antiAliasing=true;o.horizontalScale=200;o.verticalScale=200;
doc.exportFile(new File(base+'/Controls2x.png'),ExportType.PNG24,o);
return 'Illustrator '+app.version+' '+doc.layers.length+' layers';
} catch(e){return 'ERROR '+e.message+' on line '+e.line;}
finally {if(doc)doc.close(SaveOptions.DONOTSAVECHANGES);app.userInteractionLevel=old;}
})(PAD_OUTPUT)
