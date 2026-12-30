#version 330
// Gemeinsame Bausteine: Rauschen, HDR-Himmel
uniform float uTime; uniform vec3 uSun; uniform vec3 uSunCol; uniform float uCloud;   // uCloud 0 klar .. 1 bedeckt
uniform float uFlash;
float hash(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ return noise(p)*.55+noise(p*2.1+7.)*.28+noise(p*4.3-3.)*.17; }
// HDR-Himmel: dient als Umgebungslicht und Spiegelung
vec3 sky(vec3 d, float detail){
  float h=max(d.y,0.); vec3 zen=mix(vec3(.16,.34,.78),vec3(.36,.41,.48),uCloud), hor=mix(vec3(.74,.84,.95),vec3(.58,.62,.67),uCloud);
  vec3 c=mix(hor,zen,pow(h,.55)); if(d.y<0.) c=mix(hor*.7,vec3(.20,.21,.15),min(1.,-d.y*3.));
  float s=max(dot(d,uSun),0.); c+=uSunCol*(pow(s,8.)*.12+pow(s,90.)*.5+pow(s,1600.)*18.*detail)*(1.-uCloud*.9);
  if(detail>0. && d.y>.02){ vec2 p=d.xz/(d.y+.12); float n=fbm(vec3(p*1.3+uTime*.01,uTime*.006)); c=mix(c,mix(vec3(1.25),vec3(.5,.53,.58),uCloud),smoothstep(.52-.35*uCloud,.8,n)*.8*smoothstep(.02,.2,d.y)); }
  return c+uFlash*vec3(.8,.85,1.); }
