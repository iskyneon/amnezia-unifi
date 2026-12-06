"use strict";
i.d(t,{A:()=>Panel});
const React=i(602086), h=React.createElement, Redux=i(977872), NativeLayout=i(794612).A;
const NativeButton=i(997872).A, NativeInput=i(206725).A, NativeLink=i(502129).A;
const Networks=i(553732), NetworkSelectors=i(197571), Traffic=i(623568), TrafficSelectors=i(936069);
const NetworkTypes=i(581814), VpnTypes=i(794721), Routes=i(969288), usePath=i(43506).A;
const useTheme=i(418905).u, Tokens=i(11203).Ay;
const Settings=i(790002).A;
const Statistics=i(790003).A;
const CSS=`
[data-awg-panel]{font:inherit;color:inherit;min-width:0;padding:12px 20px 16px;width:100%;box-sizing:border-box;border:0;border-radius:0;font-size:13px;line-height:1.45}
[data-awg-panel] *{box-sizing:border-box}
[data-awg-panel] .awg-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:14px;flex-wrap:wrap}
[data-awg-panel] .awg-top-actions{display:flex;gap:8px;align-items:center}.awg-top-actions>button:not(.awg-gear){min-height:28px;height:28px;padding-block:0;font-size:12px}
[data-awg-panel] .awg-gear{width:28px;height:28px;display:inline-flex;align-items:center;justify-content:center;background:none;border:1px solid var(--awg-border);border-radius:5px;color:inherit;cursor:pointer}
[data-awg-panel] .awg-gear[aria-pressed=true],[data-awg-panel] .awg-gear:hover{color:var(--awg-blue);border-color:var(--awg-blue)}
[data-awg-panel] h2{font:inherit;font-size:14px;font-weight:600;margin:0 0 3px}
[data-awg-panel] h3{font:inherit;font-size:13px;font-weight:600;margin:0 0 10px}
[data-awg-panel] p{margin:0}
[data-awg-panel] .awg-muted{opacity:.65;font-size:12px}
[data-awg-panel] .awg-small{font-size:11px;opacity:.65;line-height:1.45;margin-top:4px}
[data-awg-panel] .awg-tabs{display:flex;gap:18px;border-bottom:1px solid var(--awg-border);margin-bottom:14px}
[data-awg-panel] .awg-tabs button{font:inherit;border:0;background:none;color:inherit;padding:0 0 8px;cursor:pointer;border-bottom:2px solid transparent}
[data-awg-panel] .awg-tabs button[aria-selected=true]{color:var(--awg-blue);border-color:var(--awg-blue)}
[data-awg-panel] .awg-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;align-items:start}
[data-awg-panel] .awg-grid.awg-editing{grid-template-columns:minmax(280px,1fr) 360px}
[data-awg-panel] table{border-collapse:collapse;width:100%;font:inherit}
[data-awg-panel] th{text-align:left;opacity:.65;font-weight:400;font-size:12px;padding:0 8px 8px}
[data-awg-panel] td{padding:9px 8px;border-top:1px solid var(--awg-border);vertical-align:middle}
[data-awg-panel] th:first-child,[data-awg-panel] td:first-child{padding-left:0}
[data-awg-panel] th:last-child,[data-awg-panel] td:last-child{text-align:right;padding-right:0}
[data-awg-panel] .awg-editing .awg-extra{display:none}
[data-awg-panel] .awg-name{font:inherit;border:0;padding:0;background:none;color:inherit;cursor:pointer;text-align:left;overflow-wrap:anywhere}
[data-awg-panel] .awg-name:hover{color:var(--awg-blue)}
[data-awg-panel] .awg-status{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
[data-awg-panel] .awg-dot{display:inline-block;width:6px;height:6px;background:var(--awg-neutral);border-radius:50%;flex:none}
[data-awg-panel] .awg-dot.active{background:var(--awg-green)}
[data-awg-panel] .awg-dot.fallback{background:var(--awg-blue)}
[data-awg-panel] .awg-dot.pending,[data-awg-panel] .awg-dot.stopping{background:var(--awg-orange)}
[data-awg-panel] .awg-dot.error{background:var(--awg-red)}
[data-awg-panel] .awg-drawer{border-left:1px solid var(--awg-border);padding-left:14px;min-width:0}
[data-awg-panel] .awg-drawer-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
[data-awg-panel] .awg-drawer-head h3{margin:0}
[data-awg-panel] .awg-section{background:var(--awg-panel);border-radius:6px;padding:12px;margin-bottom:12px}
[data-awg-panel] .awg-section .awg-field{margin-top:12px}
[data-awg-panel] .awg-label{display:block;font-size:12px;opacity:.7;margin-bottom:5px}
[data-awg-panel] .awg-check{display:flex;align-items:center;gap:7px;margin-top:12px;font:inherit;cursor:pointer}
[data-awg-panel] input[type=checkbox]{accent-color:var(--awg-blue);width:16px;height:16px;margin:0}
[data-awg-panel] select{font:inherit;color:inherit;width:100%;background:var(--awg-bg);border:1px solid var(--awg-border);border-radius:5px;padding:6px}
[data-awg-panel] .awg-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:14px;flex-wrap:wrap}
[data-awg-panel] .awg-file{color:var(--awg-blue);border:0;background:none;padding:0;font:inherit;cursor:pointer;text-align:left;overflow-wrap:anywhere}
[data-awg-panel] .awg-upload{border:1px dashed var(--awg-border);border-radius:6px;padding:16px 12px;text-align:center;margin-top:14px}
[data-awg-panel] .awg-notice{padding:8px 10px;background:var(--awg-panel);border-radius:6px;margin-bottom:16px;font-size:13px;line-height:1.6}
[data-awg-panel] .awg-error{color:var(--awg-red);margin-bottom:16px;overflow-wrap:anywhere}
[data-awg-panel] .awg-empty{text-align:center;padding:32px 14px 36px}
[data-awg-panel] .awg-empty p{max-width:440px;margin:0 auto 14px;opacity:.7;line-height:1.65}
[data-awg-panel] .awg-empty h3{font-size:14px}
[data-awg-panel] details{margin:12px 0}
[data-awg-panel] summary{font:inherit;opacity:.65;cursor:pointer}
[data-awg-panel] dl{display:grid;grid-template-columns:1fr auto;gap:8px;font-size:12px;margin-top:12px}
[data-awg-panel] dt{opacity:.65}
[data-awg-panel] dd{margin:0;text-align:right;font-variant-numeric:tabular-nums}
[data-awg-panel] .awg-events{list-style:none;padding:0;margin:0}
[data-awg-panel] .awg-events li{display:flex;gap:12px;padding:9px 0;border-top:1px solid var(--awg-border)}
[data-awg-panel] .awg-events time{opacity:.6;font-size:12px;white-space:nowrap}
[data-awg-panel] .awg-policy{display:block;margin-bottom:8px}
@media(max-width:1500px){[data-awg-panel] .awg-grid.awg-editing{grid-template-columns:minmax(0,1fr)}[data-awg-panel] .awg-editing>.awg-list{display:none}[data-awg-panel] .awg-drawer{border:0;padding:0;max-width:560px}}
@media(max-width:900px){[data-awg-panel]{padding:12px}[data-awg-panel] .awg-extra{display:none}}
`;
const marker=id=>'amneziawg-'+id+'.conf';
const formatBytes=n=>{if(!n)return '0 B';const units=['B','KB','MB','GB'];const x=Math.min(3,Math.floor(Math.log(n)/Math.log(1024)));return (n/1024**x).toFixed(x?1:0)+' '+units[x]};
const ago=stamp=>stamp?Math.max(0,Math.floor(Date.now()/1000-stamp))+' s ago':'—';
const stateName={active:'Online',fallback:'Failover',error:'Offline',disabled:'Disabled',unbound:'No UniFi profile',pending:'Connecting…',stopping:'Disconnecting…'};
// PBR_CORE_BEGIN
function pbrEqual(a,b){
  const normalize=x=>Array.isArray(x)?x.map(normalize):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalize(x[k])])):x;
  return JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
}
function pbrSite(path,hash){
  const match=(hash+' '+path).match(/(?:^|[\/# ])([A-Za-z0-9_-]+)\/settings\/vpn\/amnezia(?:[/?# ]|$)/);
  if(!match||match[1]==='network'||match[1]==='proxy')throw Error('Cannot identify the active UniFi site. Open the local site VPN settings.');
  return match[1];
}
function pbrId(id){return typeof id==='string'&&id.length>0&&id.length<=128&&/^[A-Za-z0-9_-]+$/.test(id)}
function pbrRouteId(route){return pbrId(route?._id)}
function pbrUnwrap(value){
  const list=Array.isArray(value)?value:Array.isArray(value?.data)?value.data:Array.isArray(value?.data?.data)?value.data.data:null;
  if(!list)throw Error('Unrecognized traffic route response (keys: '+(value&&typeof value==='object'?Object.keys(value).join(', '):typeof value)+')');
  if(list.some(r=>!r||typeof r!=='object'||Array.isArray(r)))throw Error('Invalid traffic route object');
  return list;
}
function pbrPlan(route,operation,target){
  if(!pbrId(route?._id)||route.attr_no_edit||route.no_edit||!Array.isArray(route.target_devices)||typeof route.enabled!=='boolean'||typeof route.kill_switch_enabled!=='boolean'||!['INTERNET','DOMAIN','IP','REGION'].includes(route.matching_target))throw Error('Unsupported or protected policy: '+(route?.description||route?._id||'unknown'));
  const next={...route};
  if(operation==='assign'){
    if(!pbrId(target)||route.next_hop)throw Error('Explicit next-hop or unsupported destination: '+(route.description||route._id));
    if(typeof route.network_id!=='string'||!pbrId(route.network_id))throw Error('Unknown source interface: '+(route.description||route._id));
    if(route.interface||route.vpn_client_id)throw Error('Policy has additional interface fields; edit it in UniFi.');
    next.network_id=target;
  }else if(operation==='enable'||operation==='disable')next.enabled=operation==='enable';
  else if(operation==='kill-on'||operation==='kill-off')next.kill_switch_enabled=operation==='kill-on';
  else throw Error('Unsupported operation');
  return next;
}
async function pbrRun({entries,read,write,persist,rollback=false}){
  for(const entry of entries){
    const from=rollback?entry.after:entry.before,to=rollback?entry.before:entry.after;
    const matches=(await read()).filter(r=>r._id===from._id);
    if(matches.length!==1||!pbrRouteId(from)||from._id!==to._id){entry.status='conflict';persist();throw Error('Policy identifier missing or ambiguous')}
    const current=matches[0];
    if(pbrEqual(current,to)){entry.status=rollback?'restored':'already applied';persist();continue}
    if(!pbrEqual(current,from)){entry.status='conflict';persist();throw Error('Policy changed outside this batch: '+from._id)}
    entry.status='pending';persist();
    try{
      await write(to);
      const verifiedMatches=(await read()).filter(r=>r._id===to._id);
      const verified=verifiedMatches.length===1?verifiedMatches[0]:null;
      if(!pbrEqual(verified,to))throw Error('Read-back differs from requested policy');
      entry.status=rollback?'restored':'applied';persist();
    }catch(error){entry.status='unverified';persist();throw error}
  }
}
function pbrCompleted(journal){
  return !!journal?.entries?.length&&journal.entries.every(e=>e.status==='applied'||e.status==='already applied');
}
function pbrResetState(){return {search:'',source:'',selected:[],target:'',operation:'assign',preview:null}}
function pbrJournalAfterRefresh(saved,list){
  if(pbrCompleted(saved)&&saved.entries.every(e=>list.filter(r=>r._id===e.after._id).length===1&&pbrEqual(list.find(r=>r._id===e.after._id),e.after)))return null;
  return saved;
}
// PBR_CORE_END
function Policies({native,rows,onBusy,onRefresh,locked}){
  const [routes,setRoutes]=React.useState([]),[networks,setNetworks]=React.useState([]),[search,setSearch]=React.useState(''),[source,setSource]=React.useState(''),[selected,setSelected]=React.useState([]),[target,setTarget]=React.useState(''),[operation,setOperation]=React.useState('assign'),[preview,setPreview]=React.useState(null),[journal,setJournal]=React.useState(null),[message,setMessage]=React.useState(''),[busy,setBusy]=React.useState(false),[ready,setReady]=React.useState(false),[loading,setLoading]=React.useState(false);
  const guard=React.useRef(false),csrf=React.useRef(''),feedbackRef=React.useRef(null);
  const [reviewMessage,setReviewMessage]=React.useState('');
  React.useEffect(()=>{if(preview||reviewMessage)feedbackRef.current?.scrollIntoView({block:'nearest',behavior:'smooth'})},[preview,reviewMessage]);
  let site='',siteError='';
  try{site=pbrSite(location.pathname,location.hash)}catch(e){siteError=e.message}
  const key='amnezia-unifi:pbr:v1:'+site;
  const base='/proxy/network/v2/api/site/'+encodeURIComponent(site)+'/trafficroutes';
  async function request(url,body){
    const r=await fetch(url,{credentials:'same-origin',cache:'no-store',method:body===undefined?'GET':'PUT',headers:body===undefined?{'Accept':'application/json'}:{'Accept':'application/json','Content-Type':'application/json','X-CSRF-Token':csrf.current},body:body===undefined?undefined:JSON.stringify(body)});
    const token=r.headers.get('X-CSRF-Token');if(token)csrf.current=token;
    if(!r.ok)throw Error('UniFi API HTTP '+r.status);
    const value=await r.json();if(value?.meta?.rc==='error')throw Error('UniFi rejected the request');
    return value;
  }
  async function read(){if(!site)throw Error(siteError);return pbrUnwrap(await request(base))}
  async function refresh(){if(guard.current)return;guard.current=true;setLoading(true);setReady(false);setReviewMessage('');setMessage('Loading policies…');setPreview(null);try{
    const list=await read();setRoutes(list);setSelected(old=>old.filter(id=>list.some(r=>r._id===id)));
    try{const response=await request('/proxy/network/api/s/'+encodeURIComponent(site)+'/rest/networkconf');if(Array.isArray(response?.data))setNetworks(response.data)}catch(e){setNetworks([])}
    const raw=localStorage.getItem(key);if(raw){const saved=JSON.parse(raw);if(saved.site!==site||!Array.isArray(saved.entries))throw Error('Invalid rollback journal');const remaining=pbrJournalAfterRefresh(saved,list);if(!remaining)localStorage.removeItem(key);setJournal(remaining)}else setJournal(null);
    setReady(true);setMessage('Loaded '+list.length+' policies');
  }catch(e){setMessage(e.message)}finally{setLoading(false);guard.current=false}}
  React.useEffect(()=>{refresh()},[site]);
  const allNetworks=[...networks,...(native||[])];
  const networkName=id=>allNetworks.find(n=>n._id===id)?.name||id||'Default / unknown';
  const destinations=[...new Map(allNetworks.map(n=>[n._id,n])).values()].filter(n=>pbrId(n._id)&&n.enabled===true&&(n.purpose==='vpn-client'||rows.some(r=>r.network?._id===n._id)));
  const writable=r=>pbrRouteId(r)&&routes.filter(x=>x._id===r._id).length===1;
  const selectable=routes.filter(writable);
  const visible=routes.filter(r=>(!source||r.network_id===source)&&[r.description,r.name,networkName(r.network_id)].join(' ').toLowerCase().includes(search.toLowerCase()));
  const disabled=loading||busy||locked||!ready||!!preview;
  const toggle=(id,checked)=>{setReviewMessage('');setSelected(old=>checked?[...new Set([...old,id])]:old.filter(x=>x!==id))};
  const visibleWritable=visible.filter(writable);
  const selectVisible=()=>setSelected(old=>visibleWritable.every(r=>old.includes(r._id))?old.filter(id=>!visibleWritable.some(r=>r._id===id)):[...new Set([...old,...visibleWritable.map(r=>r._id)])]);
  const persist=j=>{localStorage.setItem(key,JSON.stringify(j));setJournal({...j,entries:j.entries.map(e=>({...e}))})};
  function prepare(){
    setMessage('');setReviewMessage('');
    try{
      if(operation==='assign'&&!destinations.some(n=>n._id===target))throw Error('Select an enabled VPN profile');
      if(journal)throw Error('Restore or explicitly discard the previous rollback journal first');
      if(selected.some(id=>!selectable.some(r=>r._id===id)))throw Error('Selection contains an unsupported or duplicate identifier');
      const entries=selectable.filter(r=>selected.includes(r._id)).map(before=>({before,after:pbrPlan(before,operation,target),status:'not attempted'})).filter(e=>!pbrEqual(e.before,e.after));
      if(!entries.length){setReviewMessage(operation==='assign'?'All selected policies already use the selected VPN. Choose a different destination to reassign them.':'All selected policies already have the requested setting.');return}
      setPreview({site,operation,entries});
    }catch(e){setReviewMessage(e.message)}
  }
  async function apply(rollback=false){
    if(guard.current||locked)return;
    const j=rollback?journal:preview;if(!j||j.site!==site)return;
    guard.current=true;setBusy(true);onBusy(true);setPreview(null);setMessage('');setReviewMessage('Applying changes…');
    try{
      if(!rollback&&localStorage.getItem(key))throw Error('Another rollback journal exists; refresh first');
      const list=await read();
      if(!rollback&&j.operation==='assign'&&!destinations.some(n=>n._id===target))throw Error('Destination is no longer available');
      if(!csrf.current){const r=await fetch('/proxy/network/awg-native/state',{credentials:'same-origin',cache:'no-store'});if(r.ok)csrf.current=r.headers.get('X-CSRF-Token')||''}
      if(!csrf.current)throw Error('No UniFi CSRF token available; no policies changed');
      if(!rollback&&j.entries.some(e=>!pbrEqual(list.find(r=>r._id===e.before._id),e.before)))throw Error('Policies changed since preview. Refresh and retry.');
      persist(j);
      const entries=rollback?j.entries.slice().reverse().filter(e=>e.status!=='not attempted'&&e.status!=='restored'):j.entries;
      await pbrRun({entries,read,write:route=>request(base+'/'+encodeURIComponent(route._id),route),persist:()=>persist(j),rollback});
      const updated=await read();
      if(!entries.every(e=>{const expected=rollback?e.before:e.after;const matches=updated.filter(r=>r._id===expected._id);return matches.length===1&&pbrEqual(matches[0],expected)}))throw Error('Final verification failed; rollback journal retained');
      localStorage.removeItem(key);setJournal(null);setRoutes(updated);
      const reset=pbrResetState();setSearch(reset.search);setSource(reset.source);setSelected(reset.selected);setTarget(reset.target);setOperation(reset.operation);setPreview(reset.preview);
      setReviewMessage(rollback?'Rollback verified.':'All selected changes applied and verified.');
    }catch(e){setReviewMessage('Stopped: '+e.message+'. Review the journal before retrying.')}
    finally{try{setRoutes(await read())}catch(e){setReady(false)}try{await onRefresh()}catch(e){}setBusy(false);guard.current=false;onBusy(false)}
  }
  const btn=(label,fn,off=false,variant='default')=>h(NativeButton,{type:'button',variant,disabled:!!off,onClick:fn},label);
  const opts=(values,placeholder)=>[h('option',{key:'',value:''},placeholder),...values];
  return h('div',{className:'awg-pbr'},h('style',null,'[data-awg-panel] .awg-pbr-tools{display:flex;gap:12px;flex-wrap:wrap;align-items:end;margin:0 0 14px}[data-awg-panel] .awg-pbr-tools>label{flex:1;min-width:140px}[data-awg-panel] .awg-pbr input[type=text]{font:inherit;width:100%;padding:7px;border:1px solid var(--awg-border);border-radius:5px;background:var(--awg-bg);color:inherit}[data-awg-panel] .awg-pbr-scroll{overflow:auto}[data-awg-panel] .awg-pbr button:disabled{opacity:.5;cursor:default}'),
    h('h3',null,'Policy-based routing'),h('p',{className:'awg-muted'},'Manage native UniFi traffic routes. No VPN configuration is modified.'),
    h('div',{className:'awg-pbr-tools',style:{marginTop:12}},
      h('label',null,h('span',{className:'awg-label'},'Search'),h('input',{type:'text',value:search,disabled:disabled,onChange:e=>setSearch(e.target.value),placeholder:'Search policies'})),
      h('label',null,h('span',{className:'awg-label'},'Current interface'),h('select',{value:source,disabled,onChange:e=>setSource(e.target.value)},opts([...new Set(routes.map(r=>r.network_id).filter(Boolean))].map(id=>h('option',{key:id,value:id},networkName(id))),'All interfaces'))),
      btn(loading?'Refreshing…':'Refresh',refresh,loading||busy||locked||!!preview)),
    message&&h('p',{className:'awg-notice',role:'status'},message),
    h('div',{className:'awg-pbr-scroll'},h('table',null,h('thead',null,h('tr',null,h('th',null,h('input',{type:'checkbox','aria-label':'Select visible policies',checked:visibleWritable.length>0&&visibleWritable.every(r=>selected.includes(r._id)),disabled:disabled||!visibleWritable.length,onChange:selectVisible})),['Policy','Interface','Status','Kill Switch'].map(label=>h('th',{key:label},label)))),
      h('tbody',null,visible.map((r,index)=>h('tr',{key:writable(r)?r._id:'readonly-'+index},h('td',null,h('input',{type:'checkbox','aria-label':'Select '+(r.description||r._id),checked:writable(r)&&selected.includes(r._id),disabled:disabled||!writable(r),title:writable(r)?'':'Read-only: unsupported or duplicate policy identifier',onChange:e=>toggle(r._id,e.target.checked)})),h('td',null,r.description||r.name||r._id||'Unnamed policy',!writable(r)&&h('span',{className:'awg-small'},' · Read-only')),h('td',null,networkName(r.network_id)),h('td',null,r.enabled?'Enabled':'Disabled'),h('td',null,r.kill_switch_enabled?'On':'Off')))))),
    !visible.length&&h('p',{className:'awg-muted'},ready?'No matching policies':'Policies unavailable or loading'),
    h('p',{className:'awg-small'},selected.length+' selected · '+(routes.length-selectable.length)+' read-only · selection includes hidden filtered rows'),
    h('div',{className:'awg-pbr-tools',style:{marginTop:12}},
      h('label',null,h('span',{className:'awg-label'},'Action'),h('select',{value:operation,disabled,onChange:e=>{setOperation(e.target.value);setReviewMessage('')}},[['assign','Reassign VPN'],['enable','Enable'],['disable','Disable'],['kill-on','Enable Kill Switch'],['kill-off','Disable Kill Switch']].map(([v,l])=>h('option',{key:v,value:v},l)))),
      operation==='assign'&&h('label',null,h('span',{className:'awg-label'},'Destination VPN'),h('select',{value:target,disabled,onChange:e=>{setTarget(e.target.value);setReviewMessage('')}},opts(destinations.map(n=>h('option',{key:n._id,value:n._id},n.name+(rows.some(r=>r.network?._id===n._id)?' (AmneziaWG)':''))),'Select VPN'))),
      btn('Review changes',prepare,disabled||!selected.length||!!journal||(operation==='assign'&&!target),'primary')),
    h('div',{ref:feedbackRef,role:'status'},reviewMessage&&h('p',{className:'awg-notice'},reviewMessage)),
    preview&&h('section',{className:'awg-section'},h('h3',null,'Confirm '+preview.entries.length+' changes'),h('p',null,'Traffic may be interrupted. Disabling a route or Kill Switch can send traffic outside the VPN. The full existing rule is retained except for the chosen field.'),
      h('ul',null,preview.entries.map(e=>h('li',{key:e.before._id},(e.before.description||e.before._id)+': '+(operation==='assign'?networkName(e.before.network_id)+' → '+networkName(e.after.network_id):operation)))),
      h('div',{className:'awg-actions'},btn('Cancel',()=>{setPreview(null);setReviewMessage('')},busy),btn('Apply changes',()=>apply(),busy||locked,'primary'))),
    journal&&h('section',{className:'awg-section'},h('h3',null,'Rollback journal'),h('p',{className:'awg-small'},'An incomplete or unverified batch is saved in this browser. Rollback stops if a rule has changed independently.'),
      h('ul',null,journal.entries.map(e=>h('li',{key:e.before._id},(e.before.description||e.before._id)+' — '+e.status))),
      h('div',{className:'awg-actions'},btn('Restore previous settings',()=>{if(window.confirm('Restore the policies in this journal?'))apply(true)},busy||locked||!ready,'primary'),btn('Discard journal',()=>{if(window.confirm('Discard rollback information without changing policies?')){localStorage.removeItem(key);setJournal(null)}},busy||locked))));
}

function Panel(){
  const dispatch=Redux.wA(), native=Redux.d4(NetworkSelectors.Zl), policies=Redux.d4(TrafficSelectors.iE);
  const {themeName}=useTheme(), policyPath=usePath(`${Routes.p7}?${Routes.Rp}=${Routes.HJ}`);
  const [snapshot,setSnapshot]=React.useState(null),[error,setError]=React.useState(''),[busy,setBusy]=React.useState('');
  const [form,setForm]=React.useState(null),[tab,setTab]=React.useState('connections'),[confirm,setConfirm]=React.useState(false);
  const [changing,setChanging]=React.useState(null),[policyBusy,setPolicyBusy]=React.useState(false);
  const [fetchError,setFetchError]=React.useState('');
  const upload=React.useRef(null), mounted=React.useRef(true), lastOperation=React.useRef(false),refreshSeq=React.useRef(0);
  const color=(name,fallback)=>Tokens[`desktop-color-${name}-${themeName}`]||fallback;
  const style={'--awg-bg':color('neutral-00',themeName==='dark'?'#131416':'#fff'),'--awg-panel':color('neutral-02',themeName==='dark'?'#202225':'#f5f6f8'),'--awg-border':color('neutral-03',themeName==='dark'?'#303238':'#e6e8eb'),'--awg-blue':color('ublue-06','#4197ff'),'--awg-green':color('green-06','#39b871'),'--awg-red':color('red-06','#f1656d'),'--awg-orange':color('orange-06','#dda645'),'--awg-neutral':color('neutral-06','#858c96')};
  async function api(path,data){
    const response=await fetch('/proxy/network/awg-native/state',{credentials:'same-origin',cache:'no-store'});
    if(!response.ok)throw new Error('AmneziaWG service is unavailable or the UniFi session has expired.');
    if(data===undefined)return response.json();
    const result=await fetch('/proxy/network/awg-native/'+path,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':response.headers.get('X-CSRF-Token')||''},body:JSON.stringify(data)});
    const body=await result.json();if(!result.ok)throw new Error(body.error||'Failed to apply changes');return body;
  }
  async function refresh(force=false){if(lastOperation.current&&!force)return;const seq=++refreshSeq.current;try{const result=await api('state');if(mounted.current&&seq===refreshSeq.current){setSnapshot(result);setFetchError('')}}catch(e){if(mounted.current&&seq===refreshSeq.current)setFetchError(e.message)}}
  React.useEffect(()=>{mounted.current=true;refresh();dispatch(Networks.Sk());dispatch(Traffic.EO());const interval=setInterval(refresh,2000);return()=>{mounted.current=false;clearInterval(interval)}},[]);
  const rows=(snapshot?.connections||[]).map(c=>{const candidates=(native||[]).filter(n=>n.wireguard_client_configuration_filename===marker(c.id)&&(!c.network_id||n._id===c.network_id));const network=candidates.length===1?candidates[0]:undefined;return {...c,...(changing?.id===c.id?{phase:changing.phase}:{}),network,name:network?.name||c.name,policyList:(policies||[]).filter(p=>network&&p.network_id===network._id)}});
  const selected=rows.find(c=>c.id===form?.id);
  const nameOf=id=>rows.find(c=>c.id===id)?.name||'—';
  const status=c=>h('span',{className:'awg-status'},h('span',{className:'awg-dot '+c.phase}),stateName[c.phase]||'Checking');
  const button=(label,onClick,variant='default',disabled=false)=>h(NativeButton,{type:'button',variant,onClick,disabled:!!busy||policyBusy||disabled},label);
  const link=(label,onClick)=>h('button',{type:'button',className:'awg-file',onClick,disabled:!!busy},label);
  const open=c=>{setError('');setConfirm(false);setForm(c?{id:c.id,name:c.name,enabled:c.network?.enabled!==false,backup:c.backup||'',auto_return:c.auto_return!==false,file:null,filename:c.filename}:{id:'',name:'',enabled:true,backup:'',auto_return:true,file:null,filename:''})};
  const close=()=>{if(!busy){setForm(null);setConfirm(false);setError('')}};
  const edit=(key,value)=>setForm(previous=>({...previous,[key]:value}));
  async function perform(label,fn,transition=null){if(lastOperation.current)return;lastOperation.current=true;refreshSeq.current++;setChanging(transition);setBusy(label);setError('');try{await fn()}catch(e){setError(e.message||e.msg||'UniFi failed to apply the change.')}finally{await dispatch(Networks.Sk(undefined,{resolveWithExisting:false})).catch(()=>{});await refresh(true);lastOperation.current=false;if(mounted.current){setBusy('');setChanging(null)}}}
  async function loadFile(event){const file=event.target.files?.[0];if(!file)return;if(file.size>65536){setError('Configuration must not exceed 64 KB');return}try{const text=await file.text();if(!text.includes('[Interface]')||!text.includes('[Peer]'))throw new Error('Select an AmneziaWG configuration with Interface and Peer sections.');setForm(previous=>({...previous,file:text,filename:file.name,name:previous.name||file.name.replace(/\.conf$/i,'')}));setError('')}catch(e){setError(e.message)}event.target.value=''}
  async function saveForm(){
    if(!form.name.trim()||form.name.length>64){setError('Enter a name of up to 64 characters.');return}
    if(!form.id&&!form.file){setError('Upload an AmneziaWG configuration.');return}
    if((!selected?.network||form.enabled)&& (native||[]).filter(n=>n.enabled&&n._id!==selected?.network?._id).length>=i(742220).Ch){setError('Active UniFi VPN client limit reached.');return}
    await perform(form.file?'Checking AWG and internet connectivity…':'Saving settings…',async()=>{
      let prepared=null,record=selected?.network;
      if(selected?.network_id&&!record)throw new Error('Existing UniFi profile association unavailable. Refresh before editing; no duplicate profile will be created.');
      if(form.file){prepared=await api('prepare',{id:form.id||undefined,name:form.name.trim(),config:form.file,filename:form.filename});setForm(previous=>({...previous,id:prepared.id,file:null}));}
      if(!record){
        if(!prepared)prepared=await api('profile',{id:form.id});
        const response=await dispatch(Networks.VS({name:form.name.trim(),enabled:form.enabled,purpose:NetworkTypes.rR.VPN_CLIENT,vpn_type:VpnTypes.EF.WIREGUARD_CLIENT,wireguard_client_mode:NetworkTypes.hS.FILE,wireguard_client_configuration_file:prepared.config,wireguard_client_configuration_filename:prepared.filename,interface_mtu_enabled:true,interface_mtu:1280,mss_clamp:NetworkTypes.dY.AUTO,mss_clamp_ipv6:NetworkTypes.dY.AUTO},{},{resolveWithExisting:false}));
        const id=response?.data?.[0]?._id||response?._id;
        if(!id)throw new Error('UniFi did not return a profile ID. Refresh the list before retrying.');
        record={_id:id};
        await api('attach',{id:prepared.id,network_id:id});
      }else{
        await dispatch(Networks.ux({_id:record._id,name:form.name.trim(),enabled:form.enabled},{},{}));
        if(prepared||!selected?.network_id)await api('attach',{id:prepared?.id||form.id,network_id:record._id});
      }
      await api('settings',{id:prepared?.id||form.id,name:form.name.trim(),backup:form.backup,auto_return:form.auto_return,enabled:form.enabled});
      await dispatch(Networks.Sk(undefined,{resolveWithExisting:false}));
      setForm(null);setConfirm(false);
    },selected&&form.enabled!==selected.enabled?{id:selected.id,phase:form.enabled?'pending':'stopping'}:null);
  }
  async function remove(){
    await perform('Deleting connection…',async()=>{
      if(rows.some(c=>c.backup===selected.id))throw new Error('This connection is used as a backup. Select another backup first.');
      if(selected.policyList.length)throw new Error('Reassign or remove associated UniFi policies first.');
      if(selected.network)await dispatch(Networks.wR(selected.network._id,{},false));
      await dispatch(Networks.Sk(undefined,{resolveWithExisting:false}));
      for(let attempt=0;attempt<8;attempt++){try{await api('delete',{id:selected.id});break}catch(e){if(attempt===7||!e.message.includes('still applying'))throw e;await new Promise(resolve=>setTimeout(resolve,3000))}}
      setForm(null);setConfirm(false);
    });
  }
  const editor=form&&h('aside',{className:'awg-drawer','aria-label':'Connection settings'},
    h('div',{className:'awg-drawer-head'},h('h3',null,form.id?'Connection settings':'Add connection'),link('Close',close)),
    h('input',{type:'file',ref:upload,accept:'.conf',hidden:true,onChange:loadFile,'aria-label':'AmneziaWG configuration'}),
    h('section',{className:'awg-section'},
      selected&&h(React.Fragment,null,status(selected),selected.phase==='fallback'&&h('p',{className:'awg-small'},'Primary server is unavailable or awaiting recovery. Using backup: '+nameOf(selected.active_exit)+' .'),selected.message&&h('p',{className:'awg-small'},selected.message)),
      h('div',{className:'awg-field'},h(NativeInput,{label:'Name',variant:'secondary',width:'100%',value:form.name,onChange:e=>edit('name',e?.target?e.target.value:String(e)),disabled:!!busy,maxLength:64})),
      form.id?h('div',{className:'awg-field'},link(form.filename||'Replace configuration',()=>upload.current.click()),form.file&&h('p',{className:'awg-small'},'The new configuration will be checked after saving.')):h('div',{className:'awg-upload'},button(form.filename||'Upload .conf file',()=>upload.current.click()),h('p',{className:'awg-small'},'The connection will be checked automatically.')),
      h('label',{className:'awg-check'},h('input',{type:'checkbox',checked:form.enabled,onChange:e=>edit('enabled',e.target.checked),disabled:!!busy}),'Enable connection')),
    form.id&&h('section',{className:'awg-section'},h('h3',null,'If the connection fails'),
      h('label',null,h('span',{className:'awg-label'},'Backup connection'),h('select',{value:form.backup,onChange:e=>edit('backup',e.target.value),disabled:!!busy},h('option',{value:''},'No backup'),rows.filter(c=>c.id!==form.id).map(c=>h('option',{key:c.id,value:c.id},c.name+(c.enabled?'':' · disabled'))))),
      h('label',{className:'awg-check'},h('input',{type:'checkbox',checked:form.auto_return,onChange:e=>edit('auto_return',e.target.checked),disabled:!!busy}),'Return to primary'),h('p',{className:'awg-small'},'After three consecutive successful checks.'),
      selected?.phase==='fallback'&&selected.healthy&&button('Use primary',()=>perform('Switching…',()=>api('prefer-primary',{id:selected.id})))),
    selected&&h('section',{className:'awg-section'},h('h3',null,'UniFi policies'),selected.policyList.length?selected.policyList.map(p=>h('span',{className:'awg-policy',key:p._id},p.description||p.name||'Policy')):h('p',{className:'awg-muted'},'No policies yet'),h('div',{className:'awg-field'},h(NativeLink,{to:policyPath},'Configure policies')),h('p',{className:'awg-small'},'Select VPN '+form.name+' and enable Kill Switch. Policies remain active during failover.')),
    selected&&h('details',null,h('summary',null,'Diagnostics'),h('dl',null,
      h('dt',null,'Primary server'),h('dd',null,selected.healthy?'Available':'Unavailable'),
      h('dt',null,'Traffic routed through'),h('dd',null,nameOf(selected.active_exit)),
      h('dt',null,'Primary public IP'),h('dd',null,selected.ip||'—'),
      h('dt',null,'HTTPS probe latency'),h('dd',null,selected.healthy?selected.latency+' ms':'—'),
      h('dt',null,'Last check'),h('dd',null,ago(selected.checked)),
      h('dt',null,'Handshake'),h('dd',null,ago(selected.last_handshake)),
      h('dt',null,'Received / sent'),h('dd',null,formatBytes(selected.received)+' / '+formatBytes(selected.sent)))),
    !form.id&&h('p',{className:'awg-small'},'After creation, assign devices or sites using UniFi policies. This build carries IPv4 traffic.'),
    confirm&&h('div',{className:'awg-notice'},'Delete connection '+form.name+' and its configuration and internal VPN profile?',h('div',{className:'awg-actions'},button('Cancel',()=>setConfirm(false)),button('Delete',remove,'danger'))),
    !confirm&&h('div',{className:'awg-actions'},selected&&button('Delete',()=>setConfirm(true),'danger'),button('Cancel',close),button(form.id?(selected?.network?'Save':'Create UniFi profile'):'Create',saveForm,'primary'))
  );
  const tableRows=rows.map(c=>h('tr',{key:c.id},
    h('td',null,h('button',{className:'awg-name',type:'button',onClick:()=>open(c),disabled:!!busy},c.name)),
    h('td',null,status(c),c.phase==='fallback'&&h('div',{className:'awg-small'},nameOf(c.active_exit))),
    h('td',{className:'awg-extra'},c.backup?nameOf(c.backup):'Not selected'),
    h('td',{className:'awg-extra'},link(c.policyList.length||'None',()=>open(c)))
  ));
  const table=h('table',null,
    h('thead',null,h('tr',null,h('th',null,'Name'),h('th',null,'Status'),h('th',{className:'awg-extra'},'Backup'),h('th',{className:'awg-extra'},'Policies'))),
    h('tbody',null,tableRows));
  const empty=h('div',{className:'awg-empty'},h('h3',null,snapshot?'Your first connection':'Loading…'),h('p',null,'Upload an AmneziaWG configuration. The connection will be checked and a VPN profile created for UniFi policies.'),snapshot&&button('Add connection',()=>open(null),'primary'));
  style['--awg-secondary']=color('neutral-08',themeName==='dark'?'#b7bcc2':'#676f79');
  const list=h('div',{className:'awg-list'},rows.length?h(Statistics,{rows,onOpen:open,theme:themeName,status}):empty);
  return h(NativeLayout,{selectedSection:'amnezia'},h('div',{'data-awg-panel':'',style:{...style,'--awg-radius':i(309130).kc}},h('style',null,CSS),
    h('div',{className:'awg-top'},h('div',null,h('h2',null,'AmneziaWG Client'),h('p',{className:'awg-muted'},'AmneziaWG connections and failover')),h('div',{className:'awg-top-actions'},button('Add connection',()=>{setTab('connections');open(null)},'primary',rows.length>=(snapshot?.limit||4)),h('button',{type:'button',className:'awg-gear',title:'Settings','aria-label':'AmneziaWG settings','aria-pressed':tab==='settings',disabled:!!busy||policyBusy,onClick:()=>{setTab(tab==='settings'?'connections':'settings');setForm(null)}},h('svg',{width:16,height:16,viewBox:'0 0 24 24',fill:'none',stroke:'currentColor',strokeWidth:1.5,'aria-hidden':true},h('path',{d:'M9.5 3h5l.5 3 2 1.2 2.8-1 2.5 4.3L20 12l.3 2.4 2 2-2.5 4.3-2.8-1-2 1.2-.5 3h-5l-.5-3-2-1.2-2.8 1-2.5-4.3 2-2L4 12l-2.3-1.5 2.5-4.3 2.8 1L9 6z',transform:'translate(2 0) scale(.83)'}),h('circle',{cx:12,cy:12,r:3}))))),
    tab==='settings'?h('div',{className:'awg-tabs'},h('button',{type:'button',disabled:policyBusy,onClick:()=>setTab('connections')},'‹ Back to connections'),h('span',null,'Settings')):h('div',{className:'awg-tabs',role:'tablist','aria-label':'AmneziaWG'},['connections','events','policies'].map(value=>h('button',{type:'button',role:'tab','aria-selected':tab===value,key:value,onClick:()=>{if(!busy&&!policyBusy){setTab(value);setForm(null);setConfirm(false)}}},value==='connections'?'Connections':value==='events'?'Events':'Policies'))),
    (error||fetchError||snapshot?.error)&&h('div',{className:'awg-error',role:'alert'},error||fetchError||snapshot.error),busy&&h('div',{className:'awg-notice',role:'status'},busy),
    tab==='settings'?h(Settings,{version:snapshot?.version,healthUrl:snapshot?.health_url,onHealthSave:async url=>{const result=await api('health-check',{url});await refresh(true);return result},onBusy:setPolicyBusy}):tab==='policies'?h(Policies,{native,rows,locked:!!busy,onBusy:setPolicyBusy,onRefresh:()=>dispatch(Traffic.EO())}):tab==='connections'?h('div',{className:'awg-grid'+(form?' awg-editing':'')},list,editor):h('ul',{className:'awg-events'},(snapshot?.events||[]).length?snapshot.events.map((event,index)=>h('li',{key:index},h('time',null,new Date(event.time*1000).toLocaleTimeString()),h('div',null,event.name+': '+event.message))):h('li',null,'No events yet'))
  ));
}
