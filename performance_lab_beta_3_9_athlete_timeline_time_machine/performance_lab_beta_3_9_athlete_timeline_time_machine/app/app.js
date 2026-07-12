
const WORKOUT_BUILDER_FALLBACK = {"version":"3.5.4-offline-fallback","title":"Workout Builder V1","generated_at":"2026-07-11T21:22:09","ftp_w":198,"readiness":74,"primary_template":"threshold","athlete_context":{"archetype":"Threshold builder","limiter":null,"coach_session":"Sweet spot, tempo, or controlled threshold","prediction_context":"Uses current bounded FTP forecast and readiness context."},"controls":{"durations":[35,45,60,75,90],"workout_types":["endurance","sweet_spot","threshold","vo2","recovery"],"ftp_range":[100,400]},"templates":[{"id":"threshold","title":"Controlled Threshold Builder","purpose":"Raise sustainable FTP while protecting execution quality.","stress":"High","target_zone":"95\u201397% FTP","duration_min":60.0,"steps":[{"kind":"warmup","duration_s":720,"low":0.45,"high":0.75},{"kind":"steady","duration_s":1200,"power":0.96},{"kind":"steady","duration_s":300,"power":0.5},{"kind":"steady","duration_s":1200,"power":0.96},{"kind":"cooldown","duration_s":180,"low":0.3,"high":0.55}],"messages":[{"time_s":1020,"text":"Settle in. Smooth pressure and relaxed shoulders."},{"time_s":1800,"text":"Stay patient. Good form makes the work count."},{"time_s":3180,"text":"Finish the plan, not more than the plan."}],"zwo_xml":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>Controlled Threshold Builder</name>\n  <description>Raise sustainable FTP while protecting execution quality. Built from current Performance Lab readiness (74/100), Athlete DNA and coaching priorities.</description>\n  <sportType>bike</sportType>\n  <tags><tag name=\"Performance Lab\"/></tags>\n  <workout>\n    <Warmup Duration=\"720\" PowerLow=\"0.450\" PowerHigh=\"0.750\" pace=\"0\"/>\n    <SteadyState Duration=\"1200\" Power=\"0.960\" pace=\"0\"/>\n    <textevent timeoffset=\"1020\" message=\"Settle in. Smooth pressure and relaxed shoulders.\" duration=\"10\"/>\n    <textevent timeoffset=\"1800\" message=\"Stay patient. Good form makes the work count.\" duration=\"10\"/>\n    <SteadyState Duration=\"300\" Power=\"0.500\" pace=\"0\"/>\n    <SteadyState Duration=\"1200\" Power=\"0.960\" pace=\"0\"/>\n    <textevent timeoffset=\"3180\" message=\"Finish the plan, not more than the plan.\" duration=\"10\"/>\n    <Cooldown Duration=\"180\" PowerLow=\"0.550\" PowerHigh=\"0.300\" pace=\"0\"/>\n  </workout>\n</workout_file>\n"},{"id":"endurance","title":"Aerobic Endurance","purpose":"Develop aerobic durability and low-cost training volume.","stress":"Low\u2013moderate","target_zone":"65\u201372% FTP","duration_min":60.0,"steps":[{"kind":"warmup","duration_s":600,"low":0.4,"high":0.65},{"kind":"steady","duration_s":2820,"power":0.68},{"kind":"cooldown","duration_s":180,"low":0.3,"high":0.5}],"messages":[{"time_s":1020,"text":"Settle in. Smooth pressure and relaxed shoulders."},{"time_s":1800,"text":"Stay patient. Good form makes the work count."},{"time_s":3180,"text":"Finish the plan, not more than the plan."}],"zwo_xml":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>Aerobic Endurance</name>\n  <description>Develop aerobic durability and low-cost training volume. Built from current Performance Lab readiness (74/100), Athlete DNA and coaching priorities.</description>\n  <sportType>bike</sportType>\n  <tags><tag name=\"Performance Lab\"/></tags>\n  <workout>\n    <Warmup Duration=\"600\" PowerLow=\"0.400\" PowerHigh=\"0.650\" pace=\"0\"/>\n    <SteadyState Duration=\"2820\" Power=\"0.680\" pace=\"0\"/>\n    <textevent timeoffset=\"1020\" message=\"Settle in. Smooth pressure and relaxed shoulders.\" duration=\"10\"/>\n    <textevent timeoffset=\"1800\" message=\"Stay patient. Good form makes the work count.\" duration=\"10\"/>\n    <textevent timeoffset=\"3180\" message=\"Finish the plan, not more than the plan.\" duration=\"10\"/>\n    <Cooldown Duration=\"180\" PowerLow=\"0.500\" PowerHigh=\"0.300\" pace=\"0\"/>\n  </workout>\n</workout_file>\n"},{"id":"sweet_spot","title":"Sweet Spot Durability","purpose":"Build muscular endurance and fatigue resistance efficiently.","stress":"Moderate\u2013high","target_zone":"88\u201392% FTP","duration_min":48.0,"steps":[{"kind":"warmup","duration_s":720,"low":0.45,"high":0.75},{"kind":"steady","duration_s":900,"power":0.9},{"kind":"steady","duration_s":180,"power":0.5},{"kind":"steady","duration_s":900,"power":0.9},{"kind":"cooldown","duration_s":180,"low":0.3,"high":0.55}],"messages":[{"time_s":1020,"text":"Settle in. Smooth pressure and relaxed shoulders."},{"time_s":1440,"text":"Stay patient. Good form makes the work count."},{"time_s":2460,"text":"Finish the plan, not more than the plan."}],"zwo_xml":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>Sweet Spot Durability</name>\n  <description>Build muscular endurance and fatigue resistance efficiently. Built from current Performance Lab readiness (74/100), Athlete DNA and coaching priorities.</description>\n  <sportType>bike</sportType>\n  <tags><tag name=\"Performance Lab\"/></tags>\n  <workout>\n    <Warmup Duration=\"720\" PowerLow=\"0.450\" PowerHigh=\"0.750\" pace=\"0\"/>\n    <SteadyState Duration=\"900\" Power=\"0.900\" pace=\"0\"/>\n    <textevent timeoffset=\"1020\" message=\"Settle in. Smooth pressure and relaxed shoulders.\" duration=\"10\"/>\n    <textevent timeoffset=\"1440\" message=\"Stay patient. Good form makes the work count.\" duration=\"10\"/>\n    <SteadyState Duration=\"180\" Power=\"0.500\" pace=\"0\"/>\n    <SteadyState Duration=\"900\" Power=\"0.900\" pace=\"0\"/>\n    <textevent timeoffset=\"2460\" message=\"Finish the plan, not more than the plan.\" duration=\"10\"/>\n    <Cooldown Duration=\"180\" PowerLow=\"0.550\" PowerHigh=\"0.300\" pace=\"0\"/>\n  </workout>\n</workout_file>\n"},{"id":"vo2","title":"VO2 Capacity Builder","purpose":"Increase aerobic ceiling with form-preserving intervals.","stress":"Very high","target_zone":"110\u2013114% FTP","duration_min":55.0,"steps":[{"kind":"warmup","duration_s":720,"low":0.45,"high":0.78},{"kind":"intervals","repeat":5,"on_s":240,"off_s":240,"on":1.12,"off":0.48},{"kind":"cooldown","duration_s":180,"low":0.3,"high":0.55}],"messages":[{"time_s":1020,"text":"Settle in. Smooth pressure and relaxed shoulders."},{"time_s":1650,"text":"Stay patient. Good form makes the work count."},{"time_s":2880,"text":"Finish the plan, not more than the plan."}],"zwo_xml":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>VO2 Capacity Builder</name>\n  <description>Increase aerobic ceiling with form-preserving intervals. Built from current Performance Lab readiness (74/100), Athlete DNA and coaching priorities.</description>\n  <sportType>bike</sportType>\n  <tags><tag name=\"Performance Lab\"/></tags>\n  <workout>\n    <Warmup Duration=\"720\" PowerLow=\"0.450\" PowerHigh=\"0.780\" pace=\"0\"/>\n    <IntervalsT Repeat=\"5\" OnDuration=\"240\" OffDuration=\"240\" OnPower=\"1.120\" OffPower=\"0.480\" pace=\"0\"/>\n    <textevent timeoffset=\"1020\" message=\"Settle in. Smooth pressure and relaxed shoulders.\" duration=\"10\"/>\n    <textevent timeoffset=\"1650\" message=\"Stay patient. Good form makes the work count.\" duration=\"10\"/>\n    <textevent timeoffset=\"2880\" message=\"Finish the plan, not more than the plan.\" duration=\"10\"/>\n    <Cooldown Duration=\"180\" PowerLow=\"0.550\" PowerHigh=\"0.300\" pace=\"0\"/>\n  </workout>\n</workout_file>\n"},{"id":"recovery","title":"Recovery Reset","purpose":"Promote circulation and consistency without adding meaningful fatigue.","stress":"Very low","target_zone":"45\u201352% FTP","duration_min":60.0,"steps":[{"kind":"warmup","duration_s":300,"low":0.35,"high":0.48},{"kind":"steady","duration_s":3120,"power":0.48},{"kind":"cooldown","duration_s":180,"low":0.3,"high":0.45}],"messages":[{"time_s":1020,"text":"Settle in. Smooth pressure and relaxed shoulders."},{"time_s":1800,"text":"Stay patient. Good form makes the work count."},{"time_s":3180,"text":"Finish the plan, not more than the plan."}],"zwo_xml":"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>Recovery Reset</name>\n  <description>Promote circulation and consistency without adding meaningful fatigue. Built from current Performance Lab readiness (74/100), Athlete DNA and coaching priorities.</description>\n  <sportType>bike</sportType>\n  <tags><tag name=\"Performance Lab\"/></tags>\n  <workout>\n    <Warmup Duration=\"300\" PowerLow=\"0.350\" PowerHigh=\"0.480\" pace=\"0\"/>\n    <SteadyState Duration=\"3120\" Power=\"0.480\" pace=\"0\"/>\n    <textevent timeoffset=\"1020\" message=\"Settle in. Smooth pressure and relaxed shoulders.\" duration=\"10\"/>\n    <textevent timeoffset=\"1800\" message=\"Stay patient. Good form makes the work count.\" duration=\"10\"/>\n    <textevent timeoffset=\"3180\" message=\"Finish the plan, not more than the plan.\" duration=\"10\"/>\n    <Cooldown Duration=\"180\" PowerLow=\"0.450\" PowerHigh=\"0.300\" pace=\"0\"/>\n  </workout>\n</workout_file>\n"}],"rules":["Quality sessions are downgraded automatically when readiness is low.","Power targets are expressed as FTP percentages so exported ZWO files remain portable.","Long blocks include encouragement messages and the established 3-minute cooldown philosophy.","The builder does not prescribe extra work beyond the planned session."],"method_note":"Explainable workout generation using Coach V2, Recovery V2, Athlete DNA, Performance Prediction and the existing training preferences."};

const RUNNING_BUILDER_FALLBACK = {
  version:'3.5.5-running-offline-fallback', title:'Running Workout Builder', threshold_pace:'9:00', primary_template:'threshold',
  controls:{durations:[35,45,50,54,60,75],workout_types:['endurance','tempo','threshold','vo2','recovery']},
  templates:[
    {id:'threshold',sport:'running',title:'Run Threshold Repeats',purpose:'Build sustainable running threshold with controlled recoveries.',stress:'High',target_zone:'88% threshold pace',duration_min:54,steps:[{kind:'warmup',duration_s:600,low:.25,high:.75},{kind:'intervals',repeat:3,on_s:600,off_s:120,on:.88,off:.70},{kind:'cooldown',duration_s:480,low:.25,high:.678}],messages:[{time_s:900,text:'Settle into rhythm. Smooth and controlled.'},{time_s:1740,text:'Stay tall and keep the stride quiet.'},{time_s:2700,text:'Final block. Hold form, not tension.'}]},
    {id:'endurance',sport:'running',title:'Aerobic Endurance Run',purpose:'Develop aerobic durability at a sustainable running intensity.',stress:'Low–moderate',target_zone:'68–74% threshold pace',duration_min:60,steps:[{kind:'warmup',duration_s:600,low:.35,high:.68},{kind:'steady',duration_s:2700,power:.72},{kind:'cooldown',duration_s:300,low:.30,high:.60}],messages:[{time_s:900,text:'Easy rhythm. Let the pace come to you.'},{time_s:2100,text:'Relax the shoulders and keep breathing smooth.'},{time_s:3180,text:'Finish feeling like you could continue.'}]},
    {id:'tempo',sport:'running',title:'Tempo Progression',purpose:'Improve sustained pace control between aerobic and threshold intensity.',stress:'Moderate–high',target_zone:'82–88% threshold pace',duration_min:50,steps:[{kind:'warmup',duration_s:600,low:.30,high:.72},{kind:'intervals',repeat:3,on_s:600,off_s:120,on:.86,off:.68},{kind:'cooldown',duration_s:240,low:.28,high:.62}],messages:[{time_s:900,text:'Find the pace—comfortably hard, never rushed.'},{time_s:1740,text:'Keep cadence light and posture tall.'},{time_s:2640,text:'Strong finish. Preserve the same mechanics.'}]},
    {id:'vo2',sport:'running',title:'Run VO₂ Intervals',purpose:'Raise aerobic ceiling with short, repeatable running intervals.',stress:'Very high',target_zone:'100–106% threshold pace',duration_min:45,steps:[{kind:'warmup',duration_s:600,low:.30,high:.78},{kind:'intervals',repeat:6,on_s:180,off_s:120,on:1.03,off:.62},{kind:'cooldown',duration_s:300,low:.25,high:.58}],messages:[{time_s:780,text:'Quick feet, relaxed face.'},{time_s:1500,text:'Stay controlled through the first half.'},{time_s:2340,text:'Last repetitions—protect form.'}]},
    {id:'recovery',sport:'running',title:'Recovery Jog',purpose:'Maintain running frequency without adding meaningful fatigue.',stress:'Very low',target_zone:'50–62% threshold pace',duration_min:35,steps:[{kind:'warmup',duration_s:300,low:.30,high:.50},{kind:'steady',duration_s:1500,power:.58},{kind:'cooldown',duration_s:300,low:.25,high:.48}],messages:[{time_s:720,text:'Keep this genuinely easy.'},{time_s:1500,text:'Short stride, quiet feet, low effort.'}]}
  ]
};
const state = { library: [], selectedLibrary: null, imports: [], selectedImport: null, workouts: [], allWorkouts: [], selectedId: null, detail: null, showHR: true, showCadence: true, selectedInterval: null, trends: null, profile: null, observations: null, reports: null, engine: null, adaptation: null, recovery: null, goals: null, periodization: null, predictions: null, coach: null, fusion: null, memory: null, plan: null, planFeedback: null, physiology: null, athleteDna: null, workoutBuilder: null, calendar: null, calendarMonth: null, calendarSelectedDate: null, activeTrend: 'cycling', workoutListMode: 'structured', recommendedWorkoutLaunch: null, timeline: null, timelineIndex: 0, timelineTimer: null };
const $ = (id) => document.getElementById(id);
function scoreClass(score){ const n=Number(score||0); if(n>=90)return'high'; if(n>=75)return'mid'; return'low'; }
function fmt(v, suffix=''){ if(v===null||v===undefined||v==='')return'—'; const n=Number(v); if(Number.isFinite(n))return (Math.round(n*10)/10).toString()+suffix; return String(v)+(suffix&&String(v).match(/^\d/) ? suffix : ''); }
function metricStatusClass(status){ return status==='positive'?'good':status==='watch'?'watch':status==='negative'?'bad':'neutral'; }
function confidenceStars(level){ return level==='high'?'★★★★★':level==='medium'?'★★★★☆':level==='early'?'★★★☆☆':'★★★☆☆'; }
function signed(v){ if(v===null||v===undefined||v==='')return '—'; const n=Number(v); if(!Number.isFinite(n))return String(v); return (n>0?'+':'')+(Math.round(n*10)/10); }
function fmtTime(s){ const n=Number(s||0); const m=Math.floor(n/60), sec=Math.floor(n%60); return `${m}:${String(sec).padStart(2,'0')}`; }
function shortDate(s){ if(!s)return''; try{return new Date(s).toLocaleDateString(undefined,{month:'short',day:'numeric'});}catch(e){return s;} }
function escapeHtml(str){return String(str??'').replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));}
async function api(path){ const res=await fetch(path); if(!res.ok)throw new Error(path+' failed'); return await res.json(); }
async function safeApi(path, fallback=null){
  try{return await api(path);}catch(err){console.warn('Performance Lab API unavailable:',path,err);return fallback;}
}
function safeRender(name, fn){
  try{fn();}catch(err){console.error('Performance Lab render failed:',name,err);}
}
function showIntelligenceLoadError(message){
  const greeting=$('intelGreeting'), head=$('intelHeadline'), alerts=$('intelAlerts');
  if(greeting) greeting.textContent='Briefing temporarily unavailable';
  if(head) head.textContent=message||'The detailed app remains available while this dashboard retries its data sources.';
  if(alerts) alerts.innerHTML=`<div class="intel-alert watch"><div><strong>Dashboard data could not finish loading</strong><p>${escapeHtml(message||'Restart Performance Lab and refresh this page.')}</p></div><span>retry</span></div>`;
}
async function init(){
  bindNav(); bindRecommendedWorkoutPrompt();
  bindTrendTabs();
  bindImportPanel(); bindLibraryControls(); bindCalendarControls(); bindTimelineControls();

  // The workout builder is deliberately independent of the analytics stack.
  state.workoutBuilder=JSON.parse(JSON.stringify(WORKOUT_BUILDER_FALLBACK));
  renderWorkoutBuilder();
  const liveBuilder=await safeApi('/api/workout-builder');
  if(liveBuilder&&Array.isArray(liveBuilder.templates)&&liveBuilder.templates.length){state.workoutBuilder=liveBuilder;renderWorkoutBuilder();}
  else {const note=$('builderRuntimeNote'); if(note) note.textContent='Offline builder mode — templates and ZWO export still work locally.';}

  const status=await safeApi('/api/status');
  if(status){$('apiStatus').textContent='API live';renderStatus(status);}else{$('apiStatus').textContent='Analytics API error';$('apiStatus').classList.remove('ok');showIntelligenceLoadError('The local analytics server did not respond. Close the old server window, run run.bat again, and refresh.');}

  const bg=await safeApi('/api/background-intelligence');
  const bgPill=$('intelCacheStatus');
  if(bgPill&&bg){ const ready=String(bg.status||'').startsWith('ready'); bgPill.textContent=ready?`Intelligence ready · ${bg.duration_ms||0} ms`:`Intelligence ${bg.status||'starting'}`; if(ready)bgPill.classList.add('ok'); bgPill.title=`Generation ${bg.generation||0} · ${bg.cached_modules?.length||0} modules cached`; }

  // Independent supporting datasets. A failure in one must not block the home briefing.
  const support=await Promise.all([
    safeApi('/api/observations',[]), safeApi('/api/imports',{imports:[]}), safeApi('/api/library',{workouts:[],summary:{}}), safeApi('/api/calendar'), safeApi('/api/timeline'),
    safeApi('/api/workouts',[]), safeApi('/api/all_workouts',[]), safeApi('/api/trends'), safeApi('/api/profile'), safeApi('/api/reports'), safeApi('/api/engine')
  ]);
  state.observations=support[0]||[];
  state.imports=(support[1]&&support[1].imports)||[];
  state.library=(support[2]&&support[2].workouts)||[]; state.librarySummary=(support[2]&&support[2].summary)||{};
  state.calendar=support[3]; state.timeline=support[4]; state.workouts=support[5]||[]; state.allWorkouts=support[6]||[]; state.trends=support[7]; state.profile=support[8]; state.reports=support[9]; state.engine=support[10];
  safeRender('import history',renderImportHistory); safeRender('workout library',renderLibrary); if(state.calendar)safeRender('calendar',initCalendar); if(state.timeline)safeRender('timeline',initTimeline);
  safeRender('workout list',renderWorkoutList); safeRender('trends',renderTrends); safeRender('profile',renderProfile); safeRender('reports',renderReports);

  // Load the intelligence engines in parallel, then render the briefing FIRST.
  // Previously the briefing was the final renderer in a long chain, so any unrelated
  // deep-view error could leave the home page permanently showing skeletons.
  const intel=await Promise.all([
    safeApi('/api/adaptation'), safeApi('/api/recovery'), safeApi('/api/goals'), safeApi('/api/periodization'), safeApi('/api/predictions'),
    safeApi('/api/coach'), safeApi('/api/fusion'), safeApi('/api/memory'), safeApi('/api/plan'), safeApi('/api/plan-feedback'), safeApi('/api/physiology'), safeApi('/api/athlete-dna')
  ]);
  [state.adaptation,state.recovery,state.goals,state.periodization,state.predictions,state.coach,state.fusion,state.memory,state.plan,state.planFeedback,state.physiology,state.athleteDna]=intel;

  if(state.recovery||state.coach||state.predictions||state.athleteDna){safeRender('Performance Intelligence Dashboard',renderIntelligenceDashboard);}
  else {showIntelligenceLoadError('Recovery, Coach, Prediction, and Athlete DNA data were unavailable. Restart the local app and refresh.');}

  // Deep athlete surfaces are isolated so they cannot take down the briefing.
  safeRender('engine status',renderEngineStatus); safeRender('adaptation',renderAdaptationSurfaces); safeRender('recovery',renderRecoverySurfaces);
  safeRender('goals',renderGoalSurfaces); safeRender('periodization',renderPeriodizationSurfaces); safeRender('prediction',renderPredictionSurfaces);
  safeRender('coach',renderCoachSurfaces); safeRender('fusion',renderFusionSurfaces); safeRender('memory',renderMemorySurfaces);
  safeRender('plan',renderPlanSurfaces); safeRender('plan feedback',renderPlanFeedbackSurfaces); safeRender('physiology',renderPhysiologySurfaces);
  safeRender('Athlete DNA',renderAthleteDnaSurfaces); safeRender('workout builder',renderWorkoutBuilder); if(status)safeRender('mission',()=>renderMission(status));

  const preferred=state.workouts.find(w=>String(w.fit_file_name).includes('M3 W1 VO2')) || state.workouts.find(w=>w.has_stream&&w.has_target&&w.has_intervals) || state.workouts[state.workouts.length-1];
  if(preferred) selectWorkout(preferred.activity_id);

  $('typeFilter').addEventListener('change', renderWorkoutList); const search=$('workoutSearch'); if(search) search.addEventListener('input', renderWorkoutList);
  document.querySelectorAll('.list-mode').forEach(btn=>btn.addEventListener('click',()=>{state.workoutListMode=btn.dataset.mode; document.querySelectorAll('.list-mode').forEach(b=>b.classList.remove('active')); btn.classList.add('active'); renderWorkoutList();}));
  const rm=$('reportMonth'); if(rm) rm.addEventListener('change', renderReports);
}


