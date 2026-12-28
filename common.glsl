const float PI=3.141592654, TAU=6.283185307, aspect=16./9.;
uniform float F;
uniform vec2 size;
uniform vec3 light;
uniform sampler2D letters, noiseMap, dial;
float sat(float x){return clamp(x,0.,1.);}
float ease(float a,float b,float f){float x=sat((f-a)/(b-a));return x*x*(3.-2.*x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float pow2(float x){return x*x;}
float hash(float i){return fract(sin(i*112.49)*4381.51);}
float lumin(vec3 c){return dot(c,vec3(.26,.64,.10));}
float noise(vec2 p){return textureLod(noiseMap,p/512.,0.).r;}
float clouds(vec2 p){
    float a=0.;
    mat2 m=mat2(1.55,1.3,-1.3,1.55);
    for(int i=0;i<6;i++){a+=exp2(-1.-float(i))*(noise(p)-.46);p=m*p+2.765;}
    return a;
}
float disk(vec2 p,float r,float width){return 1.-smoothstep(r-width,r+width,length(p));}
float glyph(vec2 p,int row,int i,vec2 dim){
    vec2 q=p/dim;
    return texture(letters,(q+vec2(i,row)+.5)/vec2(12.,6.)).r*float(max(abs(q.x),abs(q.y))<.499);
}
vec3 lens(vec2 p,float s,vec3 col){
    float d=length(p);
    float beam=exp(-abs(p.y)*320.-abs(p.x)*2.4)+.17*exp(-abs(p.y)*50.-abs(p.x)*1.9);
    float rays=pow(noise(vec2(atan(p.y,p.x)*39.,s*.15)),5.)*exp(-d*9.);
    return col*(.0026*s/(d*d+.00015)+.97*beam*s+.58*rays*sqrt(s)+s*.14*exp(-abs(p.x)*260.-abs(p.y)*13.));
}
float skyDust(vec2 p,float t,float seed,float n,vec2 speed){
    vec2 uv=p*n+speed*t;
    vec2 i=floor(uv),u=fract(uv)-.5;
    vec4 h=texelFetch(noiseMap,ivec2(i+seed)&511,0);
    u+=(h.rg-.5)*.70;
    return exp(-dot(u,u)*180.)*smoothstep(.5,1.,h.b)*(.65+.35*sin(h.a*45.+t*.107));
}
