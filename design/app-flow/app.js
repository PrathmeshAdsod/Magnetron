import {screens,families,records,esc,icon,screenContent} from './screens.js';

// Local review prototype only. No authentication, authorization, upload, provider or API service.
const params=new URLSearchParams(location.search);
const initial=screens.find(x=>x.id===params.get('screen'))||screens[0];
const state={
 screen:initial.id,variant:Object.hasOwn(initial.states,params.get('state'))?params.get('state'):Object.keys(initial.states)[0],
 role:['owner','reviewer','viewer'].includes(params.get('role'))?params.get('role'):'owner',
 frame:params.get('frame')==='1',menuOpen:false,sourceAdded:false,rights:false,record:0,inspector:'record',
 researchCap:'',productionCap:'',directionAccepted:false,revisionRequested:false,invitation:null,
 project:{title:'Support policy edge cases',family:families[0],quantity:1000,goal:'Respond helpfully to policy-boundary support requests without inventing exceptions or facts.',input:'The customer query and the authorized policy context available to the learner.',output:'Structured input/context and a concise target response, with a category and source-group reference.',constraints:'Stay within the supplied policy. Never invent a delivery date, refund approval, or missing file contents.',coverage:'Policy boundaries, missing context, escalation and uncommon request phrasing.'},
 feedback:records.map(()=>({decision:'',scope:'record',comment:'',saved:false}))
};
if(state.frame)document.body.classList.add('frame-mode');
const viewedStates={[state.screen]:state.variant};
const app=document.getElementById('app'),controls=document.getElementById('review-controls'),dialog=document.getElementById('action-dialog'),toast=document.getElementById('toast');
let toastTimer,dialogOpener;
const projectFields={'project-title':'title','project-family':'family','project-quantity':'quantity','project-goal':'goal','project-input':'input','project-output':'output','project-constraints':'constraints','project-coverage':'coverage'};
const canEdit=()=>state.role!=='viewer'&&state.variant!=='permission';
const canApprove=()=>state.role==='owner'&&state.variant!=='permission'&&state.variant!=='stale';
function notify(text){clearTimeout(toastTimer);toast.textContent=text;toastTimer=setTimeout(()=>{toast.textContent='';},6500);}
function urlFor(id,variant){let u=new URL(location.href);u.searchParams.set('screen',id);u.searchParams.set('state',variant);u.searchParams.set('role',state.role);return u;}
function reviewControls(){
 const index=screens.findIndex(x=>x.id===state.screen),meta=screens[index];
 controls.innerHTML=`<div class="review-toolbar"><div class="review-title"><strong>Magnetron / Flow review</strong><span>Prototype controls · Fixture data only</span></div><a href="index.html">All screens ↗</a><label class="review-jump">Screen <select id="screen-select" aria-label="Jump to a screen">${screens.map((x,i)=>`<option value="${x.id}"${state.screen===x.id?' selected':''}>${String(i+1).padStart(2,'0')} · ${x.name}</option>`).join('')}</select></label><label class="review-variant">State <select id="state-select" aria-label="Screen state">${Object.entries(meta.states).map(([id,name])=>`<option value="${id}"${state.variant===id?' selected':''}>${name}</option>`).join('')}</select></label><label class="review-role-label">Role <select id="role-select" aria-label="Example role"><option value="owner"${state.role==='owner'?' selected':''}>Owner</option><option value="reviewer"${state.role==='reviewer'?' selected':''}>Reviewer</option><option value="viewer"${state.role==='viewer'?' selected':''}>Read-only</option></select></label><div class="review-steps"><button class="btn compact" type="button" data-action="previous-screen" ${index===0?'disabled':''} aria-label="Previous prototype screen">←</button><span>${index+1} / ${screens.length}</span><button class="btn compact" type="button" data-action="next-screen" ${index===screens.length-1?'disabled':''} aria-label="Next prototype screen">→</button></div></div>`;
 measureToolbar();
}
function measureToolbar(){document.documentElement.style.setProperty('--review-height',`${state.frame?0:controls.getBoundingClientRect().height}px`);}
new ResizeObserver(measureToolbar).observe(controls);
function render({focus=true,focusId=''}={}){
 const meta=screens.find(x=>x.id===state.screen);
 document.title=`Magnetron — ${meta.name} / Flow preview`;
 reviewControls();app.innerHTML=screenContent(state);
 if(focus){let target=focusId?document.getElementById(focusId):document.getElementById('screen-title')||document.getElementById('screen-content');target?.focus({preventScroll:true});}
}
function navigate(id,variant,replace=false){
 const meta=screens.find(x=>x.id===id);if(!meta)return;
 viewedStates[state.screen]=state.variant;
 state.screen=id;state.variant=Object.hasOwn(meta.states,variant)?variant:(viewedStates[id]||Object.keys(meta.states)[0]);state.menuOpen=false;
 viewedStates[id]=state.variant;
 history[replace?'replaceState':'pushState']({},'',urlFor(id,state.variant));
 render();window.scrollTo({top:0,behavior:'instant'});toast.textContent='';
}
function setVariant(variant){if(!Object.hasOwn(screens.find(x=>x.id===state.screen).states,variant))return;state.variant=variant;viewedStates[state.screen]=variant;history.replaceState({},'',urlFor(state.screen,variant));render();window.scrollTo({top:0,behavior:'instant'});}
addEventListener('popstate',()=>{const q=new URLSearchParams(location.search),meta=screens.find(x=>x.id===q.get('screen'))||screens[0];state.screen=meta.id;state.variant=Object.hasOwn(meta.states,q.get('state'))?q.get('state'):Object.keys(meta.states)[0];if(['owner','reviewer','viewer'].includes(q.get('role')))state.role=q.get('role');state.menuOpen=false;render();});
function closeDialog(){dialog.close();}
function openDialog(title,body,action='',label='Continue',danger=false){
 dialogOpener=document.activeElement;
 document.getElementById('dialog-content').innerHTML=`<div class="dialog-pad"><div class="dialog-top"><span class="eyebrow">Local flow preview</span><button type="button" data-action="close-dialog" aria-label="Close dialog" autofocus>×</button></div><h2 id="dialog-title">${title}</h2>${body}<div class="actions"><button type="button" class="btn" data-action="close-dialog">${action?'Back':'Close'}</button>${action?`<button type="button" class="btn primary" data-action="${action}">${label}${danger?'':icon('arrow')}</button>`:''}</div></div>`;
 dialog.showModal();
}
dialog.addEventListener('close',()=>{if(dialogOpener?.isConnected)dialogOpener.focus();else document.getElementById('screen-title')?.focus({preventScroll:true});});
dialog.addEventListener('keydown',e=>{if(e.key!=='Tab')return;let items=[...dialog.querySelectorAll('button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled])')].filter(x=>x.getClientRects().length);if(e.shiftKey&&document.activeElement===items[0]){e.preventDefault();items.at(-1)?.focus();}else if(!e.shiftKey&&document.activeElement===items.at(-1)){e.preventDefault();items[0]?.focus();}});
function requireEdit(){if(canEdit())return true;notify('This example role can inspect the view but cannot change it.');return false;}
function requireApprover(){if(canApprove())return true;notify('An authorized approver and current versions are required. No action was taken.');return false;}
function saveFeedback(){const f=state.feedback[state.record];f.saved=true;render({focusId:'save-feedback-focus'});notify(`${records[state.record].id}: ${f.decision==='keep'?'direction accepted':'changes requested'}. Scope: ${f.scope}. Saved only in this page session.`);}

