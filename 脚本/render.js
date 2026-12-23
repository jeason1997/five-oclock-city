// 晴日下午五点。所有网格共用一个顶点缓冲，日光深度图只生成一次。
async function setup(canvas) {
  const gl = canvas.getContext('webgl2', {alpha:false, antialias:false, powerPreference:'high-performance'});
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
  const detailed=typeof CORE!=='undefined';
  // 精模坐标是构件包围盒内的归一化坐标，布局版沿用世界坐标。
  const position=detailed?
    'layout(location=0) in vec3 local; uniform vec3 low,span; vec3 world(){return low+local*span;}':
    'layout(location=0) in vec3 local; vec3 world(){return local;}';
  const depth=program(`
    ${position}
    uniform mat4 light;
    void main(){gl_Position=light*vec4(world(),1.);}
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
      outColor=vec4(mix(vec3(.57,.765,.947),vec3(.095,.31,.647),t),0.);
    }
  `);
  // 玻璃薄片有轻微天光反射。正面可看清屋内，侧看时反射随掠射角增强。
  const panes=program(`
    ${position}
    layout(location=1) in vec3 normal;
    uniform mat4 camera;
    out vec3 at,axis;
    void main(){at=world();axis=normal;gl_Position=camera*vec4(at,1.);}
  `,`
    in vec3 at,axis;
    uniform vec3 eye;
    out vec4 outColor;
    void main(){
      vec3 v=normalize(eye-at),n=normalize(dot(axis,axis)>.01?axis:cross(dFdx(at),dFdy(at)));
      float facing=abs(dot(v,n));
      vec3 refl=reflect(-v,n);
      float sky=smoothstep(-.35,.65,refl.z);
      vec3 c=mix(vec3(.19,.28,.29),vec3(.75,.86,.91),sky);
      ${detailed?`
      c=mix(vec3(.067,.122,.136),vec3(.43,.54,.57),sky);
      outColor=vec4(c,.29+.38*pow(max(1.-facing,0.),3.));
      `:'outColor=vec4(c,.082+.42*pow(max(1.-facing,0.),3.));'}
    }
  `);
  const city=program(`
    ${position}
    layout(location=1) in vec4 normal;
    flat out float surface;
    layout(location=2) in vec4 rgba;
    uniform mat4 camera;
    out vec3 worldPos, nrm;
    out vec4 paint;
    void main() {
      worldPos=world(); nrm=normal.xyz; paint=rgba;
      surface=${detailed?'normal.w':'0.'};
      gl_Position=camera*vec4(worldPos,1.);
    }
  `,`
    precision highp sampler2DShadow;
    in vec3 worldPos, nrm;
    in vec4 paint;
    flat in float surface;
    uniform mat4 light;
    uniform vec3 eye, sun;
    // 每盏室内灯用三个向量描述。按房间净空限制补光，避免照穿楼板或相邻墙。
    uniform vec4 rooms[36];
    uniform int litCount;
    vec3 windowLight(vec3 p,vec3 n) {
      vec3 sum=vec3(0.);
      for(int i=0;i<litCount;i+=3) {
        vec4 lo=rooms[i+1],hi=rooms[i+2];
        if(any(lessThan(p,lo.xyz-.015))||any(greaterThan(p,hi.xyz+.015)))continue;
        vec4 lamp=rooms[i];
        vec3 off=lamp.xyz-p;
        float d2=max(dot(off,off),.002);
        float facing=max(dot(off,n)*inversesqrt(d2),0.);
        float falloff=(.06+facing)*smoothstep(-.42,.68,off.z)/(.44+lo.w*lo.w+d2);
        vec3 tint=lamp.w>0.?vec3(1.,.65,.32):vec3(.80,.95,1.);
        sum+=tint*(falloff*abs(lamp.w)*.053);
      }
      return sum;
    }
    uniform sampler2DShadow shadowMap;
    uniform vec2 texel;
    out vec4 outColor;
    // 比较采样器自带双线性过滤，四次交错采样柔化投影边缘。
    float visibility(vec3 n,float lambert){
      vec3 shifted=worldPos+n*texel.y*(.30+1.20*(1.-lambert));
      vec3 p=(light*vec4(shifted,1.)).xyz*.5+.5;
      float rim=smoothstep(.44,.498,max(abs(p.x-.5),abs(p.y-.5)));
      if(rim>=1.) return .34;
      p.z-=.000025;
      vec2 s=texel.x*vec2(.76,.39);
      float lit=.25*(texture(shadowMap,p+vec3(s,0.)) + texture(shadowMap,p-vec3(s,0.))
          +texture(shadowMap,p+vec3(-s.y,s.x,0.))+texture(shadowMap,p+vec3(s.y,-s.x,0.)));
      ${detailed?`
      vec2 ring=s*2.38;
      float wash=.25*(texture(shadowMap,p+vec3(ring,0.))+texture(shadowMap,p-vec3(ring,0.))
          +texture(shadowMap,p+vec3(-ring.y,ring.x,0.))+texture(shadowMap,p+vec3(ring.y,-ring.x,0.)));
      lit=mix(lit,wash,.42);
      `:''}
      return mix(lit,.34,rim);
    }
    // 两层固定在世界坐标的褪色与水渍，远离观察点时压低高频成分。
    float mottling(vec3 p){
      vec3 f=fract(p); f=f*f*(3.-2.*f);
      vec3 q=floor(p);
      vec4 h=vec4(dot(q,vec3(1.,59.,113.)))+vec4(0.,1.,59.,60.);
      vec4 a=fract(h*.1031),b=fract((h+113.)*.1031);
      a*=a+33.33;b*=b+33.33;
      vec4 t=mix(fract(a*(a+a)),fract(b*(b+b)),f.z);
      vec2 s=mix(t.xz,t.yw,f.x);
      return mix(s.x,s.y,f.y)-.5;
    }
    void main(){
      vec3 fallback=cross(dFdx(worldPos),dFdy(worldPos));
      vec3 n=normalize(dot(nrm,nrm)>.01?nrm:fallback);
      vec3 v=normalize(eye-worldPos);
      if(dot(n,v)<0.) n=-n;
      float low=smoothstep(-106.,14.,worldPos.z);
      float h=smoothstep(-10.,89.,worldPos.z);
      float skyWeight=n.z*.5+.5;
      vec3 ambient=mix(vec3(.19,.169,.158),vec3(.49,.655,.90),skyWeight);
      ambient*=vec3(.90,.96,1.)*(.16+.57*low+.27*h)*(1.+.13*n.y-.083*n.x);
      float incidence=max(dot(n,sun),0.);
      float shade=incidence>.001?visibility(n,incidence):0.;
      vec3 direct=vec3(1.48,1.134,.758)*incidence*shade*mix(.09,1.,low);
      vec3 reflectance=pow(max(paint.rgb,vec3(0.)),vec3(2.2));
      float fine=1.-smoothstep(.21,.85,length(fwidth(worldPos)));
      float patina=.245*mottling(worldPos*vec3(.33,.33,.19))
                  +.205*fine*mottling(worldPos*vec3(2.4,2.4,.57));
      // 近距离保留细颗粒，远处的窗面避免闪烁。
      float detail=1.-smoothstep(.012,.094,length(fwidth(worldPos)));
      if(detail>.001)patina+=detail*(.115*mottling(worldPos*13.)+.19*mottling(worldPos*52.));
      vec3 local=vec3(0.);
      if(litCount>0) local=windowLight(worldPos,n)*(1.-smoothstep(17.,22.,distance(eye,worldPos)));
      vec3 color=reflectance*((ambient+direct+local)*(1.+patina)+paint.a*7.96875);
      // 保留乳白墙面受光时的色阶，避免高光整片截白。
      ${detailed?`
      float dark=1.-smoothstep(.1,.89,abs(n.z));
      float grey=dot(reflectance,vec3(.24,.66,.1));
      reflectance=mix(reflectance,vec3(grey),.19);
      color=reflectance*((ambient*vec3(.92,.975,.925)+direct*.71+local)*(1.+patina*.68)+paint.a*5.6);
      float dirt=mottling(worldPos*vec3(10.,10.,.54));
      float pits=mottling(worldPos*vec3(61.,61.,27.));
      float porous=1.-smoothstep(.01,.19,abs(surface-.472));
      float steel=1.-smoothstep(.01,.19,abs(surface-.236));
      float stone=smoothstep(.80,.90,surface);
      float tile=smoothstep(.56,.69,surface)*(1.-stone);
      float grain=clamp((.24-dirt)*.42,.0,.34)*(1.-abs(n.z));
      color*=vec3(1.065,1.046,1.002)*(1.-grain*(.26+.74*porous));
      color+=reflectance*vec3(.135,.106,.084)*(1.-shade*.6);
      vec3 micro=normalize(n+vec3(pits,dirt,pits-dirt)*(.047*detail));
      float spec=pow(max(dot(micro,normalize(sun+v)),0.),mix(12.,59.,steel+tile));
      color+=(.016+steel*.24+tile*.095)*vec3(1.,.88,.67)*shade*spec;
      color+=vec3(.058,.082,.099)*pow(1.-max(dot(n,v),0.),3.)*(steel+.6*tile);
      float water=mottling(worldPos*vec3(4.,4.,.22))*.16+mottling(worldPos*vec3(21.,21.,.91))*.085;
      color*=1.+pits*detail*(.04+.075*porous)+water*porous*dark;
      // 造像为砂岩，保留石粒与朝上的漫反射，避开楼体雨水竖纹。
      color*=1.+stone*(.15*mottling(worldPos*1.62)+.092*pits*fine+.19*n.z+.027);
      `:''}
      vec3 over=max(color-vec3(.66),vec3(0.));
      color=min(color,vec3(.66))+.34*over/(over+.34);
      float amount=mix(1.,.48,incidence*shade)*(1.-smoothstep(0.,.075,paint.a));
      vec3 rgb=pow(max(color,vec3(0.)),vec3(1./2.2));
      ${detailed?`
      float mist=1.-exp(-.00245*max(0.,length(eye-worldPos)-13.));
      rgb=mix(rgb,vec3(.719,.766,.791),mist);
      amount*=1.19*(1.-mist);
      `:''}
      outColor=vec4(rgb,amount);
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
    // 边解压边写入顶点缓冲，手机无需额外保留整个解压后的城市副本。
    const bytes=BOUNDS.reduce((s,a)=>s+a[0]*20,0);
    if(!bytes || bytes%60) throw new Error('模型顶点数据不完整。');
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW);
    const reader=stream.getReader();
    let offset=0;
    for(;;){
      const {value,done}=await reader.read();
      if(done)break;
      if(offset+value.byteLength>bytes)throw new Error('模型几何数据超出预计大小。');
      gl.bufferSubData(gl.ARRAY_BUFFER,offset,value);
      offset+=value.byteLength;
    }
    if(offset!==bytes)throw new Error('模型顶点数据不完整。');
    if(gl.getError()!==gl.NO_ERROR) throw new Error('显存不足，无法加载街区。');
    return bytes/20;
  }
  const count=detailed?0:await upload();
  const glassCount=BOUNDS.reduce((n,b)=>n+(b[7]?b[0]:0),0);
  const vao=gl.createVertexArray();
  gl.bindVertexArray(vao);
  const drawCore=detailed?await coreMeshes(gl):null;
  const drawPlume=detailed?makePlume(gl,program):null;
  if(!detailed)for(const [idx,num,type,norm,off] of [[0,3,gl.FLOAT,false,0],[1,3,gl.BYTE,true,12],[2,4,gl.UNSIGNED_BYTE,true,16]]){
    gl.enableVertexAttribArray(idx);
    gl.vertexAttribPointer(idx,num,type,norm,20,off);
  }
  const compact=matchMedia('(pointer: coarse)').matches;
  const sun=unit([-.27,-.846,.68]);
  const center=detailed?[0,0,23]:[0,-32,161];
  const axes=basis(times(sun,-1));
  // 深度轴包含外围高层的遮挡，投影面兼顾上层建筑和南外环。
  const extent=detailed?[130,122,620]:axes.map((v,i)=>dot(v.map(Math.abs),[192,207,285])+3);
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
  if(drawCore)drawCore(depth,0,null);
  else gl.drawArrays(gl.TRIANGLES,0,count-glassCount);
  gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  gl.deleteFramebuffer(fb); gl.deleteProgram(depth.p);
  gl.useProgram(city.p);
  gl.uniformMatrix4fv(city.loc.light,false,light);
  gl.uniform3fv(city.loc.sun,sun);
  gl.uniform2f(city.loc.texel,1/size,2*Math.max(extent[0],extent[1])/size);
  gl.uniform1i(city.loc.shadowMap,0);
  // 一次场景绘制保留颜色、受遮蔽权重与深度。只在视口变化时重建附件。
  const composite=program(`
    void main(){
      vec2 xy=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
      gl_Position=vec4(xy,0.,1.);
    }`,`
    uniform highp sampler2D imageMap;
    uniform highp sampler2D rangeMap;
    uniform vec2 viewport, planes;
    uniform float pixelScale;
    out vec4 outColor;
    vec3 pointAt(vec2 pixel){
      float d=texture(rangeMap,pixel/viewport).r;
      float z=planes.x/(1.-d*(1.-planes.x/planes.y));
      return vec3((pixel-viewport*.5)*pixelScale,1.)*z;
    }
    // 避开轮廓两侧的深度跳变，以同一墙面上相邻点的差分重建法线。
    vec3 slope(vec2 pixel,vec3 p,vec2 stepXY){
      vec3 a=pointAt(pixel+stepXY)-p,b=p-pointAt(pixel-stepXY);
      return abs(a.z)<abs(b.z)?a:b;
    }
    float occlusion(vec2 pixel){
      vec3 p=pointAt(pixel);
      if(p.z>planes.y*.98)return 0.;
      vec3 dx=slope(pixel,p,vec2(1.,0.));
      vec3 dy=slope(pixel,p,vec2(0.,1.));
      vec3 normal=cross(dy,dx);
      float scale=pixelScale*p.z;
      float jump=max(abs(dx.z),abs(dy.z));
      if(jump>scale*9.||dot(normal,normal)<1e-21)return 0.;
      normal=normalize(normal);
      float radius=min(4.6,scale*${detailed?'50.':'31.'});
      float reach=radius/scale;
      if(reach<1.5)return 0.;
      float occ=0.;
      // 确定性的螺旋采样，不随镜头抖动。权重由真实空间距离决定。
      vec2 axis=vec2(.894427,.447214);
      const int taps=${compact?8:14};
      for(int i=0;i<taps;i++){
        float u=(float(i)+.5)/float(taps);
        vec2 samplePx=pixel+round(axis*(1.+u*u*(reach-1.)));
        axis=mat2(-.737369,.675490,-.675490,-.737369)*axis;
        if(any(lessThan(samplePx,vec2(0.)))||any(greaterThan(samplePx,viewport)))continue;
        vec3 ray=pointAt(samplePx)-p;
        float d2=max(1e-8,dot(ray,ray));
        float facing=(dot(normal,ray)-.055*scale)*inversesqrt(d2);
        occ+=max(facing-.075,0.)*max(1.-d2/(radius*radius),0.);
      }
      return min(.39,occ*(1.62/float(taps)));
    }
    float luma(vec3 c){return dot(c,vec3(.25,.62,.13));}
    void main(){
      vec2 pixel=gl_FragCoord.xy,uv=pixel/viewport,unitPx=1./viewport;
      vec4 center=texture(imageMap,uv);
      vec3 color=center.rgb;
      // 高反差边缘仅沿切线短距离过滤，保留招牌与细小窗格。
      float l=luma(texture(imageMap,uv-vec2(unitPx.x,0.)).rgb);
      float r=luma(texture(imageMap,uv+vec2(unitPx.x,0.)).rgb);
      float b=luma(texture(imageMap,uv-vec2(0.,unitPx.y)).rgb);
      float t=luma(texture(imageMap,uv+vec2(0.,unitPx.y)).rgb);
      vec2 tangent=vec2(b-t,r-l);
      float contrast=length(tangent);
      if(contrast>.062){
        vec2 stride=unitPx*tangent*(.70/contrast);
        vec3 smoothColor=(texture(imageMap,uv+stride).rgb+texture(imageMap,uv-stride).rgb)*.5;
        color=mix(color,smoothColor,.77*smoothstep(.062,.24,contrast));
      }
      if(center.a>.01)color*=1.-occlusion(pixel)*center.a*vec3(1.,.965,.89);
      outColor=vec4(color,1.);
    }`);
  gl.useProgram(composite.p);
  gl.uniform1i(composite.loc.imageMap,1);
  gl.uniform1i(composite.loc.rangeMap,2);
  let frame=null, colorTex, depthTex, oldW=0,oldH=0;
  function allocate(w,h){
    if(w===oldW&&h===oldH)return;
    if(frame){
      gl.deleteTexture(colorTex);gl.deleteTexture(depthTex);gl.deleteFramebuffer(frame);
    }
    oldW=w;oldH=h;
    frame=gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
    function attach(slot,format,dest,filter){
      const texture=gl.createTexture();
      gl.activeTexture(gl.TEXTURE0+slot);
      gl.bindTexture(gl.TEXTURE_2D,texture);
      gl.texStorage2D(gl.TEXTURE_2D,1,format,w,h);
      for(const [param,value] of [[gl.TEXTURE_MIN_FILTER,filter],[gl.TEXTURE_MAG_FILTER,filter],
        [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])
        gl.texParameteri(gl.TEXTURE_2D,param,value);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,dest,gl.TEXTURE_2D,texture,0);
      return texture;
    }
    colorTex=attach(1,gl.RGBA8,gl.COLOR_ATTACHMENT0,gl.LINEAR);
    depthTex=attach(2,gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT,gl.NEAREST);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){
      gl.deleteTexture(colorTex);gl.deleteTexture(depthTex);gl.deleteFramebuffer(frame);
      frame=null;
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.activeTexture(gl.TEXTURE0);
  }
  return function draw(eye,target,fov,moving=false) {
    // 精修版静止时在更高分辨率下求光照，缩回屏幕像素以抑制细线闪烁。
    const budget=detailed?(moving?1550000:compact?1720000:6240000):(compact?1080000:2520000);
    const desired=detailed?(moving?1:compact?1.65:2):Math.min(window.devicePixelRatio||1,compact?1.15:1.5);
    const ratio=Math.min(desired,Math.sqrt(budget/Math.max(1,canvas.clientWidth*canvas.clientHeight)));
    const w=Math.max(1,Math.round(canvas.clientWidth*ratio)),h=Math.max(1,Math.round(canvas.clientHeight*ratio));
    if(canvas.width!==w) canvas.width=w;
    if(canvas.height!==h) canvas.height=h;
    const f=unit([target[0]-eye[0],target[1]-eye[1],target[2]-eye[2]]);
    const [r,u]=basis(f);
    const y=Math.tan(fov*Math.PI/360), x=y*w/h;
    // 鸟瞰时让近裁面随距离外移，减少窗格与外墙重叠造成的闪烁。
    const margin=Math.max(0,Math.abs(eye[0])-177,Math.abs(eye[1])-223,eye[2]-446,-eye[2]-110);
    const near=(detailed ? .085 : .16)+Math.min(14,margin*.24),far=Math.max(1560,margin+990);
    const projection=matrix(eye,times(r,1/x),times(u,1/y),times(f,(far+near)/(far-near)),f,
                            -2*far*near/(far-near),0);
    allocate(w,h);
    gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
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
    // 从窗外接近时逐渐补入灯光，餐厅、住宅和商铺使用与 Blender 相同的灯位。
    const nearest=[];
    for(const lamp of LAMPS){
      const d=Math.hypot(eye[0]-lamp[0],eye[1]-lamp[1],eye[2]-lamp[2]);
      if(d<18)nearest.push([d,lamp]);
    }
    nearest.sort((a,b)=>a[0]-b[0]);
    const roomData=[];
    for(const [d,lamp] of nearest.slice(0,12)){
      roomData.push(...lamp);
      roomData[roomData.length-9]*=Math.min(1,(18-d)/6);
    }
    gl.uniform1i(city.loc.litCount,roomData.length/4);
    if(roomData.length) gl.uniform4fv(city.loc['rooms[0]'],roomData);
    // 按每个建筑的包围盒筛选，连续可见对象合并为一次绘制。
    const planes=[];
    for(let i=0;i<3;i++)for(const sign of [-1,1]){
      planes.push([0,4,8,12].map(j=>projection[j+3]+sign*projection[i+j]));
    }
    let cursor=0, begin=-1;
    if(drawCore)drawCore(city,0,planes);
    else for(const a of BOUNDS){
      if(a[7])break;
      let visible=true;
      for(const [nx,ny,nz,d] of planes){
        if(nx*a[nx>0?4:1]+ny*a[ny>0?5:2]+nz*a[nz>0?6:3]+d<0){visible=false;break}
      }
      if(visible&&begin<0)begin=cursor;
      if(!visible&&begin>=0){gl.drawArrays(gl.TRIANGLES,begin,cursor-begin);begin=-1}
      cursor+=a[0];
    }
    if(begin>=0)gl.drawArrays(gl.TRIANGLES,begin,cursor-begin);
    if(glassCount){
      gl.useProgram(panes.p);
      gl.uniformMatrix4fv(panes.loc.camera,false,projection);
      gl.uniform3fv(panes.loc.eye,eye);
      gl.depthMask(false);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);
      if(drawCore)drawCore(panes,1,planes);
      else gl.drawArrays(gl.TRIANGLES,count-glassCount,glassCount);
      gl.disable(gl.BLEND);
      gl.depthMask(true);
    }
    if(drawPlume)drawPlume(projection,eye);
    if(frame){
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      gl.disable(gl.DEPTH_TEST);
      gl.bindVertexArray(null);
      gl.useProgram(composite.p);
      gl.uniform2f(composite.loc.viewport,w,h);
      gl.uniform2f(composite.loc.planes,near,far);
      gl.uniform1f(composite.loc.pixelScale,2*y/h);
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
  };
}
