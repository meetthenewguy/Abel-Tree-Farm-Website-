'use strict';
const $ = (s,root=document) => root.querySelector(s);
const all = (s,root=document) => [...root.querySelectorAll(s)];
const catalog = window.abelCatalog || JSON.parse($('#data')?.textContent || '[]');
const farmSizes = window.abelFarmSizes || JSON.parse($('#farm-sizes')?.textContent || '{}');
const menu = $('.menu'), nav = $('nav'), dialog = $('dialog'), panel = $('#panel');
const escapeHTML = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const key = 'abel.quote.v23', oldKey='abel.quote.v2';
const base=document.body.dataset.base;
// Reuse the farm's published address and directions link on the entrance gate.
const entrance = $('.hero #scene');
if (entrance) {
  const address = $('#contact p').textContent.trim();
  const sign = $('#contact a').cloneNode(false);
  const street = document.createElement('strong');
  const comma = address.indexOf(',');
  street.textContent = address.slice(0,comma);
  sign.className = 'gate-address';
  sign.setAttribute('aria-label','Get directions to '+address);
  sign.append(street, ' '+address.slice(comma+1).trim());
  entrance.after(sign);
} else {
  $('.bar .logo').href = base+'index.html';
}
let items=[], project={}, scene=0, storageOK=true, legacy=false;
try {
  const stored=JSON.parse(sessionStorage.getItem(key));
  if(Array.isArray(stored))items=stored;
} catch {storageOK=false}
try {legacy=!!localStorage.getItem(oldKey)} catch {}
function save(){
  $('.count').textContent=items.length;
  try {
    if(items.length)sessionStorage.setItem(key,JSON.stringify(items));
    else sessionStorage.removeItem(key);
    storageOK=true;
  } catch {storageOK=false}
  if($('#storageWarning'))$('#storageWarning').hidden=storageOK;
}
save();
function toggleMenu(open){
  menu.setAttribute('aria-expanded',String(open));
  nav.classList.toggle('show',open);
}
menu.onclick = () => {
  toggleMenu(!nav.classList.contains('show'));
  if(nav.classList.contains('show'))$('a',nav).focus();
};
nav.addEventListener('focusout',e=>{
  if(e.relatedTarget && !nav.contains(e.relatedTarget) && e.relatedTarget!==menu)toggleMenu(false);
});
document.addEventListener('click',e=>{if(!menu.contains(e.target))toggleMenu(false)});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && nav.classList.contains('show')){toggleMenu(false);menu.focus()}
});
function show(html){
  panel.innerHTML=html;
  const heading=$('h2',panel);
  if(heading) {
    heading.tabIndex=-1;
    heading.id='panelTitle';
    dialog.setAttribute('aria-labelledby',heading.id);
  }
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
  (heading||$('.close')).focus({preventScroll:true});
}
$('.close').onclick=()=>dialog.close();
dialog.onclick=e=>{
  if(e.target!==dialog)return;
  const b=dialog.getBoundingClientRect();
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close();
};
function normalize(s){return String(s).normalize('NFD').toLowerCase().replace(/[^a-z0-9]+/g,'')}
const aliases = {
  'seagrape':['Sea Grape'], 'podocarpus':['Yew Pine','plum pine','Japanese Yew','Buddhist Pine'],
  'ficus-nitida':['Ficus nitida','Indian Cuban Laurel'], 'areca-palm':['Areca','Dypsis lutescens'],
  'coconut-palm':['Coconut','Coco Palm'], 'calophyllum':['Calophyllum tree','Beauty Leaf','Beautyleaf'],
  'schefflera-green':['Green Schefflera','Green Arboricola','Arboricola','Green Dwarf Umbrella Tree'],
  'schefflera-gold-capella':['Gold Capella Schefflera','Gold Capella Arboricola','Gold Capella Dwarf Umbrella Tree'],
  'mimusops':['Mimusop','Spanish Cherry','Spanish Cherry Tree'], 'ligustrum':['Japanese Privet','Wax Leaf Privet'],
  'garcinia':['Ornamental Garcinia','Gamboge'], 'clusia':['Clusia','Small Leaf Clusia'],
  'lineare-palm':['Lineare'], 'alexander-palm':['Alexandra Palm']
};
function names(p){
  const latin=p[2]==='Botanical identity to confirm'?[]:[p[2],p[2].split(' · ')[0].split(' (syn.')[0]];
  return [p[1],...latin,p[0],...(aliases[p[0]]||[])];
}
// Keep the previous listing and illustration searchable without asserting a species in quotes.
const searchOnly={'mimusops':['Mimusops elengi','Manilkara roxburghiana']};
const match = name => catalog.find(p=>names(p).some(n=>normalize(n)===normalize(name)));
// A shared common name can cover multiple species. Only infer unique matches.
const sourcedNames=new Map();
for(const plant of window.abelSourcing||[]){
  for(const label of [plant[0],plant[1],plant[2].split(' · ')[0],...(plant[4]||[])]){
    const key=normalize(label);
    if(!sourcedNames.has(key))sourcedNames.set(key,plant);
    else if(sourcedNames.get(key)!==plant)sourcedNames.set(key,null);
  }
}
function botanical(r){
  if(r.sourceId)return r.latin||'';
  return (match(r.name) || sourcedNames.get(normalize(r.name)))?.[2]||'';
}
if($('#grow')){
  const pictures=[[16,'Indian Laurel'],[2,'Seagrape'],[10,'Green Island Ficus'],[5,'Green Buttonwood'],[8,'Areca Palm'],[19,'Japanese Yew Pine']];
  all('.slides button').forEach((b,i)=>b.onclick=()=>{
    scene=(scene+(i?1:-1)+pictures.length)%pictures.length;
    const [n,name]=pictures[scene];
    $('#row').src='media/row'+n+'.webp';
    $('#row').alt=name+' at Abel Tree Farm';
    $('.slides span').textContent=name+' · '+(scene+1)+' / '+pictures.length;
  });
  const search=$('.search input'), filters=all('.filters button:not(.mode)'), use=$('#use'),mode=$('#mode');
  mode.onclick=()=>{
    const list=$('.grid').classList.toggle('compact');
    $('span',mode).textContent=list?'Card view':'List view';
    mode.setAttribute('aria-label',list?'Card view':'List view');
  };
  const sourcing=window.abelSourcing||[], localSearch=$('#inquiry-search'), localType=$('#inquiry-type'), result=$('#inquiry-results'), more=$('#inquiry-more');
  let visibleLimit=24;
  $('.inquiry-controls').hidden=false;
  function brokerRows(active){
    const q=normalize(search.value), lq=normalize(localSearch.value), type=localType.value;
    return sourcing.filter(p=>{
      const categories=p[3].split(' '), haystack=normalize(p.join(' '));
      return (active===filters[0]||categories.includes(active.textContent))&&(!use.value||categories.includes(use.value))&&(!type||categories.includes(type))&&haystack.includes(q)&&haystack.includes(lq);
    });
  }
  function drawBroker(matches){
    result.replaceChildren();
    for(const [slug,name,latin,cats] of matches.slice(0,visibleLimit)){
      const li=document.createElement('li'), div=document.createElement('div'), b=document.createElement('b'), button=document.createElement('button');
      li.dataset.inquiryRow=slug;li.dataset.cats=cats;li.dataset.search=[name,latin,cats].join(' ');
      b.textContent=name;div.append(b);
      if(latin){const i=document.createElement('i');i.textContent=latin;div.append(i)}
      button.type='button';button.dataset.inquiry=name;button.setAttribute('aria-label','Request '+name);button.textContent='+ Request';
      button.onclick=()=>{
        const prior=items.find(i=>i.sourceId===slug&&!i.size&&!i.spec);
        if(prior && Number(prior.qty)<99999)prior.qty++;
        else items.push({name,sourceId:slug,latin,qty:1,size:'',spec:''});
        save();quote();
      };
      li.append(div,button);result.append(li);
    }
    $('#inquiry-count').textContent=matches.length?Math.min(visibleLimit,matches.length)+' of '+matches.length.toLocaleString('en-US')+' plants': '0 plants';
    $('#inquiry-empty').hidden=matches.length!==0;
    more.hidden=matches.length<=visibleLimit;
  }
  function filter(active,reset=true){
    if(reset)visibleLimit=24;
    filters.forEach(b=>b.setAttribute('aria-pressed',String(b===active)));
    let count=0;
    all('.grid article').forEach(card=>{
      const p=catalog.find(p=>p[0]===card.dataset.id), haystack=normalize([...names(p),...(searchOnly[p[0]]||[]),p[3],p[4],p[5],...(farmSizes[p[0]]||[])].join(' '));
      const categories=p[3].split(' ');
      card.hidden=(active!==filters[0]&&!categories.includes(active.textContent))||
        (use.value!==''&&!categories.includes(use.value))||!haystack.includes(normalize(search.value));
      if(!card.hidden)count++;
    });
    const matches=brokerRows(active), extra=matches.length;drawBroker(matches);
    $('#inquiry-plants').hidden=extra===0&&!localSearch.value&&!localType.value;
    $('#total').textContent=count+' farm plant'+(count===1?'':'s')+(extra?' · '+extra.toLocaleString('en-US')+' sourcing options':'');
    $('#missing').hidden=count+extra>0||!!localSearch.value||!!localType.value;
  }
  const activeFilter=()=>$('.filters button:not(.mode)[aria-pressed=true]');
  filter(filters[0]);
  filters.forEach(b=>b.onclick=()=>{localSearch.value='';localType.value='';filter(b)});
  use.onchange=search.oninput=()=>{localSearch.value='';localType.value='';filter(activeFilter())};
  localSearch.oninput=localType.onchange=()=>filter(activeFilter());
  more.onclick=()=>{visibleLimit+=24;filter(activeFilter(),false)};
  $('#reset').onclick=()=>{search.value='';use.value='';localSearch.value='';localType.value='';filter(filters[0]);search.focus()};
  all('[data-open]').forEach(b=>b.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    const id=b.dataset.open;
    show($('#'+id).innerHTML+'<a class="permalink" href="inventory/'+id+'.html">Open plant page</a>');
  });
  if(['#availability','#inventoryGrid'].includes(location.hash))$('#grow').scrollIntoView();
  if(['#visit','#area'].includes(location.hash))$('#contact').scrollIntoView();
  if(location.hash==='#services')$('#how').scrollIntoView();
}
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-photo]');
  if(!t)return;
  const detail=t.closest('.detail');
  $('.focus',detail).src=t.dataset.photo;
  $('.focus',detail).alt=t.dataset.description;
  $('figcaption',detail).textContent=t.dataset.label+' · Reference only';
  all('[data-photo]',detail).forEach(b=>b.setAttribute('aria-pressed',String(t===b)));
});
document.addEventListener('submit',e=>{
  if(!e.target.matches('.add'))return;
  e.preventDefault();
  const form=e.target, plant=catalog.find(p=>p[0]===form.dataset.id);
  const size=form.elements.size.value, qty=Number(form.elements.qty.value);
  const prior=items.find(r=>!r.sourceId&&!r.spec&&r.name===plant[1]&&r.size===size);
  if(prior && Number(prior.qty)+qty<=99999)prior.qty=Number(prior.qty)+qty;
  else items.push({name:plant[1],size,qty});
  measureIntent("quote_add",plant[0]); save(); quote();
});
function importList(){
  show(`<small>Wholesale ordering</small><h2>Import a plant list</h2>
  <p>Paste columns from a spreadsheet or choose a CSV file. Use one row per plant, in this order: plant, quantity, size, optional specifications. Leave the size blank if you need advice.</p>
  <label>CSV or tab-separated file<input type="file" id="file" accept=".txt,.csv,.tsv"></label>
  <p><label>Plant, quantity, size, specifications<textarea id="paste" rows="6" placeholder="Areca Palm, 12, 25G&#10;Japanese Yew Pine, 30, 15G"></textarea></label></p>
  <p role="alert" id="error"></p><div class="actions"><button class="btn" id="parse">Review list →</button><button class="btn light" id="example">Try sample</button><button id="back">Back to quote</button></div>
  <p class="hint">Your browser reads the file locally. Review list adds rows to this tab and skips empty template entries. Keep private client details out of plant rows. Nothing is sent.</p>`);
  $('#back').onclick=quote;
  $('#example').onclick=()=>{$('#paste').value='Areca Palm, 12, 25G\nJapanese Yew Pine, 30, 15G\nRoyal Palm, 4, 12 ft clear trunk'};
  $('#file').onchange=async e=>{
    const file=e.target.files[0];if(!file)return;
    $('#paste').value='';
    if(file.size>250000){$('#error').textContent='Choose a CSV under 250 KB.';return}
    try{$('#paste').value=await file.text();$('#error').textContent=''}catch{$('#error').textContent='Could not read file. Paste the rows instead.'}
  };
  $('#parse').onclick=()=>{
    try{
      const raw=$('#paste').value.replace(/^\uFEFF/,'');
      if(!raw) throw Error('Paste a list or try the sample.');
      const rows=raw.split(/\r?\n/).filter(s=>s.trim());
      if(rows.length>501) throw Error('Split your list into batches of 500 plants.');
      const added=[];
      rows.forEach((s,i)=>{
        const cells=columns(s);
        while(cells.length>4 && cells.at(-1)==='')cells.pop();
        if(cells.length>4)throw Error('Row '+(i+1)+' has extra data. Keep only plant, quantity, size and optional specifications.');
        const [name,qty,size='',spec='']=cells;
        if(!i&&/^(plant|name|plant name|species)$/i.test(name)&&/^(quantity|qty|count)$/i.test(qty))return;
        if(!qty && !spec && match(name)?.[4].split('|')[0]===size && /^Plant,Quantity,Size,Specifications/i.test(rows[0]))return;
        if(!name||!/^\d{1,5}$/.test(qty)||Number(qty)<1)throw Error('Check row '+(i+1)+'. Use plant, quantity (1–99999), size, optional specifications.');
        if(name||qty||size)added.push({name,size,spec,qty:Number(qty)});
      });
      if(!added.length)throw Error('Add at least one plant below the header.');
      if(added.length>500)throw Error('Use up to 500 rows at a time.');
      items.push(...added);measureIntent("plant_list_import");save();quote();
    }catch(err){$('#error').textContent=err.message}
  };
}
function columns(line){
  const separator=line.includes('\t')?'\t':',';
  let quoted=false,chunk='',cells=[];
  for(let i=0;i<line.length;i++){
    const c=line[i];
    if(c==='"'&&quoted&&line[i+1]==='"'){chunk+='"';i++}
    else if(c==='"'&&(quoted||!chunk.trim()))quoted=!quoted;
    else if(!quoted&&c===separator){cells.push(chunk.trim());chunk=''}
    else chunk+=c;
  }
  if(quoted)throw Error('Check the quotation marks in your list.');
  return [...cells,chunk.trim()];
}
const fields={buyer:'Name or company',reply:'Phone or email',city:'Project city',date:'Needed by',method:'Pickup or delivery',deadline:'Quote due by',notes:'Delivery, pickup, access or substitutions'};
function flag(r){
  const p=!r.sourceId&&match(r.name);
  if(!p)return (r.sourceId||sourcedNames.has(normalize(r.name)))?'Sourced plant · Confirm availability and lead time':'Unlisted plant · Confirm name with farm';
  if(/inquiry only/i.test(r.size))return 'Inquiry only · Confirm availability with farm';
  if(![...p[4].split('|'),...(farmSizes[p[0]]||[])].some(s=>normalize(s)===normalize(r.size)))return 'Custom size · Confirm with farm';
  return '';
}
function quote(){
  show(`<small>Abel Tree Farm</small><h2>Quote list</h2>
  <p>${items.length?'Check quantities and sizes. The farm confirms availability and pricing.':'Add plants from the catalog or import a planting schedule.'}</p>
  <div class="actions"><button class="btn light" id="more">Explore plants</button><button class="btn light" id="import">Import plant list</button><button id="custom">+ Custom plant</button></div>
  <div class="storage"><span>Plant rows stay in this tab when storage is available.</span>
  <button type="button" id="clear">Clear saved list</button></div>
  <p role="status" class="hint" id="storageWarning" ${storageOK?'hidden':''}>Browser storage is unavailable. Download your list before leaving this page.</p>
  ${legacy?'<p class="hint">A previous version saved a list on this browser. Clear saved list also removes that earlier copy.</p>':''}
  <form id="builder" autocomplete="off">${items.map((r,i)=>`<div class="line" data-index="${i}">
  <label>Plant<input required name="name" value="${escapeHTML(r.name)}"><i class="quote-botanical">${escapeHTML(botanical(r))}</i></label>
  <label>Size<input name="size" value="${escapeHTML(r.size)}" placeholder="Advise"></label>
  <label>Qty<input name="qty" required type="number" min="1" max="99999" value="${escapeHTML(r.qty)}"></label>
  <label class="spec">Specifications (optional)<input name="spec" placeholder="Height, clear trunk, caliper, grade" value="${escapeHTML(r.spec||'')}"></label><button type="button" aria-label="Remove row ${i+1}">Remove</button><span class="flag">${flag(r)}</span></div>`).join('')}
  ${items.length?`<h3>Project details</h3><p class="hint">Optional. Enter only what we need to respond. Project details stay in page memory until cleared, shared or the page is reloaded. Reviewing creates no order or marketing signup. <a href="${base}privacy.html" target="_blank" rel="noopener">Privacy &amp; storage (new tab)</a></p>
  <div class="fields">${Object.entries(fields).map(([k,label])=>`<label class="${k==='notes'?'full':''}">${label}<input name="${k}" value="${escapeHTML(project[k]||'')}"></label>`).join('')}</div>
  <button class="btn">Review request →</button>`:''}</form>`);
  $('#clear').onclick=()=>{
    show(`<small>Abel Tree Farm</small><h2>Clear saved list?</h2>
      <p>This clears the plants and project details in this tab and any earlier V2 list saved on this browser. Other tabs, emails and downloads are unaffected.</p>
      <div class="actions"><button id="keep" class="btn light">Keep list</button><button class="btn" id="confirmClear">Clear list and details</button></div>`);
    $('#keep').onclick=quote;
    $('#confirmClear').onclick=()=>{
      items=[];project={};save();
      let oldOK=true;
      try {localStorage.removeItem(oldKey);legacy=false} catch {oldOK=false}
      quote();
      const status=$('#storageWarning');
      status.hidden=false;
      status.textContent=storageOK&&oldOK?'List and project details cleared.':'Page details cleared. Browser storage could not be verified. Clear site data on this device.';
    };
  };
  $('#more').onclick=()=>{dialog.close();if($('#grow'))$('#grow').scrollIntoView();else location.href=base+'index.html#grow'};
  $('#import').onclick=importList;
  $('#custom').onclick=()=>{items.push({name:'',qty:1,size:''});save();quote();all('.line input[name=name]').at(-1).focus()};
  all('.line').forEach((line,i)=>{
    $('button',line).onclick=()=>{items.splice(i,1);save();quote()};
    line.oninput=e=>{
      items[i][e.target.name]=e.target.value;
      if(e.target.name==='name'){
        delete items[i].sourceId;
        delete items[i].latin;
        $('.quote-botanical',line).textContent=botanical(items[i]);
      }
      $('.flag',line).textContent=flag(items[i]);save();
    };
  });
  all('.fields input').forEach(el=>el.oninput=()=>project[el.name]=el.value);
  $('#builder').onsubmit=e=>{
    e.preventDefault();
    for(const input of all('.line input[name=name]')){
      if(!input.value.trim()){input.value='';input.reportValidity();return}
    }
    measureIntent("quote_review");
    review();
  };
}
function review(){
  const message=['Abel Tree Farm | Availability request','FDACS nursery firm no. 47223228','',...items.map(r=>{
    const latin=botanical(r);
    return r.qty+' × '+r.name+' — '+(r.size||'Please advise')+(r.spec?' · '+r.spec:'')+(latin&&normalize(latin)!==normalize(r.name)?'\n    '+latin:'');
  }),'',
    ...Object.keys(fields).filter(k=>project[k]).map(k=>fields[k]+': '+project[k]),'','Please confirm sizes, quantities, pricing, order minimums and earliest pickup or delivery.'].join('\n');
  show(`<small>Review before sending</small><h2>Availability request</h2><p class="hint">Nothing has been sent or reserved. Open email draft shares these details with your email app, which may save a draft. Sending it shares your email address and request with abeltreefarm@aol.com. <a target="_blank" rel="noopener" href="${base}wholesale.html">Before you order (new tab)</a></p>
  <pre>${escapeHTML(message)}</pre><div class="actions"><a class="btn" id="email">Open email draft</a><button class="btn light" id="download">Download list</button><button id="print">Print</button><button id="edit">Edit list</button></div><p class="hint" id="long"></p><p>Need an answer quickly? <a href="tel:+15617982087">Call (561) 798-2087</a> or <a href="sms:+15617982087">text the farm</a>.</p>`);
  const url='mailto:abeltreefarm@aol.com?subject=Wholesale%20availability%20request&body='+encodeURIComponent(message);
  $('#email').href=url.length<1900?url:'mailto:abeltreefarm@aol.com?subject=Wholesale%20availability%20request';
  if(url.length>=1900){
    $('#email').textContent='Open blank email';
    $('#long').textContent='This list is long. Download it and attach the file to the blank email draft.';
    $('#panel .hint').firstChild.textContent='Nothing has been sent or reserved. Download your list first. Opening a blank draft does not attach your file. Sending shares your email address with the farm. ';
    $('#panel .actions').before($('#long'));
  }
  $('#edit').onclick=quote;$('#print').onclick=()=>window.print();
  $('#download').onclick=()=>{
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([message],{type:'text/plain'}));
    a.download='Abel-plant-list.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
}
all('[data-quote]').forEach(b=>b.onclick=quote);
all('[data-import]').forEach(b=>b.onclick=importList);