function latestActivity(){
  const rows=(state.allWorkouts||[]).slice().filter(r=>r.fit_start_time||r.start_time);
  rows.sort((a,b)=>String(b.fit_start_time||b.start_time).localeCompare(String(a.fit_start_time||a.start_time)));
  return rows[0]||null;
}
function goalCardHtml(g){
  const p=(g.progress_pct===null||g.progress_pct===undefined)?null:Number(g.progress_pct);
  const pct=Number.isFinite(p)?Math.max(0,Math.min(100,p)):0;
  return `<div class="goal-mini"><div class="goal-top"><strong>${escapeHtml(g.label)}</strong><b>${Number.isFinite(p)?Math.round(pct)+'%':'—'}</b></div><div class="goal-line"><span style="width:${pct}%"></span></div><div class="goal-values three"><span><em>Start</em>${fmt(g.start,g.unit?' '+g.unit:'')}</span><span><em>Current</em>${fmt(g.current,g.unit?' '+g.unit:'')}</span><span><em>Goal</em>${fmt(g.goal,g.unit?' '+g.unit:'')}</span></div></div>`;
}
function latestBy(predicate){
  const rows=(state.allWorkouts||[]).filter(predicate).filter(r=>r.fit_start_time||r.start_time);
  rows.sort((a,b)=>String(b.fit_start_time||b.start_time).localeCompare(String(a.fit_start_time||a.start_time)));
  return rows[0]||null;
}
function daysSince(dateStr){
  if(!dateStr) return null;
  const d=new Date(dateStr); if(isNaN(d)) return null;
  const latest=latestActivity();
  const ref=latest ? new Date(latest.fit_start_time||latest.start_time) : new Date();
  return Math.max(0, Math.round((ref-d)/(24*3600*1000)));
}
function metricLineHtml(k){
  if(!k) return '';
  const cls=metricStatusClass(k.status);
  const val=k.value!==undefined && k.value!==null ? fmt(k.value,k.unit?' '+k.unit:'') : '';
  const delta=k.delta!==undefined && k.delta!==null ? ` <b class="${cls}">${signed(k.delta)} ${k.unit||''}</b>` : '';
  return `<li><span>${escapeHtml(k.label||'Metric')}</span><strong>${escapeHtml(val)}${delta}</strong></li>`;
}
function renderDecisionList(el, items, empty){
  const node=$(el); if(!node) return;
  if(!items || !items.length){ node.innerHTML=`<p class="muted-line">${escapeHtml(empty||'Nothing significant detected.')}</p>`; return; }
  node.innerHTML=`<ul class="decision-list">${items.join('')}</ul>`;
}
function setSignal(id,value,bar,why){
  const v=$(id), b=$(id+'Bar'), w=$(id+'Why');
  if(v) v.textContent=value;
  if(b) b.style.width=Math.max(0,Math.min(100,Number(bar)||0))+'%';
  if(w) w.textContent=why;
}
function renderMission(status){
  const t=state.trends||{};
  const cycling=t.views?.cycling||{};
  const body=t.views?.body||{};
  const running=t.views?.running||{};
  const recovery=t.views?.recovery||{};
  const latest=latestActivity();
  const latestType=latest ? (latest.workout_type||latest.category||latest.sport||'Activity') : 'Activity';
  const latestDate=latest ? shortDate(latest.fit_start_time||latest.start_time) : '';
  const typeLower=String(latestType||'').toLowerCase();

  const recK=(recovery.what_changed||recovery.kpis||[]);
  const hrv=recK.find(k=>String(k.label||'').toLowerCase().includes('hrv'));
  const rhr=recK.find(k=>String(k.label||'').toLowerCase().includes('rest'));
  const recoveryScore=recK.find(k=>String(k.label||'').toLowerCase().includes('recovery')) || recK[0];
  const hasRecoveryGood = (recoveryScore && recoveryScore.status==='positive') || (hrv && hrv.status==='positive') || (rhr && rhr.status==='positive');
  const hardLatest = ['vo2','threshold','sweet'].some(x=>typeLower.includes(x));
  const enduranceLatest = ['endurance','walk','run','free','cycling'].some(x=>typeLower.includes(x));

  let statusText='On Track';
  let statusClass='good';
  let statusWhy='Training, body and recovery signals are moving in the right direction.';
  if(hardLatest){ statusText='Absorb the last hard session'; statusClass='watch'; statusWhy='The latest activity was quality work, so the next decision should protect recovery and consistency.'; }
  else if(hasRecoveryGood){ statusText='Ready to Train'; statusClass='good'; statusWhy='Recovery context looks supportive and there are no obvious watch flags on the current trend page.'; }

  const statusMini=$('profileStatusMini');
  if(statusMini){
    statusMini.innerHTML=`<div class="status-mini-top"><span class="status-dot ${statusClass}"></span><strong>${escapeHtml(statusText)}</strong></div><p>${escapeHtml(statusWhy)}</p>`;
  }

  const priority=$('missionPriority');
  if(priority){
    let title='Review the latest workout';
    let text='Open Workout Intelligence and check whether the session supports the current FTP, 5K, body composition, or recovery goal.';
    let button='Open Workout Intelligence';
    if(hardLatest){
      title='Easy aerobic or recovery work';
      text='Because the latest session was high-intensity or structured, the next useful training decision is to absorb it before adding another hard stimulus.';
    } else if(enduranceLatest && hasRecoveryGood){
      title='Quality session is reasonable';
      text='Recent work appears lower stress and recovery context is acceptable, so a planned Threshold, VO₂, or Sweet Spot session can be considered if it fits the week.';
    } else {
      title='Stay consistent';
      text='The best next action is to maintain the weekly rhythm: one quality ride, one aerobic run or ride, and protect recovery.';
    }
    priority.innerHTML=`<h4>${escapeHtml(title)}</h4><p>${escapeHtml(text)}</p><button class="small-action" onclick="document.querySelector('[data-view=workouts]').click()">${escapeHtml(button)}</button>`;
  }

  const positives=[];
  const candidates=[...(cycling.what_changed||[]),...(body.what_changed||[]),...(running.what_changed||[]),...(recovery.what_changed||[])];
  candidates.filter(k=>k && k.status==='positive').slice(0,3).forEach(k=>positives.push(metricLineHtml(k)));
  if(!positives.length){
    const k1=(cycling.kpis||[]).find(k=>String(k.label||'').toLowerCase().includes('power @150')) || (cycling.kpis||[])[0];
    const k2=(body.kpis||[]).find(k=>String(k.label||'').toLowerCase().includes('weight')) || (body.kpis||[])[0];
    [k1,k2].filter(Boolean).forEach(k=>positives.push(metricLineHtml(k)));
  }
  renderDecisionList('missionProgress', positives, 'No major positive change detected yet.');

  const watch=[];
  const watchCandidates=[...(body.what_changed||[]),...(recovery.what_changed||[]),...(running.what_changed||[]),...(cycling.what_changed||[])];
  watchCandidates.filter(k=>k && (k.status==='watch'||k.status==='negative')).slice(0,2).forEach(k=>watch.push(metricLineHtml(k)));
  if(!watch.length) watch.push('<li><span>No significant concerns detected</span><strong class="good">Clear</strong></li>');
  renderDecisionList('missionWatch', watch, 'No significant concerns detected.');

  const thought=$('missionThought');
  if(thought){
    const thoughtText = hardLatest ? 'The current priority is not proving fitness again immediately; it is absorbing the work so the next quality session can be high value.' : 'Consistency remains the strongest signal: keep stacking quality sessions without turning every day into a test.';
    thought.innerHTML=`<p>${escapeHtml(thoughtText)}</p>`;
  }

  // Final Mission Control pass: why-based readiness, momentum, and consistency signals.
  const posCount=candidates.filter(k=>k && k.status==='positive').length;
  const watchCount=watchCandidates.filter(k=>k && (k.status==='watch'||k.status==='negative')).length;
  const readinessScore=Math.max(55,Math.min(96,78 + (hasRecoveryGood?10:0) + Math.min(posCount,3)*3 - Math.min(watchCount,3)*5 - (hardLatest?5:0)));
  const readinessLabel=readinessScore>=88?'Excellent':readinessScore>=76?'Good':readinessScore>=65?'Moderate':'Low';
  const readinessWhy = hasRecoveryGood ? 'Recovery signals are supportive and no major trend warning is dominating today.' : 'Readiness is acceptable, but the current recovery signal is not strong enough to automatically chase intensity.';
  setSignal('missionReadiness', `${readinessScore} · ${readinessLabel}`, readinessScore, readinessWhy);

  const momentumScore=Math.max(45,Math.min(96,65 + Math.min(posCount,4)*7 - Math.min(watchCount,3)*6));
  const momentumLabel=momentumScore>=82?'↗ Improving':momentumScore>=65?'→ Stable':'↘ Watch';
  const momentumWhy=posCount>watchCount ? 'More positive trend signals than watch signals are showing across cycling, body, running, and recovery.' : 'Progress is still present, but watch signals deserve attention before pushing volume or intensity.';
  setSignal('missionMomentum', momentumLabel, momentumScore, momentumWhy);

  const activityCount=(state.allWorkouts||[]).length;
  const streakScore=Math.max(50,Math.min(100,Math.round(activityCount/2)));
  const latestLabel=latest ? `${escapeHtml(latestType)} on ${latestDate}` : 'No latest activity';
  setSignal('missionStreak', 'Consistent', streakScore, `Database contains ${activityCount} activities. Latest: ${latestLabel}.`);

  renderObservationSurfaces();
  const profilePulse=$('profileStatusMini');
  if(profilePulse && state.engine){
    const cyc=(state.engine.latest_by_sport||{}).cycling||{};
    const es=state.engine.summary||{};
    profilePulse.innerHTML=`<span><b>Engine V2</b> ${fmt(es.activity_metrics)} activities</span><span><b>Power @150</b> ${fmt(cyc.avg_power_at_150bpm_w,' W')}</span><span><b>NP proxy</b> ${fmt(cyc.avg_np_proxy_w,' W')}</span><span><b>Stream data</b> ${fmt(es.activities_with_streams)} activities</span>`;
  }

  const ftpGoal=(cycling.goals||[]).find(g=>String(g.label||'').toLowerCase().includes('ftp'));
  const weightGoal=(body.goals||[]).find(g=>String(g.label||'').toLowerCase().includes('weight'));
  const runGoal=(running.goals||[]).find(g=>String(g.label||'').toLowerCase().includes('5k'));
  const goals=$('missionGoals');
  if(goals){ goals.innerHTML=[ftpGoal,weightGoal,runGoal].filter(Boolean).map(goalCardHtml).join('') || '<div class="empty mini">Goal data will appear after trends load.</div>'; }

  const threshold=latestBy(r=>String(r.workout_type||r.category||r.fit_file_name||'').toLowerCase().includes('threshold'));
  const vo2=latestBy(r=>String(r.workout_type||r.category||r.fit_file_name||'').toLowerCase().includes('vo2'));
  const run=latestBy(r=>String(r.workout_type||r.category||r.sport||'').toLowerCase().includes('run'));
  const walk=latestBy(r=>String(r.workout_type||r.category||r.sport||'').toLowerCase().includes('walk'));
  const coming=$('missionComingUp');
  if(coming){
    const rows=[
      ['Last Threshold',threshold],['Last VO₂',vo2],['Last Run',run],['Last Walk',walk]
    ].map(([label,row])=>{ const d=row?daysSince(row.fit_start_time||row.start_time):null; return `<div class="coming-row"><span>${escapeHtml(label)}</span><strong>${d===null?'—':d+'d ago'}</strong></div>`; }).join('');
    coming.innerHTML=`<div class="coming-list">${rows}</div>`;
  }
}


function goalValue(g,key){
  const v=g?.[key];
  if(v===null||v===undefined||v==='') return '—';
  if(g.unit==='time') return String(v);
  return fmt(v,g.unit?' '+g.unit:'');
}
function goalEngineCard(g){
  const p=Number(g.progress_pct||0);
  return `<div class="goal-engine-card"><div class="goal-engine-head"><strong>${escapeHtml(g.label)}</strong><b>${Math.round(p)}%</b></div><div class="goal-line"><span style="width:${Math.max(0,Math.min(100,p))}%"></span></div><div class="goal-engine-values"><span>${escapeHtml(goalValue(g,'display_start'))}</span><span>${escapeHtml(goalValue(g,'display_current'))}</span><span>${escapeHtml(goalValue(g,'display_goal'))}</span></div><p>${escapeHtml(g.status||'')}</p></div>`;
}
function renderGoalSurfaces(){
  const d=state.goals; if(!d) return;
  const mission=$('missionGoalEngine');
  if(mission) mission.innerHTML=(d.goals||[]).slice(0,4).map(goalEngineCard).join('');
  const trend=$('trendGoalEngine');
  if(trend){
    const sport=state.activeTrend;
    const ids=sport==='cycling'?['ftp','weight']:sport==='running'?['five_k','weight']:sport==='body'?['weight','body_fat']:['ftp','five_k'];
    trend.innerHTML=(d.goals||[]).filter(g=>ids.includes(g.id)).map(goalEngineCard).join('');
  }
  const report=$('reportGoalEngine');
  if(report) report.innerHTML=(d.priorities||[]).map(x=>`<div class="report-item focus"><strong>${escapeHtml(x.title)}</strong><p>${escapeHtml(x.reason)}</p></div>`).join('');
}
function workoutGoalContribution(type){
  const rules=state.goals?.contribution_rules||{};
  const key=Object.keys(rules).find(k=>String(type||'').toLowerCase().includes(k.toLowerCase())) || 'Structured';
  return rules[key]||{};
}
function goalContributionHtml(type){
  const scores=workoutGoalContribution(type);
  const labels={ftp:'FTP',five_k:'5K',weight:'Weight',body_fat:'Body fat'};
  return `<div class="goal-contribution-grid">${Object.entries(scores).map(([k,v])=>`<div><span>${labels[k]||k}</span><strong>${'★'.repeat(v)}${'☆'.repeat(5-v)}</strong></div>`).join('')}</div>`;
}

function bindTrendTabs(){
  document.querySelectorAll('.trend-tab').forEach(btn=>btn.addEventListener('click',()=>{
    state.activeTrend=btn.dataset.trend;
    document.querySelectorAll('.trend-tab').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    renderTrends(); renderAdaptationSurfaces(); renderRecoverySurfaces(); renderGoalSurfaces(); renderPeriodizationSurfaces(); renderPredictionSurfaces();
  }));
}


function setPageTitle(view){
  const titles={
    mission:['Performance Intelligence.','Your daily briefing, decision, trajectory, and next actions in one place.'],
    workouts:['Workout Intelligence.','Inspect structured workouts with ZWO overlays or open any imported FIT activity.'],
    library:['Workout Library.','Search and manage the permanent athlete workout database.'],
    calendar:['Interactive Calendar.','See training, recovery, sleep, body composition, plans, and notes by date.'],
    timeline:['Athlete Timeline & Time Machine.','Travel through historically bounded snapshots of your athletic development.'],
    builder:['Workout Builder.','Generate and export adaptive cycling or running workouts.'],
    trends:['Performance Trends.','Progress over time across cycling, running, body composition, and recovery.'],
    reports:['Monthly Reports.','Generated monthly review from the local Performance Lab data engine.'],
    status:['System Status.','Local API, data files, stream parsing, and import status.']
  };
  const t=titles[view]||titles.mission;
  const title=$('pageTitle'), sub=$('pageSubtitle');
  if(title) title.textContent=t[0];
  if(sub) sub.textContent=t[1];
}


function renderProfile(){
  const p=state.profile; if(!p) return;
  const snap=$('profileSnapshot');
  if(snap){
    const records=(p.records||[]).slice(0,6).map(r=>`<div class="mini-record"><span>${escapeHtml(r.label)}</span><strong>${escapeHtml(r.value)}</strong></div>`).join('');
    snap.innerHTML=`<div class="snapshot-main"><div class="eyebrow">Athlete snapshot</div><h2>${escapeHtml(p.name||'Steve Barker')}</h2><p>${escapeHtml((p.sports||[]).join(' · '))}</p><div class="profile-facts compact">${(p.snapshot||[]).map(x=>`<div><span>${escapeHtml(x.label)}</span><strong>${escapeHtml(x.value)}</strong></div>`).join('')}</div></div><div class="snapshot-records"><div class="eyebrow">Personal records</div><div class="mini-record-grid">${records}</div></div><div id="profileStatusMini" class="profile-status-mini"><span>Loading status…</span></div></div>`;
  }
  const journey=$('profileJourney');
  if(journey){
    journey.innerHTML=(p.journey||[]).map(g=>`<div class="journey-row"><div><strong>${escapeHtml(g.label)}</strong><p>${escapeHtml(g.note||'')}</p></div><div class="journey-values"><span><em>Start</em>${escapeHtml(g.start)}</span><span><em>Current</em>${escapeHtml(g.current)}</span><span><em>Goal</em>${escapeHtml(g.goal)}</span></div><div class="goal-line"><span style="width:${Math.max(0,Math.min(100,Number(g.progress_pct)||0))}%"></span></div></div>`).join('');
  }
  const mission=$('profileMission');
  if(mission){ mission.innerHTML=(p.goals||[]).map(goalCardHtml).join(''); }
  const dna=$('profileDna');
  if(dna){
    dna.innerHTML=(p.athlete_dna||[]).map(d=>`<div class="dna-card ${escapeHtml(d.type||'')}"><div class="dna-top"><strong>${escapeHtml(d.label)}</strong><b>${escapeHtml(d.rating||'★★★☆☆')}</b></div><p>${escapeHtml(d.evidence||'')}</p></div>`).join('');
  }
  const strengths=$('profileStrengths');
  if(strengths){
    strengths.innerHTML=`<div class="profile-list"><h3>Strengths</h3><ul>${(p.strengths||[]).map(x=>`<li>✓ ${escapeHtml(x)}</li>`).join('')}</ul></div><div class="profile-list"><h3>Opportunities</h3><ul>${(p.opportunities||[]).map(x=>`<li>↗ ${escapeHtml(x)}</li>`).join('')}</ul></div>`;
  }
  const records=$('profileRecords');
  if(records){
    records.innerHTML=(p.records||[]).map(r=>`<div class="record-card"><div class="eyebrow">${escapeHtml(r.category||'Record')}</div><strong>${escapeHtml(r.label)}</strong><div class="record-value">${escapeHtml(r.value)}</div><p>${escapeHtml(r.context||'')}</p></div>`).join('');
  }
}



function reportByMonth(){
  if(!state.reports) return null;
  const sel=$('reportMonth');
  const month=sel&&sel.value ? sel.value : state.reports.default_month;
  return (state.reports.reports||[]).find(r=>r.month===month) || (state.reports.reports||[]).slice(-1)[0];
}
function reportItemHtml(x){
  const tone=x.signal||x.kind||'';
  return `<div class="report-item ${escapeHtml(tone)}"><strong>${escapeHtml(x.title||'Item')}</strong><span>${escapeHtml(x.value||'')}</span><p>${escapeHtml(x.text||'')}</p></div>`;
}
function glanceCard(label,value,sub,tone=''){
  return `<div class="metric-tile ${escapeHtml(tone)}"><span>${escapeHtml(label)}</span><strong>${escapeHtml(String(value??'—'))}</strong><em>${escapeHtml(sub||'')}</em></div>`;
}
function renderReports(){
  if(!state.reports) return;
  const sel=$('reportMonth');
  if(sel && !sel.dataset.ready){
    sel.innerHTML=(state.reports.available_months||[]).map(m=>`<option value="${escapeHtml(m.month)}" ${m.month===state.reports.default_month?'selected':''}>${escapeHtml(m.label)}</option>`).join('');
    sel.dataset.ready='1';
  }
  const r=reportByMonth(); if(!r) return;
  const hero=$('reportHero');
  if(hero) hero.innerHTML=`<div><div class="eyebrow">Monthly report</div><h2>${escapeHtml(r.label)}</h2><p>${escapeHtml(r.executive_summary||'')}</p></div><div class="report-grade"><span>Grade</span><strong>${escapeHtml(r.grade||'—')}</strong><em>${escapeHtml(r.confidence||'')} confidence</em></div>`;

  const t=r.totals||{}, c=r.cycling||{}, run=r.running||{}, b=r.body||{}, e=r.execution||{};
  const engineMonth=((state.engine&&state.engine.monthly_metrics)||[]).filter(x=>x.month===r.month);
  const reportEngine=$('reportEngineMetrics');
  if(reportEngine){
    const cyc=engineMonth.find(x=>String(x.sport_focus).toLowerCase()==='cycling')||{};
    const rr=engineMonth.find(x=>String(x.sport_focus).toLowerCase()==='running')||{};
    const cards=[];
    if(cyc.month){ cards.push(glanceCard('NP proxy',fmt(cyc.avg_np_proxy_w,' W'),'Engine V2 cycling')); cards.push(glanceCard('Power @150',fmt(cyc.avg_power_at_150bpm_w,' W'),'Fixed-HR efficiency')); }
    if(rr.month){ cards.push(glanceCard('Run pace',fmt(rr.avg_pace_min_per_mile,' min/mi'),'Engine V2 running')); }
    if(cyc.month||rr.month){ const cov=Math.max(Number(cyc.stream_coverage_pct||0),Number(rr.stream_coverage_pct||0)); cards.push(glanceCard('Stream coverage',fmt(cov,'%'),'Second-by-second confidence')); }
    reportEngine.innerHTML=cards.join('');
    reportEngine.style.display=cards.length?'grid':'none';
  }
  const totals=$('reportTotals');
  if(totals){
    const cards=[
      ['Activities',t.activities,'total'],
      ['Training',fmt(t.hours,' h'),'duration'],
      ['Distance',fmt(t.distance_mi,' mi'),'all activities'],
      ['Cycling',`${c.rides||0} rides`,'logged'],
      ['Running',`${run.runs||0} runs`,'logged'],
      ['Walking',`${t.walking||0} walks`,'logged'],
      ['Avg ride power',fmt(c.avg_power_w,' W'),'cycling'],
      ['Efficiency',fmt(c.efficiency_w_bpm,' W/bpm'),'cycling']
    ];
    totals.innerHTML=cards.map(([label,val,sub])=>glanceCard(label,val,sub)).join('');
  }

  const glance=$('reportAtGlance');
  if(glance){
    const bodyText = b.weight_delta_lb===null || b.weight_delta_lb===undefined ? 'No change data' : `${Number(b.weight_delta_lb)>0?'+':''}${b.weight_delta_lb} lb`;
    const execText = e.avg_execution ? `${e.avg_execution}/100` : '—';
    glance.innerHTML=[
      glanceCard('Body change',bodyText,'vs prior measured month', Number(b.weight_delta_lb)<0?'positive':''),
      glanceCard('Execution',execText,`${e.count||0} structured sessions`),
      glanceCard('Run pace',run.avg_pace||'—',`${run.miles||0} mi this month`)
    ].join('');
  }

  const sum=$('reportSummary');
  if(sum){
    const rows=[
      ['Rides', (r.cycling||{}).rides||0],
      ['Runs', (r.running||{}).runs||0],
      ['Walks', (r.totals||{}).walking||0],
      ['Hours', fmt((r.totals||{}).hours,' h')],
      ['Weight', fmt((r.body||{}).weight_lb,' lb')],
      ['Exec', (r.execution||{}).avg_execution ? fmt((r.execution||{}).avg_execution,'/100') : '—']
    ];
    sum.innerHTML=`<div class="mini-table six">${rows.map(([label,val])=>`<div><span>${escapeHtml(label)}</span><strong>${escapeHtml(String(val))}</strong></div>`).join('')}</div>`;
  }

  const wins=$('reportWins');
  if(wins) wins.innerHTML=(r.positives||[]).slice(0,3).map(reportItemHtml).join('') || '<div class="empty mini">No key wins for this month yet.</div>';
  const watch=$('reportWatch');
  if(watch) watch.innerHTML=(r.watch||[]).slice(0,2).map(reportItemHtml).join('') || '<div class="empty mini">No major watch items detected.</div>';
  const focus=$('reportFocus');
  if(focus){
    focus.innerHTML=(r.next_focus||[]).slice(0,3).map((x,i)=>`<div class="report-item focus"><strong>${i===0?'Primary focus':'Support focus'}</strong><p>${escapeHtml(x)}</p></div>`).join('');
  }
  const obs=$('reportObservations');
  if(obs){
    const used=new Set();
    const dedup=(r.observations||[]).filter(o=>{ const key=(o.title||'')+'|'+(o.metric||''); if(used.has(key)) return false; used.add(key); return true; }).slice(0,3);
    obs.innerHTML=dedup.map(observationCard).join('') || '<div class="empty mini">No observations yet.</div>';
  }
}

