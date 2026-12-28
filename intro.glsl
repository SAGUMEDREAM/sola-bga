vec3 wave(vec2 p,float scale){
    // Repeated offset rows of four concentric arcs
    vec2 uv=p/scale;
    float d=1.;
    float arc=0.;
    for(int i=2;i>=0;i--){
        float row=ceil(uv.y)+float(i);
        vec2 q=vec2(mod(uv.x+row*1.72+1.72,3.44)-1.72,(uv.y-row));
        float r=length(q);
        if(r<1.98){
            d=r;break;
        }
    }
    arc=(1.-smoothstep(.068,.132,abs(mod(d-.014,.437)-.219)))*smoothstep(.25,.51,d);
    float vign=1.-smoothstep(.53,.96,length(p*vec2(.94,.23)));
    float b=.35+.65*smoothstep(-.5,.48,p.y);
    return (vec3(.011,.009,.052)+b*vec3(.012,.013,.070)+arc*b*vign*vec3(.083,.066,.202))*(.46+.54*vign);
}

float stalk(vec2 p,float base,float index,float slant){
    float width=.021+.020*hash(index+5.8)+.009*p.y;
    float x=p.x-base-(p.y-.6)*slant;
    float u=x/width;
    float joint=fract((p.y+hash(index+0.2))*(2.75+hash(index+.29))+.014*u*u);
    float side=abs(u)-1.+.025*sin(joint*PI)-.065*exp(-joint*21.);
    float ink=(1.-smoothstep(-.035,.035,side));
    return ink*(1.-.84*smoothstep(.962,.990,joint))*(.48+.52*smoothstep(.005,.03,joint));
}
vec3 forest(vec2 p){
    float t=F-322.;
    vec2 q=p;
    q.y-=.025;
    float zoom=ease(290.,333.,F);
    vec3 c=wave(q+vec2(.014,.011),mix(.0352,.046,zoom));
    float base=.508-.121*ease(147.,300.,F)-.002*max(0.,F-300.);
    base=mix(base,.408+.0049*t,ease(320.,326.,F));
    float dist=0.;
    for(int j=0;j<3;j++){
        float x=p.x*mix(113.,61.,zoom)+float(j)*27.62;
        vec4 v=texelFetch(noiseMap,ivec2(int(floor(x))&511,33+j),0);
        float b=base+.06*(v.z-.5)+.019*float(j)+.055*abs(p.x);
        float dx=abs(fract(x+6.*(p.y-b)*(v.x-.5))-.5);
        float m=smoothstep(b,b+.012,p.y)*(1.-smoothstep(.08,.28,dx));
        m=max(m,smoothstep(b+.013,b+.12,p.y)*.88);
        dist=max(m,dist);
    }
    c*=1.-dist*.96;
    if(F<322.){
        float gap=.116+.045*ease(33.,150.,F),i=round(p.x/gap)+3.;
        if(i>=0.&&i<=6.){
            float tx=glyph(p-vec2((i-3.)*gap,.008),0,int(i),vec2(.067,.066));
            c=mix(c,vec3(.91,.90,1.),tx*ease(32.,43.,F)*ease(191.,167.,F));
        }
        return c*ease(1.,31.,F);
    }
    c*=.63;
    float s=skyDust(p,t,15.,11.,vec2(.003,.016))+.41*skyDust(p,t,24.,18.,vec2(.002,.034));
    c+=vec3(.74,.72,1.)*s*ease(322.,344.,F);
    float moon=-.562+(F-444.)*.00468;
    float md=length(p-vec2(0.,min(-.047,moon)));
    c+=vec3(1.,1.,.98)*(1.16*(1.-smoothstep(.072,.075,md))+.25*exp(-max(0.,md-.073)*32.));
    c+=vec3(.025,.021,.06)*exp(-md*2.);
    vec2 centers[6]=vec2[6](vec2(-.245,-.03),vec2(.453,-.249),vec2(.016,-.166),vec2(.255,-.059),vec2(-.438,-.23),vec2(.41,-.23));
    vec3 inks[6]=vec3[6](vec3(.76,.87,1.),vec3(1.,.75,.97),vec3(.8,1.,.9),vec3(1.,.69,.88),vec3(1.,.98,.83),vec3(1.,.98,.85));
    float halo=0.;
    for(int j=0;j<6;j++){
        float z=(F-351.-floor(37.28*float(j)+.15))/13.;
        if(z>=0.&&z<1.){
            float r=length(p-centers[j]);
            float d=abs(r-.425*pow(z,.355))-.082*pow(1.-z,3.4);
            halo=1.-smoothstep(-.001,.003+.019*pow(1.-z,3.),d);
            c+=inks[j]*(halo+.14*exp(-abs(d)*110.)*sat(2.-2.*z));
        }
    }
    float occl=0.;
    // Each stalk slides away from the moon with its own lean.
    float xs[12]=float[12](-.057,.018,.063,.135,.264,.301,.442,.620,.670,.759,.84,.99);
    float lean[12]=float[12](.14,.053,.076,-.137,.09,-.051,.103,-.035,.083,-.044,-.144,.102);
    float slide=(F-342.)/218.;
    for(int i=0;i<12;i++){
        float x=(xs[i]-.5)*aspect+slide*(i<=6?-.153:.153);
        float angle=lean[i];
        float u=x+angle*.1;
        occl=max(occl,stalk(p,u,float(i)+33.,angle));
    }
    c=mix(c,vec3(.001,.0007,.012),occl);
    return c*mix(.49,1.,ease(322.,339.,F));
}
vec3 burst(vec2 p){
    float t=F-557.,r=length(p);
    float a=atan(p.y,p.x);
    vec2 q=vec2(a*49.,log(r+.015)*3.-t*.37);
    float n=noise(q*vec2(.23,.4))*.4+noise(q)*.33+noise(q*vec2(2.3,1.25))*.27;
    float rad=.035+.0017*t+.26*pow(ease(587.,620.,F),2.);
    float w=pow(max(.001,n*1.52),3.3);
    vec3 c=vec3(.045,.12,.44)*(.52+1.1*w)+vec3(.58,.87,1.)*w*(.12+.24/(r+.21))*smoothstep(.27,1.,n);
    c+=vec3(.43,.76,1.)*pow(rad/max(.005,r),1.54);
    c+=vec3(.62,.75,1.)*ease(598.,622.,F);
    return mix(c,vec3(1.),ease(609.,619.,F));
}
float title(vec2 p){
    int i=clamp(int(round(p.x/.14+1.5)),0,3);
    vec2 q=p-vec2(.14*(float(i)-1.5),i==2?0.:.021);
    return glyph(q,5,i,vec2(.185,.21));
}
vec3 slate(vec2 p){
    vec3 paper=vec3(.998,1.,1.)-vec3(.107,.078,.043)*pow(length(p*vec2(.86,1.12)),4.);
    float a=.35*ease(671.,677.,F)+1.221*ease(676.,679.,F)+.085*ease(679.,683.,F)*ease(689.,683.,F);
    float k=1.-.42*ease(679.,683.,F)+.39*ease(690.,695.,F)+1.72*ease(695.,699.,F);
    vec2 q=rot(a)*p/k;
    q*=.994+.17*ease(637.,650.,F)+.16*ease(662.,670.,F);
    if(F>=628.&&F<631.){
        float x=p.x;
        float y=p.y;
        float v=abs(x)+.043;
        float l=abs(y-.022)/sqrt(max(.00006,abs(x)*.53-.036));
        float rightEdge=smoothstep(.073,.08,abs(x));
        if(F<629.)return mix(paper,vec3(0.),step(x,-.05)*ease(.70,.64,l));
        if(F<630.)return mix(paper,vec3(0.),rightEdge*ease(.85,.77,l)*max(step(0.,x),ease(.39,.52,l)));
        float m=rightEdge*ease(.70,.64,l);
        if(x>0.)m*=ease(.34,.43,l);
        else m*=1.-ease(.06,.01,abs(l-.44))*ease(.38,.12,v);
        return mix(paper,vec3(.003),m);
    }
    if(F>=631.&&F<639.){
        float age=F-631.;
        float warp=1.29*exp(-age*.32)*ease(638.,634.,F);
        q.x=p.x*(1.-.35*exp(-age*.87))/(1.+abs(p.x)*warp*2.16);
        q.y=p.y*(1.-.44*exp(-age*.73))/(1.+pow2(p.x)*warp*3.);
        q.x+=q.y*q.y*warp*.45;
    }
    float m=title(q);
    float d=max(abs(q.x)-max(-.1,(F-665.)*.26),abs(q.y)-.103);
    float band=1.-smoothstep(-.003,.003,d);
    vec3 bk=F<694.?vec3(.002):vec3(.018,.015,.048);
    return mix(mix(paper,bk,band),mix(bk,paper,band),m*step(631.,F));
}

