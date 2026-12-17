const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function toast(m,err){const t=$('#toast');t.textContent=m;t.classList.toggle('err',!!err);t.classList.add('show');setTimeout(()=>t.classList.remove('show'),3500)}
$('#theme').onclick=()=>{const n=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=n;try{localStorage.setItem('theme',n)}catch(e){}};
$('#burger').onclick=()=>$('#links').classList.toggle('open');$$('#links a').forEach(a=>a.onclick=()=>$('#links').classList.remove('open'));
const tb=$('#top-btn');tb.onclick=()=>scrollTo({top:0});addEventListener('scroll',()=>tb.classList.toggle('show',scrollY>600),{passive:true});
const io=new IntersectionObserver(e=>e.forEach(x=>x.isIntersecting&&x.target.classList.add('in')),{threshold:.1});$$('.reveal').forEach(el=>io.observe(el));
if(!reduce){addEventListener('pointermove',e=>{$('#glow').style.transform=`translate(${e.clientX-210}px,${e.clientY-210}px)`});
$$('.magnetic').forEach(b=>{b.onpointermove=e=>{const r=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.2}px,${(e.clientY-r.top-r.height/2)*.3}px)`};b.onpointerleave=()=>b.style.transform=''});
$$('.tilt').forEach(c=>{c.onpointermove=e=>{const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform=`perspective(900px) rotateY(${x*6}deg) rotateX(${-y*6}deg)`};c.onpointerleave=()=>c.style.transform=''})}
const ty=$('#typed');if(ty){const t=ty.dataset.text;if(reduce)ty.textContent=t;else{let i=0;(function f(){ty.textContent=t.slice(0,++i);if(i<t.length)setTimeout(f,35)})()}}
const cf=$('#cform');if(cf)cf.onsubmit=async e=>{e.preventDefault();const b=$('#send');const d=Object.fromEntries(new FormData(cf));
 if(!d.name.trim()||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)||!d.subject.trim()||!d.message.trim())return toast('Fill every field with a valid email.',1);
 b.classList.add('loading');b.disabled=true;try{const r=await fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});const j=await r.json();
 if(!r.ok)throw Error(j.error);cf.reset();toast('Message sent.')}catch(x){toast(x.message||'Could not send. Try again.',1)}b.classList.remove('loading');b.disabled=false};
// admin
const ad=$('#admin');if(ad){const H={'Content-Type':'application/json','X-CSRF-Token':ad.dataset.csrf},pf=$('#pform');
 const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));let P=[];
 async function load(){P=await (await fetch('/api/projects')).json();$('#plist').innerHTML=P.map(p=>`<div class=row><span>${esc(p.title)}</span><span><button class="pill sm" data-e=${p.id}>Edit</button> <button class="pill sm" data-d=${p.id}>Delete</button></span></div>`).join('')||'<p>No projects yet. Add one.</p>';
  const m=await (await fetch('/api/admin/messages')).json();$('#msgs').innerHTML=m.map(x=>`<div class=msg><b>${esc(x.subject)}</b><br>${esc(x.name)} &lt;${esc(x.email)}&gt;, ${x.created_at.slice(0,16).replace('T',' ')}<p>${esc(x.body)}</p></div>`).join('')||'No messages yet.'}
 function fill(p){pf.hidden=false;$('#ptitle').textContent=p.id?'Edit project':'New project';for(const el of pf.elements)if(el.name)el.type==='checkbox'?el.checked=p[el.name]!==false:el.value=p[el.name]||'';pf.scrollIntoView()}
 $('#newp').onclick=()=>fill({is_placeholder:false});
 $('#plist').onclick=async e=>{const t=e.target;if(t.dataset.e)fill(P.find(p=>p.id==t.dataset.e));
  if(t.dataset.d&&confirm('Delete this project?')){const r=await fetch('/api/admin/projects/'+t.dataset.d,{method:'DELETE',headers:H});toast(r.ok?'Deleted.':'Delete failed.',!r.ok);load()}};
 pf.onsubmit=async e=>{e.preventDefault();const d={};for(const el of pf.elements)if(el.name)d[el.name]=el.type==='checkbox'?el.checked:el.value;const id=d.id;delete d.id;
  const r=await fetch('/api/admin/projects'+(id?'/'+id:''),{method:id?'PUT':'POST',headers:H,body:JSON.stringify(d)});toast(r.ok?'Saved.':(await r.json()).error,!r.ok);if(r.ok){pf.hidden=true;load()}};
 $('#sform').onsubmit=async e=>{e.preventDefault();const r=await fetch('/api/admin/settings',{method:'PUT',headers:H,body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});toast(r.ok?'Saved.':'Save failed.',!r.ok)};
 load()}