function bindNav(){ document.querySelectorAll('.nav').forEach(btn=>btn.addEventListener('click',()=>{ document.querySelectorAll('.nav').forEach(b=>b.classList.remove('active')); btn.classList.add('active'); document.querySelectorAll('.view').forEach(v=>v.classList.remove('active')); const view=$('view-'+btn.dataset.view); if(view) view.classList.add('active'); setPageTitle(btn.dataset.view); })); }


function obsClass(signal){ return signal==='positive'?'good':signal==='watch'?'watch':signal==='negative'?'bad':'neutral'; }
function observationCard(o){
  return `<div class="obs-card ${obsClass(o.signal)}"><div class="obs-head"><strong>${escapeHtml(o.title)}</strong><span>${escapeHtml(o.stars||'★★★☆☆')}</span></div><div class="obs-metric">${escapeHtml(o.metric||'')}</div><p>${escapeHtml(o.text||'')}</p>${(o.evidence||[]).length?`<div class="obs-evidence">${(o.evidence||[]).slice(0,2).map(e=>`<span>${escapeHtml(e)}</span>`).join('')}</div>`:''}</div>`;
}
function observationsFor(scope, limit=3){
  const rows=(state.observations&&state.observations.observations)||[];
  return rows.filter(o=>(o.placement||[]).includes(scope)).slice(0,limit);
}
function renderObservationSurfaces(){
  const hub=$('missionObservation');
  if(hub){
    const obs=observationsFor('athlete_hub',3);
    hub.innerHTML=obs.length?`<div class="obs-stack">${obs.map(observationCard).join('')}</div>`:'<p>No observations generated yet.</p>';
  }
}
function workoutObservationsSection(list){
  const obs=(list&&list.length?list:observationsFor('workout_intelligence',2));
  if(!obs.length) return '';
  return `<section class="observation-section"><div class="module-title"><strong>Observation Engine</strong><span>Patterns from the wider dataset</span></div><div class="observation-mini-grid">${obs.slice(0,3).map(observationCard).join('')}</div></section>`;
}

function renderStatus(status){ const items=[['Activities',status.activities_loaded],['Execution scored',status.workouts_with_execution_scores],['ZWO workouts',status.zwo_workouts_loaded],['ZWO steps',status.zwo_steps_loaded],['FIT streams',status.fit_stream_workouts_parsed],['Stream points',status.fit_stream_points_loaded],['Engine metrics',status.engine_v2_activity_metrics],['Power curve rows',status.engine_v2_power_curve_rows]]; $('statusGrid').innerHTML=items.map(([label,val])=>`<div class="status-card"><div class="num">${val}</div><p>${label}</p></div>`).join(''); }

function renderEngineStatus(){
  const mount=$('engineStatus');
  if(!mount || !state.engine) return;
  const s=state.engine.summary||{};
  const feats=(state.engine.features||[]).slice(0,9).map(f=>`<div class="engine-feature"><strong>${escapeHtml(f.metric)}</strong><span>${escapeHtml(f.domain)}</span><p>${escapeHtml(f.description)}</p></div>`).join('');
  const leaders=(state.engine.power_curve_leaders||[]).map(l=>`<div class="coming-row"><span>${escapeHtml(l.duration)} best</span><strong>${fmt(l.best_power_w,' W')}</strong></div>`).join('');
  const obs=(state.engine.observations||[]).map(o=>`<div class="observation-mini ${metricStatusClass(o.signal)}"><strong>${escapeHtml(o.title)}</strong><p>${escapeHtml(o.text)}</p><span>${escapeHtml(o.confidence)} · ${escapeHtml(o.evidence)}</span></div>`).join('');
  mount.innerHTML=`<div class="engine-summary-grid"><div class="status-card"><div class="num">${s.activity_metrics||0}</div><p>Activity metrics</p></div><div class="status-card"><div class="num">${s.activities_with_streams||0}</div><p>Stream-parsed activities</p></div><div class="status-card"><div class="num">${s.stream_points||0}</div><p>Second-by-second points</p></div><div class="status-card"><div class="num">${s.power_curve_rows||0}</div><p>Power curve rows</p></div></div><div class="engine-two"><div class="chart-wrap"><div class="chart-title"><strong>Engine V2 metrics</strong></div><div class="engine-feature-grid">${feats}</div></div><div class="chart-wrap"><div class="chart-title"><strong>Power curve leaders</strong></div><div class="coming-list">${leaders}</div></div></div><div class="chart-wrap"><div class="chart-title"><strong>Engine observations</strong></div><div class="observation-mini-grid">${obs}</div></div>`;
}

function renderWorkoutList(){
  const filter=$('typeFilter').value;
  const q=(($('workoutSearch')&&$('workoutSearch').value)||'').toLowerCase().trim();
  const source=state.workoutListMode==='all' ? state.allWorkouts : state.workouts;
  let rows=source.filter(w=>{
    const type=String(w.workout_type||w.category||'').toLowerCase();
    const name=(w.zwo_workout_name||w.fit_file_name||w.file_name||'').toLowerCase();
    const sport=String(w.sport||'').toLowerCase();
    const f=String(filter||'all').toLowerCase();
    const okFilter=f==='all'||type===f||sport===f||type.includes(f)||sport.includes(f.replace(/s$/,''));
    const okSearch=!q||name.includes(q)||type.includes(q)||sport.includes(q);
    return okFilter&&okSearch;
  });
  $('workoutList').innerHTML=rows.map(w=>{
    const title=w.zwo_workout_name||w.fit_file_name||w.file_name;
    const date=w.fit_start_time||w.start_time;
    const type=w.workout_type||w.category||w.sport||'Activity';
    const score=w.execution_score||w.workout_quality_score;
    const badges=[w.has_execution?'Execution':null,w.has_zwo?'ZWO':null,w.has_stream?'FIT stream':'summary'].filter(Boolean).join(' · ');
    const onclick=w.has_execution?`selectWorkout('${w.activity_id}')`:`selectActivity('${w.activity_id}')`;
    return `<div class="workout-card ${String(w.activity_id)===String(state.selectedId)?'active':''}" onclick="${onclick}"><div class="workout-row"><div><div class="workout-title">${escapeHtml(title)}</div><div class="workout-meta">${shortDate(date)} · ${escapeHtml(type)} · ${badges}${w.distance_mi?` · ${fmt(w.distance_mi,' mi')}`:''}${w.duration_min?` · ${fmt(w.duration_min,' min')}`:''}</div></div><div class="score-badge ${scoreClass(score)}">${fmt(score)}</div></div></div>`;
  }).join('') || '<div class="empty mini">No activities match this filter.</div>';
}
async function selectWorkout(id){ state.selectedId=String(id); state.selectedInterval=null; state.detailEngine=null; renderWorkoutList(); $('emptyState').classList.add('hidden'); $('detail').classList.remove('hidden'); $('detail').innerHTML='<div class="empty"><h2>Loading workout…</h2></div>'; state.detail=await api('/api/workout/'+id); try{ state.detailEngine=await api('/api/engine/activity/'+id); }catch(e){ state.detailEngine=null; } renderDetail(state.detail); }
async function selectActivity(id){ state.selectedId=String(id); state.selectedInterval=null; state.detailEngine=null; renderWorkoutList(); $('emptyState').classList.add('hidden'); $('detail').classList.remove('hidden'); $('detail').innerHTML='<div class="empty"><h2>Loading activity…</h2></div>'; const d=await api('/api/activity/'+id); try{ state.detailEngine=await api('/api/engine/activity/'+id); }catch(e){ state.detailEngine=null; } if(d.activity_access_type==='structured_execution'){ state.detail=d; renderDetail(d); } else { renderActivityDetail(d); } }

function engineMetricValue(row, key, suffix=''){
  if(!row || row[key]===undefined || row[key]===null || row[key]==='') return '—';
  return fmt(row[key], suffix);
}
function engineV2Panel(engine){
  if(!engine || engine.error || !engine.activity) return '';
  const a=engine.activity||{};
  const sport=String(a.sport_focus||a.sport||'').toLowerCase();
  const pc=(engine.power_curve||[]).slice().sort((x,y)=>Number(x.seconds||0)-Number(y.seconds||0));
  const pcHtml=pc.length ? pc.map(p=>`<div class="engine-mini"><span>${escapeHtml(p.duration)}</span><strong>${fmt(p.best_power_w,' W')}</strong></div>`).join('') : '<div class="empty mini">Power curve unavailable for this activity.</div>';
  let metrics=[];
  if(sport==='cycling') metrics=[
    ['NP proxy','np_proxy_w',' W'],['NP W/kg','np_w_per_kg',''],['Power @150','power_at_150bpm_w',' W'],
    ['Variability','variability_index_proxy',''],['HR drift','hr_drift_pct','%'],['Efficiency drift','efficiency_drift_pct','%'],
    ['Aerobic durability','aerobic_durability_score',''],['Cadence stability','cadence_stability_score',''],['Load proxy','training_load_proxy','']
  ];
  else if(sport==='running') metrics=[
    ['Pace','pace_min_per_mile',' min/mi'],['Avg HR','avg_hr_bpm',' bpm'],['Avg cadence','avg_cadence_rpm',' spm'],
    ['HR drift','hr_drift_pct','%'],['Efficiency drift','efficiency_drift_pct','%'],['Aerobic durability','aerobic_durability_score',''],
    ['Cadence stability','cadence_stability_score',''],['Load proxy','training_load_proxy',''],['Stream quality','stream_quality_score','']
  ];
  else metrics=[
    ['Avg HR','avg_hr_bpm',' bpm'],['Pace','pace_min_per_mile',' min/mi'],['HR drift','hr_drift_pct','%'],
    ['Aerobic durability','aerobic_durability_score',''],['Load proxy','training_load_proxy',''],['Stream quality','stream_quality_score','']
  ];
  const metricHtml=metrics.map(([label,key,suf])=>`<div class="engine-metric"><span>${label}</span><strong>${engineMetricValue(a,key,suf)}</strong></div>`).join('');
  const zones=['hr_z1_min','hr_z2_min','hr_z3_min','hr_z4_min','hr_z5_min'];
  const zoneLabels=['Z1','Z2','Z3','Z4','Z5'];
  const zoneHtml=zones.map((z,i)=>`<div class="zone-row"><span>${zoneLabels[i]}</span><strong>${engineMetricValue(a,z,' min')}</strong></div>`).join('');
  const quality=`<div class="engine-quality"><span>Stream quality</span><strong>${engineMetricValue(a,'stream_quality_score')}</strong><em>${a.has_stream==='True'||a.has_stream===true?fmt(a.stream_points)+' points':'Summary-derived'}</em></div>`;
  const syn=engine.synthesis||{};
  const signals=(syn.signals||[]).map(x=>`<li>✓ ${escapeHtml(x)}</li>`).join('');
  const watch=(syn.watch||[]).map(x=>`<li>• ${escapeHtml(x)}</li>`).join('');
  const synthesis=`<div class="engine-synthesis"><div class="module-title"><strong>${escapeHtml(syn.headline||'Engine interpretation')}</strong><span>Confidence: ${escapeHtml(syn.confidence||'—')}</span></div><div class="engine-synthesis-grid"><div><h4>What the data says</h4><ul>${signals}</ul></div><div><h4>Watch items</h4><ul>${watch}</ul></div><div class="engine-next"><h4>Next action</h4><p>${escapeHtml(syn.next_action||'Use this activity as a baseline for the next comparable session.')}</p></div></div></div>`;
  return `<section class="engine-v2-panel"><div class="module-title"><strong>Engine V2 analysis</strong><span>Stream-aware, sport-specific metrics</span></div><div class="engine-v2-grid"><div class="engine-block"><h4>Activity intelligence</h4><div class="engine-metric-grid">${metricHtml}</div>${quality}</div><div class="engine-block"><h4>Power-duration</h4><div class="engine-mini-grid">${pcHtml}</div></div><div class="engine-block"><h4>HR zone time</h4><div class="zone-grid">${zoneHtml}</div></div></div>${synthesis}</section>`;
}

