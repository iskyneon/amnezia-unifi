"use strict";
i.d(t,{A:()=>Settings});
const React=i(602086),h=React.createElement,Button=i(997872).A,Input=i(206725).A;
function Settings({version,healthUrl,onHealthSave}={}){
 const [health,setHealth]=React.useState(healthUrl||'');
 React.useEffect(()=>{setHealth(healthUrl||'')},[healthUrl]);
 const healthSection=h('section',{className:'awg-section',style:{marginBottom:16}},h('h3',null,'Health Check'),h(Input,{label:'Check URL',type:'text',variant:'secondary',width:'100%',value:health,onChange:e=>setHealth(e?.target?e.target.value:String(e))}),h('p',{className:'awg-small'},'HTTPS endpoint tested independently through every enabled tunnel. Default: https://1.1.1.1/cdn-cgi/trace'),h('div',{className:'awg-actions'},h(Button,{type:'button',variant:'primary',disabled:!healthUrl||!health.trim()||health===healthUrl,onClick:()=>onHealthSave(health.trim())},'Save')));
 const[state,setState]=React.useState(null),[form,setForm]=React.useState(null),[error,setError]=React.useState(''),[busy,setBusy]=React.useState(false),[saved,setSaved]=React.useState(false);
 const mounted=React.useRef(true);
 const fields=s=>({...s,allow:s.allow.join('\n'),password:'',repeat:''});
 async function api(data){
  const r=await fetch('/proxy/network/awg-native/panel/state',{credentials:'same-origin',cache:'no-store'});
  if(!r.ok)throw Error('UniFi session expired or settings service unavailable.');
  if(!data)return r.json();
  const response=await fetch('/proxy/network/awg-native/panel/configure',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':r.headers.get('X-CSRF-Token')||''},body:JSON.stringify(data)});
  const result=await response.json();if(!response.ok)throw Error(result.error||'Failed to save settings');return result;
 }
 React.useEffect(()=>{mounted.current=true;api().then(s=>{if(mounted.current){setState(s);setForm(fields(s))}}).catch(e=>setError(e.message));return()=>{mounted.current=false}},[]);
 const edit=(key,value)=>{setForm(f=>({...f,[key]:value}));setSaved(false);setError('')};
 async function save(){
  if(form.enabled&&form.password!==form.repeat){setError('Passwords do not match');return}
  setBusy(true);setSaved(false);setError('');
  try{const s=await api({...form,allow:form.allow.split(/[\s,;]+/).filter(Boolean)});setState(s);setForm(fields(s));setSaved(true)}catch(e){setError(e.message)}finally{setBusy(false)}
 }
 const input=(key,label,type='text',placeholder='')=>h(Input,{label,type,placeholder,value:String(form[key]),variant:'secondary',width:'100%',disabled:busy,autoComplete:type==='password'?'new-password':'off',onChange:e=>edit(key,e.target.value)});
 const about=h('section',{className:'awg-section',style:{marginTop:16}},h('h3',null,'About'),h('p',{className:'awg-muted',style:{marginTop:8}},'AmneziaWG Client'),h('p',{style:{marginTop:12}},'Release: '+(version||'Unavailable')),h('p',{style:{marginTop:6}},'Release channel: Experimental · IPv4'),h('p',{style:{marginTop:6}},'Maintained fork: iskyneon'),h('p',{style:{marginTop:12}},h('a',{href:'https://github.com/iskyneon/amnezia-unifi',target:'_blank',rel:'noopener noreferrer',className:'awg-file'},'GitHub repository ↗')));
 if(!form)return h('div',{className:'awg-access',style:{maxWidth:760}},h('p',{className:'awg-muted'},error||'Loading settings…'),healthSection,about);
 return h('div',{className:'awg-access',style:{maxWidth:760}},
  h('style',null,'[data-awg-panel] .awg-access textarea{font:inherit;width:100%;min-height:84px;padding:8px;border:1px solid var(--awg-border);border-radius:5px;background:var(--awg-bg);color:inherit}[data-awg-panel] .awg-access-fields{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}@media(max-width:900px){[data-awg-panel] .awg-access-fields{grid-template-columns:1fr}}'),
  healthSection,
  h('h3',null,'Remote access'),h('p',{className:'awg-muted'},'A separate HTTPS address for AmneziaWG management. Sign in with the panel password.'),
  h('label',{className:'awg-check'},h('input',{type:'checkbox',checked:form.enabled,disabled:busy,onChange:e=>edit('enabled',e.target.checked)}),'Enable remote access'),
  form.enabled&&h('section',{className:'awg-section',style:{marginTop:14}},
   input('port','HTTPS port'),
   h('div',{className:'awg-access-fields'},input('password',state.has_password?'New password · optional':'Panel password','password',state.has_password?'Leave blank to keep existing password':'At least 12 characters'),input('repeat','Repeat password','password')),
   h('div',{className:'awg-field'},h('label',null,h('span',{className:'awg-label'},'Who can connect'),h('select',{value:form.allow_any?'any':'list',disabled:busy,onChange:e=>edit('allow_any',e.target.value==='any')},h('option',{value:'list'},'Specified IPs and subnets only'),h('option',{value:'any'},'Any IP · password required')))),
   !form.allow_any&&h('div',{className:'awg-field'},h('label',null,h('span',{className:'awg-label'},'Allowed public IPv4 addresses or subnets'),h('textarea',{value:form.allow,disabled:busy,onChange:e=>edit('allow',e.target.value),placeholder:'203.0.113.10\n198.51.100.0/24'})),h('p',{className:'awg-small'},'One per line. Enter the public IP of the device you will connect from. The restriction also applies when testing this address from the local network.')),
   form.allow_any&&h('p',{className:'awg-small'},'The sign-in page will be accessible from any IPv4 address. Use a unique password.')),
  (error||state.error)&&h('p',{className:'awg-error',role:'alert',style:{marginTop:16}},error||state.error),
  saved&&h('p',{className:'awg-notice',role:'status'},state.enabled?'Remote access enabled. All previous remote panel sessions have ended.':'Remote access disabled. Port closed.'),
  h('div',{className:'awg-actions'},h(Button,{variant:'primary',type:'button',disabled:busy,onClick:save},busy?'Applying…':'Save')),
  state.enabled&&h('section',{className:'awg-section',style:{marginTop:16}},h('h3',null,state.running?'Panel available at':'Waiting for startup'),
   state.addresses.filter(a=>a.public).map(a=>h('p',{key:a.ip,style:{marginBottom:8}},h('a',{href:'https://'+a.ip+':'+state.port+'/',target:'_blank',rel:'noopener noreferrer',className:'awg-file'},'https://'+a.ip+':'+state.port+'/'))),
   !state.addresses.some(a=>a.public)&&h('p',{className:'awg-small'},'No public IPv4 address was found on the gateway. If behind another router, forward the selected TCP port. Direct access does not work with CGNAT.'),
   h('p',{className:'awg-small'},'The panel uses its own certificate; the browser will display a trust warning. Verify the fingerprint before signing in. The panel address changes when the public IP changes.'),
   h('details',null,h('summary',null,'Certificate and local network testing'),h('p',{className:'awg-small',style:{overflowWrap:'anywhere'}},'SHA-256: '+state.fingerprint),state.addresses.filter(a=>a.interface.startsWith('br')).map(a=>h('p',{className:'awg-small',key:a.ip},'https://'+a.ip+':'+state.port+'/')))),
  h('p',{className:'awg-small',style:{marginTop:12}},'Remote access settings can only be changed here in the local UniFi interface. Removing the panel also removes its external port and access rules.'),
  about
 );
}
