import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(src,dst):
    f=TTFont(src); gs=f.getGlyphSet(); glyf={}
    for n in f.getGlyphOrder():
        p=TTGlyphPen(gs); gs[n].draw(Cu2QuPen(p,1.0,reverse_direction=True)); glyf[n]=p.glyph()
    del f['CFF ']
    if 'VORG' in f: del f['VORG']
    g=newTable('glyf'); g.glyphOrder=f.getGlyphOrder(); g.glyphs=glyf; f['glyf']=g
    f['loca']=newTable('loca'); f['maxp'].tableVersion=0x00010000
    for a in ('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements'): setattr(f['maxp'],a,0 if a!='maxZones' else 1)
    f['maxp'].maxComponentDepth=0
    f['head'].glyphDataFormat=0; f['post'].formatType=2.0; f['post'].extraNames=[]; f['post'].mapping={}
    f.sfntVersion='\x00\x01\x00\x00'; f.save(dst)
P='/home/claude/npc-motor/plantilla/'
for s,d in [('BasementGrotesque-Black.otf','Basement.ttf'),('Inter-Bold.otf','Inter-Bold.ttf'),('Inter-Medium.otf','Inter-Medium.ttf'),('Inter-Regular.otf','Inter-Regular.ttf')]: conv(P+s,'fonts/'+d)
print('ok')
