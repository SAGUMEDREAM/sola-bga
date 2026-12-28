uniform vec3 flare1,flare2;
in vec2 uv;
out vec4 rgba;
void main(){
    vec2 p=(uv-.5)*vec2(aspect,1.);
    vec3 col=vec3(0.);
    float f=F>=3507.&&F<4103.?F-1550.:F;
    if(F<570.)col=forest(p);
    if(F>=557.&&F<624.)col=mix(col,burst(p-vec2(0.,-.055*ease(589.,557.,F))),ease(557.,570.,F));
    if(F>=624.&&F<699.){
        col=slate(p);
        if(F>=694.&&abs(p.x)<.047+.143*ease(694.,699.,F)&&col.r<.14)col=tunnel(p)*.72;
    }else if(F>=699.&&F<1282.)col=tunnel(p);
    if(F>=1268.&&F<1884.){
        vec3 c=mix(vec3(.065,.047,.117)+.043*skyDust(p,F,12.,24.,vec2(.001,.002)),blue(p),ease(1280.,1287.,F));
        float r=.17+.92*ease(1268.,1285.,F);
        col=mix(col,c,1.-smoothstep(r-.037,r+.006,length(p)));
        float flare=ease(1281.,1284.,F)*ease(1288.,1284.,F);
        col+=vec3(.45,.43,.48)*flare*disk(p,.383,.09)*smoothstep(.036,.077,length(p));
    }
    if(F>=1884.&&F<1957.)col=boxTitle(p);
    if(f>=1957.&&f<2554.){
        col=aurora(p,f);
        if(f>=2216.&&f<2254.||(f>=2517.&&F<3507.)||F>=4069.){
            col=shutter(p);
            col+=.44*vec3(.11,.16,.18)*noise(p*vec2(5.,2.)+F*.49);
        }else if(f<1977.||f>=2254.&&f<2272.){
            float k=f<1977.?ease(1977.,1956.,f):ease(2272.,2254.,f);
            col=mix(col,vec3(.99,.99,1.),k);
        }
    }
    if(F>=2554.&&F<2589.||F>=4103.&&F<4175.){
        col=meteor(p,f);
        vec2 d=p-vec2(0.,F<3000.?.47:.038);
        float c=F<3000.?ease(2565.,2589.,F):ease(4140.,4173.,F);
        float haze=.012+.14*c;
        float beams=.76+.4*noise(vec2(atan(d.y,d.x)*51.,F*.009));
        col+=c*vec3(.45,.66,1.)*beams*(haze/(.004+dot(d,d)));
        col+=vec3(.65,.85,1.)*exp(-abs(d.y)*21.)*c;
        col=mix(col,vec3(1.),F<3000.?ease(2584.,2589.,F):ease(4167.,4173.,F));
    }
    if(F>=2589.&&F<2624.)col=calligraphy(p);
    if(F>=2624.&&F<3507.){
        col=fireflies(p);
        col+=lens(p-flare1.xy,flare1.z*.87,vec3(1.,.63,.45));
        col+=lens(p-flare2.xy,flare2.z*.71,vec3(1.,.42,.38));
        float z=ease(2639.,2624.,F)+ease(3450.,3492.,F);
        col=mix(col,vec3(.95,.94,.97),z);
        if(F<2631.)col*=calligraphy(p)*.28+.72;
        if((F>=2894.&&F<2929.)||(F>=3177.&&F<3222.))
            col=mix(col,shutter(p)*1.12,.88*ease(0.,4.,F<3000.?F-2893.:F-3176.));
    }
    if(F>=4175.)col=credits(p);
    rgba=vec4(col,1.);
}
