from pathlib import Path
p=Path('work/episode1-office')
s=Path('work/episode1-close/render-smooth.swift').read_text()
a=s.index('func storyBG(')
b=s.index('func testScreens',a)
s=s[:a]+'''let officeTeam:[CGImage]=["art","tuk","george"].map { name in
 let url=URL(fileURLWithPath:"work/episode1-office/"+name+".png")
 return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(url as CFURL,nil)!,0,nil)!
}
let officeInk=[0.12,0.23,0.29], officeAccent=[0.06,0.34,0.39]
func storyBG(_ c:CGContext,_ time:Double=0) {
 let wall=CGGradient(colorsSpace:CGColorSpaceCreateDeviceRGB(),colors:[col([0.67,0.77,0.78]),col([0.86,0.89,0.85]),col([0.96,0.91,0.82])] as CFArray,locations:[0,0.64,1])!
 c.drawLinearGradient(wall,start:.zero,end:CGPoint(x:740,y:1920),options:[])
 func block(_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ r:Double,_ fill:[Double],_ a:Double=1) {
  rr(c,x,y-840,w,h,r,fill,a)
 }
 block(0,1160,1080,760,0,[0.61,0.67,0.67])
 block(0,1152,1080,15,0,[0.54,0.61,0.62])
 for j in 0..<5 {
  block(Double(j)*245-65,1196,2,724,0,[0.80,0.84,0.84],0.32)
 }
 for (x,w) in [(44.0,320.0),(410.0,260.0),(716.0,320.0)] {
  block(x,735,w,315,19,[0.47,0.64,0.67],0.48)
  block(x+8,743,w-16,299,13,[0.82,0.91,0.88],0.8)
  block(x+w*0.5,747,7,290,1,[0.57,0.72,0.73],0.64)
  block(x+9,893,w-18,5,2,[0.57,0.72,0.73],0.60)
 }
 let desks:[Double]=[18,390,752]
 for (i,x) in desks.enumerated() {
  let slight=sin(time*2.2+Double(i)*1.9)*2.5
  block(x+41,1000,150,171,20,[0.29,0.44,0.49],0.80)
  let cw=179.0, ch=cw*Double(officeTeam[i].height)/Double(officeTeam[i].width)
  c.saveGState()
  c.clip(to:CGRect(x:x+27,y:1920-1160,width:204,height:304))
  c.setAlpha(0.76)
  c.draw(officeTeam[i],in:CGRect(x:x+42,y:1920-(864+slight)-ch,width:cw,height:ch))
  c.restoreGState()
  block(x+20,1150,14,168,6,[0.40,0.48,0.48])
  block(x+278,1150,14,168,6,[0.40,0.48,0.48])
  block(x,1128,310,30,8,[0.58,0.40,0.29])
  block(x,1128,310,10,5,[0.82,0.65,0.47])
  block(x+158,1015,126,91,11,[0.25,0.37,0.44])
  block(x+165,1023,112,73,7,[0.57,0.74,0.73])
  block(x+218,1104,10,25,3,[0.25,0.37,0.44])
  block(x+193,1122,59,7,3,[0.25,0.37,0.44])
  for j in 0..<3 {
   let w=37+16*sin(time*2.7+Double(j+i))
   block(x+179,1040+Double(j)*14,w,5,2,[0.35,0.54,0.55])
  }
 }
}
'''+s[b:]
s=s.replace('storyBG(c)\n let stage','storyBG(c,clock)\n let stage').replace('storyBG(c)\n let movement','storyBG(c,clock)\n let movement')
# Keep the workplace visible throughout the paper chase.
a=s.index(' let grad=',s.index('func paintChase('))
b=s.index(' let z=',a)
s=s[:a]+' storyBG(c,clock)\n'+s[b:]
# Dark-on-light headings. The end card still uses its existing bright lettering.
s=s.replace('func panelHeading(_ c:CGContext,_ text:String,_ y:Double,_ size:Double,_ fill:[Double]=white)','func panelHeading(_ c:CGContext,_ text:String,_ y:Double,_ size:Double,_ fill:[Double]=officeInk)')
s=s.replace('panelHeading(c,kickers[i],180,43,cyan)','panelHeading(c,kickers[i],180,43,officeAccent)')
s=s.replace('centerLabel(c,"ก่อนจะเป็นหน้าร้าน",455,63)','centerLabel(c,"ก่อนจะเป็นหน้าร้าน",455,63,officeInk)')
# Add a shared browser frame and navigational area just for the opening shot.
old=' panelHeading(c,idx==0 ? "ออเดอร์ไปไหน?" : idx==3 ? "รอบแรก: ลองต้นแบบ" : "รอบสอง: ลองระบบจริง",205,65)\n browser(c,570,360,580,476)'
new=''' panelHeading(c,idx==0 ? "ออเดอร์ไปไหน?" : idx==3 ? "รอบแรก: ลองต้นแบบ" : "รอบสอง: ลองระบบจริง",190,65)
 if idx==0 {
  rr(c,548,293,1270,554,26,[0.37,0.51,0.54])
  rr(c,551,296,1264,548,23,[0.93,0.96,0.95])
  rr(c,570,309,1230,45,10,[0.79,0.88,0.86])
  for j in 0..<3 {rr(c,589+Double(j)*18,326,9,9,5,[0.35,0.56,0.57])}
  label(c,"ร้านค้าออนไลน์   /   หน้าสินค้าและระบบหลังร้าน",671,312,29,officeInk)
 }
 browser(c,570,360,580,476)'''
assert s.count(old)==1
s=s.replace(old,new)
(p/'render.swift').write_text(s)