// Anonymous conversion intent hooks. No analytics event collector is configured.
// Never attach email drafts, URLs, search text, form data, custom plant names or IDs.
function measureIntent(action, plant) {
  const allowed=['phone_click','text_click','email_click','directions_click','plant_interest','quote_add','quote_review','quote_email_draft','quote_download','quote_print','plant_list_import'];
  if(!allowed.includes(action))return;
  const detail={action};
  if(plant && catalog.some(p=>p[0]===plant))detail.plant=plant;
  window.dispatchEvent(new CustomEvent('abel:conversion-intent',{detail}));
}
document.addEventListener('click',event=>{
  const t=event.target.closest('a,button');
  if(!t)return;
  const link=t.getAttribute('href')||'';
  if(t.id==='email')measureIntent('quote_email_draft');
  else if(/^tel:/i.test(link))measureIntent('phone_click');
  else if(/^sms:/i.test(link))measureIntent('text_click');
  else if(/^mailto:/i.test(link))measureIntent('email_click');
  else if(link.startsWith('https://www.google.com/maps/dir/'))measureIntent('directions_click');
  else if(t.dataset.open)measureIntent('plant_interest',t.dataset.open);
  else if(t.id==='download')measureIntent('quote_download');
  else if(t.id==='print')measureIntent('quote_print');
},true);
