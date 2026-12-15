import Foundation
import CoreGraphics
import CoreText
import CoreVideo
import ImageIO


let width=1920, height=1080, fps:Int32=30
let path="work/episode1-office/assets/"
func load(_ name:String)->CGImage {
 let source=CGImageSourceCreateWithURL(URL(fileURLWithPath:path+name) as CFURL,nil)!
 return CGImageSourceCreateImageAtIndex(source,0,nil)!
}
let faces=(0...0).map { pose in (0...3).map { mouth in
 let url=URL(fileURLWithPath:"work/episode1-office/assets/pose-\(pose)-\(mouth).png")
 return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(url as CFURL,nil)!,0,nil)!
} }
let gestures:[(Double,Double)] = [(1.38,3.15),(5.3,7.9),(11.5,14.0),(21.9,24.3),(32.4,35.0),(37.0,39.3),(43.2,45.6),(47.8,50.5),(57.0,59.2),(62.4,64.9)]
let talk=(try? Data(contentsOf:URL(fileURLWithPath:"work/episode1-office/assets/mouth-sync.bin"))) ?? Data()

let base=[0.034,0.072,0.13], panel=[0.065,0.135,0.225], border=[0.15,0.26,0.375], white=[0.95,0.98,1.0], mute=[0.64,0.75,0.86], cyan=[0.34,0.9,0.94], blue=[0.21,0.34,0.87], dark=[0.03,0.1,0.17]
func col(_ x:[Double],_ a:Double=1)->CGColor { CGColor(red:x[0],green:x[1],blue:x[2],alpha:a) }
func clamp(_ x:Double)->Double { max(0,min(1,x)) }
func ease(_ x:Double)->Double { let p=clamp(x); return p*p*(3-2*p) }
func rr(_ c:CGContext,_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ r:Double,_ fill:[Double],_ alpha:Double=1) {
 c.addPath(CGPath(roundedRect:CGRect(x:x,y:1080-y-h,width:w,height:h),cornerWidth:r,cornerHeight:r,transform:nil))
 c.setFillColor(col(fill,alpha)); c.fillPath()
}
func label(_ c:CGContext,_ s:String,_ x:Double,_ y:Double,_ size:Double,_ fill:[Double]=white,_ bold:Bool=true) {
 let font=CTFontCreateWithName((bold ? "SukhumvitSet-SemiBold" : "SukhumvitSet-Text") as CFString,size,nil)
 let attrs:[NSAttributedString.Key:Any] = [.init(kCTFontAttributeName as String):font,.init(kCTForegroundColorAttributeName as String):col(fill)]
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:s,attributes:attrs))
 c.textPosition=CGPoint(x:x,y:1080-y-size*0.88)
 CTLineDraw(line,c)
}
func pill(_ c:CGContext,_ title:String,_ x:Double,_ y:Double,_ w:Double,_ fill:[Double]=cyan) {
 rr(c,x,y,w,62,17,fill); label(c,title,x+19,y+12,27,dark)
}
func line(_ c:CGContext,_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ fill:[Double]=border) { rr(c,x,y,w,h,min(h/2,5),fill) }
func card(_ c:CGContext,_ x:Double,_ y:Double,_ w:Double,_ h:Double) {
 rr(c,x,y,w,h,26,border); rr(c,x+2,y+2,w-4,h-4,24,panel)
}
func shadowImage(_ c:CGContext,_ img:CGImage,_ x:Double,_ y:Double,_ w:Double,_ h:Double) {
 c.draw(img,in:CGRect(x:x,y:1080-y-h,width:w,height:h))
}
func browser(_ c:CGContext,_ x:Double,_ y:Double,_ w:Double,_ h:Double) {
 card(c,x,y,w,h); line(c,x+1,y+56,w-2,2)
 for i in 0..<3 { rr(c,x+21+Double(i)*20,y+23,10,10,5,i==0 ? cyan : mute) }
}
func productBox(_ c:CGContext,_ x:Double,_ y:Double,_ k:Double) {
 rr(c,x,y+16*k,112*k,84*k,13*k,[0.32,0.49,0.97])
 rr(c,x+48*k,y+16*k,18*k,84*k,5*k,[0.50,0.78,1])
 rr(c,x,y+7*k,112*k,32*k,9*k,[0.43,0.60,1])
}
func cursor(_ c:CGContext,_ x:Double,_ y:Double,_ a:Double=1) {
 let p=CGMutablePath();p.move(to:CGPoint(x:x,y:1080-y))
 p.addLine(to:CGPoint(x:x+6,y:1080-y-40));p.addLine(to:CGPoint(x:x+16,y:1080-y-30))
 p.addLine(to:CGPoint(x:x+28,y:1080-y-42));p.addLine(to:CGPoint(x:x+35,y:1080-y-35))
 p.addLine(to:CGPoint(x:x+22,y:1080-y-23));p.addLine(to:CGPoint(x:x+35,y:1080-y-20));p.closeSubpath()
 c.addPath(p);c.setFillColor(col(white,a));c.fillPath()
}
func entry(_ c:CGContext,_ time:Double,_ offset:Double=0,_ body:()->Void) {
 let q=ease((time-offset)/0.55)
 if q<=0 { return }
 c.saveGState();c.translateBy(x:(1-q)*30,y:0);c.setAlpha(q);body();c.restoreGState()
}
let starts:[Double] = [0,4,20,31,42,56,67]
let pacing:[Double] = [5,19,14,14,18,15]
let captionCues: [(Double,Double,String)] = [
 (0.550,1.390,"ผมกอล์ฟครับ"),
 (1.390,3.610,"เป็น CEO ของบริษัท Customix จำกัด"),
 (4.515,6.354,"Customix เป็น Software House ครับ"),
 (6.520,9.672,"พูดง่าย ๆ คือเราเป็นทีมที่ทำซอฟต์แวร์ให้ธุรกิจ"),
 (9.672,11.140,"เวลามีคนมาคุยกับเรา"),
 (11.140,13.361,"ผมอยากรู้ก่อนว่าเขาทำงานกันยังไง"),
 (13.361,15.331,"แล้วมีตรงไหนที่อยากให้ระบบช่วย"),
 (15.331,17.909,"พอรู้โจทย์ ทีมก็ออกแบบ เขียนโปรแกรม"),
 (17.909,19.677,"แล้วลองใช้ก่อนส่งให้ลูกค้าครับ"),
 (20.398,22.296,"อย่างร้านที่อยากขายของผ่านเว็บ"),
 (22.324,24.435,"คนซื้อต้องเลือกของแล้วกดสั่งได้"),
 (24.435,26.102,"พอกดปุ๊บ ฝั่งร้านก็ต้องเห็น"),
 (26.102,27.880,"ว่าเขาสั่งอะไร กี่ชิ้น"),
 (27.880,29.703,"จะได้หยิบของมาแพ็กถูกครับ"),
 (31.337,32.559,"นอกจากเว็บขายของ"),
 (32.559,33.707,"เรายังทำเว็บบริษัท"),
 (33.707,34.522,"กับแอปมือถือ"),
 (34.522,36.374,"ทั้ง Android และ iOS ครับ"),
 (36.374,38.115,"เว็บเรียนออนไลน์ก็ทำเหมือนกัน"),
 (38.115,39.559,"คนเรียนใช้เปิดบทเรียน"),
 (39.559,41.161,"ส่วนทีมงานใช้ลงคอร์ส"),
 (42.463,44.675,"Customix เป็น AI Company ด้วยครับ"),
 (44.675,45.638,"อย่างหน้าร้านนี้"),
 (45.638,46.958,"เราใช้ AI ช่วยทำแบบ"),
 (46.958,48.350,"ให้ลูกค้าเห็นเร็วขึ้น"),
 (48.350,49.956,"เขาจะได้ลองกดแล้วบอกเราได้เลย"),
 (49.956,51.525,"ว่าตรงไหนอยากให้แก้"),
 (51.525,52.560,"พอทำระบบจริง"),
 (52.560,53.666,"ทีมเราก็ลองสั่งดู"),
 (53.666,55.784,"ว่าออเดอร์เข้าหลังร้านถูกไหม"),
 (56.317,57.799,"ลองย้อนกลับไปดูหน้าร้านนี้"),
 (57.799,59.502,"ตอนที่ยังเป็นภาพร่างกันครับ"),
 (59.502,61.021,"แค่หน้าเดียวที่ลูกค้าเห็น"),
 (61.021,62.280,"ข้างในมีอะไรบ้าง"),
 (62.280,65.326,"แล้วใครบ้างที่ช่วยกันทำให้มันกดใช้งานได้จริง?"),
]

