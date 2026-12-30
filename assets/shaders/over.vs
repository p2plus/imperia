in vec3 vertexPosition; in vec4 vertexColor; uniform mat4 mvp; out vec4 c; void main(){ c=vertexColor; gl_Position=mvp*vec4(vertexPosition,1.); }
