from PIL import Image,ImageDraw,ImageFilter
import numpy as np
def fundo(n,c0,c1):
    y,x=np.mgrid[0:n,0:n]/n;d=np.clip(np.hypot(x-.5,y-.45)/.62,0,1)[...,None]**1.3
    return Image.fromarray((np.array(c0)*(1-d)+np.array(c1)*d).astype('uint8')).convert('RGBA')
def compor(im,c0=(92,226,240),c1=(6,120,168)):
    n=im.width;f=fundo(n,c0,c1);a=im.getchannel('A')
    w=a.filter(ImageFilter.MaxFilter(9 if n<800 else 17)).filter(ImageFilter.GaussianBlur(n/640))
    s=Image.new('RGBA',(n,n),(0,40,70,0));s.putalpha(w.filter(ImageFilter.GaussianBlur(n/45)).point(lambda v:int(v*.45)));f.alpha_composite(s,(0,n//70))
    b=Image.new('RGBA',(n,n),(255,255,255,0));b.putalpha(w);f.alpha_composite(b);f.alpha_composite(im);return f.convert('RGB')
def circulo(im,n):
    k=im.resize((n,n),Image.LANCZOS);m=Image.new('L',(n*4,n*4));ImageDraw.Draw(m).ellipse((0,0,n*4,n*4),fill=255);o=Image.new('RGB',(n,n),'white');o.paste(k,(0,0),m.resize((n,n),Image.LANCZOS));return o
