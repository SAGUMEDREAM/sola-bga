uniform sampler2D img;
uniform float bloom;
uniform vec3 grade;
in vec2 uv;
out vec4 color;

vec3 soft(float k){
    vec2 d=.57*exp2(k)/size;
    vec2 n=vec2(d.x,-d.y);
    return (textureLod(img,uv+d,k).rgb+textureLod(img,uv-d,k).rgb+
            textureLod(img,uv+n,k).rgb+textureLod(img,uv-n,k).rgb)*.25;
}
vec3 sweep(vec2 p,vec3 c){
    vec3 palette[12]=vec3[12](vec3(.99,.34,.52),vec3(.93,.96,.27),vec3(.35,.74,.96),vec3(.62,.95,.36),
        vec3(1.,.67,.31),vec3(.76,.51,1.),vec3(.40,.94,1.),vec3(.79,1.,.40),vec3(.99,.75,.40),
        vec3(.99,.395,.404),vec3(1.,.40,.98),vec3(.38,.125,.54));
    float stop[13]=float[13](0.,5.5,10.6,15.5,18.8,24.2,29.8,35.5,40.9,46.5,54.3,69.2,98.);
    float a=fract(atan(-p.x,-p.y)/TAU);
    float r=length(p)*90.;
    for(int j=0;j<12;j++){
        float age=F-1255.12-1.403*float(j);
        float outer=stop[j+1];
        if(age<0.||r<stop[j]-.16||r>outer+.16)continue;
        float mask=ease(stop[j]-.15,stop[j]+.15,r)*ease(outer+.15,outer-.15,r);
        float front=1.-pow(sat(1.-age/26.),3.42);
        float tail=max(0.,.5+.354*atan(1.19*(age-14.4)));
        float wipe=ease(front+.021,front-.029,a)*ease(tail-.025,tail+.034,a);
        c=mix(c,palette[j],mask*wipe*ease(1290.,1284.,F));
    }
    return c;
}
void main(){
    vec3 c=textureLod(img,uv,0.).rgb;
    vec2 p=(uv-.5)*vec2(aspect,1.);
    float s=log2(size.y/1080.);
    float g=bloom;
    vec3 a=soft(max(1.,s+1.6)),b=soft(3.7+s),d=soft(5.9+s);
    vec3 avg=textureLod(img,vec2(.5),15.).rgb;
    float amt=1.;
    if(F<1260.)amt=.43;
    if(F>=1255.&&F<1296.)amt=.18;
    if(F>2588.&&F<2624.||F>=4182.)amt=.26;
    if(F>=1957.&&F<2554.||F>=3507.&&F<4103.)amt=.69;
    c=c*(1.-g*amt*.09)+g*amt*(a*.13+b*.19+d*.22);
    if(F>=1255.&&F<1295.)c=sweep(p,c);
    if(F>=1884.&&F<1957.||F>=2894.&&F<2929.||F>=3177.&&F<3222.){
        float rate=F<1957.?ease(1923.,1947.,F)*.105:.145;
        vec3 tmp=vec3(0.);
        for(int i=-9;i<=9;i++)
            tmp+=textureLod(img,uv+vec2(0.,float(i)*rate*.11),2.+s).rgb;
        c=mix(c,tmp/19.,F<1957.?rate*9.15:.69);
    }
    // Meter against the measured per-frame exposure, limiting correction in the shadows.
    vec3 k=clamp((light+.012)/(.012+avg*(1.+amt*g*.40)),.61,1.72);
    if(F>=1284.&&F<4175.){
        float fade=F>=2589.&&F<2624.?0.:.82;
        c*=mix(vec3(1.),k,fade);
        vec3 hi=max(vec3(0.),light-avg*(1.+amt*g*.4)*k);
        c+=hi*.84;
    }
    if(F>=2216.&&F<2254.||F>=2517.&&F<2554.||F>=3766.&&F<3804.||F>=4069.&&F<4103.){
        c=mix(c,light,.22);
    }
    if(F>=1931.&&F<1957.)c=mix(c,vec3(1.),ease(1945.,1956.,F)*ease(1945.,1956.,F));
    if(F<557.)c*=mix(vec3(1.),k,.65);
    if(F>=624.&&F<699.)c*=.914;
    if(F>=557.&&F<624.)c=mix(c,c*k,.86);
    if(F>=3442.&&F<3510.)c=mix(c,vec3(.937,.93,.94),ease(3457.,3491.,F)*ease(3514.,3506.,F));
    if(F>=4167.&&F<4179.)c=mix(c,vec3(.995,.993,1.),ease(4166.,4173.,F)*ease(4179.,4174.,F));
    if(F>=1957.&&F<4179.){
        vec3 hi=max(vec3(0.),c-.86);
        c=min(c,vec3(.86))+.14*(1.-exp(-hi*8.5));
    }
    if(F>321.&&F<337.)c=mix(soft(3.+s),c,ease(322.,336.,F));
    if(F>=1957.&&F<2554.||F>=3507.&&F<4103.){
        float mid=lumin(c);
        c=mix(vec3(mid),c,1.11);
    }
    if(F>=2894.&&F<2929.||F>=3177.&&F<3222.)c+=max(vec3(0.),light-.58)*.38;
    float dith=(texelFetch(noiseMap,(ivec2(gl_FragCoord.xy)+int(F)*93)&511,0).x-.5)*.004;
    color=vec4(clamp(c*grade+dith,0.,1.),1.);
}
