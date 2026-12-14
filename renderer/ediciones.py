"""Supported stock builds and preferred virtual addresses for the x86 renderer."""
# sha, screen, refexport.Scene, scene, stretchPic, gradient, rotated, font calls
builds={
'CoDMP.exe':('2b9f5825f8fe1173d6831a7ef4f967e813a6bf620343e7428c8ffae712cdeae9',0x1895478,0xcfb5bc,0x4e0ac0,0x4ea790,0x4ea830,0x4ea930,[0x4e43e1,0x4e4571]),
'CoDSP.exe':('c755c7da411c87039ade462a2299402c3c4ca5c4fc4f1ae5cea6e25b05c69f47',0x143942c,0xc9511c,0x4deec0,0x4d4330,0x4d43d0,0x4d44d0,[0x4d6241,0x4d63d1]),
'CoDUOMP.exe':('64a5aab259160324078fb5f13f835d26128ba2c3c19d104a493f228434d9d205',0x4dc43bc,0xd92e1c,0x4e6360,0x4f0180,0x4f0220,0x4f0320,[0x4e9c61,0x4e9df4]),
'CoDUOSP.exe':('c17e57c060f08ef65d7cddea738cced61ab7ccb6d98df95fe185b1ab8aa7e325',0x48422cc,0xcb381c,0x4ea1b0,0x4df240,0x4df2e0,0x4df3e0,[0x4e1111,0x4e12a4])}
names=['ViewScene','ViewPic','ViewGradient','ViewRotated','ViewQuad','ViewGlyph','ViewNotice','ViewLabel','DisplayStart','ViewMovie']
# Two 9-argument text submissions, notifications and client-game labels.
text_sites={
'CoDMP.exe':(0x40a1d5,0x148bb7c,0x402cea),
'CoDSP.exe':(0x4091c5,0x1426e44,0x402775),
'CoDUOMP.exe':(0x40a815,0x4958184,0x402fd1),
'CoDUOSP.exe':(0x409c05,0x482e06c,0x402beb)}
quad={'CoDMP.exe':0x4eaa10,'CoDSP.exe':0x4d45b0,'CoDUOMP.exe':0x4f0400,'CoDUOSP.exe':0x4df4c0}
color={'CoDMP.exe':(0x4ea700,0x01895494),'CoDSP.exe':(0x4d42a0,0x01439448),'CoDUOMP.exe':(0x4f00f0,0x04dc43d8),'CoDUOSP.exe':(0x4df1b0,0x048422e8)}
glyph={'CoDMP.exe':(0x4ba862,0x019b0b90),'CoDSP.exe':(0x4cdc42,0x01549690),'CoDUOMP.exe':(0x4c0280,0x04898c90),'CoDUOSP.exe':(0x4d8dd0,0x047bccf0)}