function renderActivityDetail(d){
  const s=d.summary||{};
  const kpis=s.kpis||[];
  const coach=d.coach_analysis||{};
  const score=s.workout_quality_score;
  const scoreLabel=s.score_label||'Workout Quality';
  const sport=String(d.sport||'activity').toLowerCase();
  const kpiHtml=kpis.map(k=>`<div class="kpi activity-${sport}"><div class="label">${escapeHtml(k.label)}</div><div class="value">${fmt(k.value,k.unit?' '+k.unit:'')}</div></div>`).join('');
  const hasStream = d.overlay?.has_stream && Array.isArray(d.overlay?.stream) && d.overlay.stream.length;
  const timelineHtml = hasStream ? `<div class="chart-wrap"><div class="chart-title"><div><strong>Activity graph</strong><p>Unstructured activity stream.</p></div></div><div id="activityChart"></div></div>` : '';
  $('detail').innerHTML=`
    <div class="detail-header"><div class="detail-title"><div class="eyebrow">${escapeHtml(d.sport||'activity')} summary</div><h2>${escapeHtml(d.fit_file_name)}</h2><p>${shortDate(d.fit_start_time)} · ${escapeHtml(d.workout_type||'Activity')} · ${d.overlay?.has_stream?'FIT stream parsed':'summary only'} · unstructured</p></div><div class="score-wrap"><div class="score-label">${escapeHtml(scoreLabel)}</div><div class="big-score" style="--score:${Math.max(0,Math.min(100,Number(score||0)))}"><span>${fmt(score)}</span></div></div></div>
    <div class="kpi-grid activity-kpis ${escapeHtml(sport)}">${kpiHtml}</div>
    ${engineV2Panel(state.detailEngine)}
    ${timelineHtml}
    <section class="coach-analysis activity-coach">
      <div class="coach-hero"><div><div class="eyebrow">Coach analysis</div><h3>${escapeHtml(coach.headline||'Activity readout')}</h3><p>${escapeHtml(coach.goal_contribution||'Goal contribution pending.')}</p></div><div class="coach-badge">${escapeHtml(scoreLabel)}</div></div>
      <div class="coach-grid"><div class="coach-card positive"><h4>Positive signals</h4><ul>${(coach.positives||[]).map(x=>`<li>✓ ${escapeHtml(x)}</li>`).join('')||'<li>No specific positive detected yet.</li>'}</ul></div><div class="coach-card limiter"><h4>Review points</h4><ul>${(coach.review_points||[]).map(x=>`<li>⚠ ${escapeHtml(x)}</li>`).join('')||'<li>No major review point detected.</li>'}</ul></div></div>
      <div class="coach-card recommendation"><h4>Next recommendation</h4><p>${escapeHtml(coach.recommendation||'Review this activity in context with your weekly goals.')}</p></div>
    </section>`;
  if(hasStream) drawActivityChart('activityChart', d.overlay?.stream||[]);

  const gc=document.createElement('section'); gc.className='chart-wrap goal-contribution-panel'; gc.innerHTML='<div class="chart-title"><div><strong>Goal contribution</strong></div></div>'+goalContributionHtml(d.activity?.category||d.activity?.sport||'Structured'); $('detail').appendChild(gc);
}
function drawActivityChart(mountId, stream){
  const el=$(mountId); if(!el) return;
  if(!stream.length){el.innerHTML='<div class="empty mini">No second-by-second stream parsed for this activity yet. Summary metrics are available above.</div>'; return;}
  drawChart(mountId, [], stream, {}, null);
}
function renderDetail(d){
  const s=d.summary; const score=Number(s.execution_score||0); const rank=d.rank_context||{};
  $('detail').innerHTML=`
    <div class="detail-header"><div class="detail-title"><div class="eyebrow">${escapeHtml(d.workout_type)} workout</div><h2>${escapeHtml(d.zwo_workout_name||d.fit_file_name)}</h2><p>${escapeHtml(d.fit_file_name)} · ${shortDate(d.fit_start_time)} · ${d.overlay.has_stream?'FIT stream parsed':'summary only'} · ${d.overlay.has_target?'ZWO target matched':'no target'}</p></div><div class="big-score" style="--score:${Math.max(0,Math.min(100,score))}"><span>${fmt(score)}</span></div></div>
    ${sessionSummaryV2(d)}
    <div class="rank-strip"><strong>${rank.rank?`#${rank.rank} of ${rank.total} ${escapeHtml(rank.workout_type)} workouts`:'Ranking pending'}</strong><span>Best comparable score: ${fmt(rank.best_score)}</span></div>
    <div class="kpi-grid"><div class="kpi"><div class="label">Planned avg</div><div class="value">${fmt(s.planned_avg_target_w,' W')}</div></div><div class="kpi"><div class="label">Actual avg</div><div class="value">${fmt(s.actual_avg_power_w,' W')}</div></div><div class="kpi"><div class="label">Avg HR</div><div class="value">${fmt(s.avg_hr,' bpm')}</div></div><div class="kpi"><div class="label">Avg cadence</div><div class="value">${fmt(s.avg_cadence,' rpm')}</div></div></div>
    ${engineV2Panel(state.detailEngine)}
    ${goalContributionV2(d.goal_contribution||[])}
    ${executionV2Section(d.execution_v2)}
    <section class="fingerprint"><h3>Workout fingerprint</h3><div class="fingerprint-grid">${(d.fingerprint||[]).map(fingerprintCard).join('')}</div></section>
    <div class="chart-wrap"><div class="chart-title"><div><strong>Workout timeline</strong><p id="chartCaption">${escapeHtml(d.overlay.message)}</p></div><div class="chart-controls"><span class="legend"><span><i class="dot target"></i>Target</span><span><i class="dot actual"></i>Power</span><span><i class="dot hr"></i>HR</span><span><i class="dot cadence"></i>Cadence</span></span><label class="toggle"><input type="checkbox" id="toggleHR" ${state.showHR?'checked':''}> HR</label><label class="toggle"><input type="checkbox" id="toggleCadence" ${state.showCadence?'checked':''}> Cadence</label><button class="small-btn" onclick="clearIntervalZoom()">Full workout</button></div></div><div id="chartMount"></div></div>
    ${driftSection(d.drift)}
    ${coachAnalysisSection(d.coach_analysis)}
    <section class="why-grid"><div class="what-box positive"><h3>What helped</h3>${(d.what_mattered?.positive||[]).map(x=>`<p>✓ ${escapeHtml(x)}</p>`).join('')}</div><div class="what-box limiter"><h3>What limited it</h3>${(d.what_mattered?.limiter||[]).map(x=>`<p>⚠ ${escapeHtml(x)}</p>`).join('') || '<p>No major limiter detected yet.</p>'}</div></section>
    <div class="component-grid">${d.components.map(componentCard).join('')}</div>
    ${intervalTable(d.intervals||[])}
    ${coachTimeline(d.coach_timeline||[])}
    <div class="coach"><h3>Coach readout</h3>${d.coach_notes.map(n=>`<div class="coach-note">${escapeHtml(n)}</div>`).join('')}</div>`;
  $('toggleHR').addEventListener('change',e=>{state.showHR=e.target.checked; drawMainChart();});
  $('toggleCadence').addEventListener('change',e=>{state.showCadence=e.target.checked; drawMainChart();});
  drawMainChart();

  const gc=document.createElement('section'); gc.className='chart-wrap goal-contribution-panel'; gc.innerHTML='<div class="chart-title"><div><strong>Goal contribution</strong></div></div>'+goalContributionHtml(d.workout?.workout_type||d.workout?.zwo_workout_name||'Structured'); $('detail').appendChild(gc);
}
function sessionSummaryV2(d){
  const cls=d.session_classification||{};
  const frame=d.coach_report_frame||{};
  if(!cls.label && !frame.what_happened) return '';
  return `<section class="session-v2">
    <div class="session-primary"><div class="eyebrow">Session classification</div><h3>${escapeHtml(cls.label||'Structured workout')}</h3><p>${escapeHtml(frame.what_happened||cls.assessment||'Workout analyzed.')}</p></div>
    <div class="coach-frame-v2"><div><span>Why it matters</span><p>${escapeHtml(frame.why_it_matters||cls.objective||'')}</p></div><div><span>Next step</span><p>${escapeHtml(frame.next_step||'')}</p></div><div><span>Confidence</span><strong>${escapeHtml(frame.confidence||'Medium')}</strong></div></div>
  </section>`;
}

function executionV2Section(e){
  if(!e) return '';
  const comps=(e.components||[]).map(c=>`<div class="execv2-comp"><div class="component-top"><span>${escapeHtml(c.name)}</span><b>${fmt(c.score)}</b></div><div class="bar"><span style="width:${Math.max(0,Math.min(100,Number(c.score||0)))}%"></span></div><p>${escapeHtml(c.meaning||'')}</p></div>`).join('');
  const strengths=(e.strengths||[]).map(x=>`<li>✓ ${escapeHtml(x)}</li>`).join('');
  const limiters=(e.limiters||[]).map(x=>`<li>⚠ ${escapeHtml(x)}</li>`).join('');
  const intervals=(e.interval_cards||[]).slice(0,8).map(i=>`<tr onclick="selectIntervalByTime(${Number(i.start_s||0)},${Number(i.end_s||0)})"><td>${escapeHtml(i.label)}</td><td>${fmt(i.target_w,' W')}</td><td>${fmt(i.actual_w,' W')}</td><td>${fmt(i.bias_w,' W')}</td><td>${fmt(i.avg_hr,' bpm')}</td><td>${fmt(i.avg_cadence,' rpm')}</td><td>${fmt(i.score)}</td><td>${escapeHtml(i.verdict)}</td></tr>`).join('');
  return `<section class="execution-v2">
    <div class="module-title"><strong>Execution Engine V2</strong><span>Interval-level structured workout scoring</span></div>
    <div class="execv2-head"><div><span>Engine score</span><strong>${fmt(e.engine_score)}</strong></div><div><span>Work intervals</span><strong>${e.work_interval_count||0}</strong></div><div><span>Avg bias</span><strong>${fmt(e.avg_abs_bias_w,' W')}</strong></div><div><span>Efficiency drift</span><strong>${fmt(e.efficiency_drift_pct,'%')}</strong></div></div>
    <div class="execv2-grid">${comps}</div>
    <div class="coach-grid execv2-coach"><div class="coach-card positive"><h4>Execution strengths</h4><ul>${strengths}</ul></div><div class="coach-card limiter"><h4>Execution limiters</h4><ul>${limiters}</ul></div></div>
    <div class="chart-wrap compact-table"><div class="chart-title"><strong>Work interval execution</strong><span class="pill">Click row to zoom</span></div><table class="interval-table"><thead><tr><th>Interval</th><th>Target</th><th>Actual</th><th>Bias</th><th>HR</th><th>Cad</th><th>Score</th><th>Verdict</th></tr></thead><tbody>${intervals}</tbody></table></div>
  </section>`;
}
function selectIntervalByTime(start,end){ state.selectedInterval={start_s:start,end_s:end,label:'Selected interval'}; drawMainChart(); const cap=$('chartCaption'); if(cap) cap.textContent=`Zoomed interval: ${fmtTime(start)}–${fmtTime(end)}`; }

function goalContributionV2(rows){
  if(!rows || !rows.length) return '';
  return `<section class="goal-contrib"><div class="module-title"><strong>Goal contribution</strong><span>How this workout supports current goals</span></div><div class="goal-contrib-grid">${rows.map(r=>`<div class="goal-chip"><div><strong>${escapeHtml(r.goal)}</strong><span>${escapeHtml(r.reason||'')}</span></div><b>${escapeHtml(r.rating||'★★★☆☆')}</b></div>`).join('')}</div></section>`;
}

function coachAnalysisSection(c){
  if(!c) return '';
  const ev=(c.evidence||[]).map(e=>`<div class="evidence-card"><div class="evidence-label">${escapeHtml(e.label)}</div><div class="evidence-value">${escapeHtml(e.value)}</div><p>${escapeHtml(e.meaning)}</p></div>`).join('');
  const positives=(c.positives||[]).map(x=>`<li>✓ ${escapeHtml(x)}</li>`).join('') || '<li>No specific positive detected yet.</li>';
  const limiters=(c.limiters||[]).map(x=>`<li>⚠ ${escapeHtml(x)}</li>`).join('') || '<li>No major limiter detected yet.</li>';
  const f=c.fatigue_pattern||{};
  return `<section class="coach-analysis">
    <div class="coach-hero"><div><div class="eyebrow">Coach analysis</div><h3>${escapeHtml(c.headline)}</h3><p>Confidence: ${escapeHtml(c.confidence||'—')} · Workout type: ${escapeHtml(c.workout_type||'—')}</p></div><div class="coach-badge">${escapeHtml(f.label||'Pattern pending')}</div></div>
    <div class="coach-grid"><div class="coach-card"><h4>Fatigue pattern</h4><p>${escapeHtml(f.summary||'Not enough data yet.')}</p><div class="mini-metrics"><span>Power late/early: ${fmt(f.late_vs_early_power_pct,'%')}</span><span>HR late/early: ${fmt(f.late_vs_early_hr_bpm,' bpm')}</span><span>Cadence late/early: ${fmt(f.late_vs_early_cadence_rpm,' rpm')}</span></div></div><div class="coach-card recommendation"><h4>Next recommendation</h4><p>${escapeHtml(c.recommendation||'Review the graph and interval table.')}</p></div></div>
    <div class="evidence-grid">${ev}</div>
    <div class="coach-grid"><div class="coach-card positive"><h4>Positive signals</h4><ul>${positives}</ul></div><div class="coach-card limiter"><h4>Review points</h4><ul>${limiters}</ul></div></div>
  </section>`;
}

function fingerprintCard(f){return `<div class="fp-card"><div class="fp-top"><span>${escapeHtml(f.name)}</span><strong>${fmt(f.score)}</strong></div><div class="bar"><span style="width:${Math.max(0,Math.min(100,Number(f.score||0)))}%"></span></div><p>${escapeHtml(f.why)}</p></div>`;}
function componentCard(c){return `<div class="component"><div class="component-top"><span>${escapeHtml(c.name)}</span><span>${fmt(c.score)}</span></div><div class="bar"><span style="width:${Math.max(0,Math.min(100,Number(c.score||0)))}%"></span></div><div class="explain">${escapeHtml(c.explanation)}</div></div>`;}
function driftSection(d){ if(!d) return ''; return `<div class="drift-grid"><div class="drift-card"><div class="label">Efficiency drift</div><div class="value">${fmt(d.efficiency_drift_pct,'%')}</div></div><div class="drift-card"><div class="label">HR first → second</div><div class="value">${fmt(d.first_half_hr)} → ${fmt(d.second_half_hr)}</div></div><div class="drift-card"><div class="label">Power first → second</div><div class="value">${fmt(d.first_half_power,' W')} → ${fmt(d.second_half_power,' W')}</div></div></div>`; }
function intervalTable(rows){ if(!rows.length) return ''; return `<div class="chart-wrap"><div class="chart-title"><div><strong>Clickable interval / step breakdown</strong><p>Click a row to zoom the chart into that part of the workout.</p></div><span class="pill">${rows.length} plan steps</span></div><table class="interval-table"><thead><tr><th>Step</th><th>Time</th><th>Role</th><th>Target</th><th>Actual</th><th>Bias</th><th>HR</th><th>Cadence</th><th>Score</th></tr></thead><tbody>${rows.map(r=>`<tr class="interval-row ${state.selectedInterval&&state.selectedInterval.index===r.index?'selected':''}" onclick="selectInterval(${r.index})"><td>${escapeHtml(r.label)}</td><td>${fmtTime(r.start_s)}–${fmtTime(r.end_s)}</td><td>${escapeHtml(r.role)}</td><td>${fmt(r.target_w,' W')}</td><td>${fmt(r.actual_w,' W')}</td><td>${fmt(r.bias_w,' W')}</td><td>${fmt(r.avg_hr)}</td><td>${fmt(r.avg_cadence)}</td><td>${fmt(r.interval_score)}</td></tr>`).join('')}</tbody></table></div>`; }
function coachTimeline(rows){ if(!rows.length) return ''; return `<div class="chart-wrap"><div class="chart-title"><strong>Coach timeline</strong><span class="pill">Evidence-based comments</span></div><div class="timeline-notes">${rows.map(r=>`<div class="timeline-note"><div class="time">${r.time_s!==null&&r.time_s!==undefined?fmtTime(r.time_s):'All'}</div><div><strong>${escapeHtml(r.title)}</strong><p>${escapeHtml(r.text)}</p></div></div>`).join('')}</div></div>`; }
function selectInterval(index){ const row=(state.detail.intervals||[]).find(r=>Number(r.index)===Number(index)); state.selectedInterval=row||null; renderDetail(state.detail); }
function clearIntervalZoom(){ state.selectedInterval=null; drawMainChart(); const cap=$('chartCaption'); if(cap) cap.textContent=state.detail.overlay.message; document.querySelectorAll('.interval-row').forEach(r=>r.classList.remove('selected')); }
function drawMainChart(){ if(!state.detail)return; drawChart('chartMount',state.detail.overlay.target||[],state.detail.overlay.stream||[],state.detail.summary||{},state.selectedInterval); }
function interpTarget(target,t){ if(!target.length)return null; let best=target[0]; for(const p of target){ if(Number(p.time_s)<=t)best=p; else break; } return Number(best.power_w); }
function buildPowerTargetSeries(target, stream, range){ if(!target.length||!stream.length) return target; const filtered=stream.filter(p=>!range || (Number(p.time_s)>=range.start_s && Number(p.time_s)<=range.end_s)); const step=Math.max(1,Math.floor(filtered.length/500)); const out=[]; for(let i=0;i<filtered.length;i+=step){ const t=Number(filtered[i].time_s); const v=interpTarget(target,t); if(Number.isFinite(v)) out.push({time_s:t,power_w:v}); } return out; }
function downsample(points, key, range){ let pts=(points||[]).filter(p=>p[key]!==null&&p[key]!==undefined); if(range) pts=pts.filter(p=>Number(p.time_s)>=range.start_s && Number(p.time_s)<=range.end_s); const step=Math.max(1,Math.floor(pts.length/700)); return pts.filter((_,i)=>i%step===0); }
function drawChart(mountId,target,stream,summary,range){
  const el=$(mountId); let actual=downsample(stream,'power_w',range); let targ=buildPowerTargetSeries((target||[]).filter(p=>p.power_w!==null&&p.power_w!==undefined), stream, range);
  if(!actual.length){ const planned=Number(summary.planned_avg_target_w||0), done=Number(summary.actual_avg_power_w||0), dur=Number(summary.actual_duration_min||summary.planned_duration_min||60)*60; targ=[{time_s:0,power_w:planned},{time_s:dur,power_w:planned}]; actual=[{time_s:0,power_w:done},{time_s:dur,power_w:done}]; }
  const hr=state.showHR?downsample(stream,'hr_bpm',range):[]; const cad=state.showCadence?downsample(stream,'cadence_rpm',range):[];
  const all=actual.concat(targ,hr,cad); const times=all.map(p=>Number(p.time_s)).filter(Number.isFinite); const minT=range?Number(range.start_s):Math.min(...times,0); const maxT=range?Number(range.end_s):Math.max(...times,1);
  const powers=actual.map(p=>Number(p.power_w)).concat(targ.map(p=>Number(p.power_w))).filter(Number.isFinite); const minP=Math.min(...powers,0), maxP=Math.max(...powers,250);
  const hrs=hr.map(p=>Number(p.hr_bpm)).filter(Number.isFinite); const minH=Math.min(...hrs,80), maxH=Math.max(...hrs,190);
  const cads=cad.map(p=>Number(p.cadence_rpm)).filter(Number.isFinite); const minC=Math.min(...cads,50), maxC=Math.max(...cads,120);
  const pad=38,w=940,h=360; const x=v=>pad+((Number(v)-minT)/(maxT-minT||1))*(w-pad*2); const yPower=v=>h-pad-((Number(v)-minP)/(maxP-minP||1))*(h-pad*2); const yHR=v=>h-pad-((Number(v)-minH)/(maxH-minH||1))*(h-pad*2); const yCad=v=>h-pad-((Number(v)-minC)/(maxC-minC||1))*(h-pad*2);
  const line=(pts,yfn,key)=>pts.filter(p=>p[key]!==null&&p[key]!==undefined).map((p,i)=>`${i?'L':'M'} ${x(p.time_s).toFixed(1)} ${yfn(p[key]).toFixed(1)}`).join(' ');
  const grid=[0,.25,.5,.75,1].map(g=>`<line class="grid-line" x1="${pad}" x2="${w-pad}" y1="${pad+g*(h-pad*2)}" y2="${pad+g*(h-pad*2)}"/>`).join('');
  const hrPath=hr.length?`<path class="hr-line" d="${line(hr,yHR,'hr_bpm')}"/>`:''; const cadPath=cad.length?`<path class="cadence-line" d="${line(cad,yCad,'cadence_rpm')}"/>`:'';
  const caption=$('chartCaption'); if(caption && range) caption.textContent=`Zoomed to ${range.label}: ${fmtTime(range.start_s)}–${fmtTime(range.end_s)}. Click Full workout to reset.`;
  el.innerHTML=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Workout timeline chart">${grid}<line class="axis" x1="${pad}" y1="${h-pad}" x2="${w-pad}" y2="${h-pad}"/><line class="axis" x1="${pad}" y1="${pad}" x2="${pad}" y2="${h-pad}"/><line class="axis" x1="${w-pad}" y1="${pad}" x2="${w-pad}" y2="${h-pad}"/><text class="axis-label" x="${pad}" y="18">Power W</text><text class="axis-label" x="${w-pad-48}" y="18">HR / Cad</text><path class="target-line" d="${line(targ,yPower,'power_w')}"/><path class="actual-line" d="${line(actual,yPower,'power_w')}"/>${hrPath}${cadPath}</svg>`;
}


function engineTrendStrip(active){
  const e=state.engine||{};
  const latest=(e.latest_by_sport||{})[active] || e.latest_month_metrics || {};
  if(!latest.month) return '';
  const coverage=latest.stream_coverage_pct!==undefined&&latest.stream_coverage_pct!==''?fmt(latest.stream_coverage_pct,'%'):'—';
  if(active==='cycling'){
    return `<div class="engine-strip"><div><span>Engine month</span><strong>${escapeHtml(latest.month)}</strong></div><div><span>NP proxy</span><strong>${fmt(latest.avg_np_proxy_w,' W')}</strong></div><div><span>Power @150</span><strong>${fmt(latest.avg_power_at_150bpm_w,' W')}</strong></div><div><span>Avg HR</span><strong>${fmt(latest.avg_hr_bpm,' bpm')}</strong></div><div><span>HR drift</span><strong>${fmt(latest.avg_hr_drift_pct,'%')}</strong></div><div><span>Stream coverage</span><strong>${coverage}</strong></div></div>`;
  }
  if(active==='running'){
    return `<div class="engine-strip"><div><span>Engine month</span><strong>${escapeHtml(latest.month)}</strong></div><div><span>Runs</span><strong>${fmt(latest.activity_count)}</strong></div><div><span>Miles</span><strong>${fmt(latest.total_distance_mi,' mi')}</strong></div><div><span>Avg pace</span><strong>${fmt(latest.avg_pace_min_per_mile,' min/mi')}</strong></div><div><span>Avg HR</span><strong>${fmt(latest.avg_hr_bpm,' bpm')}</strong></div><div><span>Stream coverage</span><strong>${coverage}</strong></div></div>`;
  }
  if(active==='body'){
    const s=e.summary||{};
    return `<div class="engine-strip"><div><span>Engine V2</span><strong>${escapeHtml(s.engine_version||'2.0')}</strong></div><div><span>Activities</span><strong>${fmt(s.activity_metrics)}</strong></div><div><span>Power curve rows</span><strong>${fmt(s.power_curve_rows)}</strong></div><div><span>Monthly rollups</span><strong>${fmt(s.monthly_rollup_rows)}</strong></div></div>`;
  }
  if(active==='recovery'){
    const s=e.summary||{};
    return `<div class="engine-strip"><div><span>Stream points</span><strong>${fmt(s.stream_points)}</strong></div><div><span>HR activities</span><strong>${fmt(s.activities_with_hr)}</strong></div><div><span>Stream parsed</span><strong>${fmt(s.activities_with_streams)}</strong></div><div><span>Engine coverage</span><strong>${fmt(s.activity_metrics)}</strong></div></div>`;
  }
  return '';
}

function renderTrends(){
  const t=state.trends; if(!t) return;
  const view=(t.views&&t.views[state.activeTrend]) || (t.views&&t.views.cycling) || t;
  const title=$('trendTitle'); if(title) title.textContent=view.title||'Performance trends';
  const summary=$('trendSummary'); if(summary) summary.textContent=view.summary||t.subtitle||'';

  const obsMount=$('trendObservations');
  if(obsMount){
    const obs=observationsFor('trends',3).filter(o=> state.activeTrend==='cycling' || o.scope===state.activeTrend || o.scope==='global');
    obsMount.innerHTML=obs.length?obs.slice(0,3).map(observationCard).join(''):'';
  }

  const ets=$('engineTrendStrip'); if(ets) ets.innerHTML=engineTrendStrip(state.activeTrend);

  const goalsMount=$('trendGoals');
  if(goalsMount){
    const goals=view.goals||[];
    goalsMount.innerHTML=goals.map(g=>{
      const p=(g.progress_pct===null||g.progress_pct===undefined)?null:Number(g.progress_pct);
      const pct=Number.isFinite(p)?Math.max(0,Math.min(100,p)):0;
      return `<div class="goal-card"><div class="goal-top"><div><span class="eyebrow">Goal</span><strong>${escapeHtml(g.label)}</strong></div><b>${Number.isFinite(p)?Math.round(pct)+'%':'—'}</b></div><div class="goal-line"><span style="width:${pct}%"></span></div><div class="goal-values three"><span><em>Start</em>${fmt(g.start,g.unit?' '+g.unit:'')}</span><span><em>Current</em>${fmt(g.current,g.unit?' '+g.unit:'')}</span><span><em>Goal</em>${fmt(g.goal,g.unit?' '+g.unit:'')}</span></div><p>${escapeHtml(g.text||'')}</p></div>`;
    }).join('');
    goalsMount.style.display=goals.length?'grid':'none';
  }

  const wcMount=$('trendWhatChanged');
  if(wcMount){
    wcMount.innerHTML=(view.what_changed||[]).map(w=>`<div class="change-card ${metricStatusClass(w.status)}"><div class="eyebrow">${escapeHtml(w.label)}</div><div class="change-main"><span>${fmt(w.value,w.unit?' '+w.unit:'')}</span><b>${signed(w.delta)}${w.unit&&w.unit!=='min/mi'?' '+escapeHtml(w.unit):''}</b></div><p>${escapeHtml(w.text||'')}</p></div>`).join('');
  }
  const kpiMount=$('trendKpis');
  if(kpiMount){
    const topLabels = new Set((view.what_changed||[]).map(x => String(x.label||'').toLowerCase()));
    const filteredKpis = (view.kpis||[]).filter(k => !topLabels.has(String(k.label||'').toLowerCase()));
    kpiMount.innerHTML=filteredKpis.map(k=>`<div class="kpi-card ${metricStatusClass(k.status)}"><div class="label">${escapeHtml(k.label)}</div><div class="num">${fmt(k.value,k.unit?' '+k.unit:'')}</div><div class="delta">${k.delta===null||k.delta===undefined?'':signed(k.delta)} ${escapeHtml(k.delta_label||'')}</div><div class="confidence ${escapeHtml(k.confidence||'working')}"><span>${confidenceStars(k.confidence)}</span><b>${escapeHtml(k.confidence_label||'Working confidence')}</b></div></div>`).join('');
    kpiMount.style.display = filteredKpis.length ? 'grid' : 'none';
  }
  const driverMount=$('trendDrivers');
  if(driverMount){
    driverMount.innerHTML=(view.drivers||[]).map(d=>`<div class="driver-card"><div><strong>${escapeHtml(d.driver)}</strong><p>${escapeHtml(d.text||'')}</p></div><div class="impact"><span>${escapeHtml(d.impact||'')}</span><b>${confidenceStars(d.confidence)}</b></div></div>`).join('');
  }
  const actionMount=$('trendActionCards');
  if(actionMount){
    actionMount.innerHTML=(view.insights||[]).slice(0,2).map((c,i)=>`<div class="action-card ${i?'watch':'improve'}"><div class="eyebrow">${escapeHtml(c.title)}</div><h3>${escapeHtml(c.metric||'Trend signal')}</h3><p>${escapeHtml(c.text||'')}</p><div class="confidence medium"><span>★★★☆☆</span><b>Working confidence</b></div></div>`).join('');
  }
  const charts=view.charts||[];
  const c1=charts[0]||{}, c2=charts[1]||{};
  const c1t=$('trendChart1Title'); if(c1t) c1t.textContent=c1.title||'Primary trend';
  const c1d=$('trendChart1Desc'); if(c1d) c1d.textContent=c1.description||'Main trend for selected view.';
  const c2t=$('trendChart2Title'); if(c2t) c2t.textContent=c2.title||'Supporting trend';
  const c2d=$('trendChart2Desc'); if(c2d) c2d.textContent=c2.description||'Secondary trend for selected view.';
  drawTrendLines('trendChart1', c1.rows||[], (c1.series||[]).map((s,i)=>({...s, cls:['svg-line-power','svg-line-hr','svg-line-eff','svg-line-weight'][i%4]})));
  drawTrendLines('trendChart2', c2.rows||[], (c2.series||[]).map((s,i)=>({...s, cls:['svg-line-volume','svg-line-exec','svg-line-power','svg-line-hr'][i%4]})));
  const context=$('trendCyclingContext');
  if(context){
    if(state.activeTrend==='cycling'){
      context.classList.remove('hidden'); context.style.display='grid';
      drawTrendLines('trendBodyContext', (t.body||[]).filter(r=>String(r.month).startsWith('2026-')||String(r.month).startsWith('2025-')), [
        {key:'weight_lb', cls:'svg-line-weight', label:'Weight lb'},
        {key:'body_fat_pct', cls:'svg-line-hr', label:'Body fat %', scale:5}
      ]);
      drawTrendLines('trendExecutionContext', t.execution||[], [
        {key:'avg_execution_score', cls:'svg-line-exec', label:'Avg execution'},
        {key:'best_execution_score', cls:'svg-line-power', label:'Best execution'}
      ]);
    } else {
      context.classList.add('hidden'); context.style.display='none';
    }
  }
  const timeline=$('trendTimeline');
  if(timeline){timeline.innerHTML=(t.timeline||[]).map(e=>`<div class="milestone"><div class="month">${escapeHtml(e.label)}</div><div><strong>${escapeHtml(e.title)}</strong><p>${escapeHtml(e.detail||'')}</p></div></div>`).join('');}
  const support=$('trendSupport');
  if(support){
    const supp=view.supporting||[];
    support.innerHTML=supp.length?supp.map(w=>`<div class="support-row"><div><strong>${escapeHtml(w.date||w.label||'Evidence')} · ${escapeHtml(w.category||w.name||'Data point')}</strong><p>${escapeHtml(w.why||w.text||'Supporting data point.')}</p></div><div class="support-metrics"><span>${fmt(w.avg_power,' W')}</span><span>${fmt(w.avg_hr,' bpm')}</span><span>${fmt(w.efficiency_w_per_bpm,' W/bpm')}</span></div></div>`).join(''):'<div class="empty mini">No supporting workout list for this view yet.</div>';
  }
  const im=$('trendInsights');
  if(im){
    const frame=view.coach_frame||{};
    const frameHtml=frame.what_happened?`<div class="coach-frame"><div><span>What happened</span><p>${escapeHtml(frame.what_happened)}</p></div><div><span>Why it matters</span><p>${escapeHtml(frame.why_it_matters||'')}</p></div><div><span>Next step</span><p>${escapeHtml(frame.next_step||'')}</p></div></div>`:'';
    im.innerHTML=frameHtml+(view.insights||[]).map(x=>`<div class="insight-card ${escapeHtml(x.signal||'')} "><div class="eyebrow">${escapeHtml(x.title)}</div><div class="metric">${escapeHtml(x.metric)}</div><p>${escapeHtml(x.text)}</p></div>`).join('');
  }
}