document.addEventListener('input',event=>{
 const element=event.target;
 if(projectFields[element.id])state.project[projectFields[element.id]]=element.value;
 if(element.id==='feedback-comment'){let f=state.feedback[state.record];f.comment=element.value;f.saved=false;document.getElementById('feedback-status').textContent='Unsaved feedback in this page session.';}
});
document.addEventListener('change',event=>{
 const e=event.target;
 if(e.id==='screen-select'){navigate(e.value);return;}
 if(e.id==='state-select'){setVariant(e.value);return;}
 if(e.id==='role-select'){state.role=e.value;history.replaceState({},'',urlFor(state.screen,state.variant));render();return;}
 if(e.id==='source-rights')state.rights=e.checked;
 if(e.id==='project-family'){
   state.project.family=e.value;
   render({focusId:'project-family'});return;
 }
 if(e.id==='feedback-scope'){
   let f=state.feedback[state.record];f.scope=e.value;f.saved=false;render({focusId:'feedback-scope'});
 }
});

document.addEventListener('click',event=>{
 const target=event.target.closest('button,a');if(!target)return;
 if(target.matches(':disabled'))return;
 if(target.dataset.nav){navigate(target.dataset.nav);return;}
 if(target.dataset.state){setVariant(target.dataset.state);return;}
 if(target.dataset.record!==undefined){state.record=Number(target.dataset.record);state.inspector='record';render({focusId:'record-tab'});return;}
 if(target.dataset.inspector){state.inspector=target.dataset.inspector;render({focusId:state.inspector==='record'?'record-tab':'checks-tab'});return;}
 if(target.dataset.setting){setVariant(target.dataset.setting);document.getElementById(`settings-${target.dataset.setting}`)?.focus({preventScroll:true});return;}
 if(target.dataset.decision){if(!requireEdit())return;let f=state.feedback[state.record];f.decision=target.dataset.decision;f.saved=false;render({focus:false});app.querySelector(`[data-decision="${f.decision}"]`)?.focus({preventScroll:true});return;}
 const action=target.dataset.action;if(!action)return;
 const index=screens.findIndex(x=>x.id===state.screen);
 switch(action){
 case 'next-screen':navigate(screens[Math.min(index+1,screens.length-1)].id);break;
 case 'previous-screen':navigate(screens[Math.max(index-1,0)].id);break;
 case 'toggle-menu':state.menuOpen=!state.menuOpen;render({focus:false});app.querySelector(state.menuOpen?'.sidebar-close':'.mobile-menu')?.focus({preventScroll:true});break;
 case 'close-menu':state.menuOpen=false;render({focus:false});app.querySelector('.mobile-menu')?.focus({preventScroll:true});break;
 case 'enter':navigate('projects');break;
 case 'email-notice':notify('Verification email preview only. No email was sent.');break;
 case 'retry':setVariant(state.screen==='projects'?'filled':'normal');notify('The local example view was restored. No remote request was retried.');break;
 case 'add-source':if(requireEdit()){state.sourceAdded=true;render({focus:false});notify('Included authored source attached. No private file was opened or uploaded.');}break;
 case 'save-feedback':{
   if(!requireEdit())break;const f=state.feedback[state.record];if(!f.decision){document.getElementById('feedback-status').textContent='Choose Looks right or Needs changes before saving.';app.querySelector('[data-decision]')?.focus();break;}
   if(f.scope==='record'){saveFeedback();break;}
   openDialog('Confirm the feedback scope.',`<p>This feedback applies to <strong>${f.scope==='project'?'the entire project':esc(records[state.record].category)}</strong>, beyond this individual record.</p><p>Its interpretation must be checked on fresh cases and regressions before changing a production method. Other records are not automatically marked accepted.</p>`,'confirm-feedback','Apply this feedback scope');break;
 }
 case 'confirm-feedback':closeDialog();saveFeedback();break;
 case 'sampling':openDialog('Representative, not cherry-picked.',`<p>A real preview must document its sampling method, coverage, requirement and generation-policy versions, and any missing slices.</p><p>This design uses three authored policy fixtures. They are not a representative benchmark or live generation result. Source groups, preference calibration and fresh qualification remain distinct.</p>`);break;
 case 'accept-preview':
   if(requireEdit()&&!state.revisionRequested&&state.feedback.every(f=>f.saved&&f.decision==='keep'))openDialog('Accept this sample direction?',`<p>This records your preference for <strong>PREVIEW v1</strong>. It authorizes no production spending.</p><p>The method still needs fresh qualification. Production later binds the qualified versions, quantity, rights and spend ceiling.</p>`,'confirm-direction','Accept direction');break;
 case 'confirm-direction':closeDialog();state.directionAccepted=true;navigate('qualification','pending');notify('Direction accepted in this local preview. No production was authorized.');break;
 case 'request-revision':if(requireEdit()){state.directionAccepted=false;state.revisionRequested=true;navigate('research');notify('Illustrative revision request saved. No research job was started.');}break;
 case 'confirm-research':if(requireApprover()){closeDialog();navigate('research');notify('Research authorization preview only. No funds were reserved or providers contacted.');}break;
 case 'confirm-production':if(requireApprover()){closeDialog();navigate('production','normal');notify('Production authorization preview only. No order or billable job was created.');}break;
 case 'pause-production':if(requireApprover())openDialog('Pause new batches?',`<p>New admission stops. Already-submitted remote attempts may still return and must be reconciled.</p><p>This is a local state preview. It does not pause a real worker or guarantee a refund.</p>`,'confirm-pause','Pause new batches',true);break;
 case 'confirm-pause':closeDialog();setVariant('paused');break;
 case 'cancel-production':if(requireApprover())openDialog('Request cancellation?',`<p>Stop admitting new work and reconcile in-flight results and possible charges. Cancellation will remain <strong>requested</strong> until reconciliation is complete.</p>`,'confirm-cancel-production','Request cancellation',true);break;
 case 'confirm-cancel-production':closeDialog();setVariant('canceling');break;
 case 'cancel-research':if(requireApprover())openDialog('Request research cancellation?',`<p>Stop new research admission. Existing provider attempts may finish or have uncertain cost exposure. A request is not a completed cancellation.</p>`,'confirm-cancel-research','Request cancellation',true);break;
 case 'confirm-cancel-research':closeDialog();setVariant('canceling');break;
 case 'production-scope':openDialog('The authorized order scope.',`<p>Illustrative requirement <strong>REQ v1</strong>, preview <strong>PREVIEW v1</strong>, policy <strong>POLICY v1</strong> and evaluator <strong>EVAL v1</strong>.</p><p>Quantity: ${esc(state.project.quantity)} qualified records. Production ceiling: ${state.productionCap?`USD ${esc(state.productionCap)} entered in the demo`:'not entered in this preview'}. No actual grant exists.</p>`);break;
 case 'release-requirements':openDialog('Release remains independent.',`<p>Required qualified quantity and coverage, complete audits, artifact integrity, eligible use, current approval and export permissions must all hold.</p><p>A customer, generator or evaluator cannot waive a mandatory release gate. The delivery screen shows a separate illustrative released state.</p>`);break;
 case 'download':
   if(!requireApprover()||state.variant==='revoked')break;
   openDialog('Download the included fixture?',`<p>The ZIP contains <strong>3 authored example records</strong>, a schema, file hashes, split mapping, usage information and an evidence/limitations note.</p><p>No real dataset order was produced. This is not a qualified dataset or a model-performance result.</p><a class="btn primary" href="fixtures/dataset-fixture.zip" download>Download fixture ZIP ${icon('download')}</a>`);break;
 case 'invite':setVariant('invitations');break;
 case 'close-dialog':closeDialog();break;
 }
});

