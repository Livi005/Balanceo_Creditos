/* Simulation engine: equivalent selection and scores to escritorio/motor.py. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.Motor=api;})(globalThis,()=>{
  const sum=xs=>xs.reduce((a,b)=>a+b,0), clone=x=>JSON.parse(JSON.stringify(x));
  const assert=(ok,msg)=>{if(!ok)throw new Error(msg)};
  const text=x=>typeof x==='string'&&x.trim().length>0&&x.length<=120;
  const number=(x,min=0,max=100000)=>typeof x==='number'&&Number.isFinite(x)&&x>=min&&x<=max;
  const integer=(x,min,max)=>Number.isSafeInteger(x)&&x>=min&&x<=max;
  function validate(c){
    assert(c&&text(c.nombre),'Introduce el nombre de la asignatura (hasta 120 caracteres).');
    assert(Array.isArray(c.actividades)&&c.actividades.length>=1&&c.actividades.length<=200,'Se requieren entre 1 y 200 actividades.');
    assert(Array.isArray(c.perfiles)&&c.perfiles.length>=1&&c.perfiles.length<=30,'Se requieren entre 1 y 30 perfiles.');
    const ids=new Set(),names=new Set();
    for(const a of c.actividades){
      assert(a&&text(a.id)&&text(a.nombre)&&text(a.categoria)&&!ids.has(a.id),'Actividad: nombre, categoría e identificador único obligatorios.');ids.add(a.id);
      assert(number(a.horas,0.000001)&&number(a.peso,0,1),'Actividad '+a.nombre+': esfuerzo positivo y peso entre 0 y 1.');
      assert(integer(a.minimo,0,100000)&&integer(a.maximo,a.minimo,100000)&&integer(a.creditos,a.minimo,a.maximo),'Actividad '+a.nombre+': mínimo ≤ créditos ≤ máximo (enteros).');
      assert(typeof a.saciedad==='boolean','Saciedad debe ser verdadera o falsa.');
    }
    for(const p of c.perfiles){
      assert(p&&text(p.nombre)&&!names.has(p.nombre),'Los perfiles deben tener nombres únicos.');names.add(p.nombre);
      assert([p.alpha,p.beta,p.gamma,p.tiempo].every(v=>number(v)),'Los parámetros del perfil deben ser números no negativos.');
    }
    if(c.presupuesto!=null)assert(integer(c.presupuesto,sum(c.actividades.map(a=>a.minimo)),sum(c.actividades.map(a=>a.maximo))),'El presupuesto debe estar entre la suma de mínimos y la suma de máximos.');
    return c;
  }
  const base=c=>Object.fromEntries(c.actividades.map(a=>[a.id,a.creditos]));
  function creditsValid(c,v){assert(v&&Object.keys(v).length===c.actividades.length&&c.actividades.every(a=>Object.hasOwn(v,a.id)&&integer(v[a.id],a.minimo,a.maximo)),'Distribución de créditos inválida.');}
  function simulate(c,p,v){
    const pool=c.actividades.slice(), selection=[];let horas=0,prev=0,valor=0,creditos=0;
    while(pool.length){let bi=-1,best=0;for(let i=0;i<pool.length;i++){const a=pool[i];if(horas+a.horas>p.tiempo+1e-9)continue;const score=p.alpha*v[a.id]/a.horas-p.beta*a.horas-(a.saciedad?p.gamma*prev:0);if(score>best){best=score;bi=i}}
      if(bi<0)break;const a=pool.splice(bi,1)[0];horas+=a.horas;prev+=Number(a.saciedad);valor+=a.peso;creditos+=v[a.id];selection.push(a.id);
    }
    const selected=new Set(selection),cats=Object.fromEntries([...new Set(c.actividades.map(a=>a.categoria))].sort().map(cat=>[cat,c.actividades.filter(a=>a.categoria===cat&&selected.has(a.id)).length]));
    return {perfil:p.nombre,seleccion:selection,horas,creditos,valor,actividades:selection.length,saciedad:prev,categorias:cats};
  }
  function gini(xs){const s=xs.slice().sort((a,b)=>a-b),t=sum(s);return t?sum(s.map((v,i)=>(2*(i+1)-s.length-1)*v))/(s.length*t):0;}
  function evalRaw(c,v){const perfiles=c.perfiles.map(p=>simulate(c,p,v));return {perfiles,valor:sum(perfiles.map(p=>p.valor)),creditos:sum(perfiles.map(p=>p.creditos)),actividades:sum(perfiles.map(p=>p.actividades)),saciedad:sum(perfiles.map(p=>p.saciedad)),gini:gini(perfiles.map(p=>p.creditos)),min_valor:Math.min(...perfiles.map(p=>p.valor))};}
  function evaluate(c,v=base(c)){validate(c);creditsValid(c,v);return evalRaw(c,v);}
  function score(r,obj){if(obj==='Equidad')return[r.min_valor,-r.gini,r.valor,-r.saciedad,-r.creditos];if(obj==='Participación')return[r.actividades,r.valor,-r.gini,-r.saciedad,-r.creditos];assert(obj==='Valor educativo','Objetivo inválido.');return[r.valor,r.min_valor,-r.gini,-r.saciedad,-r.creditos];}
  function better(a,b){for(let i=0;i<a.length;i++){if(a[i]>b[i]+1e-10)return true;if(a[i]<b[i]-1e-10)return false;}return false}
  function rng(seed){let x=seed>>>0;return()=>{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
  function shuffle(a,r){for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a;}
  function candidate(c,r){
    if(c.presupuesto==null)return Object.fromEntries(c.actividades.map(a=>[a.id,a.minimo+Math.floor(r()*(a.maximo-a.minimo+1))]));
    const a=shuffle(c.actividades.slice(),r),v=Object.fromEntries(a.map(x=>[x.id,x.minimo]));let rem=c.presupuesto-sum(a.map(x=>x.minimo)),cap=sum(a.map(x=>x.maximo-x.minimo));
    for(const x of a){let space=x.maximo-x.minimo;cap-=space;const lo=Math.max(0,rem-cap),hi=Math.min(rem,space),n=lo+Math.floor(r()*(hi-lo+1));v[x.id]+=n;rem-=n;}
    return v;
  }
  function search(c,n,seed,obj){
    validate(c);assert(integer(n,1,100000),'Iteraciones entre 1 y 100000.');assert(integer(seed,0,4294967295),'Semilla entera entre 0 y 4294967295.');
    c=clone(c);const r=rng(seed),baseline=base(c);let best=c.presupuesto==null||sum(Object.values(baseline))===c.presupuesto?baseline:candidate(c,r),res=evalRaw(c,best),points=score(res,obj),done=0;
    return {step(){if(done>=n)return;const v=candidate(c,r),out=evalRaw(c,v),s=score(out,obj);if(better(s,points)){best=v;res=out;points=s;}done++;},get done(){return done;},result(){return {credits:clone(best),result:clone(res),iterations:done,seed,objective:obj};}};
  }
  function importCourse(x){assert(x&&[1,2].includes(x.version),'Formato de escenario no compatible.');const c={version:2,nombre:x.nombre,actividades:x.actividades,perfiles:x.perfiles,presupuesto:x.presupuesto??null};return validate(c);}
  return {sum,clone,validate,base,evaluate,simulate,gini,score,better,candidate,search,importCourse};
});
