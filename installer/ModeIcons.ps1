$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing.Common,System.Drawing.Primitives,System.Private.Windows.Core,System.Private.Windows.GdiPlus -Path (Join-Path $PSScriptRoot 'ModeBadge.cs')
$preview=[Drawing.Bitmap]::new(1104,380)
$canvas=[Drawing.Graphics]::FromImage($preview)
$canvas.Clear([Drawing.Color]::FromArgb(240,240,240))
$column=0
foreach($name in 'CoDMP','CoDSP','CoDUOMP','CoDUOSP'){
 $mode=$name.Substring($name.Length-2)
 $source=$name.Substring(0,$name.Length-2)+'SP.exe.ico'
 $bytes=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot $source))
 if([BitConverter]::ToUInt16($bytes,4) -ne 6){throw 'Expected six frames'}
 $x=276*$column+10
 $small=$x
 foreach($i in 0..5){
  $e=6+16*$i
  $n=[int]$bytes[$e]
  if(!$n){$n=256}
  $offset=[BitConverter]::ToInt32($bytes,$e+12)
  $bitmap=[ModeBadge]::Edit($bytes,$offset,$n,$mode,$name.Contains("UO"))
  if($n -eq 256){$canvas.DrawImageUnscaled($bitmap,$x,10)}
  elseif($n -le 64){$canvas.DrawImageUnscaled($bitmap,$small,280);$small+=$n+8}
  $bitmap.Dispose()
 }
 [IO.File]::WriteAllBytes((Join-Path $PSScriptRoot "$name.exe.mode.ico"),$bytes)
 $canvas.DrawString("$name.exe",[Drawing.SystemFonts]::MessageBoxFont,[Drawing.Brushes]::Black,$x,352)
 $column++
}
$canvas.Dispose()
$preview.Save((Join-Path $PSScriptRoot 'modes.png'),[Drawing.Imaging.ImageFormat]::Png)
$preview.Dispose()