function numericSeries(rows, key, scale){ return rows.map((r,i)=>({i,label:r.label||r.month,value: r[key]===null||r[key]===undefined||r[key]===''?null:Number(r[key])*(scale||1)})).filter(p=>Number.isFinite(p.value)); }
function drawTrendLines(mountId, rows, series){
  const el=$(mountId); if(!el) return; if(!rows||!rows.length){el.innerHTML='<div class="empty mini">No trend data yet.</div>'; return;}
  const w=760,h=300,pad=42; const all=[]; const built=series.map(s=>{const pts=numericSeries(rows,s.key,s.scale); all.push(...pts.map(p=>p.value)); return {...s,pts};});
  if(!all.length){el.innerHTML='<div class="empty mini">No numeric data available.</div>'; return;}
  const minV=Math.min(...all), maxV=Math.max(...all); const maxI=Math.max(...rows.map((_,i)=>i),1);
  const y=v=>h-pad-((v-minV)/(maxV-minV||1))*(h-pad*2); const x=i=>pad+(i/(maxI||1))*(w-pad*2);
  const grid=[0,.25,.5,.75,1].map(g=>`<line class="grid-line" x1="${pad}" x2="${w-pad}" y1="${pad+g*(h-pad*2)}" y2="${pad+g*(h-pad*2)}"/>`).join('');
  const paths=built.map(s=>`<path class="${s.cls}" d="${s.pts.map((p,j)=>`${j?'L':'M'} ${x(p.i).toFixed(1)} ${y(p.value).toFixed(1)}`).join(' ')}"/>${s.pts.map(p=>`<circle class="point" cx="${x(p.i).toFixed(1)}" cy="${y(p.value).toFixed(1)}" r="4" fill="currentColor"><title>${p.label}: ${Math.round(p.value*10)/10}</title></circle>`).join('')}`).join('');
  const labels=rows.map((r,i)=>`<text class="axis-text" x="${x(i)}" y="${h-12}" text-anchor="middle">${escapeHtml(String(r.label||r.month).replace(' 2026',''))}</text>`).join('');
  const legend=`<div class="legend-row">${series.map(s=>`<span class="legend-dot" style="color:${s.cls.includes('hr')?'#ff8d8d':s.cls.includes('eff')?'#a6ffbe':s.cls.includes('weight')?'#ffd166':s.cls.includes('exec')?'#7cffcb':'#8bd3ff'}">${escapeHtml(s.label)}</span>`).join('')}</div>`;
  el.innerHTML=`<svg viewBox="0 0 ${w} ${h}">${grid}<line class="axis" x1="${pad}" y1="${h-pad}" x2="${w-pad}" y2="${h-pad}"/>${paths}${labels}</svg>${legend}`;
}
function drawTrendBarsLine(mountId, rows, barKey, lineKey){
  const el=$(mountId); if(!el) return; if(!rows||!rows.length){el.innerHTML='<div class="empty mini">No volume data yet.</div>';return;}
  const w=760,h=300,pad=42; const vals=rows.map(r=>Number(r[barKey])).filter(Number.isFinite); const rides=rows.map(r=>Number(r[lineKey])).filter(Number.isFinite); const maxV=Math.max(...vals,1), maxR=Math.max(...rides,1); const bw=(w-pad*2)/rows.length*0.58; const x=i=>pad+(i/(rows.length-1||1))*(w-pad*2); const yV=v=>h-pad-(v/maxV)*(h-pad*2); const yR=v=>h-pad-(v/maxR)*(h-pad*2);
  const bars=rows.map((r,i)=>{const v=Number(r[barKey])||0;return`<rect x="${x(i)-bw/2}" y="${yV(v)}" width="${bw}" height="${h-pad-yV(v)}" rx="7" fill="rgba(139,211,255,.35)"><title>${r.label}: ${v} h</title></rect>`}).join('');
  const line=rows.map((r,i)=>`${i?'L':'M'} ${x(i).toFixed(1)} ${yR(Number(r[lineKey])||0).toFixed(1)}`).join(' ');
  const labels=rows.map((r,i)=>`<text class="axis-text" x="${x(i)}" y="${h-12}" text-anchor="middle">${escapeHtml(String(r.label||r.month).replace(' 2026',''))}</text>`).join('');
  el.innerHTML=`<svg viewBox="0 0 ${w} ${h}"><line class="axis" x1="${pad}" y1="${h-pad}" x2="${w-pad}" y2="${h-pad}"/>${bars}<path class="svg-line-volume" d="${line}"/>${labels}</svg><div class="legend-row"><span class="legend-dot" style="color:#8bd3ff">Hours</span><span class="legend-dot" style="color:#d4a6ff">Ride count</span></div>`;
}



function recoveryMetric(label,value,unit,source){
  return `<div class="recovery-metric"><span>${escapeHtml(label)}</span><strong>${fmt(value,unit?` ${unit}`:'')}</strong>${source?`<em>${escapeHtml(source)}</em>`:''}</div>`;
}
function recoveryDriverCard(d){
  const cls=metricStatusClass(d.signal);
  return `<div class="recovery-driver ${cls}"><span>${escapeHtml(d.metric)}</span><strong>${signed(d.delta)} ${escapeHtml(d.unit||'')}</strong></div>`;
}
function readinessSystemCard(key,value,meta,limiting){
  const cls=value===null||value===undefined?'neutral':value>=75?'good':value>=55?'neutral':'watch';
  return `<div class="readiness-system ${cls} ${limiting?'limiting':''}"><div><span>${escapeHtml((meta||{}).label||key)}</span>${limiting?'<em>Limiter</em>':''}</div><strong>${fmt(value,'/100')}</strong><div class="readiness-bar"><i style="width:${Math.max(0,Math.min(100,Number(value)||0))}%"></i></div><p>${escapeHtml((meta||{}).meaning||'')}</p></div>`;
}
function recoveryRecommendation(r){
  const rec=r.recommendation||{};
  return `<div class="recovery-recommendation"><div class="recovery-decision"><span>Recommended today</span><strong>${escapeHtml(rec.session||'—')}</strong><em>${escapeHtml(rec.intensity||'')}</em></div><div class="recovery-guardrail"><span>Guardrail</span><p>${escapeHtml(rec.guardrail||'')}</p></div></div>`;
}
function recoveryReason(x){
  const cls=metricStatusClass(x.signal);
  return `<div class="recovery-reason ${cls}"><strong>${escapeHtml(x.title||'Signal')}</strong><span>${escapeHtml(x.detail||'')}</span></div>`;
}
function recoveryV2Markup(r,compact=false){
  const latest=r.latest||{}, rec=r.recommendation||{}, systems=r.systems||{}, meta=r.system_meta||{};
  const order=['general','cardiovascular','muscular','neurological','metabolic'];
  const cards=order.map(k=>readinessSystemCard(k,systems[k],meta[k],rec.limiting_system===k)).join('');
  return `<div class="module-title"><strong>Recovery Engine V2</strong><span>${escapeHtml(r.status||'')} · ${escapeHtml(String(r.confidence_pct??'—'))}% confidence</span></div>
    ${recoveryRecommendation(r)}
    <div class="readiness-system-grid ${compact?'compact':''}">${cards}</div>
    <div class="recovery-kpi-row compact">${recoveryMetric('Device readiness',latest.readiness,'',latest.source)}${recoveryMetric('Sleep',latest.sleep_score,'')}${recoveryMetric('HRV',latest.hrv_ms,'ms')}${recoveryMetric('Residual cost',(r.residual_load||{}).score,'/55')}</div>
    <div class="recovery-reasons">${(rec.reasons||[]).slice(0,compact?3:5).map(recoveryReason).join('')}</div>
    ${compact?'':`<div class="recovery-driver-row">${(r.drivers||[]).map(recoveryDriverCard).join('')}</div><p class="recovery-policy">${escapeHtml(r.summary||'')} ${escapeHtml(r.method_note||'')}</p>`}`;
}
function renderRecoverySurfaces(){
  const r=state.recovery; if(!r) return;
  const hub=$('recoveryPulse'); if(hub) hub.innerHTML=recoveryV2Markup(r,true);
  const trend=$('trendRecovery');
  if(trend){ trend.innerHTML=state.activeTrend==='recovery'?recoveryV2Markup(r,false):''; }
  const report=$('reportRecovery');
  if(report) report.innerHTML=recoveryV2Markup(r,true);
}


function periodizationFlag(f){
  const cls=metricStatusClass(f.signal);
  return `<div class="period-flag ${cls}"><strong>${escapeHtml(f.title||'Signal')}</strong><span>${escapeHtml(f.detail||'')}</span></div>`;
}
function renderPeriodizationSurfaces(){
  const p=state.periodization; if(!p) return;
  const rec=p.recommendation||{}, bal=p.current_balance||{};
  const summary=`<div class="module-title"><strong>Periodization Engine</strong><span>${escapeHtml(p.phase||'Current phase')}</span></div>
    <div class="period-grid">
      <div class="period-primary"><span>Next emphasis</span><strong>${escapeHtml(rec.emphasis||'—')}</strong><p>${escapeHtml(rec.prescription||'')}</p><em>${escapeHtml(rec.reason||'')}</em></div>
      <div class="period-kpis"><div><span>7d volume</span><strong>${fmt(bal.hours,' h')}</strong></div><div><span>Quality</span><strong>${fmt(bal.quality)}</strong></div><div><span>Runs</span><strong>${fmt(bal.running)}</strong></div><div><span>Endurance</span><strong>${fmt(bal.endurance)}</strong></div></div>
    </div><div class="period-flags">${(p.flags||[]).slice(0,3).map(periodizationFlag).join('')}</div>`;
  const hub=$('periodizationPulse'); if(hub) hub.innerHTML=summary;
  const trend=$('trendPeriodization');
  if(trend){
    const weeks=p.weekly_history||[];
    trend.innerHTML=`<div class="module-title"><strong>Training balance</strong><span>${escapeHtml(p.phase||'')}</span></div><div class="period-week-grid">${weeks.map(w=>`<div><span>${escapeHtml(w.label)}</span><strong>${fmt(w.hours,' h')}</strong><em>${fmt(w.quality)} quality · ${fmt(w.running)} run</em></div>`).join('')}</div>`;
  }
  const report=$('reportPeriodization');
  if(report) report.innerHTML=`<div class="module-title"><strong>Next training emphasis</strong><span>${escapeHtml(rec.confidence||'')} confidence</span></div><div class="period-report"><strong>${escapeHtml(rec.emphasis||'')}</strong><p>${escapeHtml(rec.prescription||'')}</p><em>${escapeHtml(rec.reason||'')}</em></div>`;
}

window.selectWorkout=selectWorkout; window.selectActivity=selectActivity; window.selectInterval=selectInterval; window.clearIntervalZoom=clearIntervalZoom; init();


function adaptationCard(f){
  if(!f) return '';
  const cls=metricStatusClass(f.signal);
  const delta=(f.delta===null||f.delta===undefined)?'—':`${Number(f.delta)>0?'+':''}${fmt(f.delta,f.unit?' '+f.unit:'')}`;
  return `<div class="adaptation-card ${cls}"><div class="adaptation-head"><span>${escapeHtml(f.metric)}</span><strong>${escapeHtml(delta)}</strong></div><div class="adaptation-values"><span>${escapeHtml(f.start_month||'Start')} · ${fmt(f.start_value,f.unit?' '+f.unit:'')}</span><b>→</b><span>${escapeHtml(f.end_month||'Current')} · ${fmt(f.current_value,f.unit?' '+f.unit:'')}</span></div><p>${escapeHtml(f.meaning||'')}</p><div class="adaptation-foot"><span>${confidenceStars(f.confidence)}</span><em>${escapeHtml(f.evidence||'')}</em></div></div>`;
}
function renderAdaptationSurfaces(){
  const a=state.adaptation; if(!a) return;
  const hub=$('adaptationPulse');
  if(hub){
    hub.innerHTML=`<div class="module-title"><strong>Adaptation pulse</strong><span>${escapeHtml(a.summary||'')}</span></div><div class="adaptation-grid compact">${(a.top_adaptations||[]).slice(0,3).map(adaptationCard).join('')}</div>`;
  }
  const trend=$('trendAdaptation');
  if(trend){
    const sport=state.activeTrend;
    const rows=(a.findings||[]).filter(f=>f.sport===sport);
    trend.innerHTML=rows.length?`<div class="module-title"><strong>Adaptation Engine</strong><span>Longitudinal response signals</span></div><div class="adaptation-grid">${rows.slice(0,4).map(adaptationCard).join('')}</div>`:'';
  }
  const report=$('reportAdaptation');
  if(report){ report.innerHTML=`<div class="module-title"><strong>Current adaptation signals</strong><span>Context for the selected month</span></div><div class="adaptation-grid compact">${(a.top_adaptations||[]).slice(0,3).map(adaptationCard).join('')}</div>`; }
}







function feedbackAlignmentRow(r){
  const label=(r.bucket||'').replaceAll('_',' ');
  return `<div class="feedback-align-row ${escapeHtml(r.status||'')}"><strong>${escapeHtml(label)}</strong><span>${escapeHtml(String(r.actual||0))} / ${escapeHtml(String(r.planned||0))}</span><em>${escapeHtml(r.status||'')}</em></div>`;
}
function feedbackAdjustment(a){
  return `<div class="feedback-adjustment ${escapeHtml(a.priority||'low')}"><strong>${escapeHtml(a.action||'')}</strong><span>${escapeHtml(a.reason||'')}</span></div>`;
}
function renderPlanFeedbackSurfaces(){
  const f=state.planFeedback;if(!f)return;
  const n=f.next_action||{};
  const core=`<div class="module-title"><strong>Plan feedback</strong><span>${escapeHtml(f.mode||'')} · ${escapeHtml(String(f.adherence_pct??'—'))}% alignment</span></div>
    <div class="feedback-hero"><div><span>Adjusted next action</span><strong>${escapeHtml(n.title||'Maintain plan')}</strong><small>${escapeHtml(String(n.confidence_pct||'—'))}% confidence</small></div><p>${escapeHtml(n.reason||'')}</p></div>
    <div class="feedback-grid"><div><h4>Plan alignment</h4>${(f.alignment||[]).map(feedbackAlignmentRow).join('')}</div><div><h4>Adjustments</h4>${(f.adjustments||[]).slice(0,4).map(feedbackAdjustment).join('')}</div></div>
    <div class="feedback-note">${escapeHtml((f.learning_state||{}).note||'')}</div>`;
  const hub=$('planFeedbackPulse');if(hub)hub.innerHTML=core;
  const trend=$('trendPlanFeedback');if(trend)trend.innerHTML=`<div class="chart-wrap">${core}</div>`;
  const report=$('reportPlanFeedback');if(report)report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Plan follow-through</strong><span>${escapeHtml(String(f.adherence_pct??'—'))}% alignment</span></div><div class="feedback-grid"><div>${(f.alignment||[]).map(feedbackAlignmentRow).join('')}</div><div>${(f.adjustments||[]).slice(0,3).map(feedbackAdjustment).join('')}</div></div></div>`;
}

function planSessionRow(s){
  return `<div class="plan-session-row">
    <b>${escapeHtml(s.day||'')}</b>
    <div><strong>${escapeHtml(s.session||'')}</strong><span>${escapeHtml(s.purpose||'')}</span></div>
    <em>${escapeHtml(s.priority||'')}</em>
    <small>${escapeHtml(s.intensity||'')} · ${escapeHtml(s.duration||'')}</small>
  </div>`;
}
function renderPlanSurfaces(){
  const p=state.plan;if(!p)return;
  const first=(p.sessions||[])[0]||{};
  const compact=`<div class="module-title"><strong>Adaptive plan</strong><span>${escapeHtml(String(p.confidence_pct||'—'))}% confidence · ${escapeHtml(p.plan_horizon||'')}</span></div>
    <div class="plan-hero"><div><span>Primary emphasis</span><strong>${escapeHtml(p.primary_emphasis||'Maintain consistency')}</strong></div>
    <div><span>Next session</span><strong>${escapeHtml(first.session||'—')}</strong><small>${escapeHtml(first.intensity||'')} · ${escapeHtml(first.duration||'')}</small></div></div>
    <div class="plan-list">${(p.sessions||[]).slice(0,7).map(planSessionRow).join('')}</div>
    <div class="plan-guardrails">${(p.guardrails||[]).slice(0,3).map(x=>`<span>${escapeHtml(x)}</span>`).join('')}</div>`;
  const hub=$('planPulse');if(hub)hub.innerHTML=compact;
  const trend=$('trendPlan');if(trend)trend.innerHTML=`<div class="chart-wrap">${compact}</div>`;
  const report=$('reportPlan');if(report)report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Next seven days</strong><span>${escapeHtml(p.primary_emphasis||'')}</span></div><div class="plan-list">${(p.sessions||[]).map(planSessionRow).join('')}</div></div>`;
}

function memoryStatusLabel(s){
  return s==='confirmed'?'Confirmed':s==='likely'?'Likely':s==='emerging'?'Learning':'Monitoring';
}
function memoryCard(m){
  const evidence=(m.evidence||[]).slice(0,2).map(x=>`<li>${escapeHtml(String(x))}</li>`).join('');
  return `<article class="memory-card ${escapeHtml(m.status||'monitoring')}">
    <header><strong>${escapeHtml(m.title||'Athlete memory')}</strong><span>${memoryStatusLabel(m.status)} · ${escapeHtml(String(m.confidence_pct||'—'))}%</span></header>
    <p>${escapeHtml(m.rule||'')}</p>
    <div class="memory-use"><b>Coach use</b><span>${escapeHtml(m.coaching_use||'')}</span></div>
    ${evidence?`<ul>${evidence}</ul>`:''}
    ${m.caution?`<small>${escapeHtml(m.caution)}</small>`:''}
  </article>`;
}
function relevantMemories(scope,limit=4){
  const rows=(state.memory&&state.memory.memories)||[];
  return rows.filter(m=>(m.applies_to||[]).some(x=>x===scope||x==='global')).slice(0,limit);
}
function renderMemorySurfaces(){
  const mem=state.memory;if(!mem)return;
  const summary=mem.summary||{};
  const top=(mem.memories||[]).filter(m=>m.status==='confirmed'||m.status==='likely').slice(0,5);
  const core=`<div class="module-title"><strong>Athlete Memory</strong><span>${summary.confirmed||0} confirmed · ${summary.likely||0} likely · ${summary.learning||0} learning</span></div>
    <div class="memory-grid">${top.map(memoryCard).join('')}</div>`;
  const hub=$('memoryPulse');if(hub)hub.innerHTML=core;
  const trend=$('trendMemory');if(trend){
    const scoped=relevantMemories(state.activeTrend,4);
    trend.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>${escapeHtml(state.activeTrend)} memories</strong><span>Reusable athlete rules</span></div><div class="memory-grid">${(scoped.length?scoped:top.slice(0,3)).map(memoryCard).join('')}</div></div>`;
  }
  const report=$('reportMemory');if(report)report.innerHTML=`<div class="chart-wrap">${core}</div>`;
}

function fusionReason(r){return `<div class="fusion-reason"><b>${escapeHtml(r.engine||'')}</b><span>${escapeHtml(r.text||'')}</span><em>${escapeHtml(String(r.confidence||''))}%</em></div>`}
function fusionConflict(c){return `<div class="fusion-conflict ${escapeHtml(c.level||'')}"><div><strong>${escapeHtml(c.issue||'')}</strong><span>${escapeHtml((c.engines||[]).join(' + '))}</span></div><p>${escapeHtml(c.resolution||'')}</p></div>`}
function fusionConfidenceRows(obj){return Object.entries(obj||{}).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<div class="fusion-confidence-row"><span>${escapeHtml(k)}</span><div><i style="width:${Math.max(0,Math.min(100,v))}%"></i></div><b>${Math.round(v)}%</b></div>`).join('')}
function renderFusionSurfaces(){
 const f=state.fusion;if(!f)return; const d=f.unified_decision||{};
 const core=`<div class="module-title"><strong>Intelligence Fusion</strong><span>${escapeHtml(String(d.confidence_pct||''))}% confidence</span></div>
 <div class="fusion-hero ${escapeHtml(d.status||'')}"><div><small>${escapeHtml(d.headline||'Unified decision')}</small><strong>${escapeHtml(d.action||'')}</strong><em>${escapeHtml(d.intensity||'')}</em></div><div class="fusion-score">${escapeHtml(String(d.confidence_pct||'—'))}<span>FUSION</span></div></div>
 <div class="fusion-reasons">${(d.why||[]).map(fusionReason).join('')}</div>
 <div class="fusion-grid"><div><h4>Engine confidence</h4>${fusionConfidenceRows(f.engine_confidence)}</div><div><h4>Conflict resolution</h4>${(f.conflicts||[]).map(fusionConflict).join('')}</div></div>
 <div class="fusion-actions">${(f.next_actions||[]).map(a=>`<div><b>${escapeHtml(String(a.rank||''))}</b><span><strong>${escapeHtml(a.title||'')}</strong><small>${escapeHtml(a.why||'')}</small></span></div>`).join('')}</div>`;
 const hub=$('fusionPulse');if(hub)hub.innerHTML=core;
 const trend=$('trendFusion');if(trend)trend.innerHTML=`<div class="chart-wrap">${core}</div>`;
 const report=$('reportFusion');if(report)report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Unified coaching decision</strong><span>${escapeHtml(String(d.confidence_pct||''))}% confidence</span></div><div class="fusion-hero ${escapeHtml(d.status||'')}"><div><small>${escapeHtml(d.headline||'')}</small><strong>${escapeHtml(d.action||'')}</strong></div><div class="fusion-score">${escapeHtml(String(d.confidence_pct||'—'))}<span>FUSION</span></div></div><div class="fusion-reasons">${(d.why||[]).map(fusionReason).join('')}</div></div>`;
}

function coachList(items){
  return `<ul class="coach-engine-list">${(items||[]).map(x=>`<li>${escapeHtml(String(x))}</li>`).join('')}</ul>`;
}
function coachAlert(a){
  const cls=a.level==='positive'?'positive':'watch';
  return `<div class="coach-alert ${cls}"><strong>${escapeHtml(a.title||'')}</strong><span>${escapeHtml(a.detail||'')}</span></div>`;
}
function coachPlanRow(r){
  return `<div class="coach-plan-row"><b>${escapeHtml(String(r.order||''))}</b><div><strong>${escapeHtml(r.session||'')}</strong><span>${escapeHtml(r.purpose||'')}</span></div><em>${escapeHtml(r.priority||'')}</em></div>`;
}
function coachReason(r){return `<div class="coach-v2-reason"><b>${escapeHtml(r.engine||'Signal')}</b><span>${escapeHtml(r.text||'')}</span><em>${escapeHtml(String(r.confidence||''))}%</em></div>`}
function coachConflict(c){return `<div class="coach-v2-conflict ${escapeHtml(c.level||'')}"><strong>${escapeHtml(c.issue||'')}</strong><span>${escapeHtml(c.resolution||'')}</span></div>`}
function renderCoachSurfaces(){
  const c=state.coach; if(!c) return;
  const d=c.daily_decision||{}, b=c.briefing||{};
  const hero=`<div class="module-title"><strong>Coach Engine V2</strong><span>${escapeHtml(String(b.confidence_pct??d.confidence_pct??'—'))}% confidence</span></div>
    <div class="coach-v2-brief ${escapeHtml(b.status||'')}"><div><small>${escapeHtml(b.greeting||'Today')}</small><h3>${escapeHtml(b.headline||d.headline||'Training decision')}</h3><strong>${escapeHtml(d.session||'Maintain consistency')}</strong><em>${escapeHtml(d.intensity||'')}</em></div><div class="coach-v2-score">${escapeHtml(String(b.readiness??'—'))}<span>READY</span></div></div>
    <div class="coach-v2-meta"><span>Primary goal <b>${escapeHtml(b.primary_goal||'—')}</b></span><span>Limiter <b>${escapeHtml(b.limiter||'—')}</b></span></div>
    <div class="coach-v2-why">${(c.why||[]).map(coachReason).join('')}</div>
    <div class="coach-v2-grid"><div><h4>Alternatives</h4>${coachList(d.alternatives||[])}</div><div><h4>Stop rules</h4>${coachList(d.guardrails||[])}</div></div>
    <div class="coach-v2-warmup"><b>Warm-up decision gate</b><span>${escapeHtml(d.warmup_check||'')}</span></div>
    <div class="coach-v2-conflicts">${(c.conflicts||[]).map(coachConflict).join('')}</div>`;
  const hub=$('coachPulse'); if(hub) hub.innerHTML=hero;
  const trend=$('trendCoach'); if(trend) trend.innerHTML=`<div class="chart-wrap">${hero}<div class="module-title"><strong>Weekly coaching agenda</strong><span>Conditional, not a fixed calendar</span></div><div class="coach-plan">${(c.weekly_emphasis||[]).slice(0,5).map(r=>`<div class="coach-plan-row"><b>${escapeHtml(String(r.order||''))}</b><div><strong>${escapeHtml(r.session||'')}</strong><span>${escapeHtml(r.purpose||'')}</span><small>${escapeHtml(r.condition||'')}</small></div><em>${escapeHtml(r.priority||'')}</em></div>`).join('')}</div></div>`;
  const p=c.post_session_review||{};
  const report=$('reportCoach'); if(report) report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Post-session coach review</strong><span>Close the feedback loop</span></div>${coachList(p.questions||[])}<p class="coach-v2-next-rule">${escapeHtml(p.next_rule||'')}</p><div class="module-title"><strong>Weekly emphasis</strong><span>Current sequence</span></div><div class="coach-plan">${(c.weekly_emphasis||[]).slice(0,5).map(coachPlanRow).join('')}</div></div>`;
}

