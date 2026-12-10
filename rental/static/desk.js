const $=id=>document.getElementById(id), base='/api/bookings/'
const keys=['search','category','status','ordering']
const state={new:'Новая',held:'В резерве',done:'Возвращена'}
const html=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
let selected,editing,epoch=0,version=0,controller,delay,busy=false
const key='kadr:'+document.querySelector('.navbar form span').textContent
async function api(url,method='GET',body,signal){
 const r=await fetch(url,{method,signal,headers:{'Content-Type':'application/json','X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value},body:body?JSON.stringify(body):undefined})
 if(r.status===204)return
 if(r.status===403)throw Error('Доступ запрещён. Войдите снова.')
 if(r.status===404)throw Error('Заявка не найдена или принадлежит другому пользователю.')
 if(r.status>=500)throw Error('Сервис временно недоступен. Повторите запрос.')
 const data=await r.json()
 if(!r.ok)throw Error(Object.values(data).flat().join(' '))
 return data
}
function message(text,bad=false){
 $('msg').className=text?'alert '+(bad?'alert-danger':'alert-info'):''
 $('msg').textContent=text
}
function failure(e){message(e instanceof TypeError?'Проверьте соединение и повторите запрос.':e.message,true)}
function filters(){return Object.fromEntries(keys.map(k=>[k,$(k).value]))}
async function list(id,notice=''){
 const n=++epoch
 ++version
 controller?.abort()
 controller=new AbortController()
 const args=filters()
 localStorage.setItem(key,JSON.stringify(args))
 message('Загрузка заявок…')
 $('detail').replaceChildren()
 $('rows').replaceChildren()
 $('summary').textContent=''
 selected=null
 try{
  const rows=await api(base+'?'+new URLSearchParams(args),'GET',null,controller.signal)
  if(n!==epoch)return
  message(notice)
  $('summary').textContent=rows.length?'Найдено: '+rows.length:'Ничего не найдено. Измените условия поиска.'
  for(const b of rows){
   const el=document.createElement('button')
   el.className='booking';el.dataset.id=b.id
   el.innerHTML='<span><b>'+html(b.title)+'</b><small>№ '+b.id+' · '+html(b.equipment)+' × '+b.qty+'</small></span><span class="badge bg-'+({new:'blue',held:'teal',done:'secondary'}[b.status])+'-lt">'+state[b.status]+'</span>'
   el.onclick=()=>show(b.id);$('rows').append(el)
  }
  if(rows.length)await show(rows.find(b=>b.id===id)?.id||rows[0].id)
 }catch(e){if(n===epoch&&e.name!=='AbortError')failure(e)}
}
async function show(id){
 const v=++version
 $('detail').textContent='Загрузка карточки…'
 try{
  const b=await api(base+id+'/')
  if(version!==v)return
  selected=b
  document.querySelectorAll('.booking').forEach(el=>el.classList.toggle('active',Number(el.dataset.id)===id))
  $('detail').innerHTML='<div class="subheader">Заявка № '+id+' · '+state[b.status]+'</div><h2>'+html(b.title)+'</h2><p>'+html(b.category)+' / '+html(b.equipment)+'<br>Запрошено: '+b.qty+' · Свободно: '+b.free+'</p><p>'+html(b.note||'Нет заметки')+'</p><div class="actions" id="acts"></div><hr><h3>История заявки</h3><ul class="ps-3">'+b.events.slice().reverse().map(e=>'<li>'+html(e.action)+'<br><small>'+html(e.actor)+' · '+new Date(e.at).toLocaleString('ru-RU')+'</small></li>').join('')+'</ul>'
  function btn(name,fn,style=''){
   const x=document.createElement('button');x.className='btn btn-sm '+style;x.textContent=name;x.onclick=fn;$('acts').append(x)
  }
  if(b.status!=='done')btn(b.status==='new'?'Зарезервировать':'Вернуть',()=>save(id,'PATCH',{status:b.status==='new'?'held':'done'}),'btn-primary')
  btn(b.status==='new'?'Изменить':'Заметка',()=>edit(b))
  btn('Удалить',()=>{$('target').textContent='№ '+id+' · '+b.title;$('yes').onclick=()=>{$('confirm').close();save(id,'DELETE')};$('confirm').showModal()},'text-danger')
 }catch(e){if(v===version){$('detail').replaceChildren();failure(e)}}
}
function edit(b,gear){
 editing=b
 $('formtitle').textContent=b?'Изменить заявку':'Новая заявка'
 for(const k of ['title','qty','gear','note']){
  $(k).disabled=!!b&&b.status!=='new'&&k!=='note'
  $(k).value=b?b[k]:k==='qty'?1:k==='gear'?gear||$('gear').options[0].value:''
 }
 $('error').textContent='';$('editor').showModal()
}
async function save(id,method,body){
 if(busy)return
 busy=true
 try{
  const b=await api(base+(id?id+'/':''),method,body)
  $('editor').close()
  if(method==='POST')reset()
  await list(b?.id,method==='DELETE'?'Заявка удалена':method==='POST'?'Заявка создана':'Изменения сохранены')
 }catch(e){if($('editor').open)$('error').textContent=e instanceof TypeError?'Нет связи с сервером':e.message;else failure(e)}
 finally{busy=false}
}
$('entry').onsubmit=e=>{
 e.preventDefault()
 const body={note:$('note').value}
 if(!$('qty').disabled)Object.assign(body,{title:$('title').value,gear:Number($('gear').value),qty:Number($('qty').value)})
 save(editing?.id,editing?'PATCH':'POST',body)
}
function reset(){keys.forEach(k=>$(k).value=k==='ordering'?'-id':'')}
$('reset').onclick=()=>{reset();list()}
$('no').onclick=()=>$('confirm').close()
$('add').onclick=()=>edit()
async function init(){
 $('add').disabled=true
 try{
  const [cats,gear]=await Promise.all([api('/api/categories/'),api('/api/gear/')])
  cats.forEach(c=>$('category').add(new Option(c.name,c.id)))
  gear.forEach(g=>$('gear').add(new Option(g.name,g.id)))
  $('add').disabled=!gear.length
  const stored=JSON.parse(localStorage.getItem(key)||'{}')
  keys.forEach(k=>{
   if(k in stored)$(k).value=stored[k]
   $(k).oninput=()=>{clearTimeout(delay);++epoch;++version;controller?.abort();delay=setTimeout(()=>list(),k==='search'?220:0)}
  })
  await list()
  const choice=new URLSearchParams(location.search).get('gear')
  if(gear.some(g=>String(g.id)===choice))edit(null,choice)
 }catch(e){failure(e)}
}
init()
