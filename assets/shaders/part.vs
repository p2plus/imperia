// Partikel: je Instanz Ort+Größe, Farbe, (Art, Drehung, Alter)
in vec2 vertexPosition; in vec4 iPos; in vec4 iCol; in vec3 iMisc; uniform mat4 mvp; uniform vec3 uRight; uniform vec3 uUp; out vec2 uv; out vec4 c; flat out vec3 m;
void main(){ uv=vertexPosition; c=iCol; m=iMisc; vec2 q=vertexPosition; vec3 p=iPos.xyz; if(iMisc.x>1.5&&iMisc.x<2.5) p+=uRight*q.x*iPos.w*.035+vec3(iMisc.y,1.,0.)*q.y*iPos.w; else { float s=sin(iMisc.y),k=cos(iMisc.y); q=mat2(k,s,-s,k)*q; p+=(uRight*q.x+uUp*q.y)*iPos.w; } gl_Position=mvp*vec4(p,1.); }
