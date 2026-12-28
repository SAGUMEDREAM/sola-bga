"""All glyphs are rasterised from local outlines. No stills from the reference movie."""
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
import os, numpy as np

fontdir=Path(os.getenv('WINDIR',r'C:\Windows'))/'Fonts'
def glyph(ch,font,sz=220):
    fonts={'NotoSerifSC-VF.ttf':['simsun.ttc','msmincho.ttc','msyh.ttc','msgothic.ttc'],
           'georgiab.ttf':['timesbd.ttf','arialbd.ttf'],'timesbd.ttf':['georgiab.ttf','arialbd.ttf']}
    path=next((fontdir/f for f in [font,*fonts.get(font,[])] if (fontdir/f).is_file()),None)
    if path is None:
        raise FileNotFoundError(f'Install {font} in {fontdir} or change the font mapping in typefaces.py')
    face=ImageFont.truetype(str(path),sz)
    if 'Noto' in path.name:face.set_variation_by_axes([470])
    l,t,r,b=face.getbbox(ch)
    image=Image.new('L',(r-l+4,b-t+4))
    ImageDraw.Draw(image).text((2-l,2-t),ch,255,font=face)
    return image

def atlas():
    sheet=Image.new('L',(3072,1536))
    for j,(chars,font) in enumerate([
            ('東方音弾遊戯6','NotoSerifSC-VF.ttf'),
            ('子丑寅卯辰巳午未申酉戌亥','NotoSerifSC-VF.ttf'),
            ('sola','timesbd.ttf'),('REMIXMOVIE','timesbd.ttf'),('nmkoptie','timesbd.ttf'),
            ('sola','georgiab.ttf')]):
        for i,ch in enumerate(chars):
            g=glyph(ch,font)
            sheet.paste(g,(256*i+128-g.width//2,256*j+128-g.height//2))
    return sheet

def make_clock(c):
    from moderngl import LINEAR_MIPMAP_LINEAR,LINEAR
    target=c.texture((4096,4096),2)
    fbo=c.framebuffer([target])
    fbo.use()
    pr=c.program(vertex_shader='''#version 430
    out vec2 p;
    void main(){
        vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
        gl_Position=vec4(a,0,1); p=a*1.015;
    }''',fragment_shader='''#version 430
    in vec2 p;out vec2 val;
    uniform sampler2D letters;
    const float tau=6.28318531;
    void main(){
        float r=length(p);
        float k=mod(atan(-p.x,-p.y)*12./tau,12.);
        float u=fract(k)-.5;
        float ang=u*tau/12.;
        vec2 q=(vec2(-sin(ang)*r, .802-cos(ang)*r)*3.91);
        float g=textureLod(letters,(vec2(floor(k),1)+.5+q)/vec2(12,6),0.).r;
        float inward=textureLod(letters,(vec2(floor(k),1)+.5-q)/vec2(12,6),0.).r;
        float d=min(abs(r-.997),abs(r-.937))-.004;
        d=min(d,min(abs(r-.674),abs(r-.614))-.0044);
        d=min(d,min(abs(r-.967),abs(r-.644))-.003);
        d=min(d,max(abs(r-.804)-.19, (.5-abs(u))*r*.5236-.009));
        float rim=min(abs(r-.982),abs(r-.63));
        d=min(d,max(rim-.015,abs(fract(k*8.+.5)-.5)*r*.06545-.0034));
        val=max(vec2(1.-smoothstep(-.00038,.00038,d)),vec2(g,inward)*float(max(abs(q.x),abs(q.y))<.498));
    }''')
    pr['letters']=0
    c.vertex_array(pr,[]).render(vertices=3)
    target.build_mipmaps()
    target.filter=(LINEAR_MIPMAP_LINEAR,LINEAR)
    target.repeat_x=target.repeat_y=False
    return target
