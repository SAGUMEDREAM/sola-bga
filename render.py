"""sola • offline OpenGL compositor and 4K render CLI"""
import ctypes, os, sys, argparse, subprocess, time
from pathlib import Path
if os.name=='nt':
    try: nv=ctypes.WinDLL('nvapi64')
    except OSError: pass
import moderngl as gl
from motion import *
from particles import particles
import typefaces
from settings import read_settings,shot_index,CUTS
from PIL import Image

QUAD='''#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}'''
def read(file):return (ROOT/file).read_text(encoding='utf-8')+'\n'
def attr(shader,name,value):
    if name in shader:shader[name].value=value
def program_init(c,frag):
    p=c.program(vertex_shader=QUAD,fragment_shader='#version 430\n'+read('common.glsl')+frag)
    for k,i in [('letters',0),('dial',1),('noiseMap',2),('img',3)]:
        attr(p,k,i)
    return p,c.vertex_array(p,[])
def batch(c,vs,fs,fmt,*attrs):
    program=c.program(vertex_shader='#version 430\n'+vs,fragment_shader='#version 430\n'+fs)
    buf=c.buffer(reserve=5_000_000,dynamic=True)
    vao=c.vertex_array(program,[(buf,fmt,*attrs)])
    return program,buf,vao

class Studio:
    def __init__(self,h,bloom=1.):
        self.bloom=bloom
        self.settings=read_settings()
        self.w=w=h*16//9;self.h=h
        c=self.c=gl.create_standalone_context(require=430)
        print('OpenGL:',c.info['GL_RENDERER'],w,h,flush=True)
        sheet=typefaces.atlas()
        self.font=c.texture(sheet.size,1,sheet.tobytes())
        self.font.build_mipmaps()
        self.font.use(0)
        self.dial=typefaces.make_clock(c)
        self.noise=c.texture((512,512),4,np.random.default_rng(64).integers(0,256,(512,512,4),'uint8').tobytes())
        self.val=c.texture((w,h),4,dtype='f2')
        self.final=c.texture((w,h),4,dtype='f1')
        self.fb=c.framebuffer([self.val])
        self.out=c.framebuffer([self.final])
        for tex in (self.val,self.final):tex.repeat_x=tex.repeat_y=False
        self.stage=program_init(c,read('intro.glsl')+read('acts.glsl')+read('scene.glsl'))
        self.post=program_init(c,read('post.glsl'))
        self.planes=batch(c,'''
        in vec3 center, axisX, axisY, tint;
        in vec2 params;
        out vec2 uv;flat out vec3 col;out float blur;
        void main(){
          uv=vec2(gl_VertexID&1,gl_VertexID>>1);
          vec2 p=(uv-.5)*2.03*center.z;
          vec3 d=p.x*axisX+p.y*axisY;
          float z=1.+params.y*d.z;
          gl_Position=vec4((center.xy*z+d.xy)*vec2(1.125,2.),0.,z);
          blur=params.x+max(0.,.74-z)*6.;
          col=tint;
        }''','''
        uniform sampler2D tex;uniform bool inward;
        in vec2 uv;flat in vec3 col;in float blur;out vec4 c;
        void main(){
          vec2 pair=texture(tex,uv,blur).rg;float g=inward?pair.g:pair.r;
          c=vec4(col*g,1.);
        }''','3f 3f 3f 3f 2f /i','center','axisX','axisY','tint','params')
        self.planes[0]['tex']=1
        self.billboards=batch(c,'''
        in vec4 shape;in float a;in vec3 col;in float mode;
        out vec2 uv;flat out vec3 tint;flat out float kind;
        void main(){
            uv=(vec2(gl_VertexID&1,gl_VertexID>>1)-.5)*3.4;
            vec2 p=shape.xy+mat2(cos(a),sin(a),-sin(a),cos(a))*(uv*shape.zw);
            gl_Position=vec4(p*vec2(1.125,2.),0.,1.);
            tint=col;kind=mode;
        }''','''
        in vec2 uv;flat in vec3 tint;flat in float kind;out vec4 c;
        void main(){
            float r=length(uv);
            float u=kind==1.?(.85*(1.-smoothstep(.87,1.05,r))+.15*exp(-r*r)+.034*exp(-r*r*.32))
                             :(kind==2.?exp(-r*r*1.46):exp(-r*r*2.8));
            c=vec4(tint*u,1.);
        }''','4f 1f 3f 1f /i','shape','a','col','mode')
        c.blend_func=gl.ONE,gl.ONE
        for i,tx in enumerate((self.font,self.dial,self.noise,self.val)):tx.use(i)

    def draw(self,f):
        c=self.c
        cfg=self.settings[str(CUTS[shot_index(int(2*f))][0])]
        point=cue(f)
        guide=at(RAIL,f-699)
        beams=at(BEAMS,f-1957)
        self.fb.use()
        for pg,_ in (self.stage,self.post):
            attr(pg,'size',(self.w,self.h))
            attr(pg,'F',float(f))
            attr(pg,'bendA',tuple(guide[:4]))
            attr(pg,'beamA',tuple(beams[:4]))
            attr(pg,'beamB',tuple(beams[4:]))
            attr(pg,'arch',tuple(at(GATES,f-699)))
            attr(pg,'bendB',tuple(guide[4:]))
            attr(pg,'light',tuple(point[1:4]/255))
            attr(pg,'flare1',tuple(point[4:7]))
            attr(pg,'focus',tuple(camera(f)))
            attr(pg,'flare2',tuple(point[7:10]))
            attr(pg,'bloom',self.bloom*cfg['bloom'])
            attr(pg,'grade',(cfg['red'],cfg['green'],cfg['blue']))
        self.stage[1].render(vertices=3)
        c.enable(gl.BLEND)
        attr(self.planes[0],'inward',True)
        for (_,buf,vao),data,chan,key in [(self.planes,rings(f),9,'rings'),(self.billboards,particles(f),5,'particles')]:
            if len(data) and cfg[key]>0:
                if key=='rings':
                    z=cfg['angle']*pi/180
                    a,b=data[:,3:6].copy(),data[:,6:9].copy()
                    data[:,3:6]=a*cos(z)+b*sin(z)
                    data[:,6:9]=b*cos(z)-a*sin(z)
                    data[:,2]*=cfg['radius']
                else:
                    data[:,2:4]*=cfg['size']
                    data[:,:2]*=cfg['spread']
                data[:,chan:chan+3]*=cfg[key]
                buf.write(data)
                vao.render(gl.TRIANGLE_STRIP,vertices=4,instances=len(data))
        c.disable(gl.BLEND)
        self.val.build_mipmaps()
        self.out.use()
        self.post[1].render(vertices=3)

    def render(self,f):
        self.draw(f*.5)
        return self.out.read(components=4,alignment=1)

