from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import os
F='/home/user/fonts/'
def run(fontfile,text,size,x0,base,tracking=0):
    f=TTFont(F+fontfile); gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm; s=size/upm
    hm=f['hmtx']; pen=SVGPathPen(gs); x=x0
    for ch in text:
        g=cmap[ord(ch)]
        tp=TransformPen(pen,(s,0,0,-s,x,base)); gs[g].draw(tp)
        x+=hm[g][0]*s+tracking
    return pen.getCommands(), x-tracking-x0
def width(fontfile,text,size):
    return run(fontfile,text,size,0,0)[1]
N="DANIEL COMMERCIAL"; C="CHAPMAN COMMERCIAL REAL ESTATE"
ns=100; nt=2
W=width('BC-ExtraBold.ttf',N,ns)+nt*(len(N)-1)
cs=32; cn=width('Mont-Bold.ttf',C,cs); ct=(W-cn)/(len(C)-1)
pad=8
dN,_=run('BC-ExtraBold.ttf',N,ns,pad,pad+72,nt)   # cap height of Barlow Cond ~0.7em
ry=pad+72+16; rh=10
dC,_=run('Mont-Bold.ttf',C,cs,pad,ry+rh+16+23,ct)  # Montserrat cap ~0.7em => 25
H=ry+rh+16+23+pad; Wt=W+2*pad
print(W,ct,H)
def svg(n,r,c,bg=None):
    b=f'<rect width="{Wt:.1f}" height="{H:.1f}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wt:.1f} {H:.1f}" width="{Wt:.0f}" height="{H:.0f}" role="img" aria-label="Daniel Commercial, Chapman Commercial Real Estate">'
      f'<title>Daniel Commercial | Chapman Commercial Real Estate</title>{b}'
      f'<path d="{dN}" fill="{n}"/><polygon points="{pad},{ry} {pad+W},{ry} {pad+W-rh},{ry+rh} {pad},{ry+rh}" fill="{r}"/><path d="{dC}" fill="{c}"/></svg>')
V={'primary':('#1B2540','#F2B705','#2F66B3'),'reversed':('#FFFFFF','#F2B705','#8FB8EA'),'black':('#000000','#000000','#000000'),'white':('#FFFFFF','#FFFFFF','#FFFFFF')}
out='/home/user/kc-commercial/brand/logo/'
for k,v in V.items(): open(out+f'daniel-commercial-logo-{k}.svg','w').write(svg(*v))
# monogram DC
dm,mw=run('BC-ExtraBold.ttf','DC',150,0,0,2)
S=200; ox=(S-mw)/2
dm,_=run('BC-ExtraBold.ttf','DC',150,ox,128,2)
mono=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}"><rect width="{S}" height="{S}" fill="#1B2540"/>'
      f'<path d="{dm}" fill="#FFFFFF"/><polygon points="{ox},146 {ox+mw},146 {ox+mw-14},162 {ox},162" fill="#F2B705"/></svg>')
open(out+'daniel-commercial-monogram.svg','w').write(mono)
