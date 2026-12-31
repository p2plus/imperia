in vec3 vWorld; in vec3 vLocal; in vec3 vNormal; in vec4 vColor; flat in float vKind; in float vTeam; flat in vec3 vTeamCol; flat in float vMark; flat in float vOpacity; flat in float vSeed;
uniform sampler2D uShadow; uniform sampler2D uFow; uniform sampler2D uRefl; uniform mat4 uLightVP; uniform vec3 uEye; uniform vec2 uMap; uniform vec2 uRes;
uniform float uWet; uniform float uSnow; uniform float uWater; uniform float uClip; uniform float uIcon; uniform float uShadowOn; uniform float uHaze; uniform float uReflOn; uniform float uDetail; uniform float uXray; uniform vec3 uGrass; uniform vec4 uLeaf; uniform vec4 uTurf; uniform float uBare; uniform float uBloom;   // Jahreszeit: Laub- und Grasfarbe (a = Stärke), kahle Zweige, Baumblüte
out vec4 fragColor;
// Bump aus prozeduraler Höhe: ersetzt Normal-Map-Dateien
vec3 bump(vec3 P, vec3 N, float h, float k){ vec3 x=dFdx(P), y=dFdy(P), a=cross(y,N), b=cross(N,x); float d=dot(x,a); vec3 g=sign(d)*(dFdx(h)*a+dFdy(h)*b); return normalize(abs(d)*N-k*g+N*1e-9); }
float line(float x, float w){ float f=abs(fract(x)-.5); float aa=fwidth(x); return smoothstep(.5-w-aa,.5-w+aa,f); }
float shadow(vec3 w, vec3 n){
  if(uShadowOn<.5) return 1.; vec4 c=uLightVP*vec4(w+n*.05,1.); vec3 p=c.xyz/c.w*.5+.5; if(p.x<0.||p.y<0.||p.x>1.||p.y>1.||p.z>1.) return 1.;
  vec2 t=1./vec2(textureSize(uShadow,0)); float s=0.; float r=hash(vec3(gl_FragCoord.xy,1.))*6.283; mat2 R=mat2(cos(r),-sin(r),sin(r),cos(r));
  const vec2 P[8]=vec2[](vec2(-.33,-.94),vec2(.94,-.33),vec2(.33,.94),vec2(-.94,.33),vec2(-.4,-.2),vec2(.2,-.4),vec2(.4,.2),vec2(-.2,.4));
  for(int i=0;i<8;i++) s+=step(p.z-.0006,texture(uShadow,p.xy+R*P[i]*t*1.7).r); vec2 e=smoothstep(vec2(0.),vec2(.06),p.xy)*smoothstep(vec2(0.),vec2(.06),1.-p.xy); return mix(1.,s/8.,e.x*e.y); }
