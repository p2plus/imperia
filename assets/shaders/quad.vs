in vec3 vertexPosition; in vec2 vertexTexCoord; in vec4 vertexColor; uniform mat4 mvp; out vec2 uv; void main(){ uv=vertexTexCoord; gl_Position=mvp*vec4(vertexPosition,1.); }