function predictionValue(p,h){
  const x=(p.horizons||[]).find(v=>Number(v.days)===Number(h));
  if(!x)return '—';
  return p.unit==='time'?String(x.value||'—'):`${fmt(x.value)} ${p.unit||''}`;
}
function predictionRange(p,h){
  const x=(p.horizons||[]).find(v=>Number(v.days)===Number(h)),r=x&&x.range;
  if(!r)return '';
  return p.unit==='time'?`${r.low}–${r.high}`:`${fmt(r.low)}–${fmt(r.high)} ${p.unit||''}`;
}
function predictionCard(p){
  const eta=p.estimated_goal_date?`Expected goal date ${p.estimated_goal_date}`:p.estimated_days_to_goal===0?'Goal reached':'Goal timing uncertain';
  const cls=p.trajectory==='improving'?'positive':p.trajectory==='declining'?'watch':'neutral';
  return `<div class="prediction-v2-card ${cls}"><div class="prediction-v2-head"><div><small>${escapeHtml(p.label)}</small><strong>${escapeHtml(String(p.current))}${p.unit!=='time'?' '+escapeHtml(p.unit||''):''}</strong><span>Goal ${escapeHtml(String(p.goal??'—'))}${p.unit!=='time'?' '+escapeHtml(p.unit||''):''}</span></div><div class="prediction-v2-confidence"><b>${escapeHtml(String(p.confidence_pct||'—'))}%</b><span>${escapeHtml(p.confidence||'')} confidence</span></div></div><div class="prediction-v2-horizons">${(p.horizons||[]).map(x=>`<div><span>${escapeHtml(String(x.days))} days · ${escapeHtml(x.date||'')}</span><strong>${escapeHtml(p.unit==='time'?String(x.value):`${fmt(x.value)} ${p.unit||''}`)}</strong><small>${escapeHtml(predictionRange(p,x.days))}</small></div>`).join('')}</div><div class="prediction-v2-meta"><span>${escapeHtml(p.trajectory||'stable')}</span><span>${escapeHtml(eta)}</span><span>${escapeHtml(String(p.monthly_rate))} ${escapeHtml(p.unit||'')}/30d</span></div><p>${escapeHtml(p.driver||'')}</p><em>${escapeHtml(p.assumption||'')}</em></div>`;
}
function predictionScenarioTable(d){
  const ps=d.projections||[];
  return `<div class="prediction-v2-scenarios"><div class="module-title"><strong>Scenario range at 90 days</strong><span>Do not train to force the accelerated case</span></div><div class="prediction-v2-table"><div class="head"><b>Metric</b><b>Conservative</b><b>Expected</b><b>Accelerated</b></div>${ps.map(p=>{const s=p.scenarios||{};return `<div><strong>${escapeHtml(p.label)}</strong><span>${escapeHtml(String((s.conservative||[])[2]??'—'))}</span><span>${escapeHtml(String((s.expected||[])[2]??'—'))}</span><span>${escapeHtml(String((s.accelerated||[])[2]??'—'))}</span></div>`}).join('')}</div></div>`;
}
function renderPredictionSurfaces(){
  const d=state.predictions;if(!d)return; const all=d.projections||[];
  const hero=`<div class="prediction-v2-hero"><div><small>Performance Prediction V2</small><h3>Where current evidence points next</h3><p>Forecasts include uncertainty bands, bounded rates, and conservative/expected/accelerated scenarios.</p></div><div><b>${escapeHtml(d.anchor_date||'')}</b><span>DATA ANCHOR</span></div></div>`;
  const caveats=`<div class="prediction-v2-caveats">${(d.caveats||[]).map(x=>`<p>${escapeHtml(x)}</p>`).join('')}</div>`;
  const hub=$('predictionPulse');if(hub)hub.innerHTML=`${hero}<div class="prediction-v2-grid">${all.map(predictionCard).join('')}</div>${predictionScenarioTable(d)}${caveats}<p class="prediction-note">${escapeHtml(d.method_note||'')}</p>`;
  const trend=$('trendPrediction');if(trend){const ids=state.activeTrend==='cycling'?['ftp']:state.activeTrend==='running'?['five_k']:state.activeTrend==='body'?['weight','body_fat']:state.activeTrend==='recovery'?['readiness']:[];const rows=all.filter(p=>ids.includes(p.id));trend.innerHTML=rows.length?`<div class="chart-wrap">${hero}<div class="prediction-v2-grid focus">${rows.map(predictionCard).join('')}</div></div>`:'';}
  const report=$('reportPrediction');if(report)report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Forward outlook</strong><span>30 / 60 / 90 day forecast</span></div><div class="prediction-v2-grid compact">${all.map(predictionCard).join('')}</div>${predictionScenarioTable(d)}</div>`;
}


function dnaTraitCard(d){
  return `<div class="dna-v1-card"><div class="dna-v1-head"><div><strong>${escapeHtml(d.label||'Trait')}</strong><span>${escapeHtml(d.classification||'')}</span></div><b>${escapeHtml(String(d.score??'—'))}</b></div><div class="dna-v1-bar"><i style="width:${Math.max(0,Math.min(100,Number(d.score)||0))}%"></i></div><div class="dna-v1-meta"><span>${escapeHtml(d.trajectory||'stable')}</span><span>${escapeHtml(String(d.confidence_pct||'—'))}% confidence</span><span>${escapeHtml(d.trainability||'')} trainability</span></div><p>${escapeHtml(d.meaning||'')}</p><ul>${(d.evidence||[]).slice(0,3).map(x=>`<li>${escapeHtml(x)}</li>`).join('')}</ul></div>`;
}
function renderAthleteDnaSurfaces(){
  const d=state.athleteDna;if(!d)return; const a=d.archetype||{};
  const hero=`<div class="dna-v1-hero"><div><small>Athlete archetype</small><h3>${escapeHtml(a.primary||'Developing athlete')}</h3><strong>${escapeHtml(a.secondary||'')}</strong><p>${escapeHtml(a.summary||'')}</p></div><div class="dna-v1-confidence">${escapeHtml(String(a.confidence_pct||'—'))}<span>CONFIDENCE</span></div></div>`;
  const hub=$('athleteDnaV1');if(hub)hub.innerHTML=`${hero}<div class="dna-v1-grid">${(d.dimensions||[]).map(dnaTraitCard).join('')}</div><div class="dna-v1-coach"><h4>Coach translation</h4>${coachList(d.coach_translation||[])}</div><p class="dna-v1-note">${escapeHtml(d.method_note||'')}</p>`;
  const trend=$('trendAthleteDna');if(trend)trend.innerHTML=`<div class="chart-wrap">${hero}<div class="module-title"><strong>Trait map</strong><span>Evolves with new evidence</span></div><div class="dna-v1-grid compact">${(d.dimensions||[]).map(dnaTraitCard).join('')}</div></div>`;
  const report=$('reportAthleteDna');if(report)report.innerHTML=`<div class="chart-wrap"><div class="module-title"><strong>Athlete DNA priorities</strong><span>${escapeHtml(String(a.confidence_pct||'—'))}% confidence</span></div><div class="dna-v1-priority"><div><h4>Current strengths</h4>${(d.strengths||[]).map(x=>`<p><b>${escapeHtml(x.label)}</b><span>${escapeHtml(String(x.score))}/100 · ${escapeHtml(x.trajectory||'')}</span></p>`).join('')}</div><div><h4>Development priorities</h4>${(d.development_priorities||[]).map(x=>`<p><b>${escapeHtml(x.label)}</b><span>${escapeHtml(String(x.score))}/100 · ${escapeHtml(x.trainability||'')} trainability</span></p>`).join('')}</div></div></div>`;
  const old=$('profileDna');if(old)old.innerHTML=(d.dimensions||[]).slice(0,6).map(x=>`<div class="dna-card ${x.score>=70?'strength':'developing'}"><div class="dna-top"><strong>${escapeHtml(x.label)}</strong><b>${escapeHtml(String(x.score))}/100</b></div><p>${escapeHtml(x.classification)} · ${escapeHtml(String(x.confidence_pct))}% confidence</p></div>`).join('');
}


function builderSport(){const active=document.querySelector('.builder-sport.active');return state.builderSport||active?.dataset.sport||'cycling';}
function builderData(){
 const sport=builderSport();
 if(sport==='running'){
   const live=state.workoutBuilder?.running_templates;
   return {sport:'running',templates:(Array.isArray(live)&&live.length)?live:RUNNING_BUILDER_FALLBACK.templates,primary_template:state.workoutBuilder?.running_primary_template||RUNNING_BUILDER_FALLBACK.primary_template,benchmark:state.workoutBuilder?.threshold_pace||RUNNING_BUILDER_FALLBACK.threshold_pace,controls:state.workoutBuilder?.running_controls||RUNNING_BUILDER_FALLBACK.controls};
 }
 return {sport:'cycling',templates:state.workoutBuilder?.templates||[],primary_template:state.workoutBuilder?.primary_template||'endurance',benchmark:state.workoutBuilder?.ftp_w||198,controls:state.workoutBuilder?.controls||{}};
}
function builderDuration(st){return Number(st.duration_s||((st.repeat||1)*((st.on_s||0)+(st.off_s||0))))}
function builderUnitLabel(){return builderSport()==='running'?'threshold pace':'FTP';}
function builderStepLabel(st){
 const unit=builderUnitLabel();
 if(st.kind==='intervals')return `${st.repeat} × ${Math.round(st.on_s/60)} min @ ${Math.round(st.on*100)}% ${unit} / ${Math.round(st.off_s/60)} min recovery`;
 if(st.kind==='warmup')return `${Math.round(st.duration_s/60)} min progressive warm-up · ${Math.round(st.low*100)}–${Math.round(st.high*100)}% ${unit}`;
 if(st.kind==='cooldown')return `${Math.round(st.duration_s/60)} min cooldown · ${Math.round(st.high*100)}–${Math.round(st.low*100)}% ${unit}`;
 return `${Math.round(st.duration_s/60)} min @ ${Math.round(st.power*100)}% ${unit}`;
}
function cloneBuilderTemplate(kind,duration){
 const templates=builderData().templates||[];
 const src=templates.find(x=>x.id===kind)||templates[0];
 if(!src)return null; const x=JSON.parse(JSON.stringify(src)), target=Number(duration||60);x.sport=x.sport||builderSport();
 if(Math.abs(target-Number(x.duration_min||60))>2){
   const current=x.steps.reduce((a,b)=>a+builderDuration(b),0), delta=(target*60)-current;
   const steady=x.steps.filter(s=>s.kind==='steady'&&s.power>=.55);
   if(steady.length){const each=Math.round(delta/steady.length);steady.forEach(s=>s.duration_s=Math.max(180,s.duration_s+each));}
   else {const ints=x.steps.find(s=>s.kind==='intervals');if(ints){ints.on_s=Math.max(60,Math.round(ints.on_s+delta/Math.max(1,ints.repeat)));}}
 }
 x.duration_min=Math.round(x.steps.reduce((a,b)=>a+builderDuration(b),0)/60);
 return x;
}
function makeZwo(x){
 const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');let rows=[];
 (x.steps||[]).forEach(st=>{if(st.kind==='warmup')rows.push(`<Warmup Duration="${st.duration_s}" PowerLow="${st.low.toFixed(3)}" PowerHigh="${st.high.toFixed(3)}" pace="0"/>`);else if(st.kind==='cooldown')rows.push(`<Cooldown Duration="${st.duration_s}" PowerLow="${st.high.toFixed(3)}" PowerHigh="${st.low.toFixed(3)}" pace="0"/>`);else if(st.kind==='intervals')rows.push(`<IntervalsT Repeat="${st.repeat}" OnDuration="${st.on_s}" OffDuration="${st.off_s}" OnPower="${st.on.toFixed(3)}" OffPower="${st.off.toFixed(3)}" pace="0"/>`);else rows.push(`<SteadyState Duration="${st.duration_s}" Power="${st.power.toFixed(3)}" pace="0"/>`);});
 (x.messages||[]).forEach(m=>rows.push(`<textevent timeoffset="${m.time_s}" message="${esc(m.text)}" duration="10"/>`));
 const sport=(x.sport||builderSport())==='running'?'run':'bike';
 const durationType=sport==='run'?'\n<durationType>time</durationType>':'';
 return `<?xml version="1.0" encoding="UTF-8"?>\n<workout_file>\n<author>Performance Lab</author>\n<name>${esc(x.title)}</name>\n<description>${esc(x.purpose)}</description>\n<sportType>${sport}</sportType>${durationType}\n<tags><tag name="Performance Lab"/></tags>\n<workout>\n${rows.map(r=>'  '+r).join('\n')}\n</workout>\n</workout_file>\n`;
}
function downloadBuilder(x){const blob=new Blob([makeZwo(x)],{type:'application/xml'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=x.title.replace(/[^a-z0-9]+/gi,'_')+'.zwo';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
function builderProfileSegments(x){
 const rows=[];let t=0;
 (x.steps||[]).forEach((st,stepIndex)=>{if(st.kind==='intervals'){for(let i=0;i<Number(st.repeat||1);i++){rows.push({start:t,end:t+Number(st.on_s||0),low:Number(st.on||0),high:Number(st.on||0),label:`Interval ${i+1} work`,stepIndex});t+=Number(st.on_s||0);rows.push({start:t,end:t+Number(st.off_s||0),low:Number(st.off||0),high:Number(st.off||0),label:`Interval ${i+1} recovery`,stepIndex});t+=Number(st.off_s||0);}}else{const dur=Number(st.duration_s||0),startPower=st.kind==='cooldown'?Number(st.high??st.power??0):Number(st.low??st.power??0),endPower=st.kind==='cooldown'?Number(st.low??st.power??0):Number(st.high??st.power??0);rows.push({start:t,end:t+dur,low:startPower,high:endPower,label:builderStepLabel(st),stepIndex});t+=dur;}});
 return {rows,total:t};
}
function parsePaceSeconds(v){const m=String(v||'').trim().match(/^(\d+)(?::([0-5]?\d))?$/);if(!m)return 540;return Number(m[1])*60+Number(m[2]||0)}
function formatPace(sec){if(!isFinite(sec)||sec<=0)return '—';const m=Math.floor(sec/60),s=Math.round(sec%60);return `${m}:${String(s).padStart(2,'0')}/mi`;}
function runningPaceAt(ratio){return formatPace(parsePaceSeconds($('builderFtp').value||'9:00')/Math.max(.1,ratio));}
function builderProfileSvg(x,benchmark){
 const {rows,total}=builderProfileSegments(x);if(!rows.length||!total)return '<div class="builder-profile-empty">No profile available.</div>';
 const running=builderSport()==='running',ftp=Number(benchmark)||198,W=900,H=300,pad={l:58,r:18,t:22,b:38};
 const maxPct=Math.max(1.12,...rows.flatMap(r=>[r.low,r.high]))+.08,chartW=W-pad.l-pad.r,chartH=H-pad.t-pad.b,X=t=>pad.l+(t/total)*chartW,Y=p=>pad.t+chartH-(p/maxPct)*chartH;
 let grid='';for(let i=0;i<=5;i++){const sec=total*i/5,xp=X(sec);grid+=`<line x1="${xp}" y1="${pad.t}" x2="${xp}" y2="${pad.t+chartH}" class="profile-grid"/><text x="${xp}" y="${H-12}" text-anchor="middle" class="profile-axis">${Math.round(sec/60)} min</text>`;}
 for(let i=0;i<=4;i++){const pct=maxPct*i/4,yp=Y(pct),label=running?`${Math.round(pct*100)}% TP`:`${Math.round(pct*ftp)} W`;grid+=`<line x1="${pad.l}" y1="${yp}" x2="${pad.l+chartW}" y2="${yp}" class="profile-grid"/><text x="${pad.l-9}" y="${yp+4}" text-anchor="end" class="profile-axis">${label}</text>`;}
 const blocks=rows.map((r,i)=>{const x1=X(r.start),x2=X(r.end),y1=Y(r.low),y2=Y(r.high),base=Y(0),pts=`${x1},${base} ${x1},${y1} ${x2},${y2} ${x2},${base}`,target=running?(r.low===r.high?runningPaceAt(r.low):`${runningPaceAt(r.low)} → ${runningPaceAt(r.high)}`):(r.low===r.high?`${Math.round(r.low*ftp)} W`:`${Math.round(r.low*ftp)}–${Math.round(r.high*ftp)} W`);return `<polygon points="${pts}" class="profile-block profile-zone-${i%5}"><title>${escapeHtml(r.label)} · ${target} · ${Math.round((r.end-r.start)/60)} min</title></polygon><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="profile-line"/>`;}).join('');
 const title=running?'Workout pace profile':'Workout power profile',sub=running?'Time × threshold-pace intensity':'Time × target power',legend=running?'Target pace':'Target power',axis=running?'THRESHOLD PACE %':'POWER';
 return `<div class="builder-profile-head"><div><strong>${title}</strong><span>${sub}</span></div><div class="builder-profile-legend"><span><i></i>${legend}</span><span>${Math.round(total/60)} min total</span></div></div><svg class="builder-profile-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}">${grid}${blocks}<text x="16" y="${pad.t+chartH/2}" text-anchor="middle" transform="rotate(-90 16 ${pad.t+chartH/2})" class="profile-axis-title">${axis}</text></svg>`;
}
function builderStepTarget(st,benchmark){
 if(builderSport()==='running'){
   const target=r=>`${Math.round(r*100)}% · ${runningPaceAt(r)}`;
   if(st.kind==='intervals')return `${target(st.on)} / ${target(st.off)}`;
   if(st.kind==='warmup')return `${target(st.low)} → ${target(st.high)}`;
   if(st.kind==='cooldown')return `${target(st.high)} → ${target(st.low)}`;
   return st.power?target(st.power):'';
 }
 const ftp=Number(benchmark)||198;if(st.kind==='intervals')return `${Math.round(st.on*ftp)} W / ${Math.round(st.off*ftp)} W`;if(st.kind==='warmup')return `${Math.round(st.low*ftp)}–${Math.round(st.high*ftp)} W`;if(st.kind==='cooldown')return `${Math.round(st.high*ftp)}–${Math.round(st.low*ftp)} W`;return st.power?`${Math.round(st.power*ftp)} W`:'';
}
function builderOutput(x){
 const running=builderSport()==='running',benchmark=$('builderFtp').value||(running?'9:00':state.workoutBuilder.ftp_w||198),benchmarkTag=running?`Threshold pace ${escapeHtml(String(benchmark))}/mi`:`FTP ${escapeHtml(String(benchmark))} W`;
 return `<div class="builder-hero"><div><small>GENERATED ${running?'RUN':'CYCLING'} WORKOUT</small><h3>${escapeHtml(x.title)}</h3><p>${escapeHtml(x.purpose)}</p><div class="builder-tags"><span>${x.duration_min} min</span><span>${escapeHtml(x.stress)}</span><span>${escapeHtml(x.target_zone)}</span><span>${benchmarkTag}</span></div></div><button id="builderDownload" class="builder-button">Download .ZWO</button></div><div class="builder-workout-view"><div class="builder-steps">${x.steps.map((st,i)=>`<div><b>${i+1}</b><span>${escapeHtml(builderStepLabel(st))}</span><em>${escapeHtml(builderStepTarget(st,benchmark))}</em></div>`).join('')}</div><div class="builder-profile">${builderProfileSvg(x,benchmark)}</div></div><div class="builder-messages"><strong>In-workout messages</strong>${(x.messages||[]).map(m=>`<span>${fmtTime(m.time_s)} · ${escapeHtml(m.text)}</span>`).join('')}</div>`;
}
function builderTypeLabel(id){const running=builderSport()==='running',labels=running?{endurance:'Easy / Endurance',tempo:'Tempo',threshold:'Threshold',vo2:'VO₂ Max',recovery:'Recovery Jog'}:{endurance:'Endurance',sweet_spot:'Sweet Spot',threshold:'Threshold',vo2:'VO₂ Max',recovery:'Recovery'};return labels[id]||String(id||'Workout').replaceAll('_',' ');}
function generateBuilder(){const d=builderData(),typeEl=$('builderType'),durationEl=$('builderDuration'),kind=(typeEl&&typeEl.value)||d.primary_template||'endurance',x=cloneBuilderTemplate(kind,(durationEl&&durationEl.value)||60);if(!x){$('builderOutput').innerHTML='<div class="note-box"><strong>Workout unavailable</strong><p>The selected workout could not be loaded.</p></div>';return;}state.currentBuiltWorkout=x;$('builderOutput').innerHTML=builderOutput(x);const dl=$('builderDownload');if(dl)dl.onclick=()=>downloadBuilder(x);}
function coachRecommendedType(sport){
 const text=String(state.coach?.daily_decision?.session||state.coach?.briefing?.one_line||state.workoutBuilder?.athlete_context?.coach_session||'').toLowerCase();
 if(text.includes('recovery')||text.includes('rest'))return 'recovery';
 if(text.includes('vo2')||text.includes('vo₂'))return 'vo2';
 if(text.includes('threshold'))return 'threshold';
 if(text.includes('sweet'))return sport==='running'?'tempo':'sweet_spot';
 if(text.includes('tempo'))return sport==='running'?'tempo':'sweet_spot';
 if(text.includes('endurance')||text.includes('aerobic')||text.includes('easy'))return 'endurance';
 const d=sport==='running'?(state.workoutBuilder?.running_primary_template||'endurance'):(state.workoutBuilder?.primary_template||'endurance');
 return d;
}
function closestBuilderDuration(sport,type){
 const data=sport==='running'?{controls:state.workoutBuilder?.running_controls||RUNNING_BUILDER_FALLBACK.controls,templates:state.workoutBuilder?.running_templates||RUNNING_BUILDER_FALLBACK.templates}:{controls:state.workoutBuilder?.controls||WORKOUT_BUILDER_FALLBACK.controls,templates:state.workoutBuilder?.templates||WORKOUT_BUILDER_FALLBACK.templates};
 const readiness=Number(state.coach?.briefing?.readiness??state.recovery?.systems?.general??state.workoutBuilder?.readiness??70);
 const template=(data.templates||[]).find(x=>x.id===type);
 let target=Number(template?.duration_min||60);
 if(readiness<60)target=Math.min(target,sport==='running'?35:45);
 else if(readiness<70)target=Math.min(target,sport==='running'?45:60);
 const options=(data.controls?.durations||[]).map(Number).filter(Number.isFinite);
 return options.length?options.reduce((a,b)=>Math.abs(b-target)<Math.abs(a-target)?b:a,options[0]):target;
}
function showRecommendedSportPrompt(){
 const modal=$('recommendedSportModal'); if(!modal)return;
 const session=state.coach?.daily_decision?.session||state.coach?.briefing?.one_line||'Recommended training session';
 const readiness=Math.round(Number(state.coach?.briefing?.readiness??state.recovery?.systems?.general??state.workoutBuilder?.readiness??0));
 const limiter=String(state.coach?.briefing?.limiter||'current recovery context').replaceAll('_',' ');
 $('recommendedModalSession').textContent=session;
 $('recommendedModalContext').textContent=`${readiness||'—'}/100 readiness · Limiter: ${limiter}`;
 modal.classList.add('open'); modal.setAttribute('aria-hidden','false');
}
function closeRecommendedSportPrompt(){const modal=$('recommendedSportModal');if(modal){modal.classList.remove('open');modal.setAttribute('aria-hidden','true');}}
function launchRecommendedWorkout(sport){
 closeRecommendedSportPrompt();
 const type=coachRecommendedType(sport), duration=closestBuilderDuration(sport,type);
 state.recommendedWorkoutLaunch={sport,type,duration};
 state.builderSport=sport;
 document.querySelectorAll('.builder-sport').forEach(b=>b.classList.toggle('active',b.dataset.sport===sport));
 document.querySelector('[data-view=builder]')?.click();
 renderWorkoutBuilder();
 const typeEl=$('builderType'),durationEl=$('builderDuration');
 if(typeEl&&[...typeEl.options].some(o=>o.value===type))typeEl.value=type;
 if(durationEl){const opts=[...durationEl.options].map(o=>Number(o.value));const chosen=opts.length?opts.reduce((a,b)=>Math.abs(b-duration)<Math.abs(a-duration)?b:a,opts[0]):duration;durationEl.value=String(chosen);}
 generateBuilder();
 const banner=$('builderRecommendationBanner');
 if(banner){banner.className='builder-recommendation-banner show';banner.innerHTML=`<strong>Recommended ${sport==='running'?'run':'ride'} created</strong><span>${escapeHtml(builderTypeLabel(type))} · ${escapeHtml(String(durationEl?.value||duration))} min · Built from the latest recovery and coaching data.</span>`;}
 $('builderOutput')?.scrollIntoView({behavior:'smooth',block:'start'});
}
function bindRecommendedWorkoutPrompt(){
 const modal=$('recommendedSportModal'); if(!modal)return;
 $('recommendedRide')?.addEventListener('click',()=>launchRecommendedWorkout('cycling'));
 $('recommendedRun')?.addEventListener('click',()=>launchRecommendedWorkout('running'));
 $('recommendedCancel')?.addEventListener('click',closeRecommendedSportPrompt);
 modal.addEventListener('click',e=>{if(e.target===modal)closeRecommendedSportPrompt();});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')closeRecommendedSportPrompt();});
}
function setBuilderSport(sport){state.builderSport=sport;document.querySelectorAll('.builder-sport').forEach(b=>b.classList.toggle('active',b.dataset.sport===sport));renderWorkoutBuilder();}
function renderWorkoutBuilder(){
 const root=state.workoutBuilder;if(!root)return;
 const selectedSport=state.builderSport||document.querySelector('.builder-sport.active')?.dataset.sport||'cycling';
 state.builderSport=selectedSport;
 document.querySelectorAll('.builder-sport').forEach(b=>b.classList.toggle('active',b.dataset.sport===selectedSport));
 const d=builderData(),c=root.athlete_context||{},templates=d.templates||[],running=d.sport==='running';
 $('builderContext').innerHTML=`<div><span>Sport</span><b>${running?'Running':'Cycling'}</b></div><div><span>Readiness</span><b>${escapeHtml(String(root.readiness??'—'))}/100</b></div><div><span>Primary template</span><b>${escapeHtml(builderTypeLabel(d.primary_template))}</b></div><div><span>Athlete DNA</span><b>${escapeHtml(c.archetype||'—')}</b></div>`;
 const benchmarkLabel=$('builderBenchmarkLabel');benchmarkLabel.childNodes[0].nodeValue=running?'Threshold pace (min/mi)':'FTP (watts)';$('builderFtp').value=running?d.benchmark:(root.ftp_w||198);$('builderFtp').placeholder=running?'9:00':'198';
 const typeEl=$('builderType'),durationEl=$('builderDuration'),types=[...new Set([...(d.controls?.workout_types||[]),...templates.map(x=>x.id)])];typeEl.innerHTML=types.map(id=>`<option value="${escapeHtml(id)}">${escapeHtml(builderTypeLabel(id))}</option>`).join('');typeEl.value=types.includes(d.primary_template)?d.primary_template:types[0];
 const durations=d.controls?.durations||[35,45,60,75,90];durationEl.innerHTML=durations.map(v=>`<option value="${v}" ${Number(v)===Number(templates.find(t=>t.id===typeEl.value)?.duration_min)?'selected':''}>${v}</option>`).join('');
 $('builderLibrary').innerHTML=templates.map(x=>`<article class="builder-template-card" data-kind="${escapeHtml(x.id)}"><div><strong>${escapeHtml(x.title)}</strong><span>${escapeHtml(x.purpose)}</span><em>${escapeHtml(String(x.duration_min))} min · ${escapeHtml(x.stress)} · ${escapeHtml(x.target_zone||'')}</em></div><div class="builder-template-actions"><button class="builder-use" data-kind="${escapeHtml(x.id)}">Use in builder</button><button class="builder-direct-download" data-kind="${escapeHtml(x.id)}">Download .ZWO</button></div></article>`).join('');
 document.querySelectorAll('.builder-use').forEach(b=>b.onclick=()=>{typeEl.value=b.dataset.kind;const t=templates.find(x=>x.id===b.dataset.kind);if(t&&[...durationEl.options].some(o=>Number(o.value)===Number(t.duration_min)))durationEl.value=String(t.duration_min);generateBuilder();$('builderOutput').scrollIntoView({behavior:'smooth',block:'start'});});document.querySelectorAll('.builder-direct-download').forEach(b=>b.onclick=()=>{const t=templates.find(x=>x.id===b.dataset.kind),x=cloneBuilderTemplate(b.dataset.kind,t?.duration_min||60);if(x)downloadBuilder(x);});
 $('builderGenerate').onclick=generateBuilder;typeEl.onchange=()=>{const t=templates.find(x=>x.id===typeEl.value);if(t&&[...durationEl.options].some(o=>Number(o.value)===Number(t.duration_min)))durationEl.value=String(t.duration_min);generateBuilder();};$('builderFtp').onchange=generateBuilder;document.querySelectorAll('.builder-sport').forEach(b=>b.onclick=()=>setBuilderSport(b.dataset.sport));generateBuilder();
}



function bindLibraryControls(){['librarySearch','librarySport','libraryType'].forEach(id=>{const el=$(id);if(el)el.addEventListener(id==='librarySearch'?'input':'change',renderLibrary);});}
function renderLibrary(){
 const list=$('libraryList'),summary=$('librarySummary');if(!list)return;const s=state.librarySummary||{};
 if(summary)summary.innerHTML=`<div><span>Permanent workouts</span><b>${s.total||0}</b></div><div><span>Cycling</span><b>${s.cycling||0}</b></div><div><span>Running</span><b>${s.running||0}</b></div><div><span>Average execution</span><b>${s.average_execution??'—'}</b></div>`;
 const q=($('librarySearch')?.value||'').toLowerCase(),sport=$('librarySport')?.value||'all',type=$('libraryType')?.value||'all';
 const rows=(state.library||[]).filter(x=>(sport==='all'||x.sport===sport)&&(type==='all'||x.workout_type===type)&&(!q||JSON.stringify(x).toLowerCase().includes(q)));
 if(!rows.length){list.innerHTML='<div class="empty"><p>No permanent workouts match these filters.</p></div>';return;}
 list.innerHTML=rows.map(x=>`<article class="library-card ${state.selectedLibrary?.id===x.id?'active':''}" data-id="${escapeHtml(x.id)}"><div><strong>${escapeHtml(x.name)}</strong><span>${escapeHtml(x.activity_date||'Date unavailable')} · ${escapeHtml(x.sport)} · ${escapeHtml(x.workout_type||'structured')}</span></div><b>${fmt(x.execution_score)}</b><em>${escapeHtml(x.fit_file||'')}</em></article>`).join('');
 list.querySelectorAll('.library-card').forEach(card=>card.onclick=()=>{state.selectedLibrary=state.library.find(x=>x.id===card.dataset.id);renderLibrary();renderLibraryDetail(state.selectedLibrary);});
 if(!state.selectedLibrary&&rows[0]){state.selectedLibrary=rows[0];renderLibraryDetail(rows[0]);}
}
function renderLibraryDetail(x){const root=$('libraryDetail');if(!root||!x)return;root.innerHTML=`<div class="panel-head"><div><div class="eyebrow">Permanent workout record</div><h2>${escapeHtml(x.name)}</h2><p>${escapeHtml(x.activity_date||'')} · ${escapeHtml(x.sport)} · ${fmt(x.duration_min,' min')}</p></div><span class="pill ok">Stored</span></div><div class="library-file-grid"><div><span>Planned workout</span><b>${escapeHtml(x.zwo_file||'No ZWO — FIT-only activity')}</b></div><div><span>Completed activity</span><b>${escapeHtml(x.fit_file||'—')}</b></div><div><span>Execution</span><b>${fmt(x.execution_score)}/100</b></div><div><span>Target compliance</span><b>${fmt(x.target_compliance_pct,'%')}</b></div><div><span>HR drift</span><b>${fmt(x.hr_drift_pct,'%')}</b></div><div><span>Completion</span><b>${fmt(x.completion_pct,'%')}</b></div></div><div class="library-edit"><label>Workout name<input id="libraryRename" class="search" value="${escapeHtml(x.name)}"></label><button id="librarySaveName" class="builder-button">Save name</button><button id="libraryOpenAnalysis">Open analysis</button></div>${x.user_notes?`<div class="user-note-card"><strong>Your notes</strong>${escapeHtml(x.user_notes)}</div>`:''}<div class="library-feeds"><strong>Feeds the athlete system</strong>${(x.feeds||[]).map(f=>`<span>${escapeHtml(f)}</span>`).join('')}</div><div class="note-box"><strong>Permanent storage</strong><p>The original ZWO, original FIT, analysis JSON, and searchable database record are stored inside this Performance Lab folder. They remain after the app or computer restarts and are included when you back up the project folder.</p></div>`;
 $('librarySaveName').onclick=async()=>{const name=$('libraryRename').value.trim();if(!name)return;const res=await fetch('/api/library/update',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:x.id,name})});const d=await res.json();if(!res.ok)return;Object.assign(x,d.updated);renderLibrary();renderLibraryDetail(x);};
 $('libraryOpenAnalysis').onclick=async()=>{const d=await api('/api/import-result/'+x.id);state.selectedImport=d;document.querySelector('[data-view=workouts]').click();renderImportHistory();renderImportResult(d);$('importResult').scrollIntoView({behavior:'smooth'});};
}

function paceText(sec){if(sec===null||sec===undefined)return '—';const m=Math.floor(Number(sec)/60),s=Math.round(Number(sec)%60);return `${m}:${String(s).padStart(2,'0')}/mi`;}
function setImportStatus(kind,title,message){const el=$('importStatus');if(!el)return;el.className=`import-status ${kind}`;el.innerHTML=`<strong>${escapeHtml(title)}</strong><span>${escapeHtml(message)}</span>`;}
function bindImportPanel(){
 const form=$('pairImportForm');if(!form)return;
 form.addEventListener('submit',async e=>{e.preventDefault();const z=$('importZwo').files[0],f=$('importFit').files[0];if(!f){setImportStatus('error','Import blocked','Select a FIT activity file. The ZWO is optional.');return;}
  const fd=new FormData();if(z)fd.append('zwo',z);fd.append('fit',f);fd.append('threshold_pace',$('importPace').value||'9:00');fd.append('ftp',$('importFtp').value||'198');fd.append('user_notes',$('importUserNotes').value||'');
  $('importAnalyze').disabled=true;setImportStatus('loading','Importing',z?'Matching the planned workout, analyzing execution, and saving both files…':'Analyzing the FIT activity and saving it permanently…');
  try{const res=await fetch('/api/import-pair',{method:'POST',body:fd});let data={};try{data=await res.json();}catch(_){throw new Error(`Server returned ${res.status}`)}if(!res.ok)throw new Error(data.message||'Import failed');state.selectedImport=data;state.imports=state.imports.filter(x=>x.id!==data.id);state.imports.unshift({id:data.id,name:data.plan.name,sport:data.sport,import_mode:data.import_mode||'structured',zwo_file:data.files.zwo,fit_file:data.files.fit,imported_at:data.imported_at,execution_score:data.summary.execution_score,user_notes:data.user_notes});renderImportHistory();renderImportResult(data);try{const lib=await api('/api/library');state.library=lib.workouts||[];state.librarySummary=lib.summary||{};renderLibrary();}catch(e){} try{state.calendar=await api('/api/calendar');initCalendar();}catch(e){}const mode=data.import_mode==='activity_only'?'FIT activity':'structured workout';setImportStatus('success','Import successful',`${data.plan.name} was permanently saved as a ${mode}. It is now available in the Workout Library.`);form.reset();$('importPace').value='9:00';$('importFtp').value='198';}
  catch(err){setImportStatus('error','Import failed',err.message);}finally{$('importAnalyze').disabled=false;}
 });
}
function renderImportHistory(){const root=$('importHistory');if(!root)return;if(!state.imports.length){root.innerHTML='<div class="empty"><p>No permanent imports yet.</p></div>';return;}root.innerHTML=state.imports.map(x=>{const activity=x.import_mode==='activity_only'||!x.zwo_file;return `<article class="import-history-card ${state.selectedImport?.id===x.id?'active':''}" data-id="${escapeHtml(x.id)}"><strong>${escapeHtml(x.name||x.fit_file)}</strong><span>${escapeHtml(x.sport)} · ${escapeHtml(x.fit_file)}</span><em>${activity?'FIT-only activity':`Execution ${escapeHtml(x.execution_score)} / 100`}</em></article>`}).join('');root.querySelectorAll('.import-history-card').forEach(card=>card.onclick=async()=>{try{const d=await api('/api/import-result/'+card.dataset.id);state.selectedImport=d;renderImportHistory();renderImportResult(d);}catch(e){setImportStatus('error','Open failed','Could not reopen that import.');}});}
function executionChart(d){const rows=d.stream||[];if(!rows.length)return '<div class="empty"><p>No chartable stream.</p></div>';const W=900,H=280,p={l:48,r:18,t:20,b:35},cw=W-p.l-p.r,ch=H-p.t-p.b,total=Math.max(...rows.map(x=>Number(x.time_s)||0),1);const vals=rows.flatMap(x=>[x.target_ratio,x.actual_ratio]).filter(v=>v!==null&&v!==undefined&&Number.isFinite(Number(v))).map(Number);const min=Math.max(0,Math.min(...vals,.2)-.08),max=Math.max(...vals,1)+.08;const x=t=>p.l+(Number(t)/total)*cw,y=v=>p.t+(max-Number(v))/(max-min)*ch;const path=key=>{let dpath='';let started=false;rows.forEach(r=>{const v=r[key];if(v===null||v===undefined||!Number.isFinite(Number(v))){started=false;return;}dpath+=(started?' L':'M')+`${x(r.time_s).toFixed(1)} ${y(v).toFixed(1)}`;started=true;});return dpath};let grid='';for(let i=0;i<=4;i++){const yy=p.t+i*ch/4,val=max-i*(max-min)/4;grid+=`<line x1="${p.l}" y1="${yy}" x2="${W-p.r}" y2="${yy}" stroke="#1b2a40"/><text x="${p.l-7}" y="${yy+4}" text-anchor="end" fill="#7393b8" font-size="10">${Math.round(val*100)}%</text>`;}for(let i=0;i<=5;i++){const xx=p.l+i*cw/5;grid+=`<line x1="${xx}" y1="${p.t}" x2="${xx}" y2="${H-p.b}" stroke="#142237"/><text x="${xx}" y="${H-10}" text-anchor="middle" fill="#7393b8" font-size="10">${Math.round(total*i/300)}m</text>`;}return `<div class="module-title"><strong>${d.sport==='running'?'Planned vs actual pace intensity':'Planned vs actual power intensity'}</strong><span>Cyan planned · white actual</span></div><svg class="execution-svg" viewBox="0 0 ${W} ${H}">${grid}<path d="${path('target_ratio')}" fill="none" stroke="#40d4e7" stroke-width="3"/><path d="${path('actual_ratio')}" fill="none" stroke="#f3f7ff" stroke-width="2" opacity=".9"/></svg>`;}
function renderImportResult(d){const root=$('importResult');if(!root)return;const s=d.summary||{},running=d.sport==='running',activity=d.import_mode==='activity_only';const metrics=d.metrics||{};if(activity){root.innerHTML=`<div class="panel-head"><div><div class="activity-only-badge">FIT-only activity</div><h2>${escapeHtml(d.plan?.name||'Imported activity')}</h2><p>${running?'Running activity':'Cycling activity'} · ${escapeHtml(d.files?.fit||'')}</p></div><span class="pill ok">Permanently stored</span></div><div class="execution-kpis"><div class="execution-kpi"><span>Duration</span><b>${fmt((d.fit_duration_s||0)/60,' min')}</b></div><div class="execution-kpi"><span>Average HR</span><b>${fmt(metrics.avg_hr,' bpm')}</b></div><div class="execution-kpi"><span>${running?'Average pace':'Average power'}</span><b>${running?paceText(metrics.avg_pace_sec_mi):fmt(metrics.avg_power,' W')}</b></div><div class="execution-kpi"><span>Cadence</span><b>${fmt(metrics.avg_cadence,' rpm')}</b></div><div class="execution-kpi"><span>HR drift</span><b>${fmt(s.hr_drift_pct,'%')}</b></div></div>${d.user_notes?`<div class="user-note-card"><strong>Your notes</strong>${escapeHtml(d.user_notes)}</div>`:''}<div class="import-notes">${(d.notes||[]).map(n=>`<div>${escapeHtml(n)}</div>`).join('')}</div>`;return;}root.innerHTML=`<div class="panel-head"><div><h2>${escapeHtml(d.plan?.name||'Imported workout')}</h2><p>${running?'Running pace execution':'Cycling power execution'} · ${escapeHtml(d.files?.fit||'')}</p></div><span class="pill ok">${escapeHtml(s.headline||'Analyzed')}</span></div><div class="execution-kpis"><div class="execution-kpi"><span>Execution</span><b>${fmt(s.execution_score)}</b></div><div class="execution-kpi"><span>Target compliance</span><b>${fmt(s.target_compliance_pct,'%')}</b></div><div class="execution-kpi"><span>Accuracy</span><b>${fmt(s.accuracy_score)}</b></div><div class="execution-kpi"><span>Completion</span><b>${fmt(s.completion_pct,'%')}</b></div><div class="execution-kpi"><span>HR drift</span><b>${fmt(s.hr_drift_pct,'%')}</b></div></div><div class="execution-chart">${executionChart(d)}</div><table class="execution-phase-table"><thead><tr><th>Phase</th><th>Target</th><th>Actual</th><th>Compliance</th><th>HR</th><th>Cadence</th></tr></thead><tbody>${(d.phases||[]).map(x=>`<tr><td>${escapeHtml(x.label)}</td><td>${Math.round(Number(x.target_ratio||0)*100)}%</td><td>${x.actual_value===null||x.actual_value===undefined?'—':running?paceText(x.actual_value):Math.round(x.actual_value)+' W'}</td><td>${fmt(x.compliance_pct,'%')}</td><td>${fmt(x.avg_hr,' bpm')}</td><td>${fmt(x.avg_cadence,' rpm')}</td></tr>`).join('')}</tbody></table>${d.user_notes?`<div class="user-note-card"><strong>Your notes</strong>${escapeHtml(d.user_notes)}</div>`:''}<div class="import-notes">${(d.notes||[]).map(n=>`<div>${escapeHtml(n)}</div>`).join('')}</div>`;}


function isoDateLocal(d){return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;}
function initCalendar(){
  if(!state.calendar)return;
  const seed=state.calendar.latest_date||isoDateLocal(new Date());
  state.calendarMonth=new Date(seed+'T12:00:00'); state.calendarMonth.setDate(1);
  state.calendarSelectedDate=seed; renderCalendar();
}
function bindCalendarControls(){
  const prev=$('calendarPrev'),next=$('calendarNext'),today=$('calendarToday');
  if(prev)prev.onclick=()=>{state.calendarMonth.setMonth(state.calendarMonth.getMonth()-1);renderCalendar();};
  if(next)next.onclick=()=>{state.calendarMonth.setMonth(state.calendarMonth.getMonth()+1);renderCalendar();};
  if(today)today.onclick=()=>{const d=new Date((state.calendar?.latest_date||isoDateLocal(new Date()))+'T12:00:00');state.calendarMonth=new Date(d.getFullYear(),d.getMonth(),1);state.calendarSelectedDate=isoDateLocal(d);renderCalendar();};
}
function calendarKindLabel(k){return {workout:'Workout',planned:'Planned',recovery:'Recovery',sleep:'Sleep',body:'Body'}[k]||k;}
function renderCalendar(){
  if(!state.calendar||!state.calendarMonth)return;
  const y=state.calendarMonth.getFullYear(),m=state.calendarMonth.getMonth();
  $('calendarMonthTitle').textContent=state.calendarMonth.toLocaleDateString(undefined,{month:'long',year:'numeric'});
  const first=new Date(y,m,1),last=new Date(y,m+1,0),start=first.getDay(); let html='';
  for(let i=0;i<start;i++)html+='<div class="calendar-cell outside"></div>';
  for(let day=1;day<=last.getDate();day++){
    const d=isoDateLocal(new Date(y,m,day)),events=(state.calendar.by_date||{})[d]||[];
    const kinds=[...new Set(events.map(e=>e.kind))]; const workout=events.find(e=>e.kind==='workout');
    html+=`<button class="calendar-cell ${d===state.calendarSelectedDate?'selected':''} ${events.length?'has-events':''}" data-date="${d}"><span class="calendar-date">${day}</span>${workout?`<strong class="calendar-workout ${escapeHtml(workout.sport||'')}">${escapeHtml(workout.title)}</strong>`:''}<div class="calendar-dots">${kinds.slice(0,5).map(k=>`<i class="${k}" title="${calendarKindLabel(k)}"></i>`).join('')}</div>${events.length?`<small>${events.length} item${events.length===1?'':'s'}</small>`:''}</button>`;
  }
  $('calendarGrid').innerHTML=html;
  $('calendarGrid').querySelectorAll('[data-date]').forEach(el=>el.onclick=()=>{state.calendarSelectedDate=el.dataset.date;renderCalendar();});
  const sum=state.calendar.summary||{};$('calendarSummary').innerHTML=`<div><strong>${sum.workouts||0}</strong><span>Permanent workouts</span></div><div><strong>${sum.planned||0}</strong><span>Planned sessions</span></div><div><strong>${sum.recovery_days||0}</strong><span>Recovery days</span></div><div><strong>${sum.body_measurements||0}</strong><span>Body measurements</span></div>`;
  renderCalendarDay(state.calendarSelectedDate);
}
function renderCalendarDay(date){
  const box=$('calendarDayDetail'); if(!box)return; const events=(state.calendar?.by_date||{})[date]||[];
  const pretty=new Date(date+'T12:00:00').toLocaleDateString(undefined,{weekday:'long',month:'long',day:'numeric',year:'numeric'});
  const cards=events.map(e=>{
    if(e.kind==='workout')return `<article class="calendar-event workout"><div class="event-head"><span>${calendarKindLabel(e.kind)} · ${escapeHtml(e.sport||'')}</span>${e.execution_score!=null?`<b>${fmt(e.execution_score)} score</b>`:''}</div><h4>${escapeHtml(e.title)}</h4><p>${escapeHtml(e.subtitle||'')}${e.duration_min?` · ${fmt(e.duration_min)} min`:''}</p>${e.notes?`<blockquote>${escapeHtml(e.notes)}</blockquote>`:''}<button class="small-action" onclick="openCalendarWorkout('${escapeHtml(e.record_id)}','${escapeHtml(e.source||'library')}')">Open analysis</button></article>`;
    if(e.kind==='planned')return `<article class="calendar-event planned"><div class="event-head"><span>Planned · ${escapeHtml(e.sport||'')}</span><button class="event-delete" onclick="deleteCalendarPlan('${escapeHtml(e.id)}')">×</button></div><h4>${escapeHtml(e.title)}</h4><p>${escapeHtml(String(e.workout_type||'').replace('_',' '))} · ${fmt(e.duration_min)} min</p>${e.notes?`<blockquote>${escapeHtml(e.notes)}</blockquote>`:''}</article>`;
    if(e.kind==='recovery')return `<article class="calendar-event recovery"><div class="event-head"><span>Recovery</span><b>${fmt(e.recovery_score)}%</b></div><div class="calendar-recovery-metrics"><div><span>Calories burned</span><strong>${e.calories_burned!=null&&String(e.calories_burned).trim()!==''?`${Math.round(Number(e.calories_burned)).toLocaleString()} kcal`:'—'}</strong></div><div><span>HRV</span><strong>${fmt(e.hrv_ms)} ms</strong></div><div><span>Resting HR</span><strong>${fmt(e.rhr_bpm)} bpm</strong></div><div><span>Day strain</span><strong>${e.strain!=null&&String(e.strain).trim()!==''?fmt(e.strain):'—'}</strong></div></div>${e.calories_burned!=null&&String(e.calories_burned).trim()!==''?`<small class="calendar-source-note">Daily energy burned · ${escapeHtml(e.calorie_source||'Whoop')}</small>`:''}</article>`;
    if(e.kind==='sleep')return `<article class="calendar-event sleep"><div class="event-head"><span>Sleep</span><b>${fmt(e.performance_pct)}%</b></div><p>${fmt((Number(e.asleep_min)||0)/60)} h asleep · ${fmt(e.efficiency_pct)}% efficiency · Deep ${fmt(e.deep_min)} min · REM ${fmt(e.rem_min)} min</p></article>`;
    if(e.kind==='body')return `<article class="calendar-event body"><div class="event-head"><span>Body composition</span><b>${fmt(e.weight_lb)} lb</b></div><p>Body fat ${fmt(e.body_fat_pct)}% · Muscle ${fmt(e.muscle_lb)} lb · Visceral ${fmt(e.visceral_fat)}</p></article>`;
    return '';
  }).join('');
  box.innerHTML=`<div class="calendar-detail-head"><div><span class="eyebrow">Day detail</span><h3>${pretty}</h3></div><span class="pill">${events.length} items</span></div>${cards||'<div class="calendar-empty-day">No recorded data for this day.</div>'}<form id="calendarPlanForm" class="calendar-plan-form"><h4>Add planned workout</h4><input id="calendarPlanTitle" class="search" placeholder="Workout name" required><div><select id="calendarPlanSport" class="select"><option value="cycling">Cycling</option><option value="running">Running</option><option value="strength">Strength</option><option value="recovery">Recovery</option></select><select id="calendarPlanType" class="select"><option value="endurance">Endurance</option><option value="sweet_spot">Sweet spot</option><option value="threshold">Threshold</option><option value="vo2">VO₂</option><option value="recovery">Recovery</option></select><input id="calendarPlanDuration" class="search" type="number" value="60" min="5" max="300"></div><textarea id="calendarPlanNotes" placeholder="Optional plan notes"></textarea><button class="builder-button" type="submit">Add to calendar</button></form>`;
  $('calendarPlanForm').onsubmit=async ev=>{ev.preventDefault();await addCalendarPlan(date);};
}
async function addCalendarPlan(date){
  const payload={date,title:$('calendarPlanTitle').value,sport:$('calendarPlanSport').value,workout_type:$('calendarPlanType').value,duration_min:Number($('calendarPlanDuration').value||60),notes:$('calendarPlanNotes').value};
  const r=await fetch('/api/calendar/plan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}); if(!r.ok)return alert('Could not save planned workout.'); state.calendar=await api('/api/calendar');state.calendarSelectedDate=date;renderCalendar();
}
async function deleteCalendarPlan(id){const r=await fetch('/api/calendar/delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id})});if(r.ok){state.calendar=await api('/api/calendar');renderCalendar();}}
async function openCalendarWorkout(id,source='library'){
  document.querySelector('[data-view=workouts]').click();
  if(source==='engine'){await selectWorkout(id);return;}
  const d=await api('/api/import-result/'+id);state.selectedImport=d;renderImportHistory();renderImportResult(d);$('importResult').scrollIntoView({behavior:'smooth'});
}


// Beta 3.8 — Performance Intelligence Dashboard
function intelDateLabel(value){
  if(!value)return 'Latest available data';
  const d=new Date(String(value).slice(0,10)+'T12:00:00');
  return isNaN(d)?String(value):d.toLocaleDateString(undefined,{weekday:'long',month:'long',day:'numeric'});
}
function intelMetric(label,value,sub='',tone=''){
  return `<div class="intel-metric ${tone}"><span>${escapeHtml(label)}</span><strong>${escapeHtml(String(value??'—'))}</strong>${sub?`<small>${escapeHtml(sub)}</small>`:''}</div>`;
}
function intelProgress(label,current,goal,pct,displayCurrent,displayGoal){
  const p=Math.max(0,Math.min(100,Number(pct)||0));
  return `<div class="intel-goal-row"><div><strong>${escapeHtml(label)}</strong><span>${escapeHtml(String(displayCurrent??current))} → ${escapeHtml(String(displayGoal??goal))}</span></div><b>${Math.round(p)}%</b><div class="intel-progress"><i style="width:${p}%"></i></div></div>`;
}
function latestCalendarEvents(){
  const cal=state.calendar||{}, by=cal.by_date||{};
  const latest=cal.latest_date||state.recovery?.latest?.date||'';
  const today=(by[latest]||[]);
  const future=[];
  Object.keys(by).sort().forEach(date=>{if(date>=latest)(by[date]||[]).filter(e=>e.kind==='planned').forEach(e=>future.push({...e,date}));});
  return {latest,today,future:future.slice(0,3)};
}
function renderIntelligenceDashboard(){
  const coach=state.coach||{}, brief=coach.briefing||{}, decision=coach.daily_decision||{};
  const rec=state.recovery||{}, latest=rec.latest||{}, systems=rec.systems||{};
  const pred=state.predictions||{}, dna=state.athleteDna||{}, goals=state.goals||{};
  const cal=latestCalendarEvents();
  const readiness=Math.round(Number(brief.readiness??systems.general??latest.readiness??0));
  const limiter=String(brief.limiter||Object.entries(systems).filter(([k])=>k!=='general').sort((a,b)=>a[1]-b[1])[0]?.[0]||'unknown').replace('_',' ');
  const headline=brief.headline||decision.headline||'Use the available evidence to choose today’s training.';
  const greeting=$('intelGreeting'), head=$('intelHeadline');
  if(greeting)greeting.textContent=`${intelDateLabel(latest.date||cal.latest)} · ${readiness ? readiness+'/100 readiness' : 'Daily briefing'}`;
  if(head)head.textContent=headline;
  const strip=$('intelDecisionStrip');
  if(strip)strip.innerHTML=`<div><span>Recommended session</span><strong>${escapeHtml(decision.session||brief.one_line||'Review current plan')}</strong></div><div><span>Intensity</span><strong>${escapeHtml(decision.intensity||'Controlled')}</strong></div><div><span>Current limiter</span><strong>${escapeHtml(limiter)}</strong></div><div><span>Decision confidence</span><strong>${fmt(brief.confidence_pct||decision.confidence_pct||rec.confidence_pct,'%')}</strong></div>`;
  const today=$('intelTodayCard');
  if(today)today.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">Coach decision</span><h3>${escapeHtml(decision.session||'Training decision')}</h3></div><span class="intel-score ${readiness>=80?'high':readiness>=65?'medium':'low'}">${readiness}</span></div><p class="intel-lead">${escapeHtml(decision.rationale?.[0]||brief.one_line||headline)}</p><div class="intel-two-col"><div><strong>Guardrails</strong>${(decision.guardrails||[]).slice(0,3).map(x=>`<p>• ${escapeHtml(x)}</p>`).join('')||'<p>Follow normal pain and fatigue rules.</p>'}</div><div><strong>Fallback options</strong>${(decision.alternatives||[]).slice(0,3).map(x=>`<p>• ${escapeHtml(x)}</p>`).join('')||'<p>Easy aerobic training if readiness changes.</p>'}</div></div><div class="intel-gate"><strong>Warm-up gate</strong><span>${escapeHtml(decision.warmup_check||'Confirm RPE, HR response, and movement quality before committing to intensity.')}</span></div>`;
  const rr=$('intelReadinessCard');
  if(rr)rr.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">System readiness</span><h3>What is ready—and what is not</h3></div><span class="pill">${fmt(rec.confidence_pct,'%')} confidence</span></div><div class="intel-system-grid">${intelMetric('Cardiovascular',fmt(systems.cardiovascular),'/100',systems.cardiovascular>=75?'good':'')}${intelMetric('Muscular',fmt(systems.muscular),'/100',systems.muscular>=75?'good':'')}${intelMetric('Neurological',fmt(systems.neurological),'/100',systems.neurological<65?'watch':'')}${intelMetric('Metabolic',fmt(systems.metabolic),'/100',systems.metabolic<65?'watch':'')}</div><p class="intel-foot">Sleep ${fmt(latest.sleep_min/60)} h · HRV ${fmt(latest.hrv_ms)} ms · Acute load ${fmt(latest.acute_load)}</p>`;
  const sched=$('intelScheduleCard');
  const todays=cal.today.filter(e=>e.kind==='workout'||e.kind==='planned');
  if(sched)sched.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">Calendar context</span><h3>Today and coming up</h3></div><span class="pill">${intelDateLabel(cal.latest)}</span></div>${todays.length?todays.slice(0,2).map(e=>`<div class="intel-event"><b>${escapeHtml(e.title||'Workout')}</b><span>${escapeHtml(e.kind==='planned'?'Planned':'Completed')} · ${escapeHtml(e.sport||'activity')}</span></div>`).join(''):'<div class="intel-empty">No workout is attached to the latest data date.</div>'}<strong class="intel-section-label">Next planned</strong>${cal.future.length?cal.future.map(e=>`<div class="intel-event"><b>${escapeHtml(e.title)}</b><span>${intelDateLabel(e.date)} · ${escapeHtml(e.sport||'')}</span></div>`).join(''):'<p class="intel-foot">No future sessions are currently planned in the Calendar.</p>'}`;
  const projections=pred.projections||[];
  const traj=$('intelTrajectoryCard');
  if(traj)traj.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">90-day trajectory</span><h3>Where current behavior leads</h3></div></div><div class="intel-forecast-list">${projections.slice(0,4).map(p=>{const h=(p.horizons||[]).find(x=>x.days===90)||(p.horizons||[]).at(-1)||{};return `<div><span>${escapeHtml(p.label)}</span><b>${escapeHtml(String(h.value??'—'))}${p.unit&&p.unit!=='time'?' '+escapeHtml(p.unit):''}</b><small>${escapeHtml(p.trajectory||'uncertain')} · ${fmt(p.confidence_pct,'%')}</small></div>`}).join('')}</div>`;
  const dims=(dna.dimensions||[]).slice().sort((a,b)=>b.score-a.score), strongest=dims[0], weakest=dims.slice().sort((a,b)=>a.score-b.score)[0];
  const dc=$('intelDnaCard');
  if(dc)dc.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">Athlete DNA</span><h3>${escapeHtml(dna.archetype?.primary||'Developing athlete profile')}</h3></div><span class="pill">${fmt(dna.archetype?.confidence_pct,'%')}</span></div>${strongest?intelMetric('Strongest trait',strongest.label,`${strongest.score}/100 · ${strongest.trajectory}`,'good'):''}${weakest?intelMetric('Highest-upside trait',weakest.label,`${weakest.score}/100 · ${weakest.trainability} trainability`,'watch'):''}<p class="intel-foot">${escapeHtml(dna.archetype?.summary||'Profile updates as the permanent workout database grows.')}</p>`;
  const gc=$('intelGoalCard');
  if(gc)gc.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">Goal momentum</span><h3>Progress that matters</h3></div></div>${(goals.goals||[]).slice(0,4).map(g=>intelProgress(g.label,g.current,g.goal,g.progress_pct,g.display_current,g.display_goal)).join('')}`;
  const evidence=$('intelEvidenceCard'), why=coach.why||[];
  if(evidence)evidence.innerHTML=`<div class="intel-card-head"><div><span class="eyebrow">Decision evidence</span><h3>Why the app is saying this</h3></div></div>${why.slice(0,4).map(x=>`<div class="intel-evidence"><b>${escapeHtml(x.engine)}</b><span>${escapeHtml(x.text)}</span><small>${fmt(x.confidence,'%')} confidence</small></div>`).join('')||'<p>No engine evidence is available.</p>'}`;
  const alerts=$('intelAlerts'), conflicts=coach.conflicts||[];
  if(alerts)alerts.innerHTML=conflicts.length?conflicts.map(c=>`<div class="intel-alert ${escapeHtml(c.level||'watch')}"><div><strong>${escapeHtml(c.issue)}</strong><p>${escapeHtml(c.resolution)}</p></div><span>${escapeHtml(c.level||'watch')}</span></div>`).join(''):`<div class="intel-alert clear"><div><strong>No major cross-engine conflict</strong><p>The current recommendation is aligned across the available systems.</p></div><span>clear</span></div>`;
  const b=$('intelOpenBuilder'), c=$('intelOpenCalendar');
  if(b)b.onclick=showRecommendedSportPrompt;
  if(c)c.onclick=()=>document.querySelector('[data-view=calendar]')?.click();
}


