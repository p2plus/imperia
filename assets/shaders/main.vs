in vec3 vertexPosition; in vec2 vertexTexCoord; in vec3 vertexNormal; in vec4 vertexColor; in mat4 instanceTransform;
uniform mat4 mvp; uniform float uWind; uniform float uXray; uniform vec3 uEye;
out vec3 vWorld; out vec3 vLocal; out vec3 vNormal; out vec4 vColor; flat out float vKind; out float vTeam; flat out vec3 vTeamCol; flat out float vMark; flat out float vOpacity; flat out float vSeed;
void main(){
  mat4 M=instanceTransform; float team=M[0][3], sway=M[2][3]; vMark=M[1][3]; vOpacity=M[3][3]; M[0][3]=0.; M[1][3]=0.; M[2][3]=0.; M[3][3]=1.;
  vTeamCol=vec3(floor(team/65536.),floor(mod(team,65536.)/256.),mod(team,256.))/255.;
  vec3 p=vertexPosition, nrm=vertexNormal; float k=vertexTexCoord.x;
  // Gelenke: sway < 0 trägt Art und Winkel. 1 Knie, 2 Ellbogen, 3 Pferdebein, 4 Werkzeug in der Hand (dreht ganz um den Ellbogen), 5 Umhang im Laufwind
  if(sway<0.){ float kind=floor(-sway/100.), an=mod(-sway,100.)-10.; sway=0.;
    if(kind>4.5){ if(k>5.5&&k<6.5&&p.z<-.045){ float w=clamp(.22-p.y,0.,.5); p.z-=an*w*(.55+.30*sin(uTime*8.+p.y*11.+M[3].x*3.)); p.y+=an*w*.22; } }
    else { float jy=kind<1.5?-.16:kind<2.5?-.11:kind<3.5?-.19:-.11, w=kind>3.5?1.:smoothstep(jy+.035,jy-.035,p.y), a=an*w, c=cos(a), s=sin(a); p.y-=jy; p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c); p.y+=jy; nrm=vec3(nrm.x,nrm.y*c-nrm.z*s,nrm.y*s+nrm.z*c); } } vec3 o=M[3].xyz; vSeed=fract(dot(o.xz,vec2(.137,.291)));
  if(sway>0.){ float a=p.x*sway; p.z+=sin(p.x*9.-uTime*(5.+uWind*3.)+vSeed*20.)*.10*a*(1.+uWind); p.y+=cos(p.x*7.-uTime*4.)*.03*a; }
  vec4 w=M*vec4(p,1.);
  if(k>7.5&&k<8.5){ float g=max(p.y,0.); w.x+=(sin(uTime*1.3+o.x*.7+o.z*.4)+.4*sin(uTime*3.1+p.y*2.+o.z))*.022*g*(1.+uWind*2.5); w.z+=sin(uTime*1.1+o.x*.5)*.014*g*(1.+uWind*2.); }
  vWorld=w.xyz; vLocal=vertexPosition; vNormal=mat3(M)*nrm; vColor=vertexColor; vKind=k; vTeam=vertexTexCoord.y;
  if(uXray>0.) w.xyz+=normalize(uEye-w.xyz)*uXray;   // Vorsprung: Füße im Gras gelten nicht als verdeckt
  gl_Position=mvp*w;
}