func caption(_ c:CGContext,_ s:String) {
 let font=CTFontCreateWithName("SukhumvitSet-SemiBold" as CFString,38,nil)
 let attrs:[NSAttributedString.Key:Any] = [.init(kCTFontAttributeName as String):font,.init(kCTForegroundColorAttributeName as String):col(white)]
 let lines=s.split(separator:"\n").map { CTLineCreateWithAttributedString(NSAttributedString(string:String($0),attributes:attrs)) }
 let widths=lines.map { CTLineGetTypographicBounds($0,nil,nil,nil) }
 let widest=widths.max()!
 let scale=min(1, 890/max(1,widest))
 let h=Double(lines.count)*50+28
 rr(c,540-widest*scale/2-30,1540,widest*scale+60,h,21,panel)
 for (i,line) in lines.enumerated() {
  c.saveGState()
  c.translateBy(x:540-widths[i]*scale/2,y:1920-1590-Double(i)*50)
  c.scaleBy(x:scale,y:scale)
  c.textPosition = .zero
  CTLineDraw(line,c)
  c.restoreGState()
 }
}
let headings=["รู้จัก Customix","Software House","เมื่อร้านอยากขายของผ่านเว็บ","งานที่เราทำ","AI Company","ก่อนจะเป็นหน้าร้าน"]
let kickers=["แนะนำบริษัท","จากโจทย์ธุรกิจสู่ระบบ","หน้าร้านและหลังร้าน","เว็บไซต์ แอป และระบบ","จากภาพร่างสู่ต้นแบบ","ย้อนกลับไปที่ภาพร่าง"]
let outroLogoSource=CGImageSourceCreateWithURL(URL(fileURLWithPath:"work/episode1-office/assets/outro-logo.png") as CFURL,nil)!
let outroLogo=CGImageSourceCreateImageAtIndex(outroLogoSource,0,nil)!
func centerLabel(_ c:CGContext,_ text:String,_ y:Double,_ size:Double,_ fill:[Double]=white) {
 let font=CTFontCreateWithName("SukhumvitSet-SemiBold" as CFString,size,nil)
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:text,attributes:[.init(kCTFontAttributeName as String):font,.init(kCTForegroundColorAttributeName as String):col(fill)]))
 c.textPosition=CGPoint(x:540-CTLineGetTypographicBounds(line,nil,nil,nil)/2,y:1920-y)
 CTLineDraw(line,c)
}