document.addEventListener('submit',event=>{
 const form=event.target;if(!(form instanceof HTMLFormElement))return;event.preventDefault();
 if(!form.reportValidity())return;
 const data=new FormData(form);
 switch(form.id){
 case 'access-form':navigate('projects');break;
 case 'recovery-form':openDialog('Reset request preview.',`<p>If a matching account existed, a real recovery flow would send instructions without exposing whether the account exists.</p><p>No lookup or email occurred in this prototype.</p>`);break;
 case 'brief-form':
   if(!requireEdit())break;
   Object.entries(projectFields).forEach(([field,key])=>{if(data.has(field))state.project[key]=data.get(field);});state.rights=data.has('source-rights');navigate('agreement');break;
 case 'research-form':
   if(!requireApprover())break;state.researchCap=data.get('research-cap');
   openDialog('Confirm the research boundary.',`<p>Requirement <strong>REQ v1</strong>, confirmed source rights and the described training/evaluation purpose.</p><p>Research ceiling: <strong>USD ${esc(state.researchCap)}</strong>, entered by you for this demo. Production remains unauthorized.</p><p>This confirms only a local interaction preview; no spending or remote work occurs.</p>`,'confirm-research','Confirm research preview');break;
 case 'production-form':
   if(!requireApprover())break;state.productionCap=data.get('production-cap');
   openDialog('Confirm the production boundary.',`<p>${esc(state.project.quantity)} qualified records, bound to <strong>REQ v1 / PREVIEW v1 / POLICY v1 / EVAL v1 / RIGHTS v1</strong>.</p><p>Production ceiling: <strong>USD ${esc(state.productionCap)}</strong>, entered in this demo. Material version changes invalidate the affected grant.</p><p>No real authorization, funds reservation, or provider call is created.</p>`,'confirm-production','Confirm production preview');break;
 case 'clarification-form':if(requireEdit()){state.revisionRequested=true;setVariant('normal');notify('Clarification saved in this page session. A real interpretation change would create a new version.');}break;
 case 'invite-form':
   if(!requireApprover())break;state.invitation={email:data.get('invite-email'),role:data.get('invite-role')};render({focusId:'invite-email'});notify('Invitation draft prepared locally. No email was sent and no membership was created.');break;
 case 'preferences-form':if(requireApprover())notify('Preferences preview saved in page memory only. No retention policy or stored data changed.');break;
 }
});
document.addEventListener('keydown',event=>{
 if(event.key==='Escape'&&state.menuOpen){state.menuOpen=false;render({focus:false});app.querySelector('.mobile-menu')?.focus();}
 if(event.key==='Tab'&&state.menuOpen&&!dialog.open){
   const items=[...app.querySelectorAll('.sidebar button:not([disabled]), .sidebar a[href]')].filter(x=>x.getClientRects().length);
   if(event.shiftKey&&document.activeElement===items[0]){event.preventDefault();items.at(-1)?.focus();}
   else if(!event.shiftKey&&document.activeElement===items.at(-1)){event.preventDefault();items[0]?.focus();}
 }
 if(event.target.matches('[role=tab]')&&['ArrowLeft','ArrowRight','Home','End'].includes(event.key)){
   const tabs=[...event.target.closest('[role=tablist]').querySelectorAll('[role=tab]')];let index=tabs.indexOf(event.target);index=event.key==='Home'?0:event.key==='End'?tabs.length-1:(index+(event.key==='ArrowRight'?1:tabs.length-1))%tabs.length;event.preventDefault();tabs[index].click();
 }
});
matchMedia('(min-width:801px)').addEventListener('change',event=>{if(event.matches&&state.menuOpen){state.menuOpen=false;render({focus:false});}});
document.addEventListener('dragover',e=>{if(e.target.closest('[data-drop-zone]'))e.preventDefault();});
document.addEventListener('drop',e=>{if(e.target.closest('[data-drop-zone]')){e.preventDefault();notify('Use the included example source. This prototype does not read or upload private files.');}});
render({focus:false});