def encode(path,studio,a):
    w,h=studio.w,studio.h
    out=Path(path).resolve()
    out.parent.mkdir(exist_ok=True,parents=True)
    fmt='yuv420p' if a.codec=='h264_nvenc' or a.codec=='libx264' else 'p010le'
    cmd=['ffmpeg','-y','-nostdin','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgba',
         '-video_size',f'{w}x{h}','-framerate',str(FPS),'-i','-']
    audio=ROOT/'sola.m4a'
    if not a.silent and audio.is_file():
        if a.start:cmd+=['-ss',str(a.start/FPS)]
        if a.end<N:cmd+=['-t',str((a.end-a.start)/FPS)]
        cmd+=['-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:a','copy']
    elif not a.silent:
        print('No local sola.m4a found. Rendering silent video.',flush=True)
    # RGB to BT.709 YUV only. Frame dimensions are identical before and after conversion.
    cmd+=['-vf',f'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format={fmt}',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v',a.codec]
    if 'nvenc' in a.codec:
        cmd+=['-preset','p5','-tune','hq','-rc','vbr','-cq',str(a.cq),'-b:v','0','-g','120','-bf','3','-spatial-aq','1','-aq-strength','6','-rc-lookahead','16']
        if a.codec=='hevc_nvenc':cmd+=['-tag:v','hvc1','-profile:v','main10']
    else:cmd+=['-crf',str(a.cq),'-preset','fast']
    cmd+=['-movflags','+faststart','-metadata','title=sola | BGA reanimation',str(out)]
    st=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**22) as proc:
        for i in range(a.start,a.end):
            proc.stdin.write(studio.render(i))
            if (i-a.start)%60==0:
                print('frame',i,round((i-a.start+1)/(time.monotonic()-st),2),'fps',flush=True)
        proc.stdin.close()
        if proc.wait():raise SystemExit('Encoding failed')
    print(out,'encoded in',round(time.monotonic()-st,2),'seconds')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',nargs='+',type=int)
    ap.add_argument('--height',type=int,default=2160)
    ap.add_argument('--start',type=int,default=0)
    ap.add_argument('--end',type=int,default=N)
    ap.add_argument('--bloom',type=float,default=1.)
    ap.add_argument('--silent',action='store_true')
    ap.add_argument('--cq',type=int,default=15)
    ap.add_argument('--codec',choices=['hevc_nvenc','h264_nvenc','libx264'],default='hevc_nvenc')
    ap.add_argument('--out',default='sola60.mp4')
    a=ap.parse_args()
    if a.height<=0 or a.height%18:
        ap.error('Choose a positive multiple of 18 for an even 16:9 video frame')
    if not 0<=a.start<a.end<=N:
        ap.error(f'Expected 0 <= start < end <= {N}')
    if a.frames and not all(0<=n<N for n in a.frames):
        ap.error(f'Still frame numbers must be in 0..{N-1}')
    s=Studio(a.height,a.bloom)
    if a.frames:
        folder=Path(a.out)
        folder.mkdir(parents=True,exist_ok=True)
        for f in a.frames:
            data=s.render(f)
            Image.frombytes('RGBA',(s.w,s.h),data).save(folder/f'{f:04d}.png',compress_level=1)
    else:encode(a.out,s,a)
if __name__=='__main__':main()