let walkFrames:[CGImage]=(0..<16).map { i in
 let u=URL(fileURLWithPath:"work/episode1-office/assets/walk-\(i).png")
 return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(u as CFURL,nil)!,0,nil)!
}
let introLogoSource=CGImageSourceCreateWithURL(URL(fileURLWithPath:"work/episode1-office/assets/intro-logo.png") as CFURL,nil)!
let introLogo=CGImageSourceCreateImageAtIndex(introLogoSource,0,nil)!
func panelHeading(_ c:CGContext,_ text:String,_ y:Double,_ size:Double,_ fill:[Double]=officeInk) {
 let font=CTFontCreateWithName("SukhumvitSet-SemiBold" as CFString,size,nil)
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:text,attributes:[.init(kCTFontAttributeName as String):font,.init(kCTForegroundColorAttributeName as String):col(fill)]))
 let width=CTLineGetTypographicBounds(line,nil,nil,nil)
 c.textPosition=CGPoint(x:1170-width/2,y:1080-y-size*0.88)
 CTLineDraw(line,c)
}
func paintPanel(_ c:CGContext,_ i:Int,_ s:Double,_ offset:Double,_ grab:Double?=nil) {
 c.saveGState(); c.translateBy(x:offset,y:0)
 c.translateBy(x:-361,y:1054); c.scaleBy(x:0.77,y:0.77)
 if i != 0 { entry(c,s) {
  panelHeading(c,kickers[i],180,43,officeAccent)
  panelHeading(c,headings[i],242,i==2 ? 64 : 73)
 } }
 switch i {
 case 0:
  entry(c,s,0.47) {
   let w=1020.0, h=w*Double(introLogo.height)/Double(introLogo.width)
   shadowImage(c,introLogo,660,340,w,h)
  }
 case 1:
  entry(c,s,0) {
   let sketch=ease((s-6.0)/1.1), live=ease((s-13.2)/1.15)
   let x=920-240*sketch-48*live, y=425-38*sketch, w=500+480*sketch+98*live
   let title = live>0.55 ? "หน้าร้านที่กดได้" : sketch>0.55 ? "ภาพร่าง" : "โจทย์ธุรกิจ"
   card(c,x,y,w,420)
   label(c,title,x+42,y+32,37,cyan)
   if sketch<1 {
    c.saveGState();c.setAlpha(1-sketch)
    rr(c,x+38,y+114,424,219,20,[0.98,0.89,0.60])
    label(c,"อยากขายของ",x+74,y+153,49,dark)
    label(c,"ผ่านเว็บ",x+74,y+217,49,dark)
    c.restoreGState()
   }
   if sketch>0 {
    c.saveGState();c.setAlpha(sketch)
    let xx=x+42, yy=y+116
    rr(c,xx,yy,w-84,258,15,live>0.55 ? [0.12,0.25,0.40] : border)
    line(c,xx+27,yy+24,(w-135)*0.91,12,mute)
    rr(c,xx+30,yy+60,(w-132)*0.43,169,12,live>0.55 ? blue : panel)
    if live>0.55 {productBox(c,xx+94,yy+83,1.24)}
    line(c,xx+w*0.51,yy+71,w*0.31,14,mute)
    line(c,xx+w*0.51,yy+107,w*0.25,10,mute)
    if live>0.55 {pill(c,"สั่งซื้อ",xx+w*0.51,yy+152,190)}
    else {rr(c,xx+w*0.51,yy+152,190,56,10,panel)}
    c.restoreGState()
   }
  }
 case 2:
  entry(c,s,0.5) {
   browser(c,570,385,586,472);label(c,"หน้าร้าน",601,469,42)
   productBox(c,609,553,1.33)
   label(c,"สินค้า 1 ชิ้น",798,550,33)
   let push=sin(Double.pi*clamp((s-6.42)/0.26))
   pill(c,"สั่งซื้อ",798+4*push,629+8*push,215-8*push)
   let p=ease((s-4.1)/2.35)
   cursor(c,985-p*53,730-p*65)
  }
  entry(c,s,3.2) {
   browser(c,1193,385,605,472);label(c,"หลังร้าน",1227,469,42)
   entry(c,s,8.2) {
    rr(c,1226,551,536,138,18,[0.13,0.32,0.40])
    label(c,"ออเดอร์ใหม่",1251,567,36,cyan);label(c,"สินค้า 1 ชิ้น",1251,619,32)
   }
  }
  if s>=6.53 && s<8.28 {
   let u=clamp((s-6.53)/1.73), move=ease(u)
   let x=924+393*move,y=641-42*move-110*sin(Double.pi*u)
   rr(c,x,y,152,85,13,[0.89,0.96,1])
   label(c,"ออเดอร์",x+14,y+18,34,dark)
   line(c,x+15,y+61,79,6,blue)
  }
 case 3:
  let titles=["เว็บไซต์ธุรกิจ","ร้านค้าออนไลน์","แอปมือถือ","ระบบเรียนออนไลน์"]
  let subs=["ข้อมูลธุรกิจและบริการ","เลือกสินค้าและสั่งซื้อ","Android และ iOS","เปิดบทเรียนและลงคอร์ส"]
  let demo:[Double]=[0.85,2.6,4.6,7.5]
  for j in 0..<4 {
   let x=570+Double(j%2)*624,y=360+Double(j/2)*260
   entry(c,s,demo[j]-0.4) {
    card(c,x,y,584,223)
    let d=s-demo[j], p=ease(d/0.7), q=ease((d-0.6)/0.85)
    rr(c,x+22,y+25,131,172,15,[0.12,0.26,0.43])
    if j==0 {
     c.saveGState()
     c.clip(to:CGRect(x:x+34,y:1080-(y+185),width:107,height:147))
     for k in 0..<4 {
      let yy=y+46+Double(k)*59-87*q
      rr(c,x+38,yy,96,37,6,k%2==0 ? blue : border)
      line(c,x+49,yy+11,63,6,cyan)
     }
     c.restoreGState()
    } else if j==1 {
     productBox(c,x+46,y+52,0.74)
     rr(c,x+43,y+143+5*sin(Double.pi*p),88,23,6,cyan)
     if q>0.65 {label(c,"✓",x+75,y+141,21,dark)}
    } else if j==2 {
     rr(c,x+49,y+43,76,132,13,border)
     rr(c,x+56,y+51,62,104,7,p>0.55 ? cyan : blue)
     line(c,x+64,y+72+32*q,46,7,p>0.55 ? dark : white)
     rr(c,x+83,y+161,8,8,4,mute)
    } else {
     rr(c,x+39,y+61,97,73,8,blue)
     label(c,q>0.65 ? "Ⅱ" : "▶",x+71,y+75,29)
     line(c,x+40,y+153,94,6,mute)
     line(c,x+40,y+153,max(2,94*q),6,cyan)
    }
    label(c,titles[j],x+174,y+58,38)
    label(c,subs[j],x+174,y+120,27,mute,false)
   }
  }
 case 4:
  entry(c,s,0.4) {
   card(c,570,404,351,388);label(c,"ภาพร่าง",611,449,39)
   for k in 0..<3 { line(c,608,580+Double(k)*32,218-Double(k)*39,10) }
   rr(c,608,530,250,31,8,border)
  }
  entry(c,s,2.1) {
   let blink=0.84+0.16*sin(s*4.2)
   rr(c,952,544,99,99,22,cyan,blink);label(c,"AI",980,562,49,dark)
  }
  entry(c,s,4.4) {
   browser(c,1085,404,708,388);label(c,"ต้นแบบที่ลองกดได้",1121,481,43)
   productBox(c,1139,592,1.03)
   let change=ease((s-11.15)/1.16)
   let x=1410-78*change,y=687-83*change
   pill(c,"ลองสั่งซื้อ",x,y,225+55*change)
   if s>=8.7 && s<12.85 {
    c.saveGState();c.setAlpha(ease((s-8.7)/0.35)*(1-ease((s-12.3)/0.55)))
    rr(c,1148,809,575,59,12,[0.98,0.89,0.60])
    label(c,"ขอให้ปุ่มเห็นง่ายขึ้น",1173,817,35,dark)
    c.restoreGState()
   }
   if s>=13.1 {
    let click=ease((s-13.1)/1.25)
    cursor(c,1640-140*click,749-110*click)
   }
   entry(c,s,15.3) {pill(c,"ออเดอร์เข้าหลังร้านแล้ว",1308,714,442)}
  }
 default:
  entry(c,s,0.3) {
   let p=ease((s-3.7)/2.1)
   let up=ease((s-12.1)/2.1)*24
   let pull=grab.map { ease(($0-0.36)/0.64) } ?? 0
   let x=675+p*163+pull*1100,y=391-p*25-up-pull*48,w=986-p*279,h=448-p*36
   rr(c,x,y,w,h,27,[0.91,0.95,0.97])
   rr(c,x+28,y+27,w-56,46,11,[0.73,0.80,0.85])
   rr(c,x+32,y+110,w*0.39,h-160,14,[0.70,0.79,0.87])
   if p<0.68 {productBox(c,x+99,y+171,1.31)}
   for j in 0..<3 {line(c,x+w*0.50,y+122+Double(j)*44,w*(0.39-Double(j)*0.052),11,[0.60,0.70,0.76])}
   rr(c,x+w*0.50,y+279,w*0.34,56,14,p>0.65 ? [0.67,0.76,0.81] : blue)
   if p<0.65 {label(c,"สั่งซื้อ",x+w*0.50+25,y+288,27)}
   if let grab=grab {
    let shift=(1-ease(grab/0.36))*370
    rr(c,x+w-80+shift,y+h-74,209,75,35,[0.99,0.77,0.64])
    rr(c,x+w+36+shift,y+h-64,120,62,16,[0.34,0.50,0.73])
   }
  }
 }
 c.restoreGState()
}
func contactLine(_ c:CGContext,_ label:String,_ value:String,_ y:Double) {
 let font=CTFontCreateWithName("SukhumvitSet-SemiBold" as CFString,45,nil)
 let parts=NSMutableAttributedString()
 for (text,fill) in [(label,cyan),(value,white)] {
  parts.append(NSAttributedString(string:text,attributes:[.init(kCTFontAttributeName as String):font,.init(kCTForegroundColorAttributeName as String):col(fill)]))
 }
 let line=CTLineCreateWithAttributedString(parts)
 c.textPosition=CGPoint(x:540-CTLineGetTypographicBounds(line,nil,nil,nil)/2,y:1920-y)
 CTLineDraw(line,c)
}
let shock=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:"work/episode1-office/assets/shock.png") as CFURL,nil)!,0,nil)!
let goodbyeMouth=(try! Data(contentsOf:URL(fileURLWithPath:"work/episode1-office/assets/goodbye-mouth.bin")))
let playPoses:[String:[CGImage]]=Dictionary(uniqueKeysWithValues:["phone","tap","puzzled","pleased","box","paper"].map { key in
 (key,(0...3).map { m in
  let url=URL(fileURLWithPath:"work/episode1-office/assets/\(key)-\(m).png")
  return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(url as CFURL,nil)!,0,nil)!
 })
})
func golfPaper(_ c:CGContext,_ travel:Double,_ reach:Double,_ hasThief:Bool) {
 let x=457+travel*820, y=1031-travel*100
 c.saveGState()
 let yy=y-840
 rr(c,x,yy,184,133,9,[0.92,0.96,0.98])
 rr(c,x+11,yy+13,162,17,5,[0.67,0.76,0.84])
 rr(c,x+12,yy+42,65,72,5,[0.69,0.80,0.88])
 for n in 0..<3 { line(c,x+89,yy+46+Double(n)*18,73-Double(n)*13,6,[0.58,0.69,0.77]) }
 if travel<0.03 {
  rr(c,x+12,yy+92,24,28,12,[0.99,0.80,0.65])
  rr(c,x+142,yy+92,24,27,12,[0.99,0.80,0.65])
 }
 if hasThief {
  let dx=(1-ease(reach/0.34))*445
  rr(c,x+153+dx,yy+70,186,37,17,[0.99,0.77,0.64])
  rr(c,x+223+dx,yy+66,122,45,12,[0.34,0.50,0.73])
 }
 c.restoreGState()
}
func draftScale(_ c:CGContext,_ scale:Double) {
 c.translateBy(x:540*(1-scale),y:455*(1-scale))
 c.scaleBy(x:scale,y:scale)
}
func paintChase(_ c:CGContext,_ clock:Double) {
 let e=clock-72.42
 if clock>=80 {
  c.setFillColor(col([0,0,0])); c.fill(CGRect(x:0,y:0,width:1080,height:1920))
  c.saveGState(); c.setAlpha(ease((clock-80)/0.35))
  let w=800.0,h=w*Double(outroLogo.height)/Double(outroLogo.width)
  c.draw(outroLogo,in:CGRect(x:(1080-w)/2,y:1920-688-h,width:w,height:h))
  contactLine(c,"Email: ","info@customix.co",1085)
  contactLine(c,"Website: ","https://customix.co/",1180)
  c.restoreGState()
  return
 }
 storyBG(c,clock)
 let z=ease((e-0.95)/0.33)*(1-ease((e-1.72)/0.38))
 c.saveGState()
 let zoom=1+1.72*z
 c.translateBy(x:540*(1-zoom),y:1090*(1-zoom)-95*z)
 c.scaleBy(x:zoom,y:zoom)
 c.saveGState(); c.translateBy(x:0,y:840)
 for row in 0..<29 { for grid in 0..<16 {
  rr(c,Double(grid)*66+44,Double(row)*66+15,2,2,1,cyan,0.13)
 } }
 c.restoreGState()
 if e<0.92 {
  centerLabel(c,"ก่อนจะเป็นหน้าร้าน",455,63,officeInk)
 }
 c.saveGState()
 for step in 0..<6 {
  let footfall=2.06+Double(step)*0.135
  let age=e-footfall
  if age>=0 && age<0.73 {
   let x=510+clamp((footfall-2.03)/1.03)*780
   let alpha=ease(age/0.08)*(1-ease((age-0.12)/0.61))
   for puff in 0..<4 {
    let q=Double(puff)
    let radius=13+q*4+age*(31+q*6)
    let px=x-q*25-age*(135+q*47)
    let py=568-q*12-age*(62+q*15)
    rr(c,px-radius,py-radius,radius*2,radius*2,radius,[0.70,0.80,0.86],alpha*(0.66-q*0.08))
   }
  }
 }
 c.restoreGState()
 if e<3.42 {
  let run=clamp((e-2.03)/1.03)
  let dx=run*780
  c.saveGState()
  draftScale(c,1+0.25*(1-ease((e-0.87)/0.52)))
  c.translateBy(x:229+dx,y:355)
  if run>0 {
   c.translateBy(x:311,y:157);c.rotate(by:-0.16);c.translateBy(x:-311,y:-157)
   let stride=Int((e-2.03)/0.34*16)%16
   let lift=30*abs(sin((e-2.03)*Double.pi/0.17))
   shadowImage(c,walkFrames[stride],99,188-lift,425,765)
  } else {
   shadowImage(c,e>0.83 ? shock : ((e<0.34 ? playPoses["paper"]?[0] : nil) ?? faces[0][0]),99,188,425,765)
  }
  c.restoreGState()
 } else {
  let peek=ease((e-3.42)/0.59)
  let goodbyeStart=Double(1841)/24
  let mi=Int((clock-goodbyeStart)*24)
  let face=clock>=goodbyeStart && mi<goodbyeMouth.count ? Int(goodbyeMouth[mi]) : 0
  let exitStart=goodbyeStart+Double(goodbyeMouth.count)/24+0.16
  let elapsed=max(0,clock-exitStart)
  let leaving=clock>=exitStart
  let slide=clamp(elapsed/1.22)*470
  let stride=Int(elapsed/0.52*16)%16
  let step=leaving ? 11*abs(sin(elapsed*Double.pi/0.26)) : 0
  c.saveGState()
  c.translateBy(x:760-410*peek+slide,y:125)
  c.rotate(by:0.13-0.18*ease(elapsed/0.18))
  shadowImage(c,leaving ? walkFrames[stride] : faces[0][face],310,310-step,505,909)
  c.restoreGState()
 }
 if e<0.92 {
  c.saveGState();draftScale(c,1.25)
  golfPaper(c,ease((e-0.32)/0.55),e,true)
  c.restoreGState()
 }
 c.restoreGState()
 if clock>=Double(1841)/24 && clock<Double(1841+goodbyeMouth.count)/24 {
  caption(c,"เจอกันใหม่ตอนหน้าครับ")
 }
}
func paint(_ c:CGContext,_ clock:Double) {
 if clock>=72.42 {paintChase(c,clock); return}
 var t=0.0, pan=0.0, walkTime=0.0, characterX=0.0
 var incoming:Int?=nil
 let opening=clock<1.5
 if opening {
  characterX = -710*(1-ease((clock-0.28)/1.10))
  walkTime=max(0,clock-0.28)
 } else {
  var cursor=1.5
  t=clock-7
  for j in 0..<6 {
   let span=starts[j+1]-starts[j]
   if clock<cursor+span {
    t=starts[j]+clock-cursor
    break
   }
   cursor+=span
   if j<5 && clock<cursor+1.1 {
    let f=clamp((clock-cursor)/1.1)
    pan=ease(f)
    incoming=j+1
    walkTime=clock-cursor
    t=starts[j+1]-0.001
    break
   }
   if j<5 {cursor+=1.1}
  }
 }
 let walking=(opening && clock<1.38) || incoming != nil

 if t>=67 {
  c.setFillColor(col([0,0,0])); c.fill(CGRect(x:0,y:0,width:1080,height:1920))
  c.saveGState(); c.setAlpha(ease((t-67)/0.35))
  let w=800.0, h=w*Double(outroLogo.height)/Double(outroLogo.width)
  c.draw(outroLogo,in:CGRect(x:(1080-w)/2,y:1920-688-h,width:w,height:h))
  contactLine(c,"Email: ","info@customix.co",1085)
  contactLine(c,"Website: ","https://customix.co/",1180)
  c.restoreGState()
  return
 }
 let zoom=ease((t-65.42)/1.58)
 let scale=1+5.0*zoom
 c.saveGState()
 c.translateBy(x:(540-535)*zoom+535*(1-scale),y:(960-1395)*zoom+1395*(1-scale))
 c.scaleBy(x:scale,y:scale)

 let i = min(5,starts.lastIndex(where:{$0<=t}) ?? 0), s=(t-starts[i])*pacing[i]/(starts[i+1]-starts[i])
 let gradient=CGGradient(colorsSpace:CGColorSpaceCreateDeviceRGB(),colors:[col(base),col([0.072,0.15,0.25]),col(base)] as CFArray,locations:[0,0.64,1])!
 c.drawLinearGradient(gradient,start:.zero,end:CGPoint(x:1080,y:1920),options:[])
 if clock<0.28 { c.restoreGState(); return }
 c.saveGState(); c.translateBy(x:0,y:840)
 for row in 0..<29 { for grid in 0..<16 {
  let x=Double(grid)*66+44, y=Double(row)*66+15
  rr(c,x,y,2,2,1,cyan,0.13)
 } }
 c.restoreGState()
 c.saveGState(); c.translateBy(x:24,y:1300); c.scaleBy(x:0.54,y:0.54)
 line(c,70,135,1780,2,border)
 c.restoreGState()
 c.saveGState(); c.translateBy(x:229+characterX,y:355)
 rr(c,106,956,410,22,11,[0.10,0.22,0.34],0.45)
 let bob=walking ? -abs(sin(walkTime*Double.pi/0.28))*12 : 0
 let frameIndex=Int(t*24)
 let mouthShape=frameIndex<talk.count ? Int(talk[frameIndex]) : 0
 let walkFrame = Int(walkTime/0.59*16) % 16
 if walking {
  let lean=0.038*ease(walkTime/0.14)
  c.translateBy(x:311,y:157)
  c.rotate(by:-lean)
  c.translateBy(x:-311,y:-157)
 }
 shadowImage(c,walking ? walkFrames[walkFrame] : faces[0][mouthShape],99,188+bob,425,765)
 c.restoreGState()
 if let incoming=incoming {
  paintPanel(c,i,pacing[i]+(i==0 ? 0 : 0.85),-1080*pan)
  paintPanel(c,incoming,0.85,1080*(1-pan))
 } else if !opening {
  paintPanel(c,i,s+(i==0 ? 0 : 0.85),0)
 }
 c.restoreGState()
 if !opening && incoming == nil, let cue=captionCues.first(where:{$0.0<=t && t<$0.1}) { caption(c,cue.2) }
 let p=clamp(t/67)
 c.saveGState(); c.translateBy(x:0,y:-658)
 if t<65.42 {
  line(c,60,1096,960,4,border);line(c,60,1096,max(1,960*p),4,cyan)
 }
 c.restoreGState()
 if t>66.55 {
  c.setFillColor(col([0,0,0],ease((t-66.55)/0.45)))
  c.fill(CGRect(x:0,y:0,width:1080,height:1920))
 }
}