// Beta 3.9 — Athlete Timeline & Time Machine
function bindTimelineControls(){
  const slider=$('timelineSlider'), prev=$('timelinePrev'), next=$('timelineNext'), latest=$('timelineLatest'), play=$('timelinePlay');
  if(slider) slider.addEventListener('input',()=>{stopTimelineReplay();state.timelineIndex=Number(slider.value||0);renderTimeline();});
  if(prev) prev.onclick=()=>timelineStep(-1);
  if(next) next.onclick=()=>timelineStep(1);
  if(latest) latest.onclick=()=>{stopTimelineReplay();const n=(state.timeline?.snapshots||[]).length;state.timelineIndex=Math.max(0,n-1);renderTimeline();};
  if(play) play.onclick=toggleTimelineReplay;
}
function initTimeline(){
  const rows=state.timeline?.snapshots||[];
  state.timelineIndex=Math.max(0,rows.length-1);
  const slider=$('timelineSlider'); if(slider){slider.max=Math.max(0,rows.length-1);slider.value=state.timelineIndex;}
  renderTimeline();
}
function timelineStep(delta){
  stopTimelineReplay(); const rows=state.timeline?.snapshots||[]; if(!rows.length)return;
  state.timelineIndex=Math.max(0,Math.min(rows.length-1,state.timelineIndex+delta)); renderTimeline();
}
function toggleTimelineReplay(){
  const rows=state.timeline?.snapshots||[]; if(!rows.length)return;
  if(state.timelineTimer){stopTimelineReplay();return;}
  if(state.timelineIndex>=rows.length-1)state.timelineIndex=0;
  const b=$('timelinePlay');if(b)b.textContent='❚❚ Pause replay';renderTimeline();
  state.timelineTimer=setInterval(()=>{if(state.timelineIndex>=rows.length-1){stopTimelineReplay();return;}state.timelineIndex++;renderTimeline();},1200);
}
function stopTimelineReplay(){if(state.timelineTimer){clearInterval(state.timelineTimer);state.timelineTimer=null;}const b=$('timelinePlay');if(b)b.textContent='▶ Play evolution';}
function timelineVal(v,suffix=''){return v===null||v===undefined?'—':fmt(v,suffix)}
function timelinePace(v){if(v===null||v===undefined)return'—';const mins=Math.floor(v),sec=Math.round((v-mins)*60);return `${mins}:${String(sec).padStart(2,'0')}`;}
function timelineMetric(label,value,sub=''){return `<div class="timeline-metric"><span>${escapeHtml(label)}</span><strong>${escapeHtml(String(value))}</strong>${sub?`<small>${escapeHtml(sub)}</small>`:''}</div>`}
function renderTimeline(){
  const data=state.timeline||{}, rows=data.snapshots||[]; if(!rows.length){const x=$('timelineCoach');if(x)x.innerHTML='<div class="empty"><h3>No timeline data</h3><p>Import dated workouts and recovery records to build the time machine.</p></div>';return;}
  state.timelineIndex=Math.max(0,Math.min(rows.length-1,state.timelineIndex)); const snap=rows[state.timelineIndex], m=snap.metrics||{}, slider=$('timelineSlider');
  if(slider){slider.max=rows.length-1;slider.value=state.timelineIndex;}
  if($('timelineDate'))$('timelineDate').textContent=snap.label;
  if($('timelinePosition'))$('timelinePosition').textContent=`Snapshot ${state.timelineIndex+1} of ${rows.length}`;
  const markers=$('timelineMarkers'); if(markers)markers.innerHTML=rows.map((r,i)=>`<button class="${i===state.timelineIndex?'active':''}" data-timeline-index="${i}"><i></i><span>${escapeHtml(r.label.split(' ')[0].slice(0,3))}</span></button>`).join('');
  markers?.querySelectorAll('button').forEach(b=>b.onclick=()=>{stopTimelineReplay();state.timelineIndex=Number(b.dataset.timelineIndex);renderTimeline();});
  const coach=$('timelineCoach'); if(coach)coach.innerHTML=`<span class="eyebrow">Historical coach</span><h3>${escapeHtml(snap.coach?.headline||'Training context')}</h3><p class="timeline-lead">${escapeHtml(snap.coach?.recommendation||'Aerobic endurance')}</p><div class="timeline-confidence"><span>Decision confidence</span><b>${fmt(snap.coach?.confidence,'%')}</b></div><p class="timeline-foot">This recommendation only uses evidence available through ${escapeHtml(snap.label)}.</p>`;
  const metrics=$('timelineMetrics'); if(metrics)metrics.innerHTML=`<span class="eyebrow">Performance state</span><h3>Where you were</h3><div class="timeline-metric-grid">${timelineMetric('Estimated FTP',timelineVal(m.ftp,' W'))}${timelineMetric('5K estimate',m.five_k_min?timelinePace(m.five_k_min):'—')}${timelineMetric('Weight',timelineVal(m.weight,' lb'))}${timelineMetric('Body fat',timelineVal(m.body_fat,'%'))}${timelineMetric('Recovery',timelineVal(m.recovery,'/100'))}${timelineMetric('HRV',timelineVal(m.hrv,' ms'))}</div>`;
  const month=$('timelineMonth');if(month)month.innerHTML=`<span class="eyebrow">Period load</span><h3>${escapeHtml(snap.label)}</h3><div class="timeline-metric-grid">${timelineMetric('Workouts',m.workouts??'—')}${timelineMetric('Training',timelineVal(m.training_hours,' h'))}${timelineMetric('Load',m.training_load??'—')}${timelineMetric('Cycling',snap.sports?.cycling??0)}${timelineMetric('Running',snap.sports?.running??0)}${timelineMetric('Sleep',m.sleep_min?fmt(m.sleep_min/60,' h'):'—')}</div>`;
  renderTimelineChart(rows,state.timelineIndex);
  const dna=$('timelineDna'); if(dna)dna.innerHTML=Object.entries(snap.dna||{}).map(([k,v])=>`<div class="timeline-dna-row"><div><strong>${escapeHtml(k.replaceAll('_',' '))}</strong><span>${fmt(v)}/100</span></div><div class="timeline-dna-bar"><i style="width:${Math.max(0,Math.min(100,Number(v)||0))}%"></i></div></div>`).join('');
  if($('timelineNarrative'))$('timelineNarrative').textContent=snap.narrative||'';
  const labels={ftp:'FTP',weight:'Weight',body_fat:'Body fat',recovery:'Recovery'};
  const changes=$('timelineChanges'); if(changes)changes.innerHTML=Object.entries(snap.changes||{}).map(([k,v])=>`<div class="${v===null?'neutral':((k==='weight'||k==='body_fat')?v<0:v>0)?'positive':'watch'}"><span>${labels[k]||k}</span><b>${v===null?'No prior snapshot':signed(v)}</b></div>`).join('');
  if($('timelineMethod'))$('timelineMethod').textContent=data.method_note||'';
}
function renderTimelineChart(rows,index){
  const box=$('timelineChart');if(!box)return; const w=760,h=260,pad={l:42,r:18,t:18,b:35}, plotW=w-pad.l-pad.r,plotH=h-pad.t-pad.b;
  const series=[['ftp','#47dfff',r=>r.metrics?.ftp],['weight','#ffb45d',r=>r.metrics?.weight],['recovery','#55dfa5',r=>r.metrics?.recovery]];
  function points(fn){const vals=rows.map(fn).filter(v=>v!==null&&v!==undefined&&Number.isFinite(Number(v)));const min=Math.min(...vals),max=Math.max(...vals),range=max-min||1;return rows.map((r,i)=>{const v=fn(r);if(v===null||v===undefined)return null;return [pad.l+(i/Math.max(1,rows.length-1))*plotW,pad.t+(1-(Number(v)-min)/range)*plotH];});}
  const grid=[0,.25,.5,.75,1].map(t=>`<line x1="${pad.l}" y1="${pad.t+t*plotH}" x2="${w-pad.r}" y2="${pad.t+t*plotH}" class="timeline-gridline"/>`).join('');
  const lines=series.map(([name,color,fn])=>{const pts=points(fn);let d='';pts.forEach((p,i)=>{if(!p)return;d+=`${d?' L':'M'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`});const current=pts[index];return `<path d="${d}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>${current?`<circle cx="${current[0]}" cy="${current[1]}" r="6" fill="${color}" stroke="#06111e" stroke-width="3"/>`:''}`}).join('');
  const x=pad.l+(index/Math.max(1,rows.length-1))*plotW;
  box.innerHTML=`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Historical FTP, weight, and recovery trajectory">${grid}<line x1="${x}" y1="${pad.t}" x2="${x}" y2="${h-pad.b}" class="timeline-cursor"/>${lines}<text x="${pad.l}" y="${h-10}">${escapeHtml(rows[0].label)}</text><text x="${w-pad.r}" y="${h-10}" text-anchor="end">${escapeHtml(rows.at(-1).label)}</text></svg>`;
}