uniform vec4 bendA,bendB,arch;
float gate(vec2 p, float r, float angle, float thickness){
    float a=mod(atan(p.y,p.x)-angle+PI/5.,TAU/5.)-PI/5.;
    float d=abs(length(p)*cos(a)-r);
    float aa=.001+.012*r+.075*r*r;
    return 1.-smoothstep(thickness*r-aa,thickness*r+aa,d);
}
vec3 tunnel(vec2 p){
    float r=length(p)+.00006;
    float turn=bendA.x;
    float flight=(F-705.2)/16.875;
    float dt=fract(-flight);
    vec2 vp=vec2(.062*sin(turn*1.91+F*.012),-.029*cos(F*.040+turn));
    vec3 bg=wave(p+vec2(.013,.009),.068)*.66;
    bg+=.30*skyDust(p,F,15.,14.,vec2(.021,.001))*vec3(.76,.78,1.);
    vec3 c=bg;
    // Wire rails behind the main three strips, crossing at different depths.
    float railAngle=turn+.27+.23*sin(F*.027);
    vec2 u=rot(-railAngle)*(p-vp);
    float wire=abs(u.y-.085*sin(u.x*6.+F*.032)-.26*u.x*u.x);
    float w=.00092+.004*r;
    float gl=exp(-pow2((wire-.018*r)/w))*.71;
    gl*=smoothstep(.05,.36,r)*(.41+.39*sin(r*23.-F*.48)+.19);
    c+=vec3(.75,.78,1.)*gl;
    // A gate moves from slot j to j-1 as dt wraps. Its pose and brightness
    // must follow continuous distance, including while it becomes the nearest.
    for(int j=0;j<4;j++){
        float depth=dt+float(j);
        float layer=max(0.,depth-1.)+.5*pow2(min(depth,1.));
        float rho=arch.z/(.36+depth*16.875);
        float an=arch.w+layer*.12;
        float distant=smoothstep(.65,1.35,depth);
        vec2 off=mix(arch.xy,vp,.54*distant);
        float g=gate(p-off,rho,an,.121);
        float fall=exp(-.75*layer)*ease(1.44,.79,rho)*ease(4.,3.6,depth);
        float sheen=.68+.32*sin(atan(p.y-off.y,p.x-off.x)+an+F*.011);
        float glint=.91-.57*ease(719.,701.,F)+.11*sin(F*.057);
        glint=clamp(glint*(.54+.77*ease(.09,.39,rho)),.1,1.);
        c=mix(c,vec3(.95,.96,1.)*mix(.73,1.,sheen)*glint,g*fall);
        if(distant<1.)c+=vec3(.041,.043,.074)*gate(p-off,rho,an,.168)*fall*(1.-distant);
    }
    // Two polished tubular supports, with regularly spaced joints.
    for(int k=0;k<3;k++){
        float n=float(k);
        vec2 q=rot(-turn+.82+n*1.72)*(p-arch.xy*.56);
        float d=q.x+(.27+.105*sin(.013*F+n*4.))+.14*sin(q.y*3.+F*.044+n);
        float width=.005+.012*length(p);
        float joint=abs(fract(q.y*3.+F*.059)-.5);
        float sub=abs(d)-.058;
        float s=min(abs(sub),max(abs(d)-.073,joint*.36));
        float rail=1.-smoothstep(.67*width,1.3*width,s);
        float spec=exp(-pow2((sub+.31*width)/(.31*width)));
        float shade=.07+.55*spec+.4*exp(-joint*79.);
        float shadow=.17+.79*pow2(sin(F*.036+n*5.+q.y*2.));
        c=mix(c,vec3(.82,.84,1.)*shade*shadow,rail*ease(.06,.18,r));
    }
    // Projected ribbon headings. Eight animated scalars describe the entire cross section.
    float u0=1./(r+.069)-1.47;
    float roll=turn+u0*bendA.y+(r-.58)*bendA.z;
    float a=atan(p.y,p.x);
    for(int j=-1;j<=2;j++){
        float b=float(j)*PI*.5;
        float line=roll+b+cos(b)*(bendA.w+u0*bendB.y)+sin(b)*(bendB.x+u0*bendB.z);
        float diff=abs(mod(a-line+PI,TAU)-PI);
        float width=j<2?.5*bendB.w:.013;
        float edge=(diff-width)*r;
        float depth=ease(.023,.116,r);
        float illum=ease(.09,.365,r+.047*cos(line*3.+r*19.+F*.062));
        float rim=.004+.037*r;
        float foot=1.-smoothstep(rim*.39,rim*.57,edge);
        c=mix(c,vec3(.012,.009,.035),foot*depth);
        float metal=exp(-pow2((edge-.64*rim)/(.0019+.0011*r)));
        c+=metal*vec3(.49,.53,.74)*(.45+.3*sin(r*27.+F*.22)+.24*illum)*depth;
        float mask=(1.-smoothstep(-.0024,.0011,edge))*depth;
        vec3 white=mix(vec3(.017,.016,.058),vec3(.997,.994,1.),illum);
        float strip=.25+.32*cos(F*.132-r*22.+b);
        if(j==2)white*=max(.04,strip);
        c=mix(c,white,mask);
        c+=vec3(.038,.048,.109)*exp(-abs(edge)*102.)*depth;
    }
    float accent=ease(0.,.18,dt)*ease(1.,.82,dt);
    c+=.32*vec3(.72,.76,1.)*gate(p-vp*.47,.026+dt*.033,turn,.09)*accent;
    return c;
}
