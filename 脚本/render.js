// 晴日下午五点。所有网格共用一个顶点缓冲，日光深度图只生成一次。
async function setup(canvas) {
  const gl = canvas.getContext('webgl2', {alpha:false, antialias:true, powerPreference:'high-performance'});
  if (!gl) throw new Error('浏览器无法启用 WebGL 2，请开启硬件加速。');
  const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const unit = v => {const d = Math.hypot(...v)||1; return v.map(x=>x/d);};
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const times = (v,s) => v.map(x=>x*s);
  const basis = f => {
    const r = Math.hypot(f[0],f[1]) < 1e-7 ? [1,0,0] : unit(cross(f,[0,0,1]));
    return [r,cross(r,f),f];
  };
  // 以行向量定义各个裁剪平面，转成 WebGL 的列主序。
  function matrix(o,r,u,z,w,dz,dw) {
    return new Float32Array([r[0],u[0],z[0],w[0], r[1],u[1],z[1],w[1],
      r[2],u[2],z[2],w[2], -dot(r,o),-dot(u,o),dz-dot(z,o),dw-dot(w,o)]);
  }
  function program(vs,fs) {
    const p=gl.createProgram();
    for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
      const sh=gl.createShader(type);
      gl.shaderSource(sh,'#version 300 es\nprecision highp float;\n'+src);
      gl.compileShader(sh);
      if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p,sh); gl.deleteShader(sh);
    }
    gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const loc={};
    for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++) {
      const name=gl.getActiveUniform(p,i).name;
      loc[name]=gl.getUniformLocation(p,name);
    }
    return {p,loc};
  }
  const depth=program(`
    layout(location=0) in vec3 pos;
    uniform mat4 light;
    void main(){gl_Position=light*vec4(pos,1.);}
  `,`void main(){}`);
  const sky=program(`
    uniform vec3 zView;
    out float elevation;
    void main(){
      vec2 xy=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
      elevation=dot(vec3(xy,1.),zView);
      gl_Position=vec4(xy,1.,1.);
    }
  `,`
    in float elevation;
    out vec4 outColor;
    void main(){
      float t=pow(clamp(elevation,0.,1.),.64);
      outColor=vec4(mix(vec3(.57,.765,.947),vec3(.095,.31,.647),t),1.);
    }
  `);
  const city=program(`
    layout(location=0) in vec3 pos;
    layout(location=1) in vec3 normal;
    layout(location=2) in vec4 rgba;
    uniform mat4 camera;
    out vec3 worldPos, nrm;
    out vec4 paint;
    void main() {
      worldPos=pos; nrm=normal; paint=rgba;
      gl_Position=camera*vec4(pos,1.);
    }
  `,`
    precision highp sampler2DShadow;
    in vec3 worldPos, nrm;
    in vec4 paint;
    uniform mat4 light;
    uniform vec3 eye, sun;
    uniform sampler2DShadow shadowMap;
    uniform vec2 texel;
    out vec4 outColor;
    // 比较采样器自带双线性过滤，四次交错采样柔化投影边缘。
    float visibility(vec3 n,float lambert){
      vec3 shifted=worldPos+n*texel.y*(.30+1.20*(1.-lambert));
      vec3 p=(light*vec4(shifted,1.)).xyz*.5+.5;
      if(any(lessThan(p,vec3(0.))) || any(greaterThan(p,vec3(1.)))) return 1.;
      p.z-=.000025;
      vec2 s=texel.x*vec2(.76,.39);
      return .25*(texture(shadowMap,p+vec3(s,0.)) + texture(shadowMap,p-vec3(s,0.))
          +texture(shadowMap,p+vec3(-s.y,s.x,0.))+texture(shadowMap,p+vec3(s.y,-s.x,0.)));
    }
    void main(){
      vec3 fallback=cross(dFdx(worldPos),dFdy(worldPos));
      vec3 n=normalize(dot(nrm,nrm)>.01?nrm:fallback);
      vec3 v=normalize(eye-worldPos);
      if(dot(n,v)<0.) n=-n;
      float h=smoothstep(-4.,49.,worldPos.z);
      float skyWeight=n.z*.5+.5;
      vec3 ambient=mix(vec3(.285,.248,.222),vec3(.54,.69,.90),skyWeight)*mix(.70,1.,h);
      ambient*=1.+.10*n.y-.06*n.x;
      float incidence=max(dot(n,sun),0.);
      float shade=incidence>.001?visibility(n,incidence):0.;
      vec3 direct=vec3(1.34,1.055,.737)*incidence*shade;
      vec3 reflectance=pow(max(paint.rgb,vec3(0.)),vec3(2.2));
      vec3 color=reflectance*(ambient+direct+paint.a*7.96875);
      // 保留乳白墙面受光时的色阶，避免高光整片截白。
      vec3 over=max(color-vec3(.66),vec3(0.));
      color=min(color,vec3(.66))+.34*over/(over+.34);
      outColor=vec4(pow(max(color,vec3(0.)),vec3(1./2.2)),1.);
    }
  `);
  async function upload(){
    if(typeof DecompressionStream==='undefined') throw new Error('此浏览器不支持本地场景解压。');
    const chunks=[];
    for(let i=0;i<MODEL.length;i+=1048576){
      const part=MODEL.slice(i,i+1048576);
      if(Uint8Array.fromBase64) chunks.push(Uint8Array.fromBase64(part));
      else {
        const s=atob(part), b=new Uint8Array(s.length);
        for(let j=0;j<s.length;j++) b[j]=s.charCodeAt(j);
        chunks.push(b);
      }
    }
    const stream=new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'));
    chunks.length=0;
    const data=await new Response(stream).arrayBuffer();
    if(!data.byteLength || data.byteLength%60) throw new Error('模型顶点数据不完整。');
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
    if(gl.getError()!==gl.NO_ERROR) throw new Error('显存不足，无法加载街区。');
    return data.byteLength/20;
  }
  const count=await upload();
  const vao=gl.createVertexArray();
  gl.bindVertexArray(vao);
  for(const [idx,num,type,norm,off] of [[0,3,gl.FLOAT,false,0],[1,3,gl.BYTE,true,12],[2,4,gl.UNSIGNED_BYTE,true,16]]){
    gl.enableVertexAttribArray(idx);
    gl.vertexAttribPointer(idx,num,type,norm,20,off);
  }
  const compact=matchMedia('(pointer: coarse)').matches;
  const sun=unit([-.55,-.78,.52]);
  const center=[0,9.5,45];
  const axes=basis(times(sun,-1));
  const extent=axes.map(v=>dot(v.map(Math.abs),[95,62.5,45])+2);
  const light=matrix(center,...axes.map((v,i)=>times(v,1/extent[i])),[0,0,0],0,1);
  const fb=gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
  gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
  let size=Math.min(compact?2048:4096,gl.getParameter(gl.MAX_TEXTURE_SIZE));
  let tex;
  for(;size>=512;size=Math.floor(size/2)){
    tex=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,tex);
    gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size);
    for(const [param,value] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
      [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],
      [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])
      gl.texParameteri(gl.TEXTURE_2D,param,value);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex,0);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE) break;
    gl.deleteTexture(tex);
  }
  if(size<512) throw new Error('无法分配日照深度纹理。');
  gl.viewport(0,0,size,size);
  gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
  gl.clear(gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.POLYGON_OFFSET_FILL);
  gl.polygonOffset(1.15,2.);
  gl.useProgram(depth.p);
  gl.uniformMatrix4fv(depth.loc.light,false,light);
  gl.drawArrays(gl.TRIANGLES,0,count);
  gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  gl.deleteFramebuffer(fb); gl.deleteProgram(depth.p);
  gl.useProgram(city.p);
  gl.uniformMatrix4fv(city.loc.light,false,light);
  gl.uniform3fv(city.loc.sun,sun);
  gl.uniform2f(city.loc.texel,1/size,2*Math.max(extent[0],extent[1])/size);
  gl.uniform1i(city.loc.shadowMap,0);
  return function draw(eye,target,fov) {
    const ratio=Math.min(window.devicePixelRatio||1,compact?1.15:1.5);
    const w=Math.max(1,Math.round(canvas.clientWidth*ratio)),h=Math.max(1,Math.round(canvas.clientHeight*ratio));
    if(canvas.width!==w) canvas.width=w;
    if(canvas.height!==h) canvas.height=h;
    const f=unit([target[0]-eye[0],target[1]-eye[1],target[2]-eye[2]]);
    const [r,u]=basis(f);
    const y=Math.tan(fov*Math.PI/360), x=y*w/h;
    const near=.12, far=900;
    const projection=matrix(eye,times(r,1/x),times(u,1/y),times(f,(far+near)/(far-near)),f,
                            -2*far*near/(far-near),0);
    gl.viewport(0,0,w,h);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.DEPTH_TEST);
    gl.bindVertexArray(null);
    gl.useProgram(sky.p);
    gl.uniform3f(sky.loc.zView,r[2]*x,u[2]*y,f[2]);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.enable(gl.DEPTH_TEST);
    gl.bindVertexArray(vao);
    gl.useProgram(city.p);
    gl.uniformMatrix4fv(city.loc.camera,false,projection);
    gl.uniform3fv(city.loc.eye,eye);
    gl.drawArrays(gl.TRIANGLES,0,count);
  };
}
