uniform vec2 focus;
uniform vec4 beamA,beamB;
float streak(vec2 p,float age,float angle,float offset,float radius,float len){
    vec2 h=rot(angle)*p;
    float y=abs(h.y-offset);
    float d=exp(-pow2(y/max(.001,radius)));
    return (d+.36*exp(-y/(radius*2.8)))*exp(-pow2(age))*ease(len,len*.33,abs(h.x));
}
vec3 blue(vec2 p){
    float t=(F-1284.)/30.;
    vec2 o=focus;
    vec2 d=p-o;
    float r=length(d);
    float bright=ease(1282.,1288.,F)*(1.-ease(1440.,1456.,F))+ease(1699.,1758.,F);
    float n=clouds(rot(.08*t)*p*4.+.35*t);
    float smoke=skyDust(p,t*30.,22.,29.,vec2(.022,.016));
    vec3 c=vec3(.019,.024,.116)+vec3(.061,.057,.144)*(.52+.5*n)*smoothstep(.0,.8,length(p));
    c+=vec3(.32,.35,.74)*smoke;
    float spokes=pow(abs(cos(6.*(atan(p.y,p.x)-(.02911*(F-1284.)+.117)))),230.);
    c+=vec3(.17,.18,.32)*spokes*smoothstep(.45,.72,length(p))*(.8+n);
    float rays=pow(noise(vec2(atan(d.y,d.x)*62.,r*3.-t*4.)),3.);
    vec3 fog=vec3(.22,.45,.49)*exp(-r*2.85)*(.95+.44*n);
    c+=bright*(fog+vec3(.45,.57,.91)*exp(-r*3.77)*(rays+.26)+vec3(1.)*.0017/(.0018+r*r));
    float jet=streak(p,(F-1341.88)/.89,-.127,.148+.049*(F-1342.),.078,1.92);
    jet+=streak(p,(F-1418.2)/.99,1.446,-.22-.086*(F-1418.),.05,1.34);
    jet+=streak(p,(F-1435.94)/.83,.498,.022-.094*(F-1436.),.135,2.);
    jet+=streak(p,(F-1790.4)/1.18,.79,.131-.051*(F-1790.),.058,1.13);
    jet+=streak(p,(F-1798.3)/1.03,.728,.105-.055*(F-1798.),.063,1.29);
    jet+=streak(p,(F-1806.1)/.99,.53,.156-.081*(F-1806.),.135,1.);
    jet+=streak(p+vec2(.34,-.21),(F-1816.7)/1.86,.559,0.,.025,.57);
    return c+vec3(.87,.98,1.)*jet*1.26;
}
vec3 aurora(vec2 p,float t){
    float a=clouds(vec2(p.x*2.55,p.y*3.)+t*.0037);
    vec3 c=vec3(.037,.028,.085)+(.62+a)*vec3(.052,.14,.71)*smoothstep(-.28,.35,p.y);
    float s=beamA.x;
    c+=vec3(.09,.025,.09)*exp(-pow2(3.7*(p.y-s+.26)))*(.65+a);
    c+=vec3(.006,.193,.084)*ease(.147,.076,abs(p.y-s))*(.78+a);
    c*=1.-.56*pow(length(p*vec2(.9,1.15)),2.);
    float z=mod(t-2070.+296.,296.);
    float age=z>260.?z-296.:z;
    vec2 h=rot(-.106+.0397*age)*p;
    float hit=0.;
    for(int j=0;j<3;j++){
        float q=age-9.*float(j);
        float wid=.0011+.036*exp(-max(0.,q)*.422);
        float y=abs(h.y-float[3](0.,.228,-.113)[j]);
        float v=1.-smoothstep(.61*wid,wid*1.18,y);
        hit+=ease(-1.,0.,q)*ease(10.,2.,q)*(.28*exp(-y/(wid*1.95))+v);
    }
    return c+vec3(.73,.90,1.)*hit;
}
vec3 meteor(vec2 p,float t){
    float y=-.03+.5*(1.-exp(-.079*(t-2554.)));
    if(F>4102.)y=mix(beamB.w,.053,ease(4158.,4165.,F));
    float power=.29+1.26*ease(2555.,2584.,t);
    if(F>4102.)power=.39+1.24*ease(4116.,4160.,F);
    vec3 col=vec3(.027,.039,.116)+vec3(.063,.11,.27)*(.56+p.y)*(.7+clouds(p*2.+t*.017));
    col*=1.-.67*dot(p,p);
    return col+lens(p-vec2(0.,y),power*power,vec3(.35,.49,1.));
}
vec3 curtain(vec2 p,float f,vec3 tint){
    vec2 u=vec2(p.x*17.,p.y*.63+sin(f*.37)*1.5+f*.023);
    float a=.52+.32*noise(u*.37)+.23*noise(u)+.17*noise(u*3.)+.1*noise(u*9.);
    a*=.76+.52*noise(vec2(p.x*5.,p.y*.76+f*.13));
    a+=.33*pow(noise(vec2(p.x*102.,p.y*.28-.12*f)),2.);
    vec3 c=tint*pow(a,2.0)*.73;
    return c;
}
vec3 shutter(vec2 p){
    float z=F>4000.?F-4069.:F>3700.?F-3766.:F>2500.?F-2517.:F-2216.;
    float left=exp(-pow2((p.x-beamA.y)/max(.055,beamA.z*1.34)));
    float right=exp(-pow2((p.x-beamA.w)/max(.055,beamB.x*1.29)));
    float q=p.x*12.+.07*noise(p*12.);
    float rib=noise(vec2(q,z*.09+1.))*.51+.28*noise(vec2(q*2.44+5.,.2*z))+.21*noise(vec2(q*7.4,z*.2));
    float glow=(.35+.57*(left+right))*(.41+1.16*rib);
    vec3 col=light*glow;
    float strength=F>2600.&&F<3500.?1.:0.;
    if(strength>0.){
        float v=.33+.74*exp(-pow2(p.x*1.67));
        return mix(col*vec3(1.48,1.,.86),col*v*vec3(1.,.98,.88),.62)+vec3(.27,.036,.011)*v;
    }
    float cut=beamB.y;
    float dr=abs(beamB.z);
    bool second=(F>=2517.&&F<3507.)||F>=4069.;
    float phase=z+(second?5.:0.);
    if(phase<8.||abs(phase-17.)<2.8||abs(phase-29.)<1.3||dr>.067){
        if(dr<.067)cut=.035+.17*cos(phase*1.24);
        if(phase==3.)cut=-.044;
        float sharp=dr>.067||abs(phase-3.)<.8||abs(phase-29.)<.6||abs(phase-1.)<.6?1.:0.;
        float band=p.y-cut;
        float fold=tanh(band*(6.+95.*sharp));
        float w=mod(phase,5.)<2.?-1.:1.;
        vec3 tint=mix(vec3(.95,.73,.51),vec3(.87,1.,.55),fold*w*.5+.5);
        if(second&&phase<6.)tint=mix(vec3(.61,.49,1.),vec3(.8,1.,.83),smoothstep(-.21,.24,abs(band)-.13));
        float n=noise(vec2(q*.79,3.6*band+.19*z));
        col=col*tint*(.53+.86*n+.43*abs(fold));
        float thickness=.92-.75*sharp;
        for(int i=0;i<21;i++){
            float j=float(i);
            vec2 h=vec2(1.48*hash(j+11.)-.74,cut+w*(.04+.31*hash(j+23.)));
            vec2 u=p-h;
            u.y*=.164/thickness;
            col+=light*exp(-dot(u,u)*221.)*(phase>17.?.30:.47);
        }
    }else{
        col*=vec3(1.+.21*sin(q),1.+.126*cos(q*1.23),1.+.12*sin(q*1.8));
    }
    if(second&&z<1.){
        float grad=.5+.5*cos((p.y+.3)*6.283);
        col=vec3(.43,.42,.70)*(.62+.79*rib)*mix(vec3(.67,.72,1.1),vec3(1.27,1.61,1.),grad)*(.53+.83*(left+right));
    }
    if(second&&z>29.){
        float y=mix(-.43,-.046,ease(29.,36.,z));
        col+=lens(p-vec2(0.,y),.31*ease(29.,35.,z),vec3(.43,.52,1.));
    }
    return mix(col,light*(.53+.84*rib),.34);
}
vec3 boxTitle(vec2 p){
    vec3 c=curtain(p,F*.27,vec3(.21,.20,.54))*(1.-.53*dot(p,p));
    float y=-.59+.01635*(F-1924.);
    c+=lens(p-vec2(0,y),.48*ease(1890.,1934.,F),vec3(.26,.37,.96));
    float r=.107+.31*pow(ease(1892.,1883.,F),3.);
    float w=ease(1897.,1906.,F);
    float d=ease(1908.,1912.,F);
    float offset=F<1924.?0.:-.097*(F-1924.)-.00062*pow2(F-1924.);
    float n=clamp(round(p.x/max(.001,.251*w)+1.5),0.,3.);
    if(w==0.)n=0.;
    vec2 q=vec2(p.x-(n-1.5)*.251*w,mod(p.y+offset+.5,.999)-.5+d*(mod(n,2.)<1.?1.:-1.)*.05);
    float edge=max(abs(q.x),abs(q.y));
    float box=1.-smoothstep(r-.001,r+.001,edge);
    float frame=box*smoothstep(r-.014,r-.012,edge);
    float ch=glyph(rot(.165-.11*n)*q,2,int(n),vec2(.351,.357));
    float mask=texture(dial,q/(r*2.04)+.5).r;
    vec3 tile=vec3(.056,.063,.199);
    if(F<1913.||(F<1919.&&mod(floor(F),2.)==0.))tile+=vec3(.70,.88,1.)*(mask+.005/(.0015+dot(q,q)));
    else tile+=ch;
    vec3 col=mix(c,tile,box)+vec3(.97)*frame;
    col=mix(c,col,ease(1949.,1937.,F));
    col+=vec3(.4,.54,1.)*(.004/(dot(p-vec2(0.,y),p-vec2(0.,y))+.002)+.74*exp(-abs(p.y-y)*42.))*ease(1915.,1944.,F);
    col+=vec3(.22,.36,.89)*exp(-pow2((p.y-y)*9.))*ease(1926.,1949.,F);
    col+=vec3(.61,.78,1.)*exp(-dot(p-vec2(0.,y),p-vec2(0.,y))*12.)*ease(1924.,1947.,F);
    float streaks=.75+.8*noise(vec2(p.x*64.,F*.08))+.24*noise(vec2(p.x*169.,F*.13));
    col+=vec3(.36,.46,.95)*streaks*exp(-abs(p.x)*2.)*ease(1931.,1946.,F);
    return mix(col,vec3(1.),ease(1948.,1956.,F));
}
vec3 calligraphy(vec2 p){
    vec3 c=vec3(.985,.984,.99);
    float pos[4]=float[4](-.145,-.041,.062,.162);
    float beats[4]=float[4](2590.,2597.,2606.,2614.);
    for(int i=0;i<4;i++){
        float age=F-beats[i];
        if(age<0.)continue;
        float k=1.+.85*exp(-(age-1.)*.69);
        if(age<1.&&i<3){
            float x=p.x,y=p.y;
            float m=0.;
            if(i==0)m=ease(.068,.02,abs(x+.395+2.45*pow2(y+.03)));
            if(i==1)m=ease(.14,.035,abs(length(vec2((x+.273)*.89,(y-.25)*.75))-.32));
            if(i==2)m=ease(.24,.12,abs(x-.51-1.48*y*y));
            c=mix(c,vec3(.021,.017,.094),m);continue;
        }
        float angle=float[4](-.25,.13,-.1,.075)[i];
        vec2 q=rot(angle)*(p-vec2(pos[i],float[4](-.011,.015,-.009,.008)[i]))/k;
        if(i==2)q.x*=1.09;
        float m=glyph(q,2,i,vec2(.262,.278));
        vec3 ink=vec3(.126,.115,.34)+.28*noise(q*7.+vec2(F*.021,0.));
        c=mix(c,ink,m);
    }
    return c;
}
vec3 fireflies(vec2 p){
    float t=(F-2624.)/30.;
    vec2 q=rot(t*.77)*p;
    float h=clouds(q*vec2(3.,4.)+vec2(t*.45,t*.11));
    float m=clouds(rot(-t*.78)*p*vec2(1.7,13.)-t*.45);
    float d=length(p);
    float g=exp(-pow2(d*1.56));
    vec3 c=vec3(.058,.012,.052)+vec3(.152,.017,.054)*(h+.43);
    c+=vec3(.20,.036,.067)*g*(.83+h*1.25);
    c+=vec3(.25,.021,.09)*pow(sat(m+.76),3.)*g;
    c+=vec3(.017,.034,.198)*(.5+p.y)*(1.+.8*h);
    c+=vec3(.51,.181,.159)*pow(sat(.31+clouds(q*22.+t*.71)),2.4);
    c+=vec3(.42,.038,.025)*exp(-d*d*7.)*pow(sat(.54+clouds(q*23.-t*.87)),2.);
    // The two diffuse crossing ribbons remain behind the armillary sphere.
    for(int j=0;j<2;j++){
        vec2 u=rot(.68*sin(t*1.83+5.*float(j))+.48+t*(j==0?.43:-.66))*p;
        u.y+=.16*sin(3.4*u.x+t*1.9+float(j)*3.);
        float l=clouds(u*vec2(4.,42.)-t*1.75);
        c+=vec3(.44,.046,.094)*(.41+l)*exp(-abs(u.y)*14.);
        c+=vec3(.58,.32,.36)*pow(sat(noise(u*vec2(57.,130.)-t*13.)),3.)*exp(-abs(u.y)*46.);
    }
    return c;
}
vec3 credits(vec2 p){
    float fade=ease(4303.,4251.,F);
    float g=0.;
    float i=round(p.x/.214+1.5);
    if(i>=0.&&i<=3.)g=glyph(p-vec2((i-1.5)*.214,i==2.?-.081:-.057),2,int(i),vec2(.236,.24));
    for(int j=0;j<2;j++){
        float x=p.x+(j==0?.19:-.198);
        int k=int(round(x/.039))+2;
        if(k>=0&&k<5)g+=glyph(vec2(x-(float(k)-2.)*.039,p.y-.071),3,k+j*5,vec2(.044,.046));
        k=int(round(x/.061))+1+j;
        if(k>=0&&k<3+2*j)g+=glyph(vec2(x-(float(k)-1.-float(j))*.061,p.y-.139+(j==1&&k==1?-.01:.0)),4,k+j*3,vec2(.081,.078));
    }
    float u=exp(-.204*(F-4178.));
    vec2 d=p-vec2(0.,.055);
    float rays=.82+.28*noise(vec2(atan(d.y,d.x)*48.,F*.005));
    vec3 col=vec3(g*fade)+lens(d,6.4*u,vec3(.31,.5,1.));
    col+=vec3(.42,.62,1.)*rays*u*(.079/(.012+dot(d,d))+.34);
    return col;
}
