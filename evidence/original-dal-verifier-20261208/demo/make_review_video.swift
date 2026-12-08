import Foundation
import AppKit
import AVFoundation
import CoreVideo
import CoreMedia

let root=URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
let width=1920, height=1080, fps:Int32=24
let bg=NSColor(srgbRed:0.045,green:0.075,blue:0.12,alpha:1)
let ink=NSColor(srgbRed:0.95,green:0.97,blue:0.99,alpha:1)
let muted=NSColor(srgbRed:0.70,green:0.76,blue:0.82,alpha:1)
let mint=NSColor(srgbRed:0.49,green:0.85,blue:0.75,alpha:1)
struct Scene {
 let id:String
 let heading:String
 let lead:String
 let detail:[String]
 let metric:String
 let footer:String
 let capture:String?
 let seconds:Int
}
let scenes=[
 Scene(id:"INTRO",heading:"Pocket Scan\n0.1.2",lead:"Public Solana address inspection.\nVerified test-wallet identity.",detail:["Android 15 laboratory review","CoinGecko API + finalized Solana RPC","No real wallet, funds or transactions"],metric:"29 checks passed",footer:"8 DEC 2026  /  SUPPLEMENTAL BUILD  /  EVIDENCE MONTAGE, NOT LIVE RECORDING",capture:nil,seconds:7),
 Scene(id:"01 / IDENTITY",heading:"Verify before\nconnecting.",lead:"Official Solana Fake Wallet",detail:["Verification successful","HTTPS identity and native Android UID matched","Original verifier; laboratory ADB Reverse TLS transport"],metric:"Identity: PASS",footer:"ACTUAL WALLET CAPTURE  /  ANDROID 15 PLAY STORE EMULATOR",capture:"01-wallet-identity.png",seconds:10),
 Scene(id:"02 / CONNECTION",heading:"Connect the\ntest account.",lead:"A disposable Devnet wallet",detail:["Exact app identity checked before approval","Only a fixed nonfinancial test message","No real wallet selected"],metric:"Connected",footer:"ACTUAL APPLICATION CAPTURE  /  SAME INTEGRATED SESSION",capture:"02-connected-test-account.png",seconds:9),
 Scene(id:"03 / SIGNING",heading:"One message.\nNo transaction.",lead:"Official Fake Wallet prompt",detail:["One payload requested","Fixed message displayed in the lab app","No payment, login or account authorization"],metric:"1 message",footer:"ACTUAL WALLET CAPTURE  /  SAME INTEGRATED SESSION",capture:"03-single-message.png",seconds:8),
 Scene(id:"04 / CRYPTOGRAPHY",heading:"Independently\nverified.",lead:"Ed25519 signature checked outside the app",detail:["App returns the public test record","Independent Node.js verifier: true","64-byte signature; disposable public key only"],metric:"Ed25519: PASS",footer:"ACTUAL CAPTURE  /  SCREEN SAYS PENDING; HOST VERIFIER CONFIRMED SUCCESS",capture:"04-returned-signature.png",seconds:10),
 Scene(id:"05 / PUBLIC DATA",heading:"Inspect a\npublic mint.",lead:"Canonical USDC • read-only backend",detail:["Finalized Solana slot 479016932; 6 decimals","Fresh EUR quote at 13:57:22 UTC","CoinGecko API key stays on private backend"],metric:"1 live request",footer:"ACTUAL CAPTURE  /  HISTORICAL TEST QUOTE, NOT A LIVE PRICE OR SAFETY GUARANTEE",capture:"05-public-mint.png",seconds:12),
 Scene(id:"06 / PRIOR QR TEST",heading:"Scan a public\naddress QR.",lead:"Separate camera test on the identical APK",detail:["Synthetic QR via virtual camera","Address format validated","Not a physical camera or simultaneous wallet test"],metric:"QR: PASS",footer:"PRIOR GOOGLE APIS EMULATOR CAPTURE  /  EXACT SAME APK HASH",capture:"06-prior-qr.png",seconds:9),
 Scene(id:"REVIEW / LIMITS",heading:"Evidence,\nnot promises.",lead:"Integrated wallet and backend review passed.",detail:["Temporary ADB Reverse lab transport; not normal device networking","System App Links not verified; no physical Seeker test","Supplemental build only; submitted release unchanged"],metric:"Reproducible review",footer:"GITHUB: MICHELERIZZATO81 / MIDAS-POCKET-SCAN / REVIEW BRANCH",capture:nil,seconds:11)
]
func drawText(_ string:String,_ rect:CGRect,_ size:CGFloat,_ color:NSColor,_ weight:NSFont.Weight = .regular){
 let p=NSMutableParagraphStyle();p.lineBreakMode = .byWordWrapping;p.lineSpacing=7
 let attr:[NSAttributedString.Key:Any]=[.font:NSFont.systemFont(ofSize:size,weight:weight),.foregroundColor:color,.paragraphStyle:p]
 (string as NSString).draw(with:rect,options:[.usesLineFragmentOrigin,.usesFontLeading],attributes:attr,context:nil)
}
func rect(_ x:CGFloat,_ top:CGFloat,_ w:CGFloat,_ h:CGFloat)->CGRect {
 CGRect(x:x,y:CGFloat(height)-top-h,width:w,height:h)
}
func fill(_ color:NSColor,_ r:CGRect) {color.setFill();NSBezierPath(rect:r).fill()}
func render(_ s:Scene,_ index:Int) throws -> CGImage {
 guard let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:width,pixelsHigh:height,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:32),
       let g=NSGraphicsContext(bitmapImageRep:bmp) else {throw NSError(domain:"MIDAS",code:1)}
 NSGraphicsContext.saveGraphicsState()
 NSGraphicsContext.current=g
 fill(bg,CGRect(x:0,y:0,width:width,height:height))
 fill(mint,rect(0,0,1920,10))
 fill(NSColor(srgbRed:0.09,green:0.14,blue:0.20,alpha:1),rect(0,1017,1920,63))
 drawText("MIDAS  /  POCKET SCAN",rect(72,40,1030,36),26,mint,.semibold)
 drawText(s.id,rect(72,106,1000,45),27,muted,.medium)
 let textWidth:CGFloat=s.capture == nil ? 1700 : 1095
 drawText(s.heading,rect(72,170,textWidth,215),88,ink,.bold)
 drawText(s.lead,rect(76,412,textWidth-25,102),38,ink,.medium)
 var y:CGFloat=550
 for line in s.detail {
  fill(mint,rect(78,y+12,9,9))
  drawText(line,rect(108,y,textWidth-60,82),33,muted)
  y+=93
 }
 drawText(s.metric,rect(76,859,textWidth,100),56,mint,.semibold)
 if let name=s.capture {
  let path=root.appendingPathComponent("captures").appendingPathComponent(name)
  guard let img=NSImage(contentsOf:path),let rep=img.representations.first,rep.pixelsWide>0,rep.pixelsHigh>0 else {throw NSError(domain:"MIDAS",code:2)}
  let maxH:CGFloat=936, maxW:CGFloat=610
  let scale=min(maxW/CGFloat(rep.pixelsWide),maxH/CGFloat(rep.pixelsHigh))
  let iw=CGFloat(rep.pixelsWide)*scale,ih=CGFloat(rep.pixelsHigh)*scale
  let x=1260+(610-iw)/2, top=43+(936-ih)/2
  fill(NSColor(srgbRed:0.18,green:0.23,blue:0.30,alpha:1),rect(x-5,top-5,iw+10,ih+10))
  img.draw(in:rect(x,top,iw,ih),from:.zero,operation:.sourceOver,fraction:1)
 }
 drawText(s.footer,rect(72,1035,1720,38),22,muted,.medium)
 drawText(String(format:"%02d / %02d",index+1,scenes.count),rect(1770,1035,132,38),22,muted,.medium)
 NSGraphicsContext.restoreGraphicsState()
 guard let image=bmp.cgImage else {throw NSError(domain:"MIDAS",code:3)}
 return image
}
func buffer(_ image:CGImage, _ pool:CVPixelBufferPool) throws -> CVPixelBuffer {
 var p:CVPixelBuffer?
 guard CVPixelBufferPoolCreatePixelBuffer(kCFAllocatorDefault,pool,&p)==kCVReturnSuccess,let b=p else {throw NSError(domain:"MIDAS",code:4)}
 CVPixelBufferLockBaseAddress(b,[])
 defer{CVPixelBufferUnlockBaseAddress(b,[])}
 guard let c=CGContext(data:CVPixelBufferGetBaseAddress(b),width:width,height:height,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(b),space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue) else {throw NSError(domain:"MIDAS",code:5)}
 c.draw(image,in:CGRect(x:0,y:0,width:width,height:height))
 return b
}
let video=root.appendingPathComponent("MIDAS_Pocket_Scan_012_Review.mp4")
guard !FileManager.default.fileExists(atPath:video.path) else {throw NSError(domain:"MIDAS",code:6)}
let writer=try AVAssetWriter(outputURL:video,fileType:.mp4)
let settings:[String:Any]=[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:width,AVVideoHeightKey:height,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:1000000,AVVideoMaxKeyFrameIntervalKey:Int(fps)*5,AVVideoProfileLevelKey:AVVideoProfileLevelH264HighAutoLevel]]
let input=AVAssetWriterInput(mediaType:.video,outputSettings:settings)
input.expectsMediaDataInRealTime=false
let adaptor=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:Int(kCVPixelFormatType_32BGRA),kCVPixelBufferWidthKey as String:width,kCVPixelBufferHeightKey as String:height])
guard writer.canAdd(input) else {throw NSError(domain:"MIDAS",code:7)}
writer.add(input)
guard writer.startWriting() else {throw writer.error ?? NSError(domain:"MIDAS",code:8)}
writer.startSession(atSourceTime:.zero)
guard let pool=adaptor.pixelBufferPool else {throw NSError(domain:"MIDAS",code:9)}
var frame:Int64=0
var manifest:[[String:Any]]=[]
for (index,s) in scenes.enumerated() {
 let image=try render(s,index)
 let preview=root.appendingPathComponent(String(format:"frame-%02d.png",index+1))
 let rep=NSBitmapImageRep(cgImage:image)
 if let bytes=rep.representation(using:.png,properties:[:]) {try bytes.write(to:preview)}
 let b=try buffer(image,pool)
 let start=Double(frame)/Double(fps)
 for _ in 0..<(s.seconds*Int(fps)) {
  while !input.isReadyForMoreMediaData {
   guard writer.status == .writing else {throw writer.error ?? NSError(domain:"MIDAS",code:10)}
   try await Task.sleep(nanoseconds:4_000_000)
  }
  guard adaptor.append(b,withPresentationTime:CMTime(value:frame,timescale:fps)) else {throw writer.error ?? NSError(domain:"MIDAS",code:11)}
  frame+=1
 }
 manifest.append(["section":s.id,"start_seconds":start,"duration_seconds":s.seconds,"capture":s.capture ?? "editorial title card"])
 print("Rendered \(s.id): \(s.seconds) s")
}
input.markAsFinished()
await writer.finishWriting()
guard writer.status == .completed else {throw writer.error ?? NSError(domain:"MIDAS",code:12)}
let result:[String:Any]=["fps":fps,"width":width,"height":height,"frames":frame,"duration_seconds":Double(frame)/Double(fps),"scenes":manifest,"scope":"Edited still-image evidence montage, English captions, silent; not a continuous screen recording"]
let data=try JSONSerialization.data(withJSONObject:result,options:[.prettyPrinted,.sortedKeys])
try data.write(to:root.appendingPathComponent("VIDEO_SCENES.json"))
print("VIDEO_RENDERED \(frame) frames \(Double(frame)/Double(fps)) seconds")
