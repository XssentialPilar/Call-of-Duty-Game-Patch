# Preserve the six original DIB frames, including XP's AND masks.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$raw=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'CoDSP.exe.ico'))
if([BitConverter]::ToUInt16($raw,4) -ne 6){throw 'Expected six icon sizes'}
Add-Type -Path (Join-Path $PSScriptRoot 'CampaignBadge.cs')
foreach($i in 0..5){
 $entry=6+16*$i
 $size=[int]$raw[$entry]
 if(!$size){$size=256}
 $offset=[BitConverter]::ToInt32($raw,$entry+12)
 if([BitConverter]::ToInt32($raw,$offset) -ne 40 -or [BitConverter]::ToUInt16($raw,$offset+14) -ne 32){throw 'Expected 32-bit icon DIB'}
 [CampaignBadge]::Apply($raw,$size,$offset)
}
$target=Join-Path $PSScriptRoot 'Display.ico'
[IO.File]::WriteAllBytes($target,$raw)
foreach($n in 256,48,32,16){
 $ico=[Drawing.Icon]::new($target,$n,$n)
 $bmp=$ico.ToBitmap()
 $bmp.Save((Join-Path $PSScriptRoot "Display-$n.png"),[Drawing.Imaging.ImageFormat]::Png)
 $bmp.Dispose();$ico.Dispose()
}
