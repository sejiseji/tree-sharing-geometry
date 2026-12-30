import AppKit
let dir = URL(fileURLWithPath: FileManager.default.currentDirectoryPath).appendingPathComponent("media")
let width = 1800, height = 1040
let img = NSImage(size:NSSize(width:width,height:height))
func label(_ text:String,_ x:CGFloat,_ y:CGFloat,_ font:CGFloat,_ color:NSColor = .black) {
  (text as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:NSFont.systemFont(ofSize:font,weight:.medium),.foregroundColor:color])
}
img.lockFocus()
NSColor(calibratedWhite:0.96,alpha:1).setFill();NSBezierPath(rect:NSRect(x:0,y:0,width:width,height:height)).fill()
label("Repeated pruning and regrowth",30,980,38)
label("Two central trees in a shared 12-tree environment (drought and shade)",30,944,24)
let steps:[(Int,String)] = [(89,"89  Before pruning"),(90,"90  Pruned: 107 organs removed"),(139,"139  Regrowth: 80 new organs"),(139,"139  Before second pruning"),(140,"140  Pruned: 104 organs removed"),(180,"180  Regrowth: 57 new organs")]
for (i,(tick,title)) in steps.enumerated() {
 let x=CGFloat(30+i%3*590),y=CGFloat(i<3 ? 490 : 35)
 let src=NSImage(contentsOf:dir.appendingPathComponent("focus-5-6-stress-\(tick).png"))!
 // Fixed identical source view; no transformations beyond equal scaling.
 src.draw(in:NSRect(x:x,y:y+42,width:560,height:373),from:.zero,operation:.copy,fraction:1)
 label(title,x,y+8,23)
}
img.unlockFocus()
let bitmap=NSBitmapImageRep(data:img.tiffRepresentation!)!
let data=bitmap.representation(using:.jpeg,properties:[.compressionFactor:0.88])!
try data.write(to:dir.appendingPathComponent("prune-regrow-forest-en.jpg"))
