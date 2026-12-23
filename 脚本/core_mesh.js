// 离线精模的顶点和索引都是独立的 gzip 流。只在显存中保留展开后的共享网格。
async function coreMeshes(gl) {
  if(typeof DecompressionStream==='undefined')throw new Error('此浏览器不支持本地场景解压。');
  async function load(source,target,size,delta){
    const parts=[];
    for(let i=0;i<source.length;i+=1048576){
      const block=source.slice(i,i+1048576);
      if(Uint8Array.fromBase64)parts.push(Uint8Array.fromBase64(block));
      else{
        const raw=atob(block),b=new Uint8Array(raw.length);
        for(let k=0;k<b.length;k++)b[k]=raw.charCodeAt(k);
        parts.push(b);
      }
    }
    const stream=new Blob(parts).stream().pipeThrough(new DecompressionStream('gzip'));
    parts.length=0;
    gl.bindBuffer(target,gl.createBuffer());
    gl.bufferData(target,size,gl.STATIC_DRAW);
    if(gl.getError()!==gl.NO_ERROR)throw new Error('显存不足，请在桌面浏览器中查看核心区。');
    // 合并小块；流输出边界可能位于某个索引的中间。
    const bytes=new Uint8Array(2097152),words=new Int32Array(bytes.buffer);
    let used=0,offset=0,last=0;
    function flush(){
      if(!used)return;
      if(offset+used>size||used%4)throw new Error('三维数据长度异常。');
      if(delta)for(let i=0;i<used/4;i++){
        last+=words[i];
        if(last<0||last>=CORE.vertices)throw new Error('索引超出网格范围。');
        words[i]=last;
      }
      gl.bufferSubData(target,offset,bytes,0,used);
      offset+=used;used=0;
    }
    const reader=stream.getReader();
    for(;;){
      const {value,done}=await reader.read();
      if(done)break;
      for(let from=0;from<value.length;){
        const n=Math.min(value.length-from,bytes.length-used);
        bytes.set(value.subarray(from,from+n),used);used+=n;from+=n;
        if(used===bytes.length)flush();
      }
    }
    flush();
    if(offset!==size||gl.getError()!==gl.NO_ERROR)throw new Error('精模缓冲加载失败，请检查显存与文件完整性。');
  }
  const progress=document.getElementById('message');
  if(progress)progress.textContent='正在解压构件与表面…';
  await load(MODEL,gl.ARRAY_BUFFER,CORE.vertices*16,false);
  for(const [loc,n,type,offset] of [[0,3,gl.UNSIGNED_SHORT,0],[1,4,gl.BYTE,8],[2,4,gl.UNSIGNED_BYTE,12]]){
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc,n,type,true,16,offset);
  }
  if(progress)progress.textContent='正在装配 '+VIEWS.length+' 个机位的共享网格…';
  await load(INDICES,gl.ELEMENT_ARRAY_BUFFER,CORE.indices*4,true);
  const groups=[[],[]];
  for(const a of BOUNDS)groups[a[7]].push(a);
  return (pass,glass,planes)=>{
    const u=pass.loc;
    objects:for(const a of groups[glass]){
      if(planes)for(const [x,y,z,w] of planes){
        if(x*a[x>0?4:1]+y*a[y>0?5:2]+z*a[z>0?6:3]+w<-.001)continue objects;
      }
      gl.uniform3f(u.low,a[1],a[2],a[3]);
      gl.uniform3f(u.span,a[4]-a[1],a[5]-a[2],a[6]-a[3]);
      gl.drawElements(gl.TRIANGLES,a[0],gl.UNSIGNED_INT,a[8]*4);
    }
  };
}