float ggx(float nh, float r){ float a=r*r, d=nh*nh*(a*a-1.)+1.; return a*a/(3.1416*d*d+1e-5); }
void main(){
  if(uClip>.5 && vWorld.y<uWater-.02) discard;
  if(vOpacity<.99){ float b=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(b>vOpacity) discard; }
  if(uXray>0.){ if(mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),4.)>2.5) discard; float e=1.-abs(dot(normalize(vNormal),normalize(uEye-vWorld))); fragColor=vec4(pow(vTeamCol,vec3(2.2))*(.55+1.1*e),1.); return; }
  vec3 N=normalize(vNormal), G=N, V=normalize(uEye-vWorld), L=uSun; vec3 alb=pow(vColor.rgb,vec3(2.2)); float ao=vColor.a; if(vTeam>.5) alb*=pow(vTeamCol,vec3(2.2))*1.15;
  int k=int(vKind+.5); vec3 q=vLocal; float rough=.8, metal=0., sss=0., h=0., bk=0.; float dist=length(uEye-vWorld), fd=clamp(1.5-dist/42.,0.,1.)*uDetail;
  vec3 an=abs(normalize(cross(dFdx(vLocal),dFdy(vLocal)))+1e-5); vec2 u=an.y>an.x&&an.y>an.z?q.xz:(an.x>an.z?q.zy:q.xy); bool top=an.y>.8;
  float n1=noise(q*9.+vSeed*17.), n2=noise(q*31.);
  if(k==1){ vec2 b=u*vec2(3.4,7.); b.x+=.5*mod(floor(b.y),2.); float m=max(line(b.x,.035),line(b.y,.06)); float t=hash(vec3(floor(b+.5),3.)); alb*=mix(1.,.62,m*fd)*(.84+.3*t*fd+.12*n1); h=(1.-m)*.5+n2*.25; bk=.030; rough=.88; }
  else if(k==2){ float b=u.y*8.; float m=line(b,.05); float g=noise(vec3(u.x*3.,u.y*46.,floor(b+.5)*5.)); alb*=mix(1.,.55,m*fd)*(.8+.35*g); h=(1.-m)*.5+g*.35; bk=.022; rough=.78; }
  else if(k==3){ float g=noise(vec3(q.xz*12.,4.)); vec2 b=vec2((abs(N.x)>abs(N.z)?q.z:q.x)*11.,0.); float m=line(b.x,.10); alb*=mix(1.,.70,m*fd)*(.8+.4*hash(vec3(floor(b.x+.5),floor(q.y*14.),2.))*fd+.12*g); h=(1.-m)*.8; bk=.028; rough=.62; }
  else if(k==4){ float g=noise(vec3(q.x*38.,q.y*7.,q.z*38.)); alb*=.68+.55*g; h=g; bk=.035; rough=.95; sss=.12; }
  else if(k==5){ metal=1.; rough=.30+.25*n1; alb*=.85+.25*n2; h=n2*.3; bk=.006; }
  else if(k==6){ float g=sin(u.x*170.)*sin(u.y*170.); alb*=.92+.08*g*fd+.10*n1; rough=.92; sss=.45; h=n1; bk=.02; }
  else if(k==7){ float g=fbm(q*5.+vSeed*9.); alb*=.84+.26*g; h=n2*.4+g; bk=.014; rough=.9; alb*=mix(.80,1.,smoothstep(0.,.35,q.y)); }
  else if(k==8){ if(vColor.b<vColor.r && uIcon<.5){ bool blossom=vColor.r>vColor.g; if(blossom) alb=mix(alb*vec3(.13,.42,.10),alb,uBloom); if(uBare>.01 && hash(floor(vWorld*11.)+.5)<uBare) discard; vec3 lf=mix(uLeaf.rgb,uLeaf.rgb*vec3(1.45,.55,.6),smoothstep(.35,.9,fract(vSeed*7.3))); alb=mix(alb,lf*(.35+2.6*dot(alb,vec3(.3,.59,.11))),uLeaf.a); }
    float g=noise(vWorld*7.); alb*=.62+.75*g; h=g; bk=.10; rough=.72; sss=.8; alb=mix(alb,alb*vec3(1.18,1.04,.74),vSeed*.45); alb=mix(alb,vec3(dot(alb,vec3(.3,.59,.11)))*vec3(.80,.98,.92),min(uSnow*1.9,.72)); }
  else if(k==9){ float g=noise(vec3(q.x*24.,q.y*5.,q.z*24.)); alb*=.62+.6*g; h=g; bk=.04; rough=.92; }
  else if(k==10){ rough=.55; sss=.6; }
  else if(k==11){ float f=.8+.35*noise(vec3(q.xz*6.,uTime*5.)); fragColor=vec4(alb*5.5*f,1.); if(uIcon<.5){ float vis=texture(uFow,vWorld.xz/uMap).r; fragColor.rgb*=smoothstep(.1,.9,vis); } return; }
  else if(k==12){ float g=fbm(vWorld*3.); alb*=.62+.72*g; h=g+n2*.25; bk=.09; rough=.86; }
  else if(k==13){ float g=fbm(q*8.); alb*=.7+.6*g; h=g; bk=.05; rough=.97; }
  else if(k==14){ N=vec3(0.,1.,0.); G=N; alb*=mix(.70,1.45,clamp(q.y/.42,0.,1.))*(.85+.3*vSeed); rough=1.; sss=.5; ao=1.; alb=mix(alb,uTurf.rgb*(.25+4.*dot(alb,vec3(.3,.59,.11))),uTurf.a); }   // Halme: Licht vom Boden, unten dunkel
  else if(k==15){ float g=noise(q*vec3(14.,9.,14.)); alb*=.78+.30*g+.16*(n2-.5)*fd; alb=mix(alb,alb*vec3(.72,.80,.66),smoothstep(.62,.85,fbm(q*2.3+vSeed*7.))*.55); h=n2*.5; bk=.010; rough=.70; }   // gebrannter Ton, stellenweise bemoost
  else if(k==16){ vec3 s=abs(N.y)>.6?vec3(q.x*5.,q.y*40.,q.z*40.):vec3(q.x*30.,q.y*7.,q.z*30.); float g=noise(s); alb*=.70+.50*g; alb*=mix(1.,.80,smoothstep(.70,.9,noise(s*2.1+3.))*fd); h=g; bk=.020; rough=.80; }   // Holzfaser ohne Brettfugen
  else if(k==17){ float g=fbm(q*7.+vSeed*5.); alb*=.80+.34*g; alb*=mix(.80,1.,smoothstep(0.,.30,q.y)); h=g+n2*.35; bk=.022; rough=.88; }   // behauener Stein ohne Fugenmuster
  else if(k==20){ // Gelände: Vertexfarbe + mehrskaliges Rauschen, Alpha = Grasanteil
    vec3 w=vWorld; float a=fbm(vec3(w.xz*.55,1.)), b=noise(vec3(w.xz*4.2,2.)), c=noise(vec3(w.x*17.,3.,w.z*17.)), g=vColor.a; ao=1.;
    // Gras und Boden getrennt: an den Rändern greifen Büschel und Erde scharf ineinander, statt zu verlaufen
    float g0=min(g,.92); vec3 soil=clamp((vColor.rgb-g0*uGrass)/(1.-g0),vec3(.12),vec3(.9)); float g1=smoothstep(.38,.62,g+(b-.5)*.55+(c-.5)*.22*fd); g1=mix(g,g1,.85); alb=pow(mix(mix(soil,vColor.rgb,smoothstep(.80,.92,g)),uGrass,g1),vec3(2.2)); g=g1;
    float big=fbm(vec3(w.xz*.085,7.)), rim=g*(1.-g)*4.; alb*=mix(1.,.78,rim*fd); alb=mix(vec3(dot(alb,vec3(.3,.59,.11))),alb,.92)*.95; alb*=mix(vec3(1.),mix(vec3(.74,.90,.80),vec3(1.22,1.10,.84),smoothstep(.30,.70,big)),g*.85+.15);
    alb=mix(alb,uTurf.rgb*(.25+4.*dot(alb,vec3(.3,.59,.11))),uTurf.a*g);
    alb*=.66+.38*a+.24*b*mix(.7,1.,g)+.22*c*fd; alb=mix(alb,alb*vec3(1.22,1.10,.62),g*smoothstep(.5,.75,a)*.55); h=b*.6+c*.25; bk=.026; rough=.95; sss=g*.15;
    float st=1.-smoothstep(.55,.86,N.y); float ly=w.y*7.+fbm(vec3(w.xz*.7,5.))*3.2, bed=fract(ly); vec3 rock=pow(mix(vec3(.47,.43,.37),vec3(.38,.36,.35),hash(vec3(floor(ly),2.,5.))),vec3(2.2))*(.55+.8*fbm(w*2.6))*mix(.55,1.,smoothstep(0.,.18,bed)); alb=mix(alb,rock,st); h=mix(h,bed*.7+b*.4,st); bk=mix(bk,.07,st); float lip=smoothstep(uWater+.30,uWater+.02,w.y); alb*=mix(1.,.55,lip); rough=mix(rough,.35,lip); }
  if(k==21){ // Wasser: planare Reflexion, Fresnel, Schaum
    vec2 p=vWorld.xz; float t=uTime; vec2 d=vec2(noise(vec3(p*1.7+t*.25,t*.35))-.5,noise(vec3(p*1.7-t*.22+9.,t*.33))-.5)+.45*vec2(noise(vec3(p*5.3-t*.5,t*.8))-.5,noise(vec3(p*5.3+t*.45,t*.7+4.))-.5);
    d*=1.+uWet; vec3 n=normalize(vec3(d.x*.34,1.,d.y*.34)); float F=.03+.97*pow(1.-max(dot(n,V),0.),5.); vec3 R=reflect(-V,n); R.y=abs(R.y); vec3 rf=sky(R,1.);
    if(uReflOn>.5){ vec2 s=gl_FragCoord.xy/uRes; vec4 r=texture(uRefl,clamp(vec2(s.x,s.y)+d*.045,.002,.998)); rf=mix(rf,r.rgb,r.a); }
    float dep=vColor.a, sh=shadow(vWorld,vec3(0,1,0)); vec3 deep=mix(vec3(.060,.235,.215),vec3(.012,.070,.115),smoothstep(0.,.62,dep)); deep=mix(deep,vec3(.05,.09,.10),uCloud*.4); vec3 c=deep*(.55+.75*sh*max(L.y,0.)); c=mix(c,rf,clamp(F*1.5+.10,0.,.85));
    c+=uSunCol*ggx(max(dot(n,normalize(L+V)),0.),.13)*.10*sh; float fo=smoothstep(.22,.0,dep+(noise(vec3(p*3.5,t*.6))-.5)*.30+.06*sin(t*1.4+dep*24.)); c=mix(c,vec3(.75,.8,.8)*(.45+.55*sh),fo*.55); { float wv=dep*15.+t*.55+noise(vec3(p*.6,t*.08))*2.4, ln=smoothstep(.82,.97,sin(wv)*.5+.5)*smoothstep(.42,.05,dep)*smoothstep(.30,.62,noise(vec3(p*2.6,t*.3))); c=mix(c,vec3(.80,.87,.86)*(.45+.55*sh),ln*.55); }   // Wellenkämme laufen auf das Ufer zu if(uSnow>.5) c=mix(c,vec3(.55,.66,.74)*(.5+.5*sh),smoothstep(.30,.05,dep)*.7);
    float vis=texture(uFow,p/uMap).r; vec2 rb=smoothstep(vec2(-.2),vec2(1.2),vWorld.xz)*smoothstep(vec2(-.2),vec2(1.2),uMap-vWorld.xz); vis*=rb.x*rb.y; c=mix(vec3(.010,.013,.018),c,smoothstep(.02,1.,vis)); fragColor=vec4(c,mix(.62,.97,smoothstep(0.,.5,dep))); return; }
  if(uSnow>.01 && uIcon<.5 && k!=6 && k!=10){ float s=smoothstep(.45,.75,N.y+(noise(vWorld*3.)-.5)*.35)*uSnow; if(vTeam>.5) s*=.25; if(k==20) s*=smoothstep(uWater+.05,uWater+.4,vWorld.y)*mix(.12,.93,smoothstep(.1,.9,vColor.a)); alb=mix(alb,vec3(.80,.85,.92)*(.88+.12*n1),s); metal*=1.-s; rough=mix(rough,.7,s); }
  if(bk>0.&&fd>.01) N=bump(vWorld,N,h,bk*fd);
  float wet=uWet*(k==5?.3:1.)*smoothstep(.1,.8,G.y+.3); rough=mix(rough,.28,wet*.65); alb*=1.-.30*wet;
  float sh=uIcon>.5?1.:shadow(vWorld,G), nl=dot(N,L), dif=max(nl,0.); vec3 sun=uSunCol; float bao=ao*ao*.35+ao*.65;
  // Näherung für Subsurface Scattering: weicher Übergang + Durchlicht
  float wrap=max((nl+sss*.6)/(1.+sss*.6),0.); dif=mix(dif,wrap*wrap,step(.01,sss)); vec3 trans=alb*sun*sss*.55*pow(max(dot(V,-L)*.5+.5,0.),2.)*(1.-abs(nl)*.5)*sh;
  vec3 amb=mix(sky(vec3(0,-1,0),0.)*.9,sky(normalize(N+vec3(0,.35,0)),0.),N.y*.5+.5)*.52; vec3 F0=mix(vec3(.04),alb,metal), H=normalize(L+V); float nh=max(dot(N,H),0.), vh=max(dot(V,H),0.), nv=max(dot(N,V),.05);
  vec3 F=F0+(1.-F0)*pow(1.-vh,5.); vec3 spec=ggx(nh,max(rough,.08))*F*.25/max(nv,.25)*max(nl,0.); vec3 env=sky(reflect(-V,N),0.)*(F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.))*mix(1.,.35,rough);
  vec3 c=alb*(1.-metal)*(sun*dif*sh*mix(.6,1.,bao)+amb*bao)+trans+(spec*sun*sh+env*bao);
  if(vMark>.5) c+=vec3(1.,.85,.6)*(vMark-.5); else if(vMark<-1.5) c=mix(c,vec3(1.2,.12,.08),.55); else if(vMark<-.5) c=mix(c,vec3(.15,1.1,.25),.45);
  if(uIcon>.5){ fragColor=vec4(pow(c/(c+.62)*1.42,vec3(1./2.2)),1.); return; }
  float vis=texture(uFow,vWorld.xz/uMap).r; vec2 b=smoothstep(vec2(-.2),vec2(1.2),vWorld.xz)*smoothstep(vec2(-.2),vec2(1.2),uMap-vWorld.xz); vis*=b.x*b.y; float g=dot(c,vec3(.3,.59,.11)); c=mix(mix(vec3(g),c,.45)*.42,c,smoothstep(.5,1.,vis)); c=mix(vec3(.010,.013,.018),c,smoothstep(.02,.45,vis));
  c=mix(c,sky(vec3(V.x*-1.,.08,V.z*-1.),0.)*.8*smoothstep(.1,.8,vis),clamp((dist-14.)*uHaze,0.,.62)); fragColor=vec4(c,1.);
}
