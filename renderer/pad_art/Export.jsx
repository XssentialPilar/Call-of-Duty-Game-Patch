// Run in Photoshop after the Illustrator master is exported at double density.
(function(base,dest){
 var old=app.displayDialogs,units=app.preferences.rulerUnits,d=null;
 try {
  app.displayDialogs=DialogModes.NO;app.preferences.rulerUnits=Units.PIXELS;
  d=app.open(new File(base+'/Controls2x.png'));
  if(d.width.as('px')!==4096||d.height.as('px')!==4608)throw new Error('Unexpected master bounds');
  d.activeLayer.name='NEXO   |   CoD1    2x';
  var opts=new PNGSaveOptions();opts.interlaced=false;opts.compression=7;
  function output(w,h,path){
   d.resizeImage(UnitValue(w,'px'),UnitValue(h,'px'),72,ResampleMethod.BICUBICSHARPER);
   d.saveAs(new File(path),opts,true,Extension.LOWERCASE);
  }
  output(2048,2304,dest+'/Controls.png');
  // Render each optical size directly from the large sheet. Legacy UI
  // materials sample one level, so the client selects a packed size.
  for(var i=0,sizes=[64,48,32,28,24,20,16];i<sizes.length;i++){
   var n=sizes[i],small=d.duplicate();
   try{
    small.resizeImage(UnitValue(n*16,'px'),UnitValue(n*18,'px'),72,ResampleMethod.BICUBICSHARPER);
    small.saveAs(new File(dest+'/Controls'+n+'.png'),opts,true,Extension.LOWERCASE);
   }finally{small.close(SaveOptions.DONOTSAVECHANGES);}
  }
  // Matte only the proofs. The actual atlas must stay transparent.
  var l=d.artLayers.add(),c=new SolidColor();c.rgb.hexValue='242827';
  d.selection.selectAll();d.selection.fill(c);d.selection.deselect();
  l.move(d.layers[1],ElementPlacement.PLACEAFTER);d.flatten();
  output(1024,1152,base+'/PadProof.png');
  output(512,576,base+'/PadProofSmall.png');
  return 'Photoshop '+app.version+' 128/64/48/32/28/24/20/16';
 } catch(e){return 'ERROR '+e.message+' at '+e.line;}
 finally{if(d)d.close(SaveOptions.DONOTSAVECHANGES);app.preferences.rulerUnits=units;app.displayDialogs=old;}
})(PAD_OUTPUT,PAD_FINAL)