func writeImage(_ t:Double,_ name:String) {
 let ctx=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
 paint(ctx,t)
 let dest=CGImageDestinationCreateWithURL(URL(fileURLWithPath:path+name) as CFURL,"public.jpeg" as CFString,1,nil)!
 CGImageDestinationAddImage(dest,ctx.makeImage()!,nil);CGImageDestinationFinalize(dest)
}

let sceneStarts:[Double]=[0, 4.85, 8.45, 16.81, 28.13, 33.89, 39.01]
let action:[Double]=[5.480000000000001, 2.0299999999999985]
let closing:Double=44.166666666666664
let storyCaptions:[(Double,Double,String)]=[
 (0.830,2.420,"ลูกค้ากดสั่งสำเร็จแล้วครับ"),
 (2.670,4.820,"แล้วทำไมร้านยังไม่เห็นออเดอร์?"),
 (5.070,5.860,"ผมกอล์ฟครับ"),
 (5.950,8.420,"เป็น CEO ของบริษัท Customix จำกัด"),
 (8.670,10.580,"Customix เป็น Software House ครับ"),
 (10.750,12.580,"ธุรกิจเอาโจทย์มาคุยกับเรา"),
 (12.590,14.660,"แล้วทีมเราออกแบบ พัฒนา"),
 (14.670,16.980,"และทดสอบให้เป็นระบบที่ใช้ได้จริง"),
 (17.030,18.740,"เราเป็น AI Company ด้วยครับ"),
 (18.990,21.150,"รอบแรกเราใช้ AI ช่วยทำต้นแบบ"),
 (21.150,22.340,"ให้ลูกค้าได้ลองกด"),
 (22.430,23.940,"ตอนนี้ปุ่มกดได้แล้ว"),
 (24.110,25.700,"แต่ที่ร้านยังไม่มีออเดอร์"),
 (25.790,28.180,"เพราะต้นแบบยังไม่ได้เชื่อมกับระบบหลังร้าน"),
 (28.350,29.620,"พอทีมเชื่อมระบบแล้ว"),
 (29.710,30.660,"ลองกดอีกทีครับ"),
 (30.830,32.190,"ทีนี้ร้านเห็นแล้วว่า"),
 (32.190,33.860,"ต้องแพ็กอะไร กี่ชิ้น"),
 (34.110,35.300,"นอกจากเว็บขายของ"),
 (35.390,37.620,"เรายังทำเว็บบริษัท แอปมือถือ"),
 (37.630,39.060,"และระบบเรียนออนไลน์ครับ"),
 (39.230,40.660,"หน้าร้านนี้ใช้ได้แล้วครับ"),
 (40.830,42.510,"แต่รู้ไหมว่าปุ่มเดียวนี้"),
 (42.510,43.860,"ผ่านมือใครบ้าง?"),
]
let storyVoice=(try! Data(contentsOf:URL(fileURLWithPath:"work/episode1-office/assets/mouth.bin")))
let officeTeam:[CGImage]=["art","tuk","george"].map { name in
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
func testScreens(_ c:CGContext,_ t:Double,_ idx:Int) {
 let click:Double = idx==0 ? 0.6 : idx==3 ? action[0] : action[1]
 let elapsed=t-click
 let retry = idx==3 ? sin(Double.pi*clamp((elapsed-0.88)/0.24)) : 0
 let punched=max(retry,sin(Double.pi*clamp(elapsed/0.24)))
 let inFlight=idx==4 && elapsed>0.22 && elapsed<1.06
 let finished=idx==4 && elapsed>=1.06
 let red=[0.96,0.48,0.43], success=[0.30,0.92,0.68]
 c.saveGState();c.translateBy(x:-361,y:1054);c.scaleBy(x:0.77,y:0.77)
 panelHeading(c,idx==0 ? "ออเดอร์ไปไหน?" : idx==3 ? "รอบแรก: ลองต้นแบบ" : "รอบสอง: ลองระบบจริง",190,65)
 if idx==0 {
  rr(c,548,293,1270,554,26,[0.37,0.51,0.54])
  rr(c,551,296,1264,548,23,[0.93,0.96,0.95])
  rr(c,570,309,1230,45,10,[0.79,0.88,0.86])
  for j in 0..<3 {rr(c,589+Double(j)*18,326,9,9,5,[0.35,0.56,0.57])}
  label(c,"ร้านค้าออนไลน์   /   หน้าสินค้าและระบบหลังร้าน",671,312,29,officeInk)
 }
 browser(c,570,360,580,476)
 browser(c,1193,360,605,476)
 label(c,"หน้าร้าน",601,440,44)
 label(c,"หลังร้าน",1227,440,44)
 productBox(c,622,550,1.3)
 pill(c,elapsed<0.12 ? "สั่งซื้อ" : "สั่งซื้อสำเร็จ",805+4*punched,602+8*punched,270-8*punched,elapsed<0.12 ? cyan : success)
 if elapsed < 0.31 || (idx==3 && elapsed>=0.74 && elapsed<1.18) { cursor(c,1005,707-38*ease((elapsed+0.65)/0.65)) }
 if finished {
  rr(c,1224,546,534,145,18,[0.10,0.32,0.30])
  label(c,"ออเดอร์ใหม่",1255,559,43,success)
  label(c,"สินค้า 1 ชิ้น",1255,618,38)
 } else {
  rr(c,1224,546,534,145,18,idx==4 ? border : [0.26,0.15,0.22])
  label(c,idx==4 && elapsed>=0 ? "กำลังส่งออเดอร์…" : "0 ออเดอร์",1255,568,52,idx==4 ? white : red)
 }
 if inFlight {
  let q=(elapsed-0.22)/0.84
  let x=956+342*ease(q),y=620-118*sin(Double.pi*q)
  rr(c,x,y,141,79,12,[0.93,0.97,1]);label(c,"ออเดอร์",x+12,y+17,32,dark)
 }
 if idx==3 {
  let a=ease((elapsed-0.72)/0.5)
  if a>0 {c.saveGState();c.setAlpha(a)
   pill(c,"ยังไม่ได้เชื่อมกับระบบหลังร้าน",925,742,510,[0.99,0.87,0.58])
   c.restoreGState()
  }
 }
 c.restoreGState()
}
func storyPanel(_ c:CGContext,_ stage:Int,_ elapsed:Double) {
 let panelTime:Double
 switch stage {
 case 0,4:
  testScreens(c,elapsed,stage)
 case 3:
  if elapsed<4.8 {paintPanel(c,4,0.8+elapsed*1.34,0)}
  else {testScreens(c,elapsed,stage)}
 case 1:
  paintPanel(c,0,elapsed+0.5,0)
 case 2:
  panelTime=0.65+19*elapsed/(sceneStarts[3]-sceneStarts[2])
  paintPanel(c,1,panelTime,0)
 case 5:
  panelTime=0.7+11.5*elapsed/(sceneStarts[6]-sceneStarts[5])
  paintPanel(c,3,panelTime,0)
 default:
  centerLabel(c,"ก่อนจะเป็นหน้าร้าน",455,63,officeInk)
 }
}
func storyPaint(_ c:CGContext,_ clock:Double) {
 if clock>=closing {
  let replay=clock-closing+72.42
  paintChase(c,replay)
  return
 }
 storyBG(c,clock)
 let stage=sceneStarts.lastIndex(where:{$0<=clock}) ?? 0
 let elapsed=clock-sceneStarts[stage]
 storyPanel(c,stage,elapsed)
 c.saveGState()
 if stage==6 {draftScale(c,1+0.25*ease(elapsed/0.92))}
 c.saveGState();c.translateBy(x:229,y:355)
 rr(c,106,956,410,22,11,[0.10,0.22,0.34],0.45)
 let k=Int(clock*24)
 let mouth=k<storyVoice.count ? Int(storyVoice[k]) : 0
 var character:String?=nil
 if stage==0 {
  character=elapsed<0.46 ? "phone" : elapsed<0.84 ? "tap" : elapsed<1.34 ? "pleased" : "puzzled"
  if character=="pleased" {character="phone"}
 }
 if stage==3 && elapsed>=4.76 {
  let d=elapsed-action[0]
  character=d<(-0.16) ? "phone" : d<0.3 || (d>0.70 && d<1.13) ? "tap" : "puzzled"
 }
 if stage==4 {
  let d=elapsed-action[1]
  character=d<(-0.18) ? "phone" : d<0.36 ? "tap" : d<1.08 ? "phone" : d<1.80 ? "pleased" : "box"
 }
 if stage==6 {character="paper"}
 let art=character.flatMap{playPoses[$0]?[mouth]} ?? faces[0][mouth]
 let motion=character=="tap" ? 3*sin(clock*25) : 0
 shadowImage(c,art,99,188+motion,425,765)
 c.restoreGState()
 if stage==6 {golfPaper(c,0,0,false)}
 c.restoreGState()
 if let cue=storyCaptions.first(where:{$0.0<=clock && clock<$0.1}) {caption(c,cue.2)}
}

func hookCut(_ c:CGContext,_ clock:Double) {
 let cut=4.875, gap=0.875
 if clock<cut { storyPaint(c,clock); return }
 if clock>=cut+gap { storyPaint(c,clock-gap); return }
 let t=clock-cut
 c.saveGState()
 if t<0.34 {
  let q=ease(t/0.34), z=1+2.5*q
  c.translateBy(x:540*(1-z),y:1048*(1-z))
  c.scaleBy(x:z,y:z)
  storyPaint(c,4.84)
 } else {
  let q=ease((t-0.34)/0.37), z=1+2.5*(1-q)
  c.translateBy(x:540*(1-z),y:1048*(1-z))
  c.scaleBy(x:z,y:z)
  storyPaint(c,5.02)
 }
 c.restoreGState()

}

let swipeBase=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:"work/episode1-office/assets/golf-swipe.png") as CFURL,nil)!,0,nil)!
func swipeTransition(_ c:CGContext,_ clock:Double) {
 let cuts:[Int]=[224, 425, 697, 835, 958]
 let gap=0.75
 var soFar=0.0
 var incoming:Int?=nil
 var t=0.0
 for (index,frame) in cuts.enumerated() {
  let cut=Double(frame)/24+soFar
  if clock<cut {break}
  if clock<cut+gap {
   incoming=index+2
   t=clock-cut
   break
  }
  soFar+=gap
 }
 guard let next=incoming else {hookCut(c,clock-soFar);return}
 storyBG(c,clock)
 let movement=ease((t-0.16)/0.36)
 c.saveGState();c.translateBy(x:-1080*movement,y:0)
 storyPanel(c,next-1,sceneStarts[next]-sceneStarts[next-1]-0.001)
 c.restoreGState()
 c.saveGState();c.translateBy(x:1080*(1-movement),y:0)
 storyPanel(c,next,0)
 c.restoreGState()
 c.saveGState();c.translateBy(x:229,y:355)
 rr(c,106,956,410,22,11,[0.10,0.22,0.34],0.45)
 shadowImage(c,swipeBase,99,188,425,765)
 c.restoreGState()
 let lift=ease(t/0.16)*(1-ease((t-0.54)/0.20))
 let x=620+92*lift-263*movement*lift
 let y=1139-104*lift
 let arm=CGMutablePath()
 arm.move(to:CGPoint(x:612,y:1920-1006))
 arm.addQuadCurve(to:CGPoint(x:x,y:1920-y),control:CGPoint(x:651-40*movement,y:1920-(1111-41*lift)))
 c.addPath(arm);c.setStrokeColor(col([0.10,0.14,0.21]));c.setLineWidth(39);c.setLineCap(.round);c.strokePath()
 c.addPath(arm);c.setStrokeColor(col([0.38,0.46,0.55]));c.setLineWidth(28);c.strokePath()
 c.setFillColor(col([0.98,0.79,0.65]))
 c.fillEllipse(in:CGRect(x:x-16,y:1920-y-16,width:32,height:32))
 if movement>0.04 && movement<0.96 {
  let tail=max(0,1-abs(movement-0.50)*2)
  c.saveGState()
  rr(c,x+24,y-840-4,57,5,2,cyan,tail*0.56)
  rr(c,x+30,y-840+10,40,4,2,cyan,tail*0.40)
  c.restoreGState()
 }
}
let outputWidth=1080, outputHeight=1920
let flags=CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue
let ctx=CGContext(data:nil,width:outputWidth,height:outputHeight,bitsPerComponent:8,bytesPerRow:outputWidth*4,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:flags)!

let bytes=ctx.data!
let size=outputWidth*outputHeight*4
let sample = CommandLine.arguments.count > 1 ? Double(CommandLine.arguments[1]) : nil
for n in 0..<(sample == nil ? 1449 : 1) {
 autoreleasepool {
  swipeTransition(ctx,sample ?? Double(n)/24)
  let data=Data(bytesNoCopy:bytes,count:size,deallocator:.none)
  FileHandle.standardOutput.write(data)
 }
}
