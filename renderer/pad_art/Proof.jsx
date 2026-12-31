// Build the labelled proof in Photoshop without touching the system clipboard.
(function(base,dir){
 var old=app.displayDialogs,units=app.preferences.rulerUnits,d=null;
 try{
  app.displayDialogs=DialogModes.NO;app.preferences.rulerUnits=Units.PIXELS;
  d=app.open(new File(dir+'/Controls64.png'));
  var W=1392,H=1410,x0=304,y0=212,rows=17;
  var icons=d.activeLayer;
  icons.name="Botones del juego";
  d.resizeCanvas(UnitValue(W,"px"),UnitValue(H,"px"),AnchorPosition.TOPLEFT);
  icons.translate(x0,y0);
  var board=d.artLayers.add();board.name="Fondo";
  function c(hex){var col=new SolidColor();col.rgb.hexValue=hex;return col;}
  function fill(x,y,w,h,hex){
   d.selection.select([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
   d.selection.fill(c(hex));d.selection.deselect();
  }
  fill(0,0,W,H,'171B1C');
  fill(0,0,W,136,'111415');
  fill(44,134,W-88,1,'675C40');
  fill(44,134,104,2,'D8B775');
  for(var i=0;i<rows;i++)fill(44,y0+64*i,W-88,64,i%2?'1F2526':'252B2B');
  for(i=0;i<3;i++)fill(44,y0+64*[3,8,14][i],W-88,1,'76684A');
  for(i=0;i<5;i++)fill(x0+64*[0,4,6,10,12][i],y0,1,64*rows,'3C403B');
  board.move(icons,ElementPlacement.PLACEAFTER);
  d.activeLayer=icons;
  // Leave the standalone chord separator outside the controller matrix.
  d.selection.select([[0,1300],[W,1300],[W,1410],[0,1410]]);d.selection.clear();d.selection.deselect();
  var gold='DDC08A',white='F4EFDF',secondary='B2B6AE';
  function type(str,x,y,size,col,font,center,tracking){
   var l=d.artLayers.add();l.kind=LayerKind.TEXT;l.name=str;
   var t=l.textItem;t.contents=str;t.font=font||'Georgia';
   t.size=UnitValue(size,'pt');t.color=c(col);t.tracking=tracking||0;
   t.antiAliasMethod=AntiAlias.SHARP;
   t.position=[UnitValue(x,'px'),UnitValue(y,'px')];
   var b=l.bounds;
   l.translate(x-(center?(b[0].as('px')+b[2].as('px'))/2:b[0].as('px')),y-(b[1].as('px')+b[3].as('px'))/2);
  }
  var small='FranklinGothic-DemiCond';
  type('CALL OF DUTY     /     UNITED OFFENSIVE',46,37,17,gold,small,false,135);
  type('Guía de botones',44,86,52,white);
  type('CONTROLES    /    PC',1210,80,19,secondary,small,true,115);
  var labels=['Xbox 360','Xbox One','Xbox Series','DualShock 3','DualShock 4','DualShock 4 V2','DualSense','DualSense Edge','Switch Pro','Joy-Con','Switch 2 Pro','Joy-Con 2','Wii U Pro','Wii U GamePad','Steam Deck','Steam Controller','Steam Controller 2'];
  type('MANDO',62,178,17,gold,small,false,115);
  var groups=['FRONTALES','MENÚ','SUPERIORES','PALANCAS','CRUCETA'];
  for(i=0;i<5;i++)type(groups[i],x0+[2,5,8,11,14][i]*64,178,16,gold,small,true,75);
  for(i=0;i<rows;i++)type(labels[i],62,y0+64*i+32,21,white);
  type('ORDEN DE LOS BOTONES FRONTALES',46,1354,17,gold,small,false,65);
  type('Abajo, derecha, izquierda y arriba. La posición se conserva al cambiar de mando.',414,1354,20,secondary);
  var psd=new PhotoshopSaveOptions();psd.layers=true;
  d.saveAs(new File(base+'/Guia-de-botones.psd'),psd,true);
  var png=new PNGSaveOptions();png.compression=7;
  d.flatten();d.saveAs(new File(base+'/Guia-de-botones.png'),png,true,Extension.LOWERCASE);
  return 'Sheet complete';
 }catch(e){return 'ERROR '+e.message+' at '+e.line;}
 finally{if(d)d.close(SaveOptions.DONOTSAVECHANGES);app.preferences.rulerUnits=units;app.displayDialogs=old;}
})(PAD_OUTPUT,PAD_FINAL)
