// Zusammensetzen: SSAO, Volumenlicht, Bloom, Bewegungsunschärfe, ACES, Farbstimmung
in vec2 uv; out vec4 o; uniform sampler2D texture0; uniform sampler2D uLight; uniform sampler2D uBloom; uniform sampler2D uDepth; uniform mat4 uInvVP; uniform mat4 uPrevVP; uniform float uBlur; uniform vec3 uLift; uniform vec3 uGain; uniform float uSat; uniform float uExp; uniform float uVig;
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){
  vec3 c=texture(texture0,uv).rgb;
  if(uBlur>.01){ float d=texture(uDepth,uv).r; vec4 p=uInvVP*vec4(vec3(uv,d)*2.-1.,1.); p/=p.w; vec4 q=uPrevVP*p; vec2 v=(uv-(q.xy/q.w*.5+.5))*uBlur; v*=min(1.,.03/max(length(v),1e-5)); for(int i=1;i<8;i++) c+=texture(texture0,uv-v*float(i)/7.).rgb; c/=8.; }
  vec4 l=texture(uLight,uv); c=c*mix(.25,1.,l.a)+l.rgb; c+=texture(uBloom,uv).rgb*.32; c=aces(c*uExp); c=pow(c,vec3(1./2.2)); float g=dot(c,vec3(.299,.587,.114)); c=mix(vec3(g),c,uSat); c=c*uGain+uLift*(1.-c); vec2 q=uv-.5; c*=1.-uVig*dot(q,q); o=vec4(c,1.); }
