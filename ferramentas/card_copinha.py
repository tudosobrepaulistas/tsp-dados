"""Card do TSP com escudos para a Copinha (Thiago, 01/01/2027: foto de pré-jogo e raio-x = montagem dos escudos).
Uso:  python3 ferramentas/card_copinha.py jogo SLUG_CASA "Nome" SLUG_FORA "Nome" "LINHA1" "LINHA2" "LINHA3" arquivo.jpg
       python3 ferramentas/card_copinha.py grupo "s1,s2,s3,s4" "N1,N2,N3,N4" "LINHA1" "LINHA2" arquivo.jpg
Escudos: api/escudos-copinha/<slug de api/copinha.json>.png, só escudo conferido (site/rede oficial do clube ou enviado pelo Thiago).
Sem os escudos, não há card: use foto_pendente. Saída em api/fotos-redacao/ (URL raw do GitHub, crédito "Arte: TSP", foto.arte_autorizada = "Thiago Barbalho")."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESC_DIR=R+"/api/escudos-copinha/"
F=R+"/api/escudos-copinha/_fonte.ttf"
LOGO=R+"/api/escudos-copinha/_logo.png"
W,H=1200,675
def f(s): return ImageFont.truetype(F,s)
def card(a,na,b,nb,linha1,linha2,linha3,out):
    im=Image.new("RGB",(W,H))
    d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(6+10*t),int(20+30*t),int(70+60*(1-abs(0.5-t)*2))))
    # brilho
    gl=Image.new("L",(W,H),0); ImageDraw.Draw(gl).ellipse((W/2-420,H/2-300,W/2+420,H/2+300),fill=90)
    gl=gl.filter(ImageFilter.GaussianBlur(120)); im=Image.composite(Image.new("RGB",(W,H),(40,140,255)),im,gl)
    d=ImageDraw.Draw(im)
    # faixa topo
    d.rectangle((0,0,W,92),fill=(5,14,45))
    lg=Image.open(LOGO).convert("RGBA"); lg.thumbnail((220,70)); im.paste(lg,(40,11),lg)
    d.text((W-40,46),"PRÉ-JOGO",font=f(52),fill=(0,230,240),anchor="rm")
    d.text((W/2,140),linha1,font=f(48),fill="white",anchor="mm")
    for (e,x) in ((a,300),(b,900)):
        c=Image.open(ESC_DIR+e+'.png').convert("RGBA"); bb=c.getbbox(); c=c.crop(bb) if bb else c
        c.thumbnail((270,270),Image.LANCZOS)
        disc=Image.new("RGBA",(320,320),(0,0,0,0)); ImageDraw.Draw(disc).ellipse((0,0,319,319),fill=(255,255,255,255))
        im.paste(disc,(x-160,340-160),disc)
        im.paste(c,(x-c.width//2,340-c.height//2),c)
    d.text((W/2,340),"X",font=f(130),fill="white",anchor="mm")
    d.text((300,540),na.upper(),font=f(50),fill="white",anchor="mm")
    d.text((900,540),nb.upper(),font=f(50),fill="white",anchor="mm")
    d.rectangle((0,590,W,H),fill=(5,14,45))
    d.text((W/2,613),linha2,font=f(38),fill=(0,230,240),anchor="mm")
    d.text((W/2,653),linha3,font=f(30),fill="white",anchor="mm")
    im.save(out,quality=88)
D=R+"/api/fotos-redacao/"

def grupo(esc,nomes,l1,l2,out):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(6+10*t),int(20+30*t),int(70+60*(1-abs(0.5-t)*2))))
    d.rectangle((0,0,W,92),fill=(5,14,45))
    lg=Image.open(LOGO).convert("RGBA"); lg.thumbnail((220,70)); im.paste(lg,(40,11),lg)
    d.text((W-40,46),"RAIO-X DO GRUPO",font=f(52),fill=(0,230,240),anchor="rm")
    d.text((W/2,150),l1,font=f(64),fill="white",anchor="mm")
    for i,(e,n) in enumerate(zip(esc,nomes)):
        x=150+i*300
        c=Image.open(ESC_DIR+e+'.png').convert("RGBA"); bb=c.getbbox(); c=c.crop(bb) if bb else c; c.thumbnail((190,190),Image.LANCZOS)
        disc=Image.new("RGBA",(230,230),(0,0,0,0)); ImageDraw.Draw(disc).ellipse((0,0,229,229),fill=(255,255,255,255))
        im.paste(disc,(x-115,340-115),disc); im.paste(c,(x-c.width//2,340-c.height//2),c)
        d.text((x,500),n.upper(),font=f(42),fill="white",anchor="mm")
    d.rectangle((0,590,W,H),fill=(5,14,45))
    d.text((W/2,632),l2,font=f(36),fill=(0,230,240),anchor="mm")
    im.save(out,quality=88)

if __name__=="__main__":
    a=sys.argv[1:]
    if a[0]=="jogo": card(a[1],a[2],a[3],a[4],a[5],a[6],a[7],D+a[8])
    else: grupo(a[1].split(","),a[2].split(","),a[3],a[4],D+a[5])
    print("ok")
