from foto import fotos;from compor import *
o=dict(px=2160,z=22.3,cs=1.42,ce=.68,olha=[9,1.9,0],lado=[0,0,1],corte=[0,0,0],cam=[8.5,1.95,0],alvo=[0,1.67,0],olho=1.6,olh=1)
k=compor(fotos([o])[0]).resize((1080,1080),Image.LANCZOS);k.save('/home/claude/instagram-midia/reel/bicho/perfil/construindoanimais-perfil.png')
p=Image.new('RGB',(1000,640),'white');p.paste(circulo(k,640),(0,0));p.paste(circulo(k,150),(700,80));p.paste(circulo(k,66),(740,300));p.paste(circulo(k,32),(757,430));p.save('/tmp/f.jpg',quality=93)
