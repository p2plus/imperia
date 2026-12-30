in vec2 uv; in vec4 c; flat in vec3 m; out vec4 o;
void main(){ float r=length(uv), a=1.; vec3 k=pow(c.rgb,vec3(2.2)); if(m.x<.5){ float n=noise(vec3(uv*1.8+m.y*7.,m.z*1.5+m.y)); a=smoothstep(1.,.15,r+(n-.5)*.9); float l=.55+.45*clamp(uv.y*.6+uv.x*-.3+.5,0.,1.); o=vec4(k*l*(uSunCol*.28+.35),1.)*a*c.a; }
  else if(m.x<1.5){ a=pow(max(1.-r,0.),1.6); o=vec4(k*5.*a*c.a,0.); } else if(m.x<2.5) o=vec4(k*.7,.6)*c.a*(1.-abs(uv.x)); else o=vec4(k*1.1,1.)*smoothstep(1.,.4,r)*c.a; }
