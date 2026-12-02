"use strict";
i.d(t,{A:()=>Settings});
const React=i(602086),h=React.createElement,Button=i(997872).A,Input=i(206725).A;
function Settings({version,healthUrl,onHealthSave,onBusy}={}){
 const [health,setHealth]=React.useState(healthUrl||''),[baseline,setBaseline]=React.useState(healthUrl||'');
 const [state,setState]=React.useState(null),[form,setForm]=React.useState(null),[error,setError]=React.useState(''),[busy,setBusy]=React.useState(false),[saved,setSaved]=React.useState(false);
 const mounted=React.useRef(true),guard=React.useRef(false),healthEdited=React.useRef(false);
 React.useEffect(()=>{if(!healthEdited.current){setHealth(healthUrl||'');setBaseline(healthUrl||'')}},[healthUrl]);
 const fields=s=>({...s,allow:(s.allow||[]).join('\n'),password:'',repeat:''});
 const comparable=f=>JSON.stringify([f.enabled, f.enabled?String(f.port):'',f.enabled?!!f.allow_any:false,f.enabled&&!f.allow_any?f.allow.split(/[\s,;]+/).filter(Boolean).sort():[],f.enabled?f.password:'',f.enabled?f.repeat:'']);
 const remoteDirty=!!form&&!!state&&comparable(form)!==comparable(fields(state));
 const healthDirty=health.trim()!==baseline,dirty=remoteDirty||healthDirty;
 async function api(data){
  const r=await fetch('/proxy/network/awg-native/panel/state',{credentials:'same-origin',cache:'no-store'});
  if(!r.ok)throw Error('UniFi session expired or settings service unavailable.');
  if(!data)return r.json();
  const response=await fetch('/proxy/network/awg-native/panel/configure',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':r.headers.get('X-CSRF-Token')||''},body:JSON.stringify(data)});
  const result=await response.json();if(!response.ok)throw Error(result.error||'Failed to save remote access settings');return result;
 }
 React.useEffect(()=>{mounted.current=true;api().then(s=>{if(mounted.current){setState(s);setForm(fields(s))}}).catch(e=>setError(e.message));return()=>{mounted.current=false}},[]);
 const edit=(key,value)=>{setForm(f=>({...f,[key]:value}));setSaved(false);setError('')};
 const editHealth=value=>{healthEdited.current=true;setHealth(value);setSaved(false);setError('')};
 function discard(){healthEdited.current=false;setHealth(baseline);if(state)setForm(fields(state));setError('');setSaved(false)}
 async function save(){
  if(guard.current||!dirty)return;
  if(remoteDirty&&form.enabled&&form.password!==form.repeat){setError('Passwords do not match');return}
  if(healthDirty){try{const u=new URL(health.trim());if(u.protocol!=='https:'||u.username||u.password||u.hash||u.port&&u.port!=='443')throw Error()}catch(e){setError('Enter an HTTPS check URL without credentials, fragment or custom port.');return}}
  guard.current=true;setBusy(true);onBusy?.(true);setSaved(false);setError('');
  let healthApplied=false;
  try{
   if(healthDirty){const url=health.trim();await onHealthSave(url);setBaseline(url);setHealth(url);healthEdited.current=false;healthApplied=true}
   if(remoteDirty){const s=await api({...form,allow:form.allow.split(/[\s,;]+/).filter(Boolean)});setState(s);setForm(fields(s))}
   setSaved(true)
  }catch(e){setError((healthApplied?'Health Check saved. Remote access not saved: ':'')+e.message)}
  finally{guard.current=false;setBusy(false);onBusy?.(false)}
 }
 const row=(label,content,help)=>h('div',{className:'awg-settings-row'},h('div',{className:'awg-settings-label'},label),h('div',{className:'awg-settings-value'},content,help&&h('p',{className:'awg-small'},help)));
 const input=(key,label,type='text',placeholder='')=>h(Input,{'aria-label':label,type,placeholder,value:String(form[key]??''),variant:'secondary',width:'100%',disabled:busy,autoComplete:type==='password'?'new-password':'off',onChange:e=>edit(key,e?.target?e.target.value:String(e))});
 const section=(title,...children)=>h('section',{className:'awg-settings-group'},h('h3',null,title),...children);
 return h('div',{className:'awg-settings'},
  h('style',null,`[data-awg-panel] .awg-settings{max-width:950px;padding:4px 0;background:transparent}
[data-awg-panel] .awg-settings-group{padding:16px 0;border-bottom:1px solid var(--awg-border);background:transparent}
[data-awg-panel] .awg-settings-group:first-of-type{padding-top:6px}
[data-awg-panel] .awg-settings-group h3{margin:0 0 16px;font-weight:600}
[data-awg-panel] .awg-settings-row{display:grid;grid-template-columns:180px minmax(0,1fr);gap:20px;align-items:start;margin:0 0 12px}
[data-awg-panel] .awg-settings-row:last-child{margin-bottom:0}
[data-awg-panel] .awg-settings-label{padding:7px 0;color:var(--awg-neutral)}
[data-awg-panel] .awg-settings-value{min-width:0}
[data-awg-panel] .awg-settings-value .awg-small{margin-top:5px;line-height:1.5}
[data-awg-panel] .awg-settings-value textarea{font:inherit;width:100%;min-height:84px;padding:8px;border:1px solid var(--awg-border);border-radius:5px;background:var(--awg-bg);color:inherit}
[data-awg-panel] .awg-settings-value .awg-check{margin:5px 0}
[data-awg-panel] .awg-settings-footer{display:flex;align-items:center;justify-content:flex-end;gap:8px;position:sticky;bottom:0;background:var(--awg-bg);padding:14px 0;z-index:2;border-top:1px solid var(--awg-border)}
[data-awg-panel] .awg-settings-about{font-size:inherit}
@media(max-width:700px){[data-awg-panel] .awg-settings-row{grid-template-columns:minmax(0,1fr);gap:4px}[data-awg-panel] .awg-settings-label{padding:0}}`),
  section('Health Check',row('Check URL',h(Input,{'aria-label':'Check URL',type:'text',variant:'secondary',width:'100%',value:health,disabled:busy||!baseline,onChange:e=>editHealth(e?.target?e.target.value:String(e))}),'HTTPS endpoint tested independently through every enabled tunnel. Default: https://1.1.1.1/cdn-cgi/trace')),
  section('Remote access',!form?h('p',{className:'awg-muted'},error||'Loading remote access settings…'):h(React.Fragment,null,
   row('Remote access',h('label',{className:'awg-check'},h('input',{type:'checkbox',checked:form.enabled,disabled:busy,onChange:e=>edit('enabled',e.target.checked)}),'Enable remote access'),'A separate HTTPS address for AmneziaWG management. Sign in with the panel password.'),
   form.enabled&&h(React.Fragment,null,
    row('HTTPS port',input('port','HTTPS port')),
    row(state.has_password?'New password':'Panel password',input('password','Panel password','password',state.has_password?'Leave blank to keep existing password':'At least 12 characters')),
    row('Repeat password',input('repeat','Repeat password','password')),
    row('Who can connect',h('select',{value:form.allow_any?'any':'list',disabled:busy,onChange:e=>edit('allow_any',e.target.value==='any')},h('option',{value:'list'},'Specified IPs and subnets only'),h('option',{value:'any'},'Any IP · password required')),form.allow_any?'The sign-in page will be accessible from any IPv4 address. Use a unique password.':null),
    !form.allow_any&&row('Allowed IPv4 addresses',h('textarea',{value:form.allow,disabled:busy,onChange:e=>edit('allow',e.target.value),placeholder:'203.0.113.10\n198.51.100.0/24'}),'One public IP or subnet per line. Restrictions also apply when testing locally.')),
   state.enabled&&row(state.running?'Panel available at':'Waiting for startup',h(React.Fragment,null,
    state.addresses.filter(a=>a.public).map(a=>h('p',{key:a.ip},h('a',{href:'https://'+a.ip+':'+state.port+'/',target:'_blank',rel:'noopener noreferrer',className:'awg-file'},'https://'+a.ip+':'+state.port+'/'))),
    !state.addresses.some(a=>a.public)&&h('p',{className:'awg-small'},'No public IPv4 address found. Port forwarding may be required; CGNAT does not support direct access.'),
    h('p',{className:'awg-small'},'Verify the self-signed certificate fingerprint before signing in. The address changes when the public IP changes.'),
    h('details',null,h('summary',null,'Certificate and local network testing'),h('p',{className:'awg-small',style:{overflowWrap:'anywhere'}},'SHA-256: '+state.fingerprint),state.addresses.filter(a=>a.interface.startsWith('br')).map(a=>h('p',{className:'awg-small',key:a.ip},'https://'+a.ip+':'+state.port+'/'))))),
   row('',h('p',{className:'awg-small'},'Remote access can only be configured in the local UniFi interface. Removing the panel removes its external port and access rules.')))),
  section('About',row('Release',version||'Unavailable'),row('Release channel','Experimental · IPv4'),row('Maintained fork','iskyneon'),row('Repository',h('a',{href:'https://github.com/iskyneon/amnezia-unifi',target:'_blank',rel:'noopener noreferrer',className:'awg-file'},'GitHub repository ↗'))),
  (error||state?.error)&&h('p',{className:'awg-error',role:'alert'},error||state.error),
  saved&&h('p',{className:'awg-notice',role:'status'},'Settings saved.'),
  h('div',{className:'awg-settings-footer'},dirty&&h('span',{className:'awg-muted',style:{marginRight:'auto'}},'Unsaved changes'),h(Button,{type:'button',variant:'default',disabled:busy||!dirty,onClick:discard},'Discard'),h(Button,{type:'button',variant:'primary',disabled:busy||!dirty||!baseline||!health.trim(),onClick:save},busy?'Applying…':'Save changes'))
 );
}
