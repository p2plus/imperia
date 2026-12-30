// halbe Auflösung: rgb = volumetrisches Licht (Strahl durch die Schattenkarte), a = SSAO
in vec2 uv; out vec4 o; uniform sampler2D texture0; uniform sampler2D uDepth; uniform sampler2D uShadow; uniform sampler2D uFow; uniform mat4 uInvVP; uniform mat4 uLightVP; uniform vec3 uEye; uniform vec2 uMap; uniform float uVol; uniform float uAO; uniform vec2 uRes; uniform float uNear; uniform float uFar;
float lin(float d){ return 2.*uNear*uFar/(uFar+uNear-(2.*d-1.)*(uFar-uNear)); }
vec3 world(vec2 t, float d){ vec4 p=uInvVP*vec4(vec3(t,d)*2.-1.,1.); return p.xyz/p.w; }
void main(){
  float d=texture(uDepth,uv).r; vec3 P=world(uv,d); float j=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); float ao=1.;
  if(uAO>.5&&d<1.){ vec3 dx=world(uv+vec2(1.5/uRes.x,0.),texture(uDepth,uv+vec2(1.5/uRes.x,0.)).r)-P, dy=world(uv+vec2(0.,1.5/uRes.y),texture(uDepth,uv+vec2(0.,1.5/uRes.y)).r)-P; vec3 n=normalize(cross(dx,dy)); if(dot(n,uEye-P)<0.) n=-n; float z=lin(d), oc=0.; float R=.55, sr=R/z*1.4;
    for(int i=0;i<12;i++){ float a=(float(i)+j)*2.39996, r=sqrt((float(i)+.5)/12.)*sr; vec2 t=uv+vec2(cos(a)*uRes.y/uRes.x,sin(a))*r; vec3 v=world(t,texture(uDepth,t).r)-P; float l=length(v); oc+=max(dot(v,n)/(l+1e-4)-.12,0.)*smoothstep(R*2.,R*.3,l); } ao=clamp(1.-oc/12.*1.9,0.,1.); }
  vec3 vol=vec3(0.);
  if(uVol>.001){ vec3 dir=P-uEye; float L=length(dir); dir/=L; if(dir.y<-.01) L=min(L,(-.9-uEye.y)/dir.y); float top=4.5; float t0=dir.y<-.01?max(0.,(top-uEye.y)/dir.y):0., s=0.; const int S=14; float st=max(L-t0,0.)/float(S);
    for(int i=0;i<S;i++){ vec3 p=uEye+dir*(t0+(float(i)+j)*st); vec4 c=uLightVP*vec4(p,1.); vec3 q=c.xyz/c.w*.5+.5; float l=step(q.z-.001,texture(uShadow,q.xy).r); float dn=exp(-max(p.y,0.)*.42)*(.55+.9*noise(vec3(p.xz*.32+uTime*.08,p.y*.6+uTime*.05))); vec2 m=step(vec2(0.),p.xz)*step(p.xz,uMap); s+=l*dn*texture(uFow,p.xz/uMap).r*m.x*m.y; }
    float ph=.35+1.6*pow(max(dot(dir,uSun),0.),4.); vol=uSunCol*s*st*uVol*ph; }
  o=vec4(vol,ao); }
