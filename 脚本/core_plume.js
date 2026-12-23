// 与 refine_smoke.py 相同的筒口坐标、出口半径、上升高度、风偏、种子和密度。
// 在不透明城市及玻璃之后分层积算消光。每一层都使用当前帧的硬件深度测试。
function makePlume(gl,program) {
  const sources=[
    {base:[-41.719,18.55,43.357], shape:[.867,17.9,11.87,1.373], density:3.69},
    {base:[-86.68,67.74,80.123], shape:[1.33,23.8,16.1,4.788], density:1.776}
  ];
  const layers=72;
  const smoke=program(`
    uniform mat4 camera;
    uniform vec3 eye, rightDir, upDir, forwardDir;
    uniform vec2 slices;
    uniform vec4 bounds[${layers}];
    out vec3 world;
    void main(){
      // 每层只画和烟道外包络相交的部分，按离相机的距离从远到近排列。
      vec4 b=bounds[gl_InstanceID];
      vec2 corner=vec2(gl_VertexID&1,gl_VertexID>>1);
      vec2 xy=mix(b.xy,b.zw,corner);
      float z=slices.x-slices.y*float(gl_InstanceID);
      world=eye+forwardDir*z+rightDir*xy.x+upDir*xy.y;
      gl_Position=camera*vec4(world,1.);
    }`,`
    uniform highp sampler3D field;
    uniform vec3 origin, eye, forwardDir;
    uniform vec4 shape;
    uniform vec2 slices;
    uniform float strength;
    in vec3 world;
    out vec4 outColor;
    // 噪声固定在烟道局部坐标系，转动相机时涡纹不随视平面移动。
    vec4 swirl(vec3 p){
      vec4 a=textureLod(field,p,0.);
      vec4 b=textureLod(field,p.yzx*2.074+.17,0.);
      vec4 c=textureLod(field,p.zxy*4.271+.43,0.);
      return a*.54+b*.295+c*.165;
    }
    void main(){
      vec3 p=world-origin;
      float t=p.z/shape.y;
      if(p.z<-.063 || t>.918) discard;
      vec2 radial=(p.xy-vec2(1.,.31)*shape.z*t*t)/shape.x;
      float rim=1.57+8.1*t;
      if(dot(radial,radial)>rim*rim) discard;
      vec3 q=p/shape.x;
      vec4 flow=swirl((q*.49+shape.w*vec3(9.,4.,12.))/32.);
      vec2 curl=(flow.rg-.5)*(.512+17.1*t);
      float d=length(radial+curl)/(1.13+4.7*t);
      if(d>=1.031) discard;
      float feather=(1.-smoothstep(.14,1.031,d))*
                    (1.-smoothstep(.83,1.,length(radial)/rim));
      float cloud=mix(.136,1.29,smoothstep(.312,.666,flow.b));
      vec4 wisps=textureLod(field,(q*2.31+flow.rgb*2.6+shape.w)/32.,0.);
      float fine=mix(.13,1.139,smoothstep(.31,.676,flow.a*.35+wisps.r*.65));
      float fade=(1.-smoothstep(.021,.918,t))/(1.+5.7*t);
      float ds=slices.y/max(.25,dot(normalize(world-eye),forwardDir));
      float depth=ds*strength*cloud*fine*feather*fade;
      float light=.057*(wisps.g-.5)+.13*(flow.a-.5)+.044*t;
      outColor=vec4(vec3(.814,.821,.833)+light,1.-exp(-depth));
    }`);
  // 四个独立噪声通道共用一块 128 KiB 周期性三维纹理，取样使用硬件三线性插值。
  const voxels=new Uint8Array(32*32*32*4);
  let seed=0x1b45d8c7;
  for(let i=0;i<voxels.length;i++){
    seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;
    voxels[i]=seed>>>24;
  }
  const tex=gl.createTexture(), u=smoke.loc;
  gl.activeTexture(gl.TEXTURE3);
  gl.bindTexture(gl.TEXTURE_3D,tex);
  gl.texImage3D(gl.TEXTURE_3D,0,gl.RGBA8,32,32,32,0,gl.RGBA,gl.UNSIGNED_BYTE,voxels);
  gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.activeTexture(gl.TEXTURE0);
  gl.useProgram(smoke.p);
  gl.uniform1i(u.field,3);
  const dot=(v,w)=>v[0]*w[0]+v[1]*w[1]+v[2]*w[2];
  const boxes=new Float32Array(layers*4);
  // 二次偏移的烟羽以一串相互交叠的球作保守包围。球只限制光栅化面积，不参与着色。
  for(const s of sources){
    const [r,h,d]=s.shape;
    s.balls=[];
    for(let k=0;k<24;k++){
      const a=k*.92/24,b=(k+1)*.92/24,t=(a+b)*.5;
      const padding=Math.hypot(d*(b*b-t*t)*1.048,h*(b-t))+.07;
      s.balls.push({p:[s.base[0]+d*t*t,s.base[1]+.31*d*t*t,s.base[2]+h*t],
                    r:r*(1.57+8.1*b)+padding});
    }
  }
  return function drawPlume(projection,eye){
    const axis=k=>[projection[k],projection[k+4],projection[k+8]];
    const rx=axis(0),uy=axis(1),f=axis(3);
    const sx=1/Math.hypot(...rx),sy=1/Math.hypot(...uy);
    const right=rx.map(v=>v*sx),up=uy.map(v=>v*sy);
    let drawing=false;
    sources.sort((a,b)=>dot(f,b.base)-dot(f,a.base));
    for(const s of sources){
      let near=Infinity,far=0;
      for(const q of s.balls){
        const p=q.p.map((v,i)=>v-eye[i]);
        q.x=dot(right,p);q.y=dot(up,p);q.z=dot(f,p);
        const end=q.z+q.r;
        q.visible=end>0 && Math.abs(q.x)<end*sx+q.r && Math.abs(q.y)<end*sy+q.r;
        if(q.visible){
          near=Math.min(near,q.z-q.r);
          far=Math.max(far,end);
        }
      }
      near=Math.max(0,near);
      if(far<=near)continue;
      // 近距离时限制屏幕填充量，按真实层厚折算密度。
      const maxSlices=near<5?28:layers;
      const n=Math.min(maxSlices,Math.ceil((far-near)/(.31*s.shape[0])));
      const dz=(far-near)/n;
      for(let i=0;i<n;i++){
        const z=far-(i+.5)*dz;
        let x0=z*sx,y0=z*sy,x1=-x0,y1=-y0;
        for(const q of s.balls){
          const d=z-q.z;
          if(!q.visible||Math.abs(d)>=q.r)continue;
          const w=Math.sqrt(q.r*q.r-d*d);
          x0=Math.min(x0,q.x-w);y0=Math.min(y0,q.y-w);
          x1=Math.max(x1,q.x+w);y1=Math.max(y1,q.y+w);
        }
        const j=4*i;
        boxes[j]=x0;boxes[j+1]=y0;
        boxes[j+2]=Math.max(x0,x1);boxes[j+3]=Math.max(y0,y1);
      }
      if(!drawing){
        drawing=true;
        gl.useProgram(smoke.p);
        gl.bindVertexArray(null);
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(false);
        gl.enable(gl.BLEND);
        // 只混合颜色，保留原来的环境遮蔽权重。
        gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);
        gl.uniformMatrix4fv(u.camera,false,projection);
        gl.uniform3fv(u.eye,eye);
        gl.uniform3fv(u.rightDir,right);gl.uniform3fv(u.upDir,up);gl.uniform3fv(u.forwardDir,f);
      }
      gl.uniform3fv(u.origin,s.base);
      gl.uniform4fv(u.shape,s.shape);
      gl.uniform1f(u.strength,s.density*.71);
      gl.uniform2f(u.slices,far-dz*.5,dz);
      gl.uniform4fv(u['bounds[0]'],boxes,0,n*4);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n);
    }
    if(drawing){
      gl.disable(gl.BLEND);
      gl.depthMask(true);
    }
  };
}
