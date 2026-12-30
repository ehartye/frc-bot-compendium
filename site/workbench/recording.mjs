// One selected channel from one isolated recording yields one outcome.
export function csv(text) {
  const lines=text.trim().split(/\r?\n/);
  if (lines.length<2 || lines.length>500001) throw Error('Use a header and 1–500000 samples.');
  const cells=line=>line.split(',').map(x=>x.trim());
  const names=cells(lines.shift());
  if (names.length>128 || names.some(n=>!n || n.includes('"')) || new Set(names).size!==names.length)
    throw Error('Use distinct, unquoted CSV headers.');
  const columns=new Map(names.map(n=>[n,[]]));
  for (const line of lines) {
    const row=cells(line);
    if (row.length!==names.length) throw Error('Every row needs the same number of columns.');
    for (const [i,name] of names.entries()) {
      if (!columns.has(name)) continue;
      const v=row[i];
      if (!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(v) || !Number.isFinite(Number(v)))
        columns.delete(name);
      else columns.get(name).push(Number(v));
    }
  }
  return columns;
}

// WPILOG 1.0, little endian. Entries can end and their IDs can be reused.
// Keep each incarnation separate. File order need not be timestamp order.
export function wpilog(buffer) {
  const view=new DataView(buffer), decoder=new TextDecoder('utf-8',{fatal:true});
  let pos=0,end=buffer.byteLength;
  const check=ok=>{if (!ok) throw Error('Invalid or incomplete WPILOG 1.0 file.');};
  function take(n) {
    const start=pos;
    pos+=n;
    check(pos<=end);
    return start;
  }
  function uint(n) {
    const start=take(n);
    let x=0;
    for (let i=n-1;i>=0;i--) x=x*256+view.getUint8(start+i);
    check(Number.isSafeInteger(x));
    return x;
  }
  const str=(n=uint(4))=>decoder.decode(new Uint8Array(buffer,take(n),n));
  check(str(6)==='WPILOG' && uint(2)===256);
  take(uint(4));
  const active=new Map(), columns=new Map();
  let count=0,serial=0;
  while (pos<buffer.byteLength) {
    const flags=uint(1);
    check(flags<128);
    const id=uint(1+(flags&3)), size=uint(1+((flags>>2)&3)), time=uint(1+(flags>>4));
    end=pos+size;
    check(end<=buffer.byteLength);
    if (!id) {
      const code=uint(1), key=uint(4);
      check(key && code<=2 && active.has(key)===(code!==0));
      if (code===0) {
        const name=str(),type=str();
        str();
        active.set(key,{name:'#'+(++serial)+' '+name,type});
      } else if (code===1) active.delete(key);
      else str();
    } else {
      check(active.has(id));
      const {name,type}=active.get(id);
      if (['double','float','int64'].includes(type)) {
        if (++count>500000) throw Error('Trim the log to 500000 numeric samples.');
        const value=type==='double'?view.getFloat64(take(8),true):
          type==='float'?view.getFloat32(take(4),true):Number(view.getBigInt64(take(8),true));
        if (!columns.has(name)) columns.set(name,[]);
        const list=columns.get(name);
        if (!Number.isFinite(value) || (type==='int64' && !Number.isSafeInteger(value))) columns.set(name,null);
        else list?.push({time,value});
      } else pos=end;
    }
    check(pos===end);
    end=buffer.byteLength;
  }
  for (const [name,list] of columns) {
    if (!list) columns.delete(name);
    else columns.set(name,list.sort((a,b)=>a.time-b.time).map(x=>x.value));
  }
  return columns;
}

export function reduceRun(values,method) {
  if (!values?.length) throw Error('Select a complete numeric channel.');
  if (values.length===1) return {raw:values[0],method:'single',samples:1};
  const raw=method==='delta'?values.at(-1)-values[0]:
    method==='mean'?values.reduce((a,b)=>a+b,0)/values.length:
    values.reduce((a,b)=>Math[method](a,b));
  return {raw,method,samples:values.length};
}
