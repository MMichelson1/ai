# Makes the black, color, and white logo set for a new chapter from the Panama City template.
# Usage: python3 sponsor-campaign/tools/make_chapter_logo.py "ALBANY, GA" albany-ga sponsor-campaign/logos
# Needs the Inter Bold font. Then copy the color and white files into sponsor-campaign/generator/logos/.
import sys, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SRC=str(ROOT/'logos/panama-city/panama-city-{v}.png')
FONT='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
Y0,Y1,X0,X1=505,621,768,1392
def text_mask(label,size):
    f=ImageFont.truetype(FONT,size); sp=size*0.09
    ws=[f.getbbox(ch)[2]-f.getbbox(ch)[0] if ch!=' ' else size*0.28 for ch in label]
    adv=[f.getlength(ch) for ch in label]
    total=sum(adv)+sp*(len(label)-1)
    m=Image.new('L',(int(total)+20,size*2),0); d=ImageDraw.Draw(m); x=10
    for ch,a in zip(label,adv): d.text((x,0),ch,font=f,fill=255); x+=a+sp
    bb=m.getbbox(); return m.crop(bb)
def fit(label):
    for size in range(120,10,-1):
        m=text_mask(label,size)
        capH=ImageFont.truetype(FONT,size).getbbox('H')
        if m.width<=548 and (capH[3]-capH[1])<=63: return m
def make(label,slug,out):
    m=fit(label); os.makedirs(f'{out}/{slug}',exist_ok=True)
    for v in ['color','white','black']:
        im=Image.open(SRC.format(v=v)).convert('RGBA'); a=np.array(im)
        clean=a[Y0+3:Y0+4,X0:X1+1].copy()
        a[Y0+3:Y1-2,X0:X1+1]=np.repeat(clean,(Y1-2)-(Y0+3),axis=0)
        im=Image.fromarray(a)
        cx=(X0+X1)//2-m.width//2; cy=(Y0+Y1)//2-m.height//2+1
        if v=='white':
            al=np.array(im.getchannel('A')); mk=np.zeros_like(al); mk[cy:cy+m.height,cx:cx+m.width]=np.array(m)
            al=(al.astype(int)*(255-mk.astype(int))//255).astype('uint8'); im.putalpha(Image.fromarray(al))
        else:
            layer=Image.new('RGBA',im.size,(255,255,255,0)); layer.paste(Image.new('RGBA',m.size,(255,255,255,255)),(cx,cy),m)
            im=Image.alpha_composite(im,layer)
        im.save(f'{out}/{slug}/{slug}-{v}.png',optimize=True)
if __name__=='__main__':
    make(sys.argv[1],sys.argv[2],sys.argv[3])
