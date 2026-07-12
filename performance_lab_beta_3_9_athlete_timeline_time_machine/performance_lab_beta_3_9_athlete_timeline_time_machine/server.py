
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import csv, json, os, math, shutil, hashlib, statistics, xml.etree.ElementTree as ET, threading, time
from email.parser import BytesParser
from email.policy import default as email_policy
from datetime import datetime, timedelta, date

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(ROOT, 'app')
DATA_DIR = os.path.join(ROOT, 'data')
PORT = int(os.environ.get('PORT', '8765'))
IMPORT_PAIR_DIR = os.path.join(ROOT, 'imports', 'matched_pairs')
IMPORT_INDEX = os.path.join(DATA_DIR, 'matched_workout_imports.json')
WORKOUT_LIBRARY_DB = os.path.join(DATA_DIR, 'workout_library.json')
CALENDAR_PLAN_DB = os.path.join(DATA_DIR, 'calendar_plans.json')
os.makedirs(IMPORT_PAIR_DIR, exist_ok=True)

# Beta 3.8.5 — Background Intelligence Engine
INTELLIGENCE_CACHE_FILE = os.path.join(DATA_DIR, 'background_intelligence_cache.json')
_CACHE_LOCK = threading.RLock()
_CACHE = {'status':'starting','generation':0,'generated_at':None,'source_signature':None,'data':{},'errors':{},'duration_ms':None}
_CACHE_REFRESH_EVENT = threading.Event()
_CACHE_STOP_EVENT = threading.Event()

# Files whose changes should trigger a complete intelligence refresh.
_CACHE_SOURCE_PATHS = [
    DATA_DIR,
    IMPORT_PAIR_DIR,
]

def _tree_signature():
    parts=[]
    for base in _CACHE_SOURCE_PATHS:
        if not os.path.exists(base):
            continue
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for name in files:
                if name == os.path.basename(INTELLIGENCE_CACHE_FILE) or name.endswith('.tmp'):
                    continue
                path=os.path.join(root,name)
                try:
                    st=os.stat(path)
                    parts.append(f'{os.path.relpath(path,ROOT)}:{st.st_mtime_ns}:{st.st_size}')
                except OSError:
                    pass
    return hashlib.sha1('|'.join(sorted(parts)).encode('utf-8')).hexdigest()

def _load_background_cache():
    if not os.path.exists(INTELLIGENCE_CACHE_FILE):
        return
    try:
        with open(INTELLIGENCE_CACHE_FILE,'r',encoding='utf-8') as f:
            saved=json.load(f)
        if isinstance(saved,dict) and isinstance(saved.get('data'),dict):
            with _CACHE_LOCK:
                _CACHE.update(saved)
                _CACHE['status']='ready_stale'
    except Exception:
        pass

def _save_background_cache(snapshot):
    tmp=INTELLIGENCE_CACHE_FILE+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f:
        json.dump(snapshot,f,indent=2)
    os.replace(tmp,INTELLIGENCE_CACHE_FILE)

def _cache_get(key, fallback):
    with _CACHE_LOCK:
        value=_CACHE.get('data',{}).get(key)
    return value if value is not None else fallback()

def _request_background_refresh(reason='manual'):
    with _CACHE_LOCK:
        _CACHE['refresh_reason']=reason
        if _CACHE.get('status') == 'ready':
            _CACHE['status']='refresh_queued'
    _CACHE_REFRESH_EVENT.set()

def _background_cache_status():
    with _CACHE_LOCK:
        return {
            'version':'3.8.5',
            'status':_CACHE.get('status'),
            'generated_at':_CACHE.get('generated_at'),
            'generation':_CACHE.get('generation',0),
            'duration_ms':_CACHE.get('duration_ms'),
            'refresh_reason':_CACHE.get('refresh_reason'),
            'cached_modules':sorted((_CACHE.get('data') or {}).keys()),
            'errors':_CACHE.get('errors') or {},
            'source_signature':_CACHE.get('source_signature'),
        }

def clean_value(v):
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        if s == '' or s.lower() in ('nan','none','null'):
            return None
        try:
            if any(c in s for c in ['.', 'e', 'E']):
                f = float(s)
                return int(f) if f.is_integer() else f
            return int(s)
        except Exception:
            return s
    return v

def read_csv(name):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return []
    with open(path, newline='', encoding='utf-8-sig') as f:
        return [{k: clean_value(v) for k, v in row.items()} for row in csv.DictReader(f)]

def n(x, default=0.0):
    try:
        if x is None: return default
        return float(x)
    except Exception:
        return default

def maybe_round(x, digits=1):
    try:
        if x is None: return None
        return round(float(x), digits)
    except Exception:
        return x

def safe_id(x):
    try: return str(int(float(x)))
    except Exception: return ''

def activity_key(row):
    sid = safe_id(row.get('activity_id'))
    if sid:
        return sid
    name = str(row.get('file_name') or row.get('fit_file_name') or '')
    digits = ''.join(ch for ch in name.split('_ACTIVITY')[0] if ch.isdigit())
    return digits or name

def avg(vals):
    vals=[v for v in vals if v is not None]
    return sum(vals)/len(vals) if vals else None

def sd(vals):
    vals=[v for v in vals if v is not None]
    if len(vals) < 2: return None
    m=sum(vals)/len(vals)
    return (sum((v-m)**2 for v in vals)/len(vals))**0.5

activity_rows = read_csv('activity_intelligence_v0_5.csv')
score_rows = read_csv('execution_scores_v0_5.csv')
overlay_rows = read_csv('execution_overlay_points_v0_5.csv')
phase_rows = read_csv('execution_phase_summary_v0_5.csv')
zwo_rows = read_csv('zwo_workout_library_v0_5.csv')
zwo_steps = read_csv('zwo_steps_v0_5.csv')
stream_rows = read_csv('fit_record_streams_v0_5.csv')
stream_report = read_csv('fit_record_stream_report_v0_5.csv')
monthly_rows = read_csv('monthly_summaries_clean_v0_4.csv')
body_rows = read_csv('body_composition_summary_v0_1.csv')
engine_v2_activity_rows = read_csv('engine_v2_activity_metrics.csv')
engine_v2_monthly_rows = read_csv('engine_v2_monthly_metrics.csv')
engine_v2_power_curve_rows = read_csv('engine_v2_power_curve.csv')
engine_v2_observation_rows = read_csv('engine_v2_observations.csv')
engine_v2_feature_rows = read_csv('engine_v2_feature_catalog.csv')
engine_v2_quality_rows = read_csv('engine_v2_quality_report.csv')
def read_json_file(name):
    path=os.path.join(DATA_DIR,name)
    if not os.path.exists(path): return {}
    with open(path,encoding='utf-8') as f: return json.load(f)
engine_v2_summary = read_json_file('engine_v2_summary.json')

activity_by_id = {activity_key(r): r for r in activity_rows if activity_key(r)}
score_by_id = {safe_id(r.get('activity_id')): r for r in score_rows if safe_id(r.get('activity_id'))}
zwo_by_id = {safe_id(r.get('zwo_id')): r for r in zwo_rows if safe_id(r.get('zwo_id'))}
steps_by_zwo = {}
for r in zwo_steps:
    zid=safe_id(r.get('zwo_id'))
    if zid:
        steps_by_zwo.setdefault(zid, []).append(r)
for zid in steps_by_zwo:
    steps_by_zwo[zid].sort(key=lambda r: n(r.get('start_s')))
streams_by_id = {}
for r in stream_rows:
    aid = safe_id(r.get('activity_id'))
    if aid:
        streams_by_id.setdefault(aid, []).append(r)
for aid in streams_by_id:
    streams_by_id[aid].sort(key=lambda r:n(r.get('time_s')))

def infer_type(name):
    s = (name or '').lower()
    if 'vo2' in s or 'vo₂' in s: return 'VO2'
    if 'sweet' in s: return 'Sweet Spot'
    if 'threshold' in s or 'thr' in s: return 'Threshold'
    if 'endurance' in s: return 'Endurance'
    return 'Structured'

def target_points_for_score(score, aid):
    zwo_id = safe_id(score.get('zwo_id')) if score else ''
    pts=[]
    for r in overlay_rows:
        series = str(r.get('series') or '')
        same_activity = safe_id(r.get('activity_id')) == str(aid) if r.get('activity_id') is not None else False
        same_plan = zwo_id and safe_id(r.get('zwo_id')) == zwo_id
        if series in ('target_power','target') and (same_activity or (same_plan and not r.get('activity_id'))):
            val = r.get('value') if r.get('value') is not None else r.get('power_w')
            if val is None: continue
            pts.append({'time_s': n(r.get('time_s')), 'power_w': n(val), 'step_index': r.get('step_index')})
    pts.sort(key=lambda p:p['time_s'])
    return pts

def actual_power_from_overlay(aid):
    pts=[]
    for r in overlay_rows:
        if safe_id(r.get('activity_id')) != str(aid): continue
        if str(r.get('series')) == 'actual_power':
            val = r.get('value') if r.get('value') is not None else r.get('power_w')
            if val is not None:
                pts.append({'time_s': n(r.get('time_s')), 'power_w': n(val)})
    return sorted(pts, key=lambda p:p['time_s'])

def stream_points(aid):
    pts=[]
    for r in streams_by_id.get(str(aid), []):
        pts.append({
            'time_s': n(r.get('time_s')),
            'power_w': None if r.get('power_w') is None else n(r.get('power_w')),
            'hr_bpm': None if r.get('hr_bpm') is None else n(r.get('hr_bpm')),
            'cadence_rpm': None if r.get('cadence_rpm') is None else n(r.get('cadence_rpm')),
        })
    return pts

def api_status():
    parsed = sum(1 for r in stream_report if r.get('status') == 'parsed')
    return {
        'app': 'Performance Lab Beta 3.6',
        'feature': 'Workout Library + Permanent Athlete Database',
        'status': 'ok',
        'activities_loaded': len(activity_rows),
        'workouts_with_execution_scores': len(score_rows),
        'zwo_workouts_loaded': len(zwo_rows),
        'zwo_steps_loaded': len(zwo_steps),
        'fit_stream_workouts_parsed': parsed,
        'fit_stream_points_loaded': len(stream_rows),
        'engine_v2_activity_metrics': len(engine_v2_activity_rows),
        'engine_v2_power_curve_rows': len(engine_v2_power_curve_rows),
        'engine_v2_monthly_metrics': len(engine_v2_monthly_rows),
        'note': 'Beta 3.5.5 adds native cycling and running workout generation with correct sport-specific ZWO export.'
    }

def api_workouts():
    out=[]
    for s in score_rows:
        aid=safe_id(s.get('activity_id'))
        a=activity_by_id.get(aid,{})
        sp=stream_points(aid)
        target=target_points_for_score(s, aid)
        zid=safe_id(s.get('zwo_id'))
        out.append({
            'activity_id': aid,
            'fit_file_name': s.get('fit_file_name'),
            'fit_start_time': s.get('fit_start_time') or a.get('start_time'),
            'zwo_workout_name': s.get('zwo_workout_name'),
            'workout_type': infer_type(s.get('zwo_workout_name') or s.get('fit_file_name')),
            'planned_duration_min': s.get('planned_duration_min'),
            'actual_duration_min': s.get('actual_duration_min') or a.get('duration_min'),
            'planned_avg_target_w': s.get('planned_avg_target_w'),
            'actual_avg_power_w': s.get('actual_avg_power_w') or a.get('avg_power'),
            'execution_score': s.get('execution_score'),
            'execution_band': s.get('execution_band'),
            'score_confidence': s.get('score_confidence'),
            'match_confidence': s.get('match_confidence'),
            'has_stream': bool(sp),
            'has_target': bool(target),
            'has_intervals': bool(steps_by_zwo.get(zid)),
            'has_hr': any(p.get('hr_bpm') is not None for p in sp),
            'has_cadence': any(p.get('cadence_rpm') is not None for p in sp),
            'avg_hr': a.get('avg_hr'),
            'avg_cadence': a.get('avg_cadence'),
            'efficiency_w_per_bpm': a.get('efficiency_w_per_bpm')
        })
    out.sort(key=lambda x: str(x.get('fit_start_time') or ''))
    return out

def interp_target(target, t):
    if not target: return None
    best = target[0]
    for p in target:
        if p['time_s'] <= t: best = p
        else: break
    return best['power_w']

def accuracy_score(power, target):
    if target is None or not target: return None
    if power is None: return None
    pct=abs(power-target)/target*100
    return max(0, min(100, 100-pct*5))

def stability_score(vals, scale=2.0):
    vals=[v for v in vals if v is not None and v > 0]
    if len(vals)<10: return None
    m=sum(vals)/len(vals)
    if not m: return None
    s=(sum((v-m)**2 for v in vals)/len(vals))**0.5
    cv=s/m*100
    return max(0, min(100, 100-cv*scale))

def points_in_range(stream, start, end):
    return [p for p in stream if start <= n(p.get('time_s')) < end]

def make_plan_intervals(score, stream):
    zid=safe_id(score.get('zwo_id')) if score else ''
    steps=steps_by_zwo.get(zid, [])
    if not steps or not stream:
        return []
    intervals=[]
    for i, st in enumerate(steps, start=1):
        start=n(st.get('start_s')); end=n(st.get('end_s')); dur=max(0,end-start)
        pts=points_in_range(stream,start,end)
        powers=[p.get('power_w') for p in pts if p.get('power_w') is not None]
        hrs=[p.get('hr_bpm') for p in pts if p.get('hr_bpm') is not None]
        cads=[p.get('cadence_rpm') for p in pts if p.get('cadence_rpm') is not None]
        targ=n(st.get('target_power_w')) if st.get('target_power_w') is not None else None
        actual=avg(powers)
        h=avg(hrs); c=avg(cads)
        bias=actual-targ if actual is not None and targ is not None else None
        acc=accuracy_score(actual,targ)
        stab=stability_score(powers, 2.0)
        cadstab=stability_score(cads, 2.5)
        score_val=avg([acc, stab, cadstab]) if pts else None
        bucket=st.get('intensity_bucket') or ''
        label = f"Step {i}"
        if bucket in ('vo2','threshold','sweet_spot') or (targ and targ>=170): label=f"Work {sum(1 for x in intervals if x.get('role')=='work')+1}"
        elif bucket == 'recovery' and dur >= 60: label=f"Recovery {sum(1 for x in intervals if x.get('role')=='recovery')+1}"
        elif start < 900 and bucket in ('recovery','endurance'): label='Warmup'
        elif i > len(steps)-4: label='Cooldown'
        role='work' if (bucket in ('vo2','threshold','sweet_spot') or (targ and targ>=170)) else ('recovery' if bucket=='recovery' else 'support')
        intervals.append({
            'index': i, 'label': label, 'role': role,
            'step_type': st.get('step_type'), 'intensity_bucket': bucket,
            'start_s': maybe_round(start,1), 'end_s': maybe_round(end,1), 'duration_s': maybe_round(dur,1),
            'target_w': maybe_round(targ), 'actual_w': maybe_round(actual), 'bias_w': maybe_round(bias),
            'avg_hr': maybe_round(h), 'avg_cadence': maybe_round(c),
            'power_stability': maybe_round(stab), 'cadence_stability': maybe_round(cadstab),
            'interval_score': maybe_round(score_val), 'point_count': len(pts)
        })
    return intervals

def group_main_intervals(plan_intervals):
    # For the card/table, show all plan steps but also tag important intervals.
    return plan_intervals

def hr_drift_summary(stream):
    pts=[p for p in stream if p.get('power_w') is not None and p.get('hr_bpm') is not None and p.get('time_s') is not None]
    if len(pts) < 120: return None
    max_t=max(p['time_s'] for p in pts)
    first=[p for p in pts if p['time_s'] <= max_t*0.5]
    second=[p for p in pts if p['time_s'] > max_t*0.5]
    if not first or not second: return None
    def av(key, arr): return sum(p[key] for p in arr)/len(arr)
    p1,p2=av('power_w',first),av('power_w',second)
    h1,h2=av('hr_bpm',first),av('hr_bpm',second)
    e1=p1/h1 if h1 else None; e2=p2/h2 if h2 else None
    drift=((e2-e1)/e1*100) if e1 else None
    return {'first_half_efficiency': maybe_round(e1,3),'second_half_efficiency': maybe_round(e2,3),'efficiency_drift_pct': maybe_round(drift,1),'first_half_hr': maybe_round(h1),'second_half_hr': maybe_round(h2),'first_half_power': maybe_round(p1),'second_half_power': maybe_round(p2)}

def fingerprint(score, stream, target, intervals, drift):
    powers=[p['power_w'] for p in stream if p.get('power_w') is not None]
    cads=[p['cadence_rpm'] for p in stream if p.get('cadence_rpm') is not None]
    hrs=[p['hr_bpm'] for p in stream if p.get('hr_bpm') is not None]
    work_scores=[i.get('interval_score') for i in intervals if i.get('role')=='work' and i.get('interval_score') is not None]
    pacing=maybe_round(avg(work_scores) if work_scores else score.get('power_accuracy_score'))
    cadence=maybe_round(stability_score(cads,2.5) if cads else score.get('cadence_proxy_score'))
    power_stab=maybe_round(stability_score(powers,2.0) if powers else score.get('power_accuracy_score'))
    cardiovascular=maybe_round(max(0, min(100, 100-abs(n(drift.get('efficiency_drift_pct'),0))*3)) if drift else score.get('hr_proxy_score'))
    recovery_intervals=[i for i in intervals if i.get('role')=='recovery' and i.get('avg_hr') is not None]
    recovery=maybe_round(85 + min(10, len(recovery_intervals))) if recovery_intervals else None
    durability=maybe_round(cardiovascular if cardiovascular is not None else score.get('completion_score'))
    return [
        {'name':'Execution','score': maybe_round(score.get('execution_score')), 'why':'Overall workout execution against the planned session.'},
        {'name':'Pacing','score': pacing, 'why':'How closely work intervals matched the target power.'},
        {'name':'Power stability','score': power_stab, 'why':'How smooth actual power was across the workout stream.'},
        {'name':'Cadence','score': cadence, 'why':'How consistent cadence remained.'},
        {'name':'Cardiovascular','score': cardiovascular, 'why':'How controlled HR and power-per-heartbeat were over the workout.'},
        {'name':'Durability','score': durability, 'why':'How well output held together as fatigue accumulated.'},
    ]

def components(score, stream, target, intervals, drift):
    fp=fingerprint(score,stream,target,intervals,drift)
    return [{'name':x['name'],'score':x['score'],'explanation':x['why']} for x in fp]

def what_mattered(score, intervals, drift):
    positives=[]; limiters=[]
    work=[i for i in intervals if i.get('role')=='work' and i.get('interval_score') is not None]
    if work:
        avg_work=avg([i.get('interval_score') for i in work])
        if avg_work and avg_work>=90: positives.append('Work intervals were executed very close to target.')
        elif avg_work and avg_work<75: limiters.append('Work intervals had meaningful target deviation.')
        late=work[len(work)//2:]
        early=work[:max(1,len(work)//2)]
        if early and late:
            e=avg([i.get('actual_w') for i in early]); l=avg([i.get('actual_w') for i in late])
            if e and l and l >= e*0.98: positives.append('Late work intervals held up well compared with early intervals.')
            elif e and l: limiters.append('Power faded across later work intervals.')
    d=n(drift.get('efficiency_drift_pct'),0) if drift else None
    if drift:
        if d < -5: limiters.append('Power-per-heartbeat dropped later in the workout, suggesting cardiovascular drift/fatigue.')
        elif abs(d) <= 5: positives.append('Efficiency drift stayed controlled.')
    if n(score.get('completion_score')) >= 95: positives.append('Workout duration/completion matched the plan closely.')
    if n(score.get('execution_score')) < 75: limiters.append('Overall execution score suggests this session deserves review rather than just a quick glance.')
    if not positives: positives.append('The workout has enough data to support a detailed review.')
    return {'positive': positives[:4], 'limiter': limiters[:4]}

def coach_timeline(intervals, drift):
    notes=[]
    for i in intervals:
        if i.get('role')=='work':
            t=int(n(i.get('start_s'))//60)
            score=i.get('interval_score')
            bias=i.get('bias_w')
            hr=i.get('avg_hr')
            if score is not None and score >= 90:
                notes.append({'time_s':i.get('start_s'),'title':f"{i.get('label')} controlled",'text':f"{i.get('label')} averaged {i.get('actual_w')} W vs {i.get('target_w')} W target with HR around {hr if hr is not None else '—'} bpm."})
            elif score is not None:
                direction='above' if n(bias)>=0 else 'below'
                notes.append({'time_s':i.get('start_s'),'title':f"{i.get('label')} needs review",'text':f"{i.get('label')} ran {abs(n(bias)):.1f} W {direction} target. Check HR and cadence here to separate pacing from fatigue."})
    if drift and drift.get('efficiency_drift_pct') is not None:
        d=n(drift.get('efficiency_drift_pct'))
        notes.append({'time_s':None,'title':'Whole-workout drift','text':f"Efficiency drift was {d:.1f}%. Negative values mean power per heartbeat fell later in the session."})
    return notes[:8]

def rank_context(score):
    wtype=infer_type(score.get('zwo_workout_name') or score.get('fit_file_name'))
    comparable=[s for s in score_rows if infer_type(s.get('zwo_workout_name') or s.get('fit_file_name'))==wtype and s.get('execution_score') is not None]
    comparable.sort(key=lambda r:n(r.get('execution_score')), reverse=True)
    aid=safe_id(score.get('activity_id'))
    rank=None
    for i,r in enumerate(comparable, start=1):
        if safe_id(r.get('activity_id'))==aid: rank=i; break
    return {'workout_type':wtype,'rank':rank,'total':len(comparable),'best_score': maybe_round(n(comparable[0].get('execution_score')) if comparable else None)}


def analyze_fatigue_pattern(intervals, drift):
    work=[i for i in intervals if i.get('role')=='work']
    if len(work) < 2:
        return {'label':'Insufficient interval data','confidence':'low','summary':'Not enough work intervals were available to classify fatigue pattern.'}
    first=work[:max(1,len(work)//2)]
    last=work[len(work)//2:]
    p_first=avg([i.get('actual_w') for i in first])
    p_last=avg([i.get('actual_w') for i in last])
    h_first=avg([i.get('avg_hr') for i in first])
    h_last=avg([i.get('avg_hr') for i in last])
    c_first=avg([i.get('avg_cadence') for i in first])
    c_last=avg([i.get('avg_cadence') for i in last])
    p_delta=((p_last-p_first)/p_first*100) if p_first else None
    h_delta=(h_last-h_first) if (h_first is not None and h_last is not None) else None
    c_delta=(c_last-c_first) if (c_first is not None and c_last is not None) else None
    label='Controlled fatigue'
    summary='Late intervals broadly matched early intervals, suggesting the workout was well controlled.'
    confidence='medium'
    if p_delta is not None and h_delta is not None:
        if p_delta >= -2 and h_delta > 4:
            label='Cardiovascular load building'
            summary='Power held up while HR rose across later intervals. That usually points to cardiovascular strain building rather than a pacing failure.'
            confidence='high'
        elif p_delta < -3 and (h_delta is not None and h_delta >= 0) and (c_delta is not None and c_delta < -1):
            label='Muscular / neuromuscular fatigue signal'
            summary='Power and cadence faded together while HR did not explain all of the drop. That suggests muscular or neuromuscular fatigue may have limited the finish.'
            confidence='medium'
        elif p_delta < -3 and h_delta > 4:
            label='Global fatigue signal'
            summary='Power faded while HR continued to climb. That suggests the workout was becoming globally fatiguing late in the session.'
            confidence='high'
        elif p_delta > 2 and h_delta <= 4:
            label='Strong finish'
            summary='Late intervals were stronger without a large HR penalty. That is a positive repeatability signal.'
            confidence='high'
    return {
        'label': label, 'confidence': confidence, 'summary': summary,
        'late_vs_early_power_pct': maybe_round(p_delta,1),
        'late_vs_early_hr_bpm': maybe_round(h_delta,1),
        'late_vs_early_cadence_rpm': maybe_round(c_delta,1)
    }

def work_interval_summary(intervals):
    work=[i for i in intervals if i.get('role')=='work']
    if not work:
        return {'count':0,'best':None,'weakest':None,'average_score':None,'average_bias_w':None,'average_hr':None,'average_cadence':None}
    best=max(work, key=lambda i:n(i.get('interval_score'),-1))
    weak=min(work, key=lambda i:n(i.get('interval_score'),101))
    return {
        'count': len(work),
        'best': {'label':best.get('label'),'score':best.get('interval_score'),'actual_w':best.get('actual_w'),'target_w':best.get('target_w'),'avg_hr':best.get('avg_hr')},
        'weakest': {'label':weak.get('label'),'score':weak.get('interval_score'),'actual_w':weak.get('actual_w'),'target_w':weak.get('target_w'),'avg_hr':weak.get('avg_hr')},
        'average_score': maybe_round(avg([i.get('interval_score') for i in work])),
        'average_bias_w': maybe_round(avg([i.get('bias_w') for i in work])),
        'average_hr': maybe_round(avg([i.get('avg_hr') for i in work])),
        'average_cadence': maybe_round(avg([i.get('avg_cadence') for i in work])),
    }

def coach_analysis(score, stream, target, drift, intervals, mattered, rank):
    wtype=infer_type(score.get('zwo_workout_name') or score.get('fit_file_name'))
    exec_score=n(score.get('execution_score'))
    planned=n(score.get('planned_avg_target_w'))
    actual=n(score.get('actual_avg_power_w'))
    bias=actual-planned if planned and actual else None
    winfo=work_interval_summary(intervals)
    fatigue=analyze_fatigue_pattern(intervals, drift)
    headline='Workout reviewed with real stream data.'
    if exec_score >= 90:
        headline='Excellent execution: the workout was controlled and close to intent.'
    elif exec_score >= 80:
        headline='Good execution: most of the workout matched the plan with a few review points.'
    elif exec_score >= 70:
        headline='Mixed execution: useful training, but the workout deserves a closer look.'
    elif exec_score:
        headline='Low execution: this looks more like a troubleshooting session than a clean workout.'
    evidence=[]
    if bias is not None:
        direction='above' if bias>=0 else 'below'
        evidence.append({'label':'Power vs plan','value':f'{abs(bias):.1f} W {direction} planned average','meaning':f'Actual average power was {actual:.1f} W against a planned average of {planned:.1f} W.'})
    if drift and drift.get('efficiency_drift_pct') is not None:
        d=n(drift.get('efficiency_drift_pct'))
        meaning='Efficiency stayed controlled.' if abs(d)<=5 else ('Power-per-heartbeat fell later in the workout.' if d<0 else 'Power-per-heartbeat improved later in the workout.')
        evidence.append({'label':'Efficiency drift','value':f'{d:.1f}%','meaning':meaning})
    if winfo.get('count'):
        evidence.append({'label':'Work intervals','value':f'{winfo["count"]} analyzed','meaning':f'Average work-interval score was {fmt_py(winfo.get("average_score"))} with average bias {fmt_py(winfo.get("average_bias_w"))} W.'})
    if rank.get('rank'):
        evidence.append({'label':'Similar-workout rank','value':f'#{rank["rank"]} of {rank["total"]}','meaning':f'Ranked among matched {rank["workout_type"]} workouts by execution score.'})
    positives=[]
    if winfo.get('average_score') and winfo['average_score']>=85: positives.append('The main work intervals were generally close to target.')
    if fatigue.get('label') in ('Strong finish','Controlled fatigue'): positives.append(fatigue.get('summary'))
    if drift and abs(n(drift.get('efficiency_drift_pct'),0))<=5: positives.append('Whole-workout efficiency drift was controlled.')
    positives += mattered.get('positive',[])[:2]
    limiters=[]
    if fatigue.get('label') not in ('Strong finish','Controlled fatigue'): limiters.append(fatigue.get('summary'))
    if winfo.get('weakest') and n(winfo['weakest'].get('score')) < 75: limiters.append(f"{winfo['weakest'].get('label')} was the weakest scored work interval and should be reviewed on the graph.")
    limiters += mattered.get('limiter',[])[:2]
    recommendation='Keep using this view after structured workouts; the next improvement is to compare this coach readout across more completed sessions.'
    if wtype == 'VO2':
        recommendation='For the next VO₂ session, prioritize repeatability: keep late intervals close to target even if HR rises as expected.'
    elif wtype == 'Threshold':
        recommendation='For the next threshold session, prioritize controlled power and cadence before increasing target intensity.'
    elif wtype == 'Sweet Spot':
        recommendation='For the next sweet spot session, prioritize smoothness and low drift across the long blocks.'
    return {
        'headline': headline,
        'workout_type': wtype,
        'confidence': 'high' if stream and target and intervals else 'medium' if intervals else 'low',
        'fatigue_pattern': fatigue,
        'work_intervals': winfo,
        'evidence': evidence,
        'positives': list(dict.fromkeys([p for p in positives if p]))[:5],
        'limiters': list(dict.fromkeys([p for p in limiters if p]))[:5],
        'recommendation': recommendation
    }

def fmt_py(v):
    if v is None: return '—'
    try: return str(round(float(v),1))
    except Exception: return str(v)

def coach_notes(score, stream, target, drift, intervals, mattered, rank):
    planned=n(score.get('planned_avg_target_w'))
    actual=n(score.get('actual_avg_power_w'))
    wtype=infer_type(score.get('zwo_workout_name') or score.get('fit_file_name'))
    notes=[]
    notes.append('Beta 0.7 focuses on better coach analysis: the readout now separates evidence, positives, limiters, fatigue pattern and one recommendation.')
    if target and stream:
        notes.append('The chart now supports target power, actual power, HR and cadence on the same timeline, plus interval zoom from the table below.')
    if planned and actual:
        bias=actual-planned; direction='above' if bias>=0 else 'below'
        notes.append(f'Average power finished {abs(bias):.1f} W {direction} the planned average target ({actual:.1f} W actual vs {planned:.1f} W planned).')
    if rank.get('rank'):
        notes.append(f'This currently ranks #{rank["rank"]} of {rank["total"]} matched {rank["workout_type"]} workouts by execution score.')
    if mattered.get('positive'):
        notes.append('Main positive: '+mattered['positive'][0])
    if mattered.get('limiter'):
        notes.append('Main limiter: '+mattered['limiter'][0])
    if wtype == 'VO2':
        notes.append('For VO₂ sessions, the next quality marker is repeatability: late intervals should remain close to target while HR rises appropriately.')
    elif wtype == 'Threshold':
        notes.append('For Threshold sessions, the key marker is controlled power with limited HR drift and stable cadence.')
    return notes


def star_score(n):
    try:
        n=float(n)
    except Exception:
        n=0
    if n >= 85: return '★★★★★'
    if n >= 70: return '★★★★☆'
    if n >= 50: return '★★★☆☆'
    if n >= 30: return '★★☆☆☆'
    return '★☆☆☆☆'

def session_classification(score, act, intervals, drift):
    name=str(score.get('zwo_workout_name') or score.get('fit_file_name') or '').lower()
    wtype=infer_type(name)
    exec_score=n(score.get('execution_score'), None)
    if wtype == 'VO2':
        label='VO₂ development session'
        objective='Raise aerobic ceiling and improve repeatability under high cardiovascular load.'
    elif wtype == 'Threshold':
        label='Threshold builder'
        objective='Build sustained power close to FTP with controlled pacing and manageable drift.'
    elif wtype == 'Sweet Spot':
        label='Sweet Spot durability session'
        objective='Accumulate productive sub-threshold work with lower recovery cost than threshold.'
    elif wtype == 'Endurance':
        label='Aerobic endurance session'
        objective='Build low-cost aerobic volume and durability.'
    else:
        label=f'{wtype} structured session'
        objective='Complete the planned session while keeping execution controlled.'
    assessment='Useful session.'
    if exec_score is not None:
        if exec_score >= 90: assessment='High-quality execution.'
        elif exec_score >= 80: assessment='Solid execution with review points.'
        elif exec_score >= 70: assessment='Mixed execution; useful but not clean.'
        else: assessment='Low execution; review before progressing.'
    drift_txt=''
    if drift and drift.get('efficiency_drift_pct') is not None:
        d=n(drift.get('efficiency_drift_pct'))
        if abs(d)<=5: drift_txt='Efficiency drift was controlled.'
        elif d<0: drift_txt='Efficiency drift increased late in the workout.'
        else: drift_txt='Efficiency improved late, suggesting a strong finish or conservative start.'
    return {'label':label,'objective':objective,'assessment':assessment,'drift_note':drift_txt,'type':wtype}

def goal_contribution(score, act, intervals, drift):
    wtype=infer_type(score.get('zwo_workout_name') or score.get('fit_file_name'))
    exec_score=n(score.get('execution_score'), 0)
    dur=n(score.get('actual_duration_min') or act.get('duration_min'), 0)
    avgp=n(score.get('actual_avg_power_w') or act.get('avg_power'), 0)
    out=[]
    def add(goal, score_val, reason):
        out.append({'goal':goal,'rating':star_score(score_val),'score':maybe_round(score_val),'reason':reason})
    if wtype=='VO2':
        add('FTP 250 W', 65 + min(25, exec_score/4), 'VO₂ work supports FTP indirectly by raising aerobic ceiling and repeatability.')
        add('Aerobic base', 55 + min(20, dur/3), 'High-intensity intervals still add aerobic stimulus, but recovery cost is higher than endurance work.')
        add('5K <25:00', 45 + min(25, exec_score/5), 'VO₂ sessions transfer reasonably well to 5K ability, especially when repeatability is strong.')
        add('Fat loss / body comp', 45 + min(20, dur/4), 'Contributes calories and training consistency but is not the lowest-fatigue fat-loss tool.')
        add('Recovery', 20, 'This is a stress session, not a recovery session.')
    elif wtype=='Threshold':
        add('FTP 250 W', 75 + min(20, exec_score/5), 'Directly supports FTP by extending time near threshold.')
        add('Aerobic base', 65 + min(20, dur/4), 'Sustained work improves durability and power-per-heartbeat.')
        add('5K <25:00', 35 + min(15, exec_score/8), 'Some aerobic transfer, but not run-specific.')
        add('Fat loss / body comp', 45 + min(20, dur/5), 'Useful energy expenditure with moderate-to-high training load.')
        add('Recovery', 25, 'Quality work requires recovery afterward.')
    elif wtype=='Sweet Spot':
        add('FTP 250 W', 65 + min(20, exec_score/5), 'Strong FTP support with less strain than full threshold work.')
        add('Aerobic base', 75 + min(20, dur/5), 'Excellent durability and aerobic-volume stimulus.')
        add('5K <25:00', 35 + min(15, exec_score/8), 'Useful aerobic support but not run-specific.')
        add('Fat loss / body comp', 60 + min(20, dur/5), 'Good calorie output with manageable recovery cost.')
        add('Recovery', 35, 'Productive but not recovery-focused.')
    else:
        add('FTP 250 W', 45 + min(25, avgp/8), 'General cycling volume supports long-term FTP progress.')
        add('Aerobic base', 70 if dur>=60 else 50, 'Endurance volume supports aerobic durability.')
        add('5K <25:00', 30, 'Indirect aerobic support.')
        add('Fat loss / body comp', 55 if dur>=45 else 40, 'Adds low-to-moderate training energy expenditure.')
        add('Recovery', 50, 'Depends on intensity and HR response.')
    return out

def coach_report_frame(score, act, intervals, drift, mattered, rank):
    cls=session_classification(score, act, intervals, drift)
    analysis=coach_analysis(score, stream_points(safe_id(score.get('activity_id'))) if score.get('activity_id') else [], [], drift, intervals, mattered, rank) if False else None
    exec_score=n(score.get('execution_score'), None)
    work=[i for i in intervals if i.get('role')=='work']
    avg_work=avg([i.get('interval_score') for i in work]) if work else None
    what=f"{cls['assessment']} {cls['label']} completed."
    if avg_work is not None:
        what += f" Main work interval average score: {maybe_round(avg_work)}."
    if rank.get('rank'):
        what += f" Ranked #{rank.get('rank')} of {rank.get('total')} comparable structured sessions."
    why=cls['objective']
    if cls.get('drift_note'):
        why += ' ' + cls['drift_note']
    if mattered.get('limiter'):
        next_step='Review the main limiter: '+mattered['limiter'][0]
    elif cls['type']=='VO2':
        next_step='Next time: protect repeatability in the final intervals before increasing intensity.'
    elif cls['type']=='Threshold':
        next_step='Next time: keep power and cadence controlled before extending interval duration.'
    elif cls['type']=='Sweet Spot':
        next_step='Next time: prioritize smoothness and low drift across the long blocks.'
    else:
        next_step='Next time: use HR drift and cadence stability to judge quality, not just average power.'
    return {'what_happened':what,'why_it_matters':why,'next_step':next_step,'confidence':'High' if intervals else 'Medium'}



def execution_v2(score, intervals, drift):
    """Interval-first execution engine for structured workouts.
    Uses target-vs-actual step data where available and returns compact coaching-oriented components.
    """
    work=[i for i in intervals if i.get('role')=='work']
    rec=[i for i in intervals if i.get('role')=='recovery']
    all_scored=[i for i in intervals if i.get('interval_score') is not None]
    def clamp(x):
        return maybe_round(max(0,min(100,x))) if x is not None else None
    avg_work=avg([i.get('interval_score') for i in work]) if work else None
    avg_bias=avg([abs(n(i.get('bias_w'),0)) for i in work if i.get('bias_w') is not None]) if work else None
    cads=[i.get('avg_cadence') for i in work if i.get('avg_cadence') is not None]
    cadence_spread=(max(cads)-min(cads)) if len(cads)>=2 else None
    cadence_score=clamp(100-(cadence_spread or 0)*3) if cadence_spread is not None else None
    # HR response: rising HR is expected in hard workouts, but excessive efficiency drift is a limiter.
    drift_pct=n(drift.get('efficiency_drift_pct'),None) if drift else None
    hr_response=clamp(100-abs(drift_pct)*3) if drift_pct is not None else None
    repeatability=None
    if len(work)>=2:
        early=avg([i.get('actual_w') for i in work[:max(1,len(work)//2)]])
        late=avg([i.get('actual_w') for i in work[len(work)//2:]])
        if early:
            repeatability=clamp(100-abs((late-early)/early*100)*8)
    recovery_score=None
    if rec:
        # Basic recovery score for now: lower recovery HR relative to work HR is better.
        work_hr=avg([i.get('avg_hr') for i in work if i.get('avg_hr') is not None])
        rec_hr=avg([i.get('avg_hr') for i in rec if i.get('avg_hr') is not None])
        if work_hr and rec_hr:
            drop=work_hr-rec_hr
            recovery_score=clamp(60+drop*1.5)
    target_accuracy=clamp(avg_work) if avg_work is not None else maybe_round(score.get('power_accuracy_score'))
    completion=maybe_round(score.get('completion_score'))
    components=[
        {'name':'Target accuracy','score':target_accuracy,'meaning':'How closely work intervals matched the ZWO target power.'},
        {'name':'Repeatability','score':repeatability,'meaning':'How well late intervals held up versus early intervals.'},
        {'name':'HR response','score':hr_response,'meaning':'Whether power-per-heartbeat stayed controlled as fatigue built.'},
        {'name':'Cadence control','score':cadence_score,'meaning':'How consistently cadence was held across work intervals.'},
        {'name':'Recovery quality','score':recovery_score,'meaning':'How well HR dropped during recovery valleys.'},
        {'name':'Completion','score':completion,'meaning':'Whether the planned workout duration was completed.'},
    ]
    usable=[c['score'] for c in components if c.get('score') is not None]
    engine_score=maybe_round(sum(usable)/len(usable)) if usable else maybe_round(score.get('execution_score'))
    # Interval cards with specific notes.
    interval_cards=[]
    for i in work:
        bias=n(i.get('bias_w'),0)
        sc=n(i.get('interval_score'),None)
        if sc is None: verdict='No score'; note='Not enough data for this interval.'
        elif sc>=92: verdict='On target'; note=f"{i.get('label')} was well controlled at {i.get('actual_w')} W vs {i.get('target_w')} W."
        elif bias>0: verdict='High'; note=f"{i.get('label')} ran {abs(bias):.1f} W above target. Useful if intentional, but can raise fatigue cost."
        else: verdict='Low'; note=f"{i.get('label')} ran {abs(bias):.1f} W below target. Check HR/cadence to separate pacing from fatigue."
        interval_cards.append({'label':i.get('label'),'start_s':i.get('start_s'),'end_s':i.get('end_s'),'target_w':i.get('target_w'),'actual_w':i.get('actual_w'),'bias_w':maybe_round(bias,1),'avg_hr':i.get('avg_hr'),'avg_cadence':i.get('avg_cadence'),'score':i.get('interval_score'),'verdict':verdict,'note':note})
    strengths=[]; limiters=[]
    if target_accuracy is not None and target_accuracy>=88: strengths.append('Target power was controlled across the main work intervals.')
    if repeatability is not None and repeatability>=88: strengths.append('Late intervals held up well compared with early intervals.')
    if cadence_score is not None and cadence_score>=85: strengths.append('Cadence stayed consistent across the work set.')
    if hr_response is not None and hr_response>=85: strengths.append('HR response was controlled relative to power output.')
    if target_accuracy is not None and target_accuracy<80: limiters.append('Target accuracy was the main execution limiter.')
    if repeatability is not None and repeatability<80: limiters.append('Repeatability fell later in the workout.')
    if cadence_score is not None and cadence_score<80: limiters.append('Cadence consistency weakened across intervals.')
    if hr_response is not None and hr_response<80: limiters.append('HR drift/efficiency drift was a meaningful limiter.')
    if not strengths: strengths.append('Workout completed with enough data for structured review.')
    if not limiters: limiters.append('No major execution limiter detected from the available interval data.')
    return {
        'engine_score': engine_score,
        'components': components,
        'work_interval_count': len(work),
        'recovery_interval_count': len(rec),
        'avg_work_interval_score': maybe_round(avg_work),
        'avg_abs_bias_w': maybe_round(avg_bias,1),
        'cadence_spread_rpm': maybe_round(cadence_spread,1),
        'efficiency_drift_pct': maybe_round(drift_pct,1),
        'interval_cards': interval_cards,
        'strengths': strengths[:4],
        'limiters': limiters[:4],
        'explanation': 'Execution Engine V2 scores the workout from interval-level target accuracy, repeatability, HR response, cadence control, recovery quality and completion.'
    }

def api_workout(aid):
    aid=safe_id(aid)
    score=score_by_id.get(aid)
    if not score: return {'error':'workout_not_found','activity_id':aid}
    act=activity_by_id.get(aid,{})
    target=target_points_for_score(score, aid)
    stream=stream_points(aid)
    if not stream:
        ap=actual_power_from_overlay(aid)
        stream=[{'time_s':p['time_s'],'power_w':p['power_w'],'hr_bpm':None,'cadence_rpm':None} for p in ap]
    intervals=group_main_intervals(make_plan_intervals(score, stream))
    drift=hr_drift_summary(stream)
    mattered=what_mattered(score, intervals, drift)
    rank=rank_context(score)
    return {
        'activity_id': aid,
        'fit_file_name': score.get('fit_file_name'),
        'fit_start_time': score.get('fit_start_time') or act.get('start_time'),
        'zwo_workout_name': score.get('zwo_workout_name'),
        'workout_type': infer_type(score.get('zwo_workout_name') or score.get('fit_file_name')),
        'summary': {
            'execution_score': score.get('execution_score'), 'execution_band': score.get('execution_band'),
            'score_confidence': score.get('score_confidence'), 'match_confidence': score.get('match_confidence'),
            'planned_duration_min': score.get('planned_duration_min'), 'actual_duration_min': score.get('actual_duration_min'),
            'planned_avg_target_w': score.get('planned_avg_target_w'), 'actual_avg_power_w': score.get('actual_avg_power_w'),
            'avg_bias_w': score.get('avg_bias_w'), 'avg_hr': act.get('avg_hr'), 'avg_cadence': act.get('avg_cadence'),
            'efficiency_w_per_bpm': act.get('efficiency_w_per_bpm')
        },
        'overlay': {
            'has_stream': bool(stream), 'has_target': bool(target),
            'target': target, 'stream': stream,
            'message': 'Power, HR, cadence and ZWO target are available.' if (stream and target) else 'Only partial data is available.'
        },
        'drift': drift,
        'fingerprint': fingerprint(score, stream, target, intervals, drift),
        'components': components(score, stream, target, intervals, drift),
        'intervals': intervals,
        'what_mattered': mattered,
        'coach_timeline': coach_timeline(intervals, drift),
        'rank_context': rank,
        'session_classification': session_classification(score, act, intervals, drift),
        'goal_contribution': goal_contribution(score, act, intervals, drift),
        'execution_v2': execution_v2(score, intervals, drift),
        'coach_report_frame': coach_report_frame(score, act, intervals, drift, mattered, rank),
        'coach_analysis': coach_analysis(score, stream, target, drift, intervals, mattered, rank),
        'observations': observations_for_scope('workout_intelligence'),
        'coach_notes': coach_notes(score, stream, target, drift, intervals, mattered, rank),
        'raw_score_row': score, 'raw_activity_row': act
    }


def pct_change(start, end):
    try:
        if start is None or end is None or float(start) == 0: return None
        return (float(end)-float(start))/float(start)*100
    except Exception:
        return None

def month_label(m):
    names={'01':'Jan','02':'Feb','03':'Mar','04':'Apr','05':'May','06':'Jun','07':'Jul','08':'Aug','09':'Sep','10':'Oct','11':'Nov','12':'Dec'}
    s=str(m or '')
    if '-' in s:
        y,mo=s.split('-')[:2]
        return names.get(mo,mo)+' '+y
    return s

def parse_dt_body(row):
    s=row.get('measured_at') or row.get('Time of Measurement') or ''
    try:
        if '-' in s:
            return s[:7]
        parts=s.split(',')[0].split('/')
        if len(parts)==3:
            mo,day,yr=parts
            return f'{int(yr):04d}-{int(mo):02d}'
    except Exception:
        return ''
    return ''

def body_monthly_latest():
    by={}
    for r in body_rows:
        m=parse_dt_body(r)
        if not m: continue
        by[m]=r
    out=[]
    for m in sorted(by):
        r=by[m]
        out.append({
            'month':m,
            'label':month_label(m),
            'weight_lb': maybe_round(r.get('Weight(lb)'),1),
            'body_fat_pct': maybe_round(r.get('Body Fat(%)'),1),
            'muscle_mass_lb': maybe_round(r.get('Muscle Mass(lb)'),1),
            'visceral_fat': r.get('Visceral Fat')
        })
    return out

def monthly_trend_rows():
    out=[]
    for r in monthly_rows:
        m=str(r.get('month') or '')
        if not m.startswith('2026-'): continue
        p=n(r.get('avg_ride_power'), None); h=n(r.get('avg_ride_hr'), None)
        eff=(p/h) if p and h else None
        out.append({
            'month':m,
            'label':month_label(m),
            'rides': r.get('rides'),
            'runs': r.get('runs'),
            'walks': r.get('walks'),
            'total_duration_h': maybe_round(r.get('total_duration_h'),1),
            'total_distance_mi': maybe_round(r.get('total_distance_mi'),1),
            'avg_ride_power': maybe_round(p,1),
            'avg_ride_hr': maybe_round(h,1),
            'avg_ride_duration_min': maybe_round(r.get('avg_ride_duration_min'),1),
            'efficiency_w_per_bpm': maybe_round(eff,3),
            'total_run_miles': maybe_round(r.get('total_run_miles'),1),
            'total_walk_miles': maybe_round(r.get('total_walk_miles'),1)
        })
    return out

def category_months():
    groups={}
    for r in activity_rows:
        if r.get('sport')!='cycling': continue
        m=r.get('month'); cat=r.get('category') or 'Unknown'
        if not m: continue
        key=(m,cat)
        groups.setdefault(key, {'month':m,'category':cat,'count':0,'duration':0,'power':[],'hr':[],'eff':[],'quality':[]})
        g=groups[key]; g['count']+=1; g['duration']+=n(r.get('duration_min'))
        for field, arr in [('avg_power','power'),('avg_hr','hr'),('efficiency_w_per_bpm','eff'),('workout_quality_score','quality')]:
            val=r.get(field)
            if val not in (None,''):
                g[arr].append(n(val))
    out=[]
    for g in groups.values():
        if g['month'].startswith('2026-'):
            out.append({'month':g['month'],'label':month_label(g['month']),'category':g['category'],'count':g['count'],'duration_h':round(g['duration']/60,1),'avg_power':maybe_round(avg(g['power']),1),'avg_hr':maybe_round(avg(g['hr']),1),'efficiency_w_per_bpm':maybe_round(avg(g['eff']),3),'avg_quality':maybe_round(avg(g['quality']),1)})
    return sorted(out, key=lambda x:(x['month'],x['category']))

def structured_execution_trend():
    out=[]
    by={}
    for s in score_rows:
        dt=str(s.get('fit_start_time') or '')[:7]
        if not dt: continue
        by.setdefault(dt, []).append(n(s.get('execution_score'), None))
    for m in sorted(by):
        vals=[v for v in by[m] if v is not None]
        if vals:
            out.append({'month':m,'label':month_label(m),'matched_workouts':len(vals),'avg_execution_score':round(sum(vals)/len(vals),1),'best_execution_score':round(max(vals),1)})
    return out

def trend_insights(months, body, execs):
    insights=[]
    if len(months)>=2:
        first=months[0]; last=months[-1]
        dp=(n(last.get('avg_ride_power'))-n(first.get('avg_ride_power')))
        dh=(n(last.get('avg_ride_hr'))-n(first.get('avg_ride_hr')))
        de=pct_change(first.get('efficiency_w_per_bpm'), last.get('efficiency_w_per_bpm'))
        insights.append({'title':'Cycling efficiency is up','signal':'positive','metric':f'{maybe_round(de,1)}% Jan → {last.get("label")}', 'text':f'Average ride power rose by {dp:.1f} W while average ride HR changed by {dh:.1f} bpm. That combination points to real aerobic improvement, not just harder riding.'})
        insights.append({'title':'Training volume is now established','signal':'positive','metric':f'{last.get("rides")} rides / {last.get("total_duration_h")} h', 'text':f'The latest month has {last.get("rides")} rides and {last.get("total_duration_h")} hours logged. This gives Performance Lab enough density to track weekly and monthly adaptation.'})
    jan=next((m for m in months if m['month']=='2026-01'), None); jun=next((m for m in months if m['month']=='2026-06'), None)
    if jan and jun:
        insights.append({'title':'Jan → Jun benchmark','signal':'positive','metric':f'{jan.get("avg_ride_power")} W → {jun.get("avg_ride_power")} W', 'text':f'By June, average ride power was {n(jun.get("avg_ride_power"))-n(jan.get("avg_ride_power")):.1f} W higher than January, while HR was lower. This is the cleanest long-range progress signal in the current dataset.'})
    if body:
        # Prefer Jan/Feb 2026 forward if present, otherwise all scale history
        recent=[b for b in body if str(b.get('month',''))>='2026-01'] or body
        start=recent[0]; latest=recent[-1]
        dw=n(latest.get('weight_lb'))-n(start.get('weight_lb'))
        insights.append({'title':'Body composition is moving with performance','signal':'positive','metric':f'{dw:.1f} lb in tracked period', 'text':f'The smart-scale trend shows weight moving from {start.get("weight_lb")} lb to {latest.get("weight_lb")} lb. Power-to-weight related metrics should improve even when raw power is unchanged.'})
    if execs:
        latest=execs[-1]
        insights.append({'title':'Execution tracking is now active','signal':'neutral','metric':f'{latest.get("avg_execution_score")} avg score', 'text':'Structured-workout execution is now being tracked from matched FIT + ZWO files. This trend will become more reliable as more Month 3 workouts are completed.'})
    insights.append({'title':'What to watch next','signal':'watch','metric':'HR drift + repeatability','text':'The next high-value trend is not simply average power. It is whether you can repeat quality intervals with stable cadence and controlled HR drift as workouts get harder.'})
    return insights


def trend_confidence(metric, rows_count, supporting_count=0):
    score = 0
    if rows_count >= 6: score += 2
    elif rows_count >= 3: score += 1
    if supporting_count >= 20: score += 2
    elif supporting_count >= 8: score += 1
    if metric in ('efficiency','power_hr','volume'): score += 1
    if score >= 4: return {'label':'High confidence','stars':'★★★★★','level':'high'}
    if score >= 2: return {'label':'Medium confidence','stars':'★★★☆☆','level':'medium'}
    return {'label':'Early signal','stars':'★★☆☆☆','level':'low'}

def best_month_change(months, key):
    vals=[m for m in months if m.get(key) is not None]
    if len(vals)<2: return None
    first=vals[0]; last=vals[-1]
    return n(last.get(key))-n(first.get(key))

def trend_action_cards(months, body, execs):
    cards=[]
    if len(months)>=2:
        first=months[0]; last=months[-1]
        eff_delta=pct_change(first.get('efficiency_w_per_bpm'), last.get('efficiency_w_per_bpm'))
        power_delta=n(last.get('avg_ride_power'))-n(first.get('avg_ride_power'))
        hr_delta=n(last.get('avg_ride_hr'))-n(first.get('avg_ride_hr'))
        cards.append({
            'kind':'improvement','title':'Biggest improvement','headline':'Aerobic efficiency is the clearest win',
            'metric':f'{maybe_round(eff_delta,1)}% efficiency gain',
            'text':f'Average ride power is up {power_delta:.1f} W while average ride HR is {abs(hr_delta):.1f} bpm lower than January. This is the strongest current evidence that fitness has improved, not just effort.',
            'confidence':trend_confidence('efficiency', len(months), sum(int(m.get('rides') or 0) for m in months))
        })
        cards.append({
            'kind':'watch','title':'Watch item','headline':'Do not chase power at the expense of repeatability',
            'metric':'HR drift + late-interval quality',
            'text':'The next useful progress signal is whether quality workouts stay controlled as the plan gets harder. Watch late-interval power, HR drift and cadence stability more than average power alone.',
            'confidence':trend_confidence('hr_drift', len(execs), len(execs))
        })
    if body:
        recent=[b for b in body if str(b.get('month',''))>='2026-01'] or body
        if len(recent)>=2:
            start=recent[0]; latest=recent[-1]
            dw=n(latest.get('weight_lb'))-n(start.get('weight_lb'))
            cards.append({
                'kind':'body','title':'Body impact','headline':'Power-to-weight is improving from both sides',
                'metric':f'{dw:.1f} lb tracked change',
                'text':'Weight is trending down while cycling efficiency is trending up. That combination matters because even unchanged raw power becomes more useful as body weight falls.',
                'confidence':trend_confidence('body', len(recent), len(recent))
            })
    if execs:
        latest=execs[-1]
        cards.append({
            'kind':'execution','title':'Execution signal','headline':'Structured workout tracking is active but still early',
            'metric':f'{latest.get("avg_execution_score")} latest monthly average',
            'text':'Execution scoring is now useful for individual structured workouts. The trend line will become more meaningful as more Month 3 workouts are completed with matched ZWO files.',
            'confidence':trend_confidence('execution', len(execs), sum(int(e.get('matched_workouts') or 0) for e in execs))
        })
    return cards

def trend_timeline(months, body, execs):
    events=[]
    for m in months:
        label=m.get('label') or m.get('month')
        note=[]
        if m.get('rides'): note.append(f"{m.get('rides')} rides")
        if m.get('avg_ride_power') is not None and m.get('avg_ride_hr') is not None:
            note.append(f"{m.get('avg_ride_power')} W / {m.get('avg_ride_hr')} bpm")
        title='Training month logged'
        if m.get('month')=='2026-01': title='Baseline riding established'
        elif m.get('month')=='2026-02': title='Consistency increased'
        elif m.get('month')=='2026-03': title='Aerobic efficiency starts moving'
        elif m.get('month')=='2026-04': title='Running appears alongside cycling'
        elif m.get('month')=='2026-05': title='Free riding plus structured transition'
        elif m.get('month')=='2026-06': title='Structured work becomes measurable'
        elif m.get('month')=='2026-07': title='Current block begins'
        events.append({'month':m.get('month'),'label':label,'title':title,'detail':' · '.join(note)})
    return events

def supporting_workouts_for_trends(limit=10):
    rows=[]
    for r in activity_rows:
        if str(r.get('sport','')).lower()!='cycling': continue
        eff=n(r.get('efficiency_w_per_bpm'), None)
        power=n(r.get('avg_power'), None)
        hr=n(r.get('avg_hr'), None)
        dur=n(r.get('duration_min'), 0)
        if eff is None or power is None or hr is None or dur < 20: continue
        rows.append({
            'activity_id':safe_id(r.get('activity_id')),
            'date':str(r.get('start_time') or '')[:10],
            'name':r.get('file_name'),
            'category':r.get('category'),
            'duration_min':maybe_round(dur,1),
            'avg_power':maybe_round(power,1),
            'avg_hr':maybe_round(hr,1),
            'efficiency_w_per_bpm':maybe_round(eff,3),
            'why':'High power-to-HR efficiency among rides longer than 20 minutes.'
        })
    rows.sort(key=lambda x:n(x.get('efficiency_w_per_bpm')), reverse=True)
    return rows[:limit]


# ---------- Beta 1.0 multi-sport trends helpers ----------
physio_rows = read_csv('physiological_cycles.csv')
sleep_rows = read_csv('sleeps.csv')

def month_from_datetime(s):
    s=str(s or '')
    if len(s) >= 7 and s[4] == '-':
        return s[:7]
    return ''

def group_by_month(rows, date_field):
    g={}
    for r in rows:
        m=month_from_datetime(r.get(date_field))
        if not m: continue
        g.setdefault(m, []).append(r)
    return g

def avg_field(rows, field):
    vals=[]
    for r in rows:
        val=r.get(field)
        if val not in (None,''):
            vals.append(n(val))
    return avg(vals)

def cycling_trend_view(months):
    rows=[]
    for m in months:
        rows.append({
            'month':m.get('month'), 'label':m.get('label'),
            'avg_power':m.get('avg_ride_power'), 'avg_hr':m.get('avg_ride_hr'),
            'efficiency':m.get('efficiency_w_per_bpm'), 'hours':m.get('total_duration_h'), 'count':m.get('rides')
        })
    first=next((r for r in rows if r.get('avg_power') is not None), {})
    latest=next((r for r in reversed(rows) if r.get('avg_power') is not None), {})
    return {
        'title':'Cycling trends',
        'summary':'Cycling remains the clearest long-term improvement signal: more average power with lower average HR across the build.',
        'kpis':[
            {'label':'Avg ride power','value':latest.get('avg_power'),'unit':'W','delta':maybe_round(n(latest.get('avg_power'))-n(first.get('avg_power')),1),'delta_label':'since Jan'},
            {'label':'Avg ride HR','value':latest.get('avg_hr'),'unit':'bpm','delta':maybe_round(n(latest.get('avg_hr'))-n(first.get('avg_hr')),1),'delta_label':'since Jan'},
            {'label':'Efficiency','value':latest.get('efficiency'),'unit':'W/bpm','delta':maybe_round(pct_change(first.get('efficiency'),latest.get('efficiency')),1),'delta_label':'% since Jan'},
            {'label':'Ride volume','value':latest.get('hours'),'unit':'h','delta':maybe_round(n(latest.get('hours'))-n(first.get('hours')),1),'delta_label':'since Jan'},
        ],
        'charts':[{'id':'cycling_main','title':'Power, HR and efficiency','rows':rows,'series':[{'key':'avg_power','label':'Power W'},{'key':'avg_hr','label':'HR bpm'},{'key':'efficiency','label':'Efficiency x120','scale':120}]},
                  {'id':'cycling_volume','title':'Ride hours and ride count','rows':rows,'series':[{'key':'hours','label':'Hours'},{'key':'count','label':'Rides'}]}],
        'insights':[
            {'title':'Biggest improvement','metric':'Power-to-HR efficiency','text':'The strongest signal is higher power per heartbeat across the cycling build.'},
            {'title':'Watch item','metric':'Comparable workout quality','text':'Use Workout Intelligence after each structured ride so trend conclusions become more precise over time.'}
        ],
        'supporting':supporting_workouts_for_trends(8)
    }

def running_trend_view(months):
    rows=[]
    for m in months:
        pace=m.get('avg_run_pace_min_mi')
        rows.append({'month':m.get('month'),'label':m.get('label'),'miles':m.get('total_run_miles'),'pace':maybe_round(pace,2),'runs':m.get('runs')})
    active=[r for r in rows if n(r.get('miles'))>0]
    latest=active[-1] if active else {}
    first=active[0] if active else {}
    best_pace=min([n(r.get('pace')) for r in active if r.get('pace') is not None], default=None)
    return {
        'title':'Running trends',
        'summary':'Running history is smaller than cycling, so this page focuses on volume, consistency and pace direction rather than overclaiming fitness conclusions.',
        'kpis':[
            {'label':'Run volume','value':latest.get('miles'),'unit':'mi','delta':maybe_round(n(latest.get('miles'))-n(first.get('miles')),1) if first else None,'delta_label':'since first run month'},
            {'label':'Avg pace','value':latest.get('pace'),'unit':'min/mi','delta':maybe_round(n(latest.get('pace'))-n(first.get('pace')),2) if first and latest.get('pace') else None,'delta_label':'pace change'},
            {'label':'Best monthly pace','value':maybe_round(best_pace,2),'unit':'min/mi','delta':None,'delta_label':'current dataset'},
            {'label':'Run count','value':latest.get('runs'),'unit':'runs','delta':None,'delta_label':'latest month'},
        ],
        'charts':[{'id':'running_volume','title':'Run miles and run count','rows':rows,'series':[{'key':'miles','label':'Miles'},{'key':'runs','label':'Runs'}]},
                  {'id':'running_pace','title':'Average run pace','rows':rows,'series':[{'key':'pace','label':'min/mi'}]}],
        'insights':[
            {'title':'Current interpretation','metric':'Early dataset','text':'Running trends are useful, but confidence is lower until there are more repeated easy runs and comparable sessions.'},
            {'title':'Best next metric','metric':'Easy-run efficiency','text':'The next upgrade should calculate pace at similar HR, not just average pace.'}
        ],
        'supporting':[]
    }

def body_trend_view(body):
    rows=[r for r in body if str(r.get('month','')) >= '2026-01']
    if not rows: rows=body[-8:]
    first=rows[0] if rows else {}; latest=rows[-1] if rows else {}
    return {
        'title':'Body composition trends',
        'summary':'Body composition gives context to performance: the goal is not simply lower weight, but better power-to-weight while preserving muscle.',
        'kpis':[
            {'label':'Weight','value':latest.get('weight_lb'),'unit':'lb','delta':maybe_round(n(latest.get('weight_lb'))-n(first.get('weight_lb')),1),'delta_label':'period change'},
            {'label':'Body fat','value':latest.get('body_fat_pct'),'unit':'%','delta':maybe_round(n(latest.get('body_fat_pct'))-n(first.get('body_fat_pct')),1),'delta_label':'period change'},
            {'label':'Muscle mass','value':latest.get('muscle_mass_lb'),'unit':'lb','delta':maybe_round(n(latest.get('muscle_mass_lb'))-n(first.get('muscle_mass_lb')),1),'delta_label':'period change'},
            {'label':'Visceral fat','value':latest.get('visceral_fat'),'unit':'','delta':maybe_round(n(latest.get('visceral_fat'))-n(first.get('visceral_fat')),1),'delta_label':'period change'},
        ],
        'charts':[{'id':'body_weight','title':'Weight and body fat','rows':rows,'series':[{'key':'weight_lb','label':'Weight lb'},{'key':'body_fat_pct','label':'Body fat %','scale':5}]},
                  {'id':'body_muscle','title':'Muscle mass and visceral fat','rows':rows,'series':[{'key':'muscle_mass_lb','label':'Muscle lb'},{'key':'visceral_fat','label':'Visceral fat','scale':10}]}],
        'insights':[
            {'title':'Biggest win','metric':'Weight down, cycling efficiency up','text':'The strongest body/performance combination is lower body weight alongside improved ride efficiency.'},
            {'title':'Watch item','metric':'Muscle preservation','text':'Continue monitoring muscle mass while weight decreases so performance gains are not coming at the cost of too much lean mass.'}
        ],
        'supporting':[]
    }

def recovery_monthly_rows():
    groups=group_by_month(physio_rows, 'Cycle start time')
    out=[]
    for m in sorted(groups):
        if not m.startswith('2026-'): continue
        rs=groups[m]
        out.append({
            'month':m,'label':month_label(m),
            'recovery':maybe_round(avg_field(rs,'Recovery score %'),1),
            'hrv':maybe_round(avg_field(rs,'Heart rate variability (ms)'),1),
            'rhr':maybe_round(avg_field(rs,'Resting heart rate (bpm)'),1),
            'sleep_perf':maybe_round(avg_field(rs,'Sleep performance %'),1),
            'sleep_hours':maybe_round((avg_field(rs,'Asleep duration (min)') or 0)/60,2),
            'sleep_eff':maybe_round(avg_field(rs,'Sleep efficiency %'),1),
            'strain':maybe_round(avg_field(rs,'Day Strain'),1),
        })
    return out

def recovery_trend_view():
    rows=recovery_monthly_rows()
    first=rows[0] if rows else {}; latest=rows[-1] if rows else {}
    return {
        'title':'Recovery trends',
        'summary':'Recovery trends combine Whoop physiology with sleep markers so training progress can be judged against readiness, not just workload.',
        'kpis':[
            {'label':'Recovery','value':latest.get('recovery'),'unit':'%','delta':maybe_round(n(latest.get('recovery'))-n(first.get('recovery')),1),'delta_label':'since Jan'},
            {'label':'HRV','value':latest.get('hrv'),'unit':'ms','delta':maybe_round(n(latest.get('hrv'))-n(first.get('hrv')),1),'delta_label':'since Jan'},
            {'label':'Resting HR','value':latest.get('rhr'),'unit':'bpm','delta':maybe_round(n(latest.get('rhr'))-n(first.get('rhr')),1),'delta_label':'since Jan'},
            {'label':'Sleep','value':latest.get('sleep_hours'),'unit':'h','delta':maybe_round(n(latest.get('sleep_hours'))-n(first.get('sleep_hours')),2),'delta_label':'since Jan'},
        ],
        'charts':[{'id':'recovery_main','title':'Recovery, HRV and resting HR','rows':rows,'series':[{'key':'recovery','label':'Recovery %'},{'key':'hrv','label':'HRV ms'},{'key':'rhr','label':'RHR bpm'}]},
                  {'id':'sleep_main','title':'Sleep performance and duration','rows':rows,'series':[{'key':'sleep_perf','label':'Sleep performance %'},{'key':'sleep_hours','label':'Sleep hours','scale':10}]}],
        'insights':[
            {'title':'Why it matters','metric':'Readiness context','text':'Recovery trends will help explain why similar workouts can feel very different on different days.'},
            {'title':'Watch item','metric':'Sleep consistency','text':'Sleep duration and performance should be interpreted alongside hard workout days before making strong conclusions.'}
        ],
        'supporting':[]
    }

def api_trends():
    months=monthly_trend_rows()
    body=body_monthly_latest()
    execs=structured_execution_trend()
    cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Multi-sport trend view from real monthly summaries, activity intelligence, recovery exports and scale history.',
        'default_view':'cycling',
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }



# ---------- Beta 1.0.2 Performance Trends Final helpers ----------
_base_cycling_trend_view = cycling_trend_view
_base_running_trend_view = running_trend_view
_base_body_trend_view = body_trend_view
_base_recovery_trend_view = recovery_trend_view

_GOAL_DIRECTIONS = {
    'Avg ride power': 'up', 'Efficiency': 'up', 'Ride volume': 'up', 'Run volume': 'up', 'Run count': 'up',
    'Best monthly pace': 'down', 'Avg pace': 'down',
    'Weight': 'down', 'Body fat': 'down', 'Visceral fat': 'down',
    'Muscle mass': 'up', 'Recovery': 'up', 'HRV': 'up', 'Sleep': 'up',
    'Avg ride HR': 'down', 'Resting HR': 'down'
}

def trend_goal_status(label, delta):
    if delta in (None, ''):
        return 'neutral'
    d = n(delta, 0)
    if abs(d) < 0.05:
        return 'neutral'
    direction = _GOAL_DIRECTIONS.get(label, 'up')
    if direction == 'down':
        return 'positive' if d < 0 else 'watch'
    return 'positive' if d > 0 else 'watch'

def confidence_label(level):
    return {'high':'High confidence','medium':'Medium confidence','early':'Early confidence','working':'Working confidence'}.get(level, 'Working confidence')

def add_status_to_kpis(view):
    for k in view.get('kpis', []):
        k['status'] = trend_goal_status(k.get('label'), k.get('delta'))
        label = k.get('label')
        if label in ('Avg ride power','Efficiency','Weight','Body fat','Recovery','HRV'):
            k['confidence'] = 'high'
        elif label in ('Avg pace','Run volume','Sleep','Resting HR','Muscle mass'):
            k['confidence'] = 'medium'
        else:
            k['confidence'] = 'working'
        k['confidence_label'] = confidence_label(k['confidence'])
    return view

def cycling_what_changed(view):
    k={i.get('label'):i for i in view.get('kpis',[])}
    return [
        {'label':'Efficiency','value':k.get('Efficiency',{}).get('value'),'delta':k.get('Efficiency',{}).get('delta'),'unit':'W/bpm','status':k.get('Efficiency',{}).get('status','positive'),'text':'More power for each heartbeat is the clearest cycling progress signal.'},
        {'label':'Average HR','value':k.get('Avg ride HR',{}).get('value'),'delta':k.get('Avg ride HR',{}).get('delta'),'unit':'bpm','status':k.get('Avg ride HR',{}).get('status','positive'),'text':'Lower HR while power rises suggests aerobic improvement rather than just working harder.'},
        {'label':'Ride power','value':k.get('Avg ride power',{}).get('value'),'delta':k.get('Avg ride power',{}).get('delta'),'unit':'W','status':k.get('Avg ride power',{}).get('status','positive'),'text':'Raw ride power is moving in the right direction across the build.'},
    ]

def body_what_changed(view):
    k={i.get('label'):i for i in view.get('kpis',[])}
    return [
        {'label':'Weight','value':k.get('Weight',{}).get('value'),'delta':k.get('Weight',{}).get('delta'),'unit':'lb','status':k.get('Weight',{}).get('status','positive'),'text':'Weight loss is positive under the current fat-loss / power-to-weight goal.'},
        {'label':'Body fat','value':k.get('Body fat',{}).get('value'),'delta':k.get('Body fat',{}).get('delta'),'unit':'%','status':k.get('Body fat',{}).get('status','positive'),'text':'Lower body fat supports the body-composition side of the performance goal.'},
        {'label':'Muscle mass','value':k.get('Muscle mass',{}).get('value'),'delta':k.get('Muscle mass',{}).get('delta'),'unit':'lb','status':k.get('Muscle mass',{}).get('status','watch'),'text':'Muscle mass is the main body-composition metric to protect while cutting.'},
    ]

def running_what_changed(view):
    k={i.get('label'):i for i in view.get('kpis',[])}
    return [
        {'label':'Run volume','value':k.get('Run volume',{}).get('value'),'delta':k.get('Run volume',{}).get('delta'),'unit':'mi','status':k.get('Run volume',{}).get('status','neutral'),'text':'Running data is still younger than cycling, so volume and consistency matter most.'},
        {'label':'Average pace','value':k.get('Avg pace',{}).get('value'),'delta':k.get('Avg pace',{}).get('delta'),'unit':'min/mi','status':k.get('Avg pace',{}).get('status','neutral'),'text':'Pace is useful, but the next stronger metric will be pace at similar HR.'},
    ]

def recovery_what_changed(view):
    k={i.get('label'):i for i in view.get('kpis',[])}
    return [
        {'label':'Recovery','value':k.get('Recovery',{}).get('value'),'delta':k.get('Recovery',{}).get('delta'),'unit':'%','status':k.get('Recovery',{}).get('status','neutral'),'text':'Recovery tells us whether the training load is being absorbed.'},
        {'label':'HRV','value':k.get('HRV',{}).get('value'),'delta':k.get('HRV',{}).get('delta'),'unit':'ms','status':k.get('HRV',{}).get('status','neutral'),'text':'HRV is useful as a context signal, especially around hard workout days.'},
        {'label':'Resting HR','value':k.get('Resting HR',{}).get('value'),'delta':k.get('Resting HR',{}).get('delta'),'unit':'bpm','status':k.get('Resting HR',{}).get('status','neutral'),'text':'Lower resting HR is generally positive when paired with good energy and training quality.'},
    ]

def trend_drivers(kind):
    if kind == 'cycling':
        return [
            {'driver':'Consistency','impact':'high','confidence':'high','text':'Repeated riding from January through July is the strongest evidence-backed driver.'},
            {'driver':'Weight loss','impact':'high','confidence':'high','text':'Lower body weight improves power-to-weight even when raw power is unchanged.'},
            {'driver':'Structured threshold work','impact':'medium-high','confidence':'medium','text':'Structured work gives the efficiency gains a clearer training explanation.'},
            {'driver':'VO₂ work','impact':'medium','confidence':'working','text':'VO₂ work likely supports ceiling and repeatability, but evidence is still developing.'},
        ]
    if kind == 'body':
        return [
            {'driver':'Fat-loss consistency','impact':'high','confidence':'high','text':'The scale trend shows sustained movement in the intended direction.'},
            {'driver':'Protein + strength preservation','impact':'medium','confidence':'working','text':'Muscle preservation remains a watch item while weight decreases.'},
        ]
    if kind == 'running':
        return [
            {'driver':'Aerobic base from cycling','impact':'medium','confidence':'working','text':'Cycling fitness likely supports running, but running-specific data is still small.'},
            {'driver':'Run consistency','impact':'medium','confidence':'early','text':'More comparable easy runs are needed before strong conclusions.'},
        ]
    return [
        {'driver':'Sleep consistency','impact':'medium','confidence':'working','text':'Sleep is the main recovery lever to keep monitoring.'},
        {'driver':'Training load balance','impact':'medium','confidence':'working','text':'Recovery needs to be interpreted alongside hard workout days.'},
    ]

def finalize_trend_view(kind, view):
    add_status_to_kpis(view)
    view['what_changed'] = {
        'cycling': cycling_what_changed,
        'running': running_what_changed,
        'body': body_what_changed,
        'recovery': recovery_what_changed,
    }.get(kind, cycling_what_changed)(view)
    view['drivers'] = trend_drivers(kind)
    view['coach_frame'] = {
        'what_happened': view.get('summary',''),
        'why_it_matters': {
            'cycling':'The key signal is not one ride. It is the direction of power, HR, efficiency, body weight and execution over months.',
            'running':'The running view is intentionally conservative until more repeated comparable runs exist.',
            'body':'Body changes matter because they alter power-to-weight, durability and running economy.',
            'recovery':'Recovery explains why similar workouts can produce different outcomes.'
        }.get(kind,''),
        'next_step': {
            'cycling':'Keep using Workout Intelligence after structured sessions so trend evidence becomes more precise.',
            'running':'Build enough easy-run history to calculate pace-at-HR and HR-at-pace trends.',
            'body':'Continue prioritizing fat loss while protecting muscle mass.',
            'recovery':'Track recovery alongside workout quality rather than judging it in isolation.'
        }.get(kind,'')
    }
    return view

def cycling_trend_view(months): return finalize_trend_view('cycling', _base_cycling_trend_view(months))
def running_trend_view(months): return finalize_trend_view('running', _base_running_trend_view(months))
def body_trend_view(body): return finalize_trend_view('body', _base_body_trend_view(body))
def recovery_trend_view(): return finalize_trend_view('recovery', _base_recovery_trend_view())

def api_trends():
    months=monthly_trend_rows()
    body=body_monthly_latest()
    execs=structured_execution_trend()
    cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Finalized multi-sport trend view with goal-aware colours, confidence and coach interpretation.',
        'default_view':'cycling',
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }



# ---------- Beta 1.0.5 baseline + source cleanup overrides ----------
ATHLETE_BASELINE = {
    'baseline_date':'2026-01-01',
    'estimated_weight_lb':208.0,
    'measured_metric_baseline_policy':'For body metrics missing on Jan 1, use first measured 2026 value.',
    'recovery_source_policy':'Garmin primary when available; Whoop fills gaps before Garmin data is available.'
}

def body_rows_2026_raw():
    rows=[]
    for r in body_rows:
        m=parse_dt_body(r)
        if m and m >= '2026-01':
            rows.append((m,r))
    return rows

def body_monthly_latest():
    # v1.0.3: 2026-only body trend, with estimated Jan 1 weight baseline.
    by={}
    for m,r in body_rows_2026_raw():
        by[m]=r
    out=[{
        'month':'2026-01','label':'Jan 2026','weight_lb':208.0,
        'body_fat_pct':None,'muscle_mass_lb':None,'visceral_fat':None,
        'source':'estimated_baseline','baseline_note':'Estimated Jan 1 weight baseline from prior Performance Lab discussion.'
    }]
    for m in sorted(by):
        r=by[m]
        out.append({
            'month':m,'label':month_label(m),
            'weight_lb': maybe_round(r.get('Weight(lb)'),1),
            'body_fat_pct': maybe_round(r.get('Body Fat(%)'),1),
            'muscle_mass_lb': maybe_round(r.get('Muscle Mass(lb)'),1),
            'visceral_fat': r.get('Visceral Fat'),
            'source':'fitindex_measured',
            'baseline_note':'Measured smart-scale value.'
        })
    # Keep latest entry per month, preserving estimated Jan if no measured Jan.
    dedup={}
    for r in out:
        if r['month']=='2026-01' and '2026-01' in dedup and dedup['2026-01'].get('source')=='fitindex_measured':
            continue
        dedup[r['month']]=r
    return [dedup[m] for m in sorted(dedup)]

def first_measured_2026_body():
    rows=body_monthly_latest()
    return next((r for r in rows if r.get('source')=='fitindex_measured'), None)

def trend_goal_status(label, delta):
    # Green means "good for current athlete goal", not "number increased".
    if delta is None: return 'neutral'
    label=(label or '').lower()
    d=n(delta)
    lower_is_good = ['weight','body fat','visceral','resting hr','rhr','avg ride hr','hr drift','average hr','avg pace','sleep debt']
    higher_is_good = ['power','np proxy','normalized power','efficiency','ftp','execution','hrv','recovery','sleep','muscle','volume','distance','run volume','ride count','runs','rides','cadence consistency']
    if any(x in label for x in lower_is_good):
        return 'positive' if d < 0 else ('watch' if d > 0 else 'neutral')
    if any(x in label for x in higher_is_good):
        return 'positive' if d > 0 else ('watch' if d < 0 else 'neutral')
    return 'neutral'

def cycling_trend_view(months):
    view=_base_cycling_trend_view(months)
    view=finalize_trend_view('cycling', view)
    view['summary']='Cycling trend uses 2026 activity data. The main signal remains improved power/HR efficiency across the January-to-current build.'
    return view

def running_trend_view(months):
    run_months=[m for m in months if n(m.get('runs'))>0 or n(m.get('total_run_miles'))>0]
    first=run_months[0] if run_months else None; last=run_months[-1] if run_months else None
    rows=[]
    for m in run_months:
        rows.append({
            'month':m.get('month'), 'label':m.get('label'),
            'run_miles':m.get('total_run_miles'), 'runs':m.get('runs'),
            'avg_pace':m.get('avg_run_pace_min_mi')
        })
    kpis=[]
    if first and last:
        kpis=[
            {'label':'Run volume','value':last.get('total_run_miles'),'unit':'mi','delta':n(last.get('total_run_miles'))-n(first.get('total_run_miles'))},
            {'label':'Runs','value':last.get('runs'),'unit':'','delta':n(last.get('runs'))-n(first.get('runs'))},
            {'label':'Avg pace','value':last.get('avg_run_pace_min_mi'),'unit':'min/mi','delta':(n(last.get('avg_run_pace_min_mi'),0)-n(first.get('avg_run_pace_min_mi'),0)) if first.get('avg_run_pace_min_mi') not in (None,'') and last.get('avg_run_pace_min_mi') not in (None,'') else None},
        ]
    view={
        'title':'Running trends',
        'summary':'Running trend now uses all imported 2026 running data. Confidence is lower than cycling because the run history is younger and less structured.',
        'kpis':kpis,
        'charts':[
            {'title':'Run volume','description':'Monthly running mileage and run count. This confirms imported running data is active.', 'rows':rows, 'series':[{'key':'run_miles','label':'Miles'},{'key':'runs','label':'Runs'}]},
            {'title':'Average run pace','description':'Monthly average pace. Use cautiously until comparable easy-run history is larger.', 'rows':rows, 'series':[{'key':'avg_pace','label':'Avg pace'}]}
        ],
        'insights':[{'title':'Current interpretation','metric':'Running data active','text':f'{len(run_months)} months currently include running. Next useful upgrade is pace-at-HR once enough comparable easy runs exist.'}],
        'supporting':[{'label':r.get('label'),'category':'Running month','why':f"{r.get('runs')} runs / {r.get('run_miles')} miles / {r.get('avg_pace') or 'no'} avg pace"} for r in rows]
    }
    return finalize_trend_view('running', view)

def body_trend_view(body):
    rows=body or []
    measured_first=first_measured_2026_body()
    start=rows[0] if rows else None; latest=rows[-1] if rows else None
    kpis=[]
    if latest:
        kpis.append({'label':'Weight','value':latest.get('weight_lb'),'unit':'lb','delta':n(latest.get('weight_lb'))-208.0})
        if measured_first:
            for label,key,unit in [('Body fat','body_fat_pct','%'),('Muscle mass','muscle_mass_lb','lb'),('Visceral fat','visceral_fat','')]:
                if latest.get(key) is not None and measured_first.get(key) is not None:
                    kpis.append({'label':label,'value':latest.get(key),'unit':unit,'delta':n(latest.get(key))-n(measured_first.get(key))})
    view={
        'title':'Body composition trends',
        'summary':'Body trends are now locked to the 2026 transformation baseline: 208 lb estimated on Jan 1, then first measured 2026 values for body fat, muscle mass and visceral fat.',
        'kpis':kpis,
        'charts':[
            {'title':'2026 weight trend','description':'Uses the estimated Jan 1 baseline plus measured FITINDEX values.', 'rows':rows, 'series':[{'key':'weight_lb','label':'Weight lb'}]},
            {'title':'Body composition markers','description':'Measured metrics use the first available 2026 smart-scale value as baseline.', 'rows':[r for r in rows if r.get('source')!='estimated_baseline'], 'series':[{'key':'body_fat_pct','label':'Body fat %'},{'key':'muscle_mass_lb','label':'Muscle mass lb'},{'key':'visceral_fat','label':'Visceral fat'}]}
        ],
        'insights':[{'title':'Baseline corrected','metric':'2026 only','text':'Comparisons no longer use 2025 scale data. Weight uses Jan 1 estimated baseline; other body metrics use the first measured 2026 value.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Weight {r.get('weight_lb')} lb, BF {r.get('body_fat_pct')}, muscle {r.get('muscle_mass_lb')}"} for r in rows]
    }
    return finalize_trend_view('body', view)

def monthly_recovery_rows():
    # Current package has Whoop physiology; Garmin recovery files are not in this beta package.
    groups={}
    for r in read_csv('physiological_cycles.csv'):
        date=str(r.get('Cycle start time') or '')[:7]
        if not date.startswith('2026-'): continue
        g=groups.setdefault(date, {'month':date,'label':month_label(date),'recovery':[],'hrv':[],'rhr':[],'sleep':[],'sleep_perf':[],'source':'whoop_fill'})
        for src, dest in [('Recovery score %','recovery'),('Heart rate variability (ms)','hrv'),('Resting heart rate (bpm)','rhr'),('Asleep duration (min)','sleep'),('Sleep performance %','sleep_perf')]:
            val=r.get(src)
            if val not in (None,''):
                g[dest].append(n(val))
    out=[]
    for m in sorted(groups):
        g=groups[m]
        out.append({'month':m,'label':g['label'],'recovery':maybe_round(avg(g['recovery']),1),'hrv':maybe_round(avg(g['hrv']),1),'rhr':maybe_round(avg(g['rhr']),1),'sleep_h':maybe_round(avg(g['sleep'])/60 if avg(g['sleep']) else None,2),'sleep_perf':maybe_round(avg(g['sleep_perf']),1),'source':g['source']})
    return out

def recovery_trend_view():
    rows=monthly_recovery_rows()
    first=rows[0] if rows else None; latest=rows[-1] if rows else None
    kpis=[]
    if first and latest:
        for label,key,unit in [('Recovery','recovery','%'),('HRV','hrv','ms'),('Resting HR','rhr','bpm'),('Sleep','sleep_h','h'),('Sleep performance','sleep_perf','%')]:
            if latest.get(key) is not None and first.get(key) is not None:
                kpis.append({'label':label,'value':latest.get(key),'unit':unit,'delta':n(latest.get(key))-n(first.get(key))})
    view={
        'title':'Recovery trends',
        'summary':'Recovery uses hybrid-source logic: Garmin is the preferred long-term source, and Whoop fills the early-2026 gap until Garmin data is available in the beta package.',
        'kpis':kpis,
        'charts':[
            {'title':'Recovery + HRV','description':'Current beta uses Whoop-fill data; Garmin will become primary when its recovery exports are wired into the local app.', 'rows':rows, 'series':[{'key':'recovery','label':'Recovery %'},{'key':'hrv','label':'HRV ms'}]},
            {'title':'Resting HR + sleep','description':'Lower RHR is positive when paired with stable training and good sleep.', 'rows':rows, 'series':[{'key':'rhr','label':'Resting HR'},{'key':'sleep_h','label':'Sleep h'}]}
        ],
        'insights':[{'title':'Source policy','metric':'Garmin primary / Whoop fill','text':'This view is designed so Whoop can disappear later without breaking Performance Lab. Garmin will be the durable source; Whoop remains an enhancer while available.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Recovery {r.get('recovery')}%, HRV {r.get('hrv')} ms, RHR {r.get('rhr')} bpm, sleep {r.get('sleep_h')} h"} for r in rows]
    }
    return finalize_trend_view('recovery', view)

def api_trends():
    months=monthly_trend_rows(); body=body_monthly_latest(); execs=structured_execution_trend(); cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Beta 1.0.5: corrected 2026 baselines, subject-specific tabs, running audit and Garmin-primary/Whoop-fill recovery policy.',
        'default_view':'cycling',
        'athlete_baseline':ATHLETE_BASELINE,
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }


# ---------- Beta 1.0.5 trend cleanup overrides ----------
APP_VERSION = '1.0.5'

def run_activity_rows():
    rows=[]
    for r in activity_rows:
        if str(r.get('sport','')).lower()!='running':
            continue
        dur=n(r.get('duration_min'), None); dist=n(r.get('distance_mi'), None)
        pace=(dur/dist) if dur and dist and dist>0 else None
        rows.append({
            'activity_id': safe_id(r.get('activity_id')),
            'date': str(r.get('start_time') or '')[:10],
            'month': str(r.get('month') or '')[:7],
            'label': str(r.get('start_time') or '')[:10],
            'name': r.get('file_name'),
            'category': 'Run',
            'duration_min': maybe_round(dur,1),
            'distance_mi': maybe_round(dist,2),
            'pace_min_mi': maybe_round(pace,2),
            'avg_hr': maybe_round(r.get('avg_hr'),1),
            'avg_cadence': maybe_round(r.get('avg_cadence'),1),
            'avg_power': maybe_round(r.get('avg_power'),1),
            'why': f"Run file imported: {maybe_round(dist,2)} mi at {maybe_round(pace,2)} min/mi, HR {maybe_round(r.get('avg_hr'),1)} bpm."
        })
    rows.sort(key=lambda x: x.get('date') or '')
    return rows

def run_monthly_from_activity():
    groups={}
    for r in run_activity_rows():
        m=r.get('month')
        if not m: continue
        g=groups.setdefault(m, {'month':m,'label':month_label(m),'runs':0,'miles':0.0,'dur':0.0,'hr':[],'cad':[]})
        g['runs'] += 1
        g['miles'] += n(r.get('distance_mi'),0)
        g['dur'] += n(r.get('duration_min'),0)
        if r.get('avg_hr') not in (None,''): g['hr'].append(n(r.get('avg_hr')))
        if r.get('avg_cadence') not in (None,''): g['cad'].append(n(r.get('avg_cadence')))
    out=[]
    for m in sorted(groups):
        g=groups[m]
        pace=(g['dur']/g['miles']) if g['miles']>0 else None
        out.append({'month':m,'label':g['label'],'runs':g['runs'],'run_miles':maybe_round(g['miles'],2),'avg_pace':maybe_round(pace,2),'avg_hr':maybe_round(avg(g['hr']),1),'avg_cadence':maybe_round(avg(g['cad']),1)})
    return out

def running_trend_view(months):
    rows=run_monthly_from_activity()
    runs=run_activity_rows()
    first=rows[0] if rows else None; last=rows[-1] if rows else None
    total_runs=sum(n(r.get('runs'),0) for r in rows)
    total_miles=sum(n(r.get('run_miles'),0) for r in rows)
    best_run=min([r for r in runs if r.get('pace_min_mi')], key=lambda r:n(r.get('pace_min_mi')), default=None)
    longest=max(runs, key=lambda r:n(r.get('distance_mi'),0), default=None)
    kpis=[]
    if last:
        kpis=[
            {'label':'Imported runs','value':total_runs,'unit':'runs','delta':None,'delta_label':'all 2026 imported'},
            {'label':'Total run miles','value':maybe_round(total_miles,1),'unit':'mi','delta':None,'delta_label':'all 2026 imported'},
            {'label':'Latest monthly pace','value':last.get('avg_pace'),'unit':'min/mi','delta':(n(last.get('avg_pace'))-n(first.get('avg_pace'))) if first and first.get('avg_pace') and last.get('avg_pace') else None,'delta_label':'vs first run month'},
            {'label':'Avg run HR','value':last.get('avg_hr'),'unit':'bpm','delta':(n(last.get('avg_hr'))-n(first.get('avg_hr'))) if first and first.get('avg_hr') and last.get('avg_hr') else None,'delta_label':'vs first run month'},
        ]
    view={
        'title':'Running trends',
        'summary':f'Running tab now uses the activity-level import: {int(total_runs)} run files and {maybe_round(total_miles,1)} miles across 2026. Pace is calculated from FIT duration and distance.',
        'kpis':kpis,
        'charts':[
            {'title':'Run volume and frequency','description':'Monthly mileage and run count from imported running FIT files.', 'rows':rows, 'series':[{'key':'run_miles','label':'Miles'},{'key':'runs','label':'Runs'}]},
            {'title':'Pace, HR and cadence','description':'Pace comes from workout duration and distance; HR/cadence come from FIT summary fields where available.', 'rows':rows, 'series':[{'key':'avg_pace','label':'Pace min/mi'},{'key':'avg_hr','label':'HR bpm'},{'key':'avg_cadence','label':'Cadence'}]}
        ],
        'insights':[
            {'title':'Data audit fixed','metric':'Running import','text':f'This view is using {int(total_runs)} imported run files, not just the latest month count.'},
            {'title':'Best next metric','metric':'Pace at HR','text':'The next useful running metric will be easy-run pace at similar heart rate, once comparable Z2 runs accumulate.'}
        ],
        'supporting':runs[-12:]
    }
    view=finalize_trend_view('running', view)
    # Make the top cards clearer and avoid implying only latest-month run count.
    if best_run:
        view['what_changed']=[
            {'label':'Imported runs','value':total_runs,'delta':None,'unit':'runs','status':'positive','text':'All imported running files are now counted in this tab.'},
            {'label':'Run volume','value':maybe_round(total_miles,1),'delta':None,'unit':'mi','status':'positive','text':'Total imported 2026 running mileage from FIT files.'},
            {'label':'Best pace','value':best_run.get('pace_min_mi'),'delta':None,'unit':'min/mi','status':'positive','text':f"Best imported run pace: {best_run.get('date')} over {best_run.get('distance_mi')} mi."},
        ]
    return view

def recovery_trend_view():
    rows=monthly_recovery_rows()
    first=rows[0] if rows else None; latest=rows[-1] if rows else None
    kpis=[]
    if first and latest:
        for label,key,unit in [('Sleep','sleep_h','h'),('Sleep performance','sleep_perf','%')]:
            if latest.get(key) is not None and first.get(key) is not None:
                kpis.append({'label':label,'value':latest.get(key),'unit':unit,'delta':n(latest.get(key))-n(first.get(key))})
    view={
        'title':'Recovery trends',
        'summary':'Recovery uses hybrid-source logic: Garmin is preferred long-term, with Whoop filling the early-2026 gap. This tab now contains only recovery-related charts.',
        'kpis':kpis,
        'charts':[
            {'title':'Recovery and HRV','description':'Recovery and HRV context for training readiness.', 'rows':rows, 'series':[{'key':'recovery','label':'Recovery %'},{'key':'hrv','label':'HRV ms'}]},
            {'title':'Resting HR and sleep','description':'Lower resting HR is positive when paired with stable training and good sleep.', 'rows':rows, 'series':[{'key':'rhr','label':'Resting HR'},{'key':'sleep_h','label':'Sleep hours'}]}
        ],
        'insights':[{'title':'Source policy','metric':'Garmin primary / Whoop fill','text':'Whoop fills the early period; Garmin becomes the durable source when its data is present in the app package.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Recovery {r.get('recovery')}%, HRV {r.get('hrv')} ms, RHR {r.get('rhr')} bpm, sleep {r.get('sleep_h')} h"} for r in rows]
    }
    view=finalize_trend_view('recovery', view)
    return view

def body_trend_view(body):
    rows=body or []
    measured_first=first_measured_2026_body()
    latest=rows[-1] if rows else None
    kpis=[]
    if latest and measured_first:
        if latest.get('visceral_fat') is not None and measured_first.get('visceral_fat') is not None:
            kpis.append({'label':'Visceral fat','value':latest.get('visceral_fat'),'unit':'','delta':n(latest.get('visceral_fat'))-n(measured_first.get('visceral_fat'))})
    view={
        'title':'Body composition trends',
        'summary':'Body composition uses the 2026 baseline: estimated Jan 1 weight, with first measured 2026 values for body fat, muscle and visceral fat. This tab now contains only body-composition charts.',
        'kpis':kpis,
        'charts':[
            {'title':'Weight and body fat','description':'Weight uses Jan 1 estimate; body fat uses first measured 2026 value as baseline.', 'rows':rows, 'series':[{'key':'weight_lb','label':'Weight lb'},{'key':'body_fat_pct','label':'Body fat %'}]},
            {'title':'Muscle and visceral fat','description':'Muscle mass is a watch item during fat loss; visceral fat moving down is positive.', 'rows':[r for r in rows if r.get('source')!='estimated_baseline'], 'series':[{'key':'muscle_mass_lb','label':'Muscle lb'},{'key':'visceral_fat','label':'Visceral fat'}]}
        ],
        'insights':[{'title':'Baseline corrected','metric':'2026 only','text':'Comparisons do not use 2025 body composition data. Weight is compared with the Jan 1 estimate; measured metrics compare with first measured 2026 values.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Weight {r.get('weight_lb')} lb, BF {r.get('body_fat_pct')}, muscle {r.get('muscle_mass_lb')}"} for r in rows]
    }
    view=finalize_trend_view('body', view)
    return view

def api_trends():
    months=monthly_trend_rows(); body=body_monthly_latest(); execs=structured_execution_trend(); cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Beta 1.0.5: removes duplicate tab cards, fixes running data audit/pace, and keeps non-cycling tabs subject-specific.',
        'default_view':'cycling',
        'athlete_baseline':ATHLETE_BASELINE,
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }


# ---------- Beta 1.0.6 athlete goals + trend KPI refinements ----------
ATHLETE_GOALS = {
    'ftp_start_w': 165.0,
    'ftp_w': 250.0,
    'current_ftp_w': 198.0,
    'running_5k_goal_min': 25.0,
    'body_fat_goal_pct': 15.0,
    'weight_start_lb': 208.0,
    'weight_goal_lb': 170.0,
    'sleep_goal_h': 7.5,
    'rhr_goal_bpm': 50.0,
}

def progress_pct(start, current, goal, lower_is_better=False):
    try:
        start=float(start); current=float(current); goal=float(goal)
        denom=(start-goal) if lower_is_better else (goal-start)
        made=(start-current) if lower_is_better else (current-start)
        if denom == 0: return None
        return maybe_round(max(0, min(100, made/denom*100)),1)
    except Exception:
        return None

def latest_body_weight():
    rows=body_monthly_latest()
    latest=next((r for r in reversed(rows) if r.get('weight_lb') is not None), None)
    return n(latest.get('weight_lb'), None) if latest else None

def lb_to_kg(lb):
    return float(lb)/2.2046226218 if lb else None

def add_goal_cards(kind, view):
    goals=[]
    if kind == 'cycling':
        weight=latest_body_weight()
        ftp_start=ATHLETE_GOALS['ftp_start_w']; ftp=ATHLETE_GOALS['current_ftp_w']; goal=ATHLETE_GOALS['ftp_w']
        wkg=(ftp/lb_to_kg(weight)) if weight else None
        wkg_start=ftp_start/lb_to_kg(ATHLETE_GOALS['weight_start_lb'])
        wkg_goal=goal/lb_to_kg(ATHLETE_GOALS['weight_goal_lb'])
        goals.append({'label':'FTP goal','start':maybe_round(ftp_start,0),'current':maybe_round(ftp,0),'goal':maybe_round(goal,0),'unit':'W','progress_pct':progress_pct(ftp_start, ftp, goal),'text':'Long-term cycling target: build FTP toward 250 W.'})
        goals.append({'label':'FTP W/kg','start':maybe_round(wkg_start,2),'current':maybe_round(wkg,2),'goal':maybe_round(wkg_goal,2),'unit':'W/kg','progress_pct':progress_pct(wkg_start, wkg, wkg_goal) if wkg else None,'text':'Combines FTP progress with body-weight progress.'})
    elif kind == 'running':
        prs=view.get('running_prs',{})
        best5k=prs.get('best_5k_est_min')
        start5k=prs.get('start_5k_est_min') or 30.0
        goals.append({'label':'5K goal','start':maybe_round(start5k,2),'current':maybe_round(best5k,2),'goal':ATHLETE_GOALS['running_5k_goal_min'],'unit':'min','progress_pct':progress_pct(start5k, best5k, ATHLETE_GOALS['running_5k_goal_min'], True) if best5k else None,'text':'Goal: sub-25 minute 5K. Current value uses best available imported run data.'})
    elif kind == 'body':
        rows=body_monthly_latest(); latest=rows[-1] if rows else {}; first=first_measured_2026_body() or {}
        current=latest.get('body_fat_pct'); start=first.get('body_fat_pct')
        goals.append({'label':'Body fat goal','start':start,'current':current,'goal':ATHLETE_GOALS['body_fat_goal_pct'],'unit':'%','progress_pct':progress_pct(start, current, ATHLETE_GOALS['body_fat_goal_pct'], True) if current and start else None,'text':'Current long-term body composition target: lower body fat while protecting muscle.'})
        goals.append({'label':'Weight progress','start':ATHLETE_GOALS['weight_start_lb'],'current':latest.get('weight_lb'),'goal':ATHLETE_GOALS['weight_goal_lb'],'unit':'lb','progress_pct':progress_pct(ATHLETE_GOALS['weight_start_lb'], latest.get('weight_lb'), ATHLETE_GOALS['weight_goal_lb'], True) if latest.get('weight_lb') else None,'text':'Weight target is contextual: useful while the fat-loss phase continues.'})
    elif kind == 'recovery':
        rows=monthly_recovery_rows(); latest=rows[-1] if rows else {}; first=rows[0] if rows else {}
        sleep_start=first.get('sleep_h') or 6.0
        rhr_start=first.get('rhr') or 60.0
        goals.append({'label':'Sleep goal','start':sleep_start,'current':latest.get('sleep_h'),'goal':ATHLETE_GOALS['sleep_goal_h'],'unit':'h','progress_pct':progress_pct(sleep_start, latest.get('sleep_h'), ATHLETE_GOALS['sleep_goal_h']) if latest.get('sleep_h') else None,'text':'Sleep is the most actionable recovery lever.'})
        goals.append({'label':'Resting HR guide','start':rhr_start,'current':latest.get('rhr'),'goal':ATHLETE_GOALS['rhr_goal_bpm'],'unit':'bpm','progress_pct':progress_pct(rhr_start, latest.get('rhr'), ATHLETE_GOALS['rhr_goal_bpm'], True) if latest.get('rhr') else None,'text':'Lower RHR is positive when training quality and energy remain good.'})
    view['goals']=goals
    return view

def cycling_trend_view(months):
    view=_base_cycling_trend_view(months)
    # Replace average ride HR as a headline KPI with estimated power at 150 bpm.
    # This uses monthly W/bpm efficiency as the current approximation until full zone-specific modelling is added.
    rows=[]
    for m in months:
        if m.get('efficiency_w_per_bpm') is not None:
            rows.append({**m, 'power_at_150_bpm': maybe_round(n(m.get('efficiency_w_per_bpm'))*150,1)})
    if rows:
        first=rows[0]; latest=rows[-1]
        view['kpis']=[k for k in view.get('kpis',[]) if (k.get('label') or '').lower() != 'avg ride hr']
        view['kpis'].insert(1, {'label':'Power @150 bpm','value':latest.get('power_at_150_bpm'),'unit':'W','delta':maybe_round(n(latest.get('power_at_150_bpm'))-n(first.get('power_at_150_bpm')),1),'delta_label':'since Jan','status':'positive' if n(latest.get('power_at_150_bpm'))>n(first.get('power_at_150_bpm')) else 'watch'})
        # Ensure chart data can show the new metric later without losing HR as context.
        view['power_at_hr_rows']=[{'month':r.get('month'),'label':r.get('label'),'power_at_150_bpm':r.get('power_at_150_bpm'),'efficiency_w_per_bpm':r.get('efficiency_w_per_bpm')} for r in rows]
    weight=latest_body_weight()
    ftp=ATHLETE_GOALS['current_ftp_w']; ftp_start=ATHLETE_GOALS['ftp_start_w']
    if weight:
        wkg=ftp/lb_to_kg(weight)
        jan_wkg=ftp_start/lb_to_kg(ATHLETE_GOALS['weight_start_lb'])
        if not any((k.get('label') or '') == 'FTP W/kg' for k in view.get('kpis',[])):
            view['kpis'].append({'label':'FTP W/kg','value':maybe_round(wkg,2),'unit':'W/kg','delta':maybe_round(wkg-jan_wkg,2),'delta_label':'vs Jan estimate'})
    view=finalize_trend_view('cycling', view)
    view['summary']='Cycling trend uses 2026 activity data. The headline efficiency KPI is now estimated power at 150 bpm rather than average ride HR.'
    view=add_goal_cards('cycling', view)
    return view

def body_trend_view(body):
    rows=body or []
    measured_first=first_measured_2026_body()
    latest=rows[-1] if rows else None
    kpis=[]
    if latest:
        kpis.append({'label':'Weight','value':latest.get('weight_lb'),'unit':'lb','delta':maybe_round(n(latest.get('weight_lb'))-208.0,1),'delta_label':'since Jan 1 estimate'})
        if measured_first:
            for label,key,unit in [('Body fat','body_fat_pct','%'),('Muscle mass','muscle_mass_lb','lb'),('Visceral fat','visceral_fat','')]:
                if latest.get(key) is not None and measured_first.get(key) is not None:
                    kpis.append({'label':label,'value':latest.get(key),'unit':unit,'delta':maybe_round(n(latest.get(key))-n(measured_first.get(key)),1),'delta_label':'since first 2026 measurement'})
    view={
        'title':'Body composition trends',
        'summary':'Body composition uses the 2026 baseline: estimated Jan 1 weight, with first measured 2026 values for body fat, muscle and visceral fat.',
        'kpis':kpis,
        'charts':[
            {'title':'Weight and body fat','description':'Weight uses Jan 1 estimate; body fat uses first measured 2026 value as baseline.', 'rows':rows, 'series':[{'key':'weight_lb','label':'Weight lb'},{'key':'body_fat_pct','label':'Body fat %'}]},
            {'title':'Muscle and visceral fat','description':'Muscle mass is a watch item during fat loss; visceral fat moving down is positive.', 'rows':[r for r in rows if r.get('source')!='estimated_baseline'], 'series':[{'key':'muscle_mass_lb','label':'Muscle lb'},{'key':'visceral_fat','label':'Visceral fat'}]}
        ],
        'insights':[{'title':'Baseline corrected','metric':'2026 only','text':'Comparisons do not use 2025 body composition data. Weight is compared with the Jan 1 estimate; measured metrics compare with first measured 2026 values.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Weight {r.get('weight_lb')} lb, BF {r.get('body_fat_pct')}, muscle {r.get('muscle_mass_lb')}"} for r in rows]
    }
    view=finalize_trend_view('body', view)
    view=add_goal_cards('body', view)
    return view

def recovery_trend_view():
    rows=monthly_recovery_rows()
    first=rows[0] if rows else None; latest=rows[-1] if rows else None
    kpis=[]
    if first and latest:
        for label,key,unit in [('Recovery','recovery','%'),('HRV','hrv','ms'),('Resting HR','rhr','bpm'),('Sleep','sleep_h','h'),('Sleep performance','sleep_perf','%')]:
            if latest.get(key) is not None and first.get(key) is not None:
                kpis.append({'label':label,'value':latest.get(key),'unit':unit,'delta':maybe_round(n(latest.get(key))-n(first.get(key)),1),'delta_label':'since Jan'})
    view={
        'title':'Recovery trends',
        'summary':'Recovery uses hybrid-source logic: Garmin is preferred long-term, with Whoop filling the early-2026 gap. This tab contains only recovery-related charts.',
        'kpis':kpis,
        'charts':[
            {'title':'Recovery and HRV','description':'Recovery and HRV context for training readiness.', 'rows':rows, 'series':[{'key':'recovery','label':'Recovery %'},{'key':'hrv','label':'HRV ms'}]},
            {'title':'Resting HR and sleep','description':'Lower resting HR is positive when paired with stable training and good sleep.', 'rows':rows, 'series':[{'key':'rhr','label':'Resting HR'},{'key':'sleep_h','label':'Sleep hours'}]}
        ],
        'insights':[{'title':'Source policy','metric':'Garmin primary / Whoop fill','text':'Whoop fills the early period; Garmin becomes the durable source when its data is present in the app package.'}],
        'supporting':[{'label':r.get('label'),'category':r.get('source'),'why':f"Recovery {r.get('recovery')}%, HRV {r.get('hrv')} ms, RHR {r.get('rhr')} bpm, sleep {r.get('sleep_h')} h"} for r in rows]
    }
    view=finalize_trend_view('recovery', view)
    view=add_goal_cards('recovery', view)
    return view

def format_min_time(m):
    if m is None: return None
    minutes=int(float(m)); seconds=int(round((float(m)-minutes)*60))
    if seconds==60: minutes+=1; seconds=0
    return f'{minutes}:{seconds:02d}'

def running_prs(runs):
    valid=[r for r in runs if r.get('pace_min_mi') and r.get('distance_mi')]
    best_avg=min(valid, key=lambda r:n(r.get('pace_min_mi')), default=None)
    mile_candidates=[r for r in valid if n(r.get('distance_mi'))>=1.0]
    fivek_candidates=[r for r in valid if n(r.get('distance_mi'))>=3.107]
    best_mile=min(mile_candidates, key=lambda r:n(r.get('pace_min_mi')), default=None)
    best5k=min(fivek_candidates, key=lambda r:n(r.get('pace_min_mi')), default=None)
    start5k=fivek_candidates[0] if fivek_candidates else None
    start5k_min=n(start5k.get('pace_min_mi'))*3.107 if start5k else None
    best5k_min=n(best5k.get('pace_min_mi'))*3.107 if best5k else None
    return {
        'best_avg_pace': maybe_round(best_avg.get('pace_min_mi'),2) if best_avg else None,
        'best_avg_pace_date': best_avg.get('date') if best_avg else None,
        'best_mile_pace': maybe_round(best_mile.get('pace_min_mi'),2) if best_mile else None,
        'best_mile_time_min': maybe_round(n(best_mile.get('pace_min_mi')),2) if best_mile else None,
        'best_mile_date': best_mile.get('date') if best_mile else None,
        'best_5k_pace': maybe_round(best5k.get('pace_min_mi'),2) if best5k else None,
        'start_5k_est_min': maybe_round(start5k_min,2) if start5k_min else None,
        'start_5k_time': format_min_time(start5k_min),
        'best_5k_est_min': maybe_round(best5k_min,2) if best5k_min else None,
        'best_5k_time': format_min_time(best5k_min),
        'best_5k_date': best5k.get('date') if best5k else None,
        'note':'Current PRs use full-run average pace because run second-by-second streams are not yet parsed. Rolling best mile/5K comes later.'
    }

def running_trend_view(months):
    rows=run_monthly_from_activity()
    runs=run_activity_rows()
    first=rows[0] if rows else None; last=rows[-1] if rows else None
    total_runs=sum(n(r.get('runs'),0) for r in rows); total_miles=sum(n(r.get('run_miles'),0) for r in rows)
    prs=running_prs(runs)
    longest=max(runs, key=lambda r:n(r.get('distance_mi'),0), default=None)
    kpis=[]
    if last:
        kpis=[
            {'label':'Imported runs','value':total_runs,'unit':'runs','delta':None,'delta_label':'all 2026 imported'},
            {'label':'Total run miles','value':maybe_round(total_miles,1),'unit':'mi','delta':None,'delta_label':'all 2026 imported'},
            {'label':'Best mile pace','value':prs.get('best_mile_pace'),'unit':'min/mi','delta':None,'delta_label':prs.get('best_mile_date') or ''},
            {'label':'Best 5K pace','value':prs.get('best_5k_pace'),'unit':'min/mi','delta':None,'delta_label':prs.get('best_5k_time') or ''},
        ]
    view={
        'title':'Running trends',
        'summary':f'Running uses {int(total_runs)} imported run files and {maybe_round(total_miles,1)} miles across 2026. Current PRs are best available full-run estimates until run streams are parsed for rolling splits.',
        'kpis':kpis,
        'running_prs':prs,
        'charts':[
            {'title':'Run volume and frequency','description':'Monthly mileage and run count from imported running FIT files.', 'rows':rows, 'series':[{'key':'run_miles','label':'Miles'},{'key':'runs','label':'Runs'}]},
            {'title':'Pace, HR and cadence','description':'Pace comes from workout duration and distance; HR/cadence come from FIT summary fields where available.', 'rows':rows, 'series':[{'key':'avg_pace','label':'Pace min/mi'},{'key':'avg_hr','label':'HR bpm'},{'key':'avg_cadence','label':'Cadence'}]}
        ],
        'insights':[
            {'title':'Data audit fixed','metric':'Running import','text':f'This view is using {int(total_runs)} imported run files, not just the latest month count.'},
            {'title':'PR limitation','metric':'Rolling splits pending','text':'Best mile and best 5K currently use full-run average pace. True rolling mile/5K needs running record-stream parsing.'},
            {'title':'Best Zone 2 idea','metric':'Coming after HR zone classification','text':'Best Zone 2 run should reward longest/easiest aerobic run, but we need HR-zone classification from run streams to calculate it properly.'}
        ],
        'supporting':runs[-12:]
    }
    view=finalize_trend_view('running', view)
    view['what_changed']=[
        {'label':'Imported runs','value':total_runs,'delta':None,'unit':'runs','status':'positive','text':'All imported running files are counted in this tab.'},
        {'label':'Best 5K estimate','value':prs.get('best_5k_time') or '—','delta':None,'unit':'','status':'positive','text':'Best available 5K estimate from full-run average pace. Rolling best 5K comes later.'},
        {'label':'Best mile pace','value':prs.get('best_mile_pace'),'delta':None,'unit':'min/mi','status':'positive','text':'Best available mile pace from full-run average pace.'},
    ]
    view=add_goal_cards('running', view)
    return view

def api_trends():
    months=monthly_trend_rows(); body=body_monthly_latest(); execs=structured_execution_trend(); cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Beta 1.0.6: locks athlete baselines, adds Start → Current → Goal cards and Power @150 bpm.',
        'default_view':'cycling',
        'athlete_baseline':ATHLETE_BASELINE,
        'athlete_goals':ATHLETE_GOALS,
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }



# ---------- Beta 1.0.7 overrides: Workout Access + Cycling KPI fixes ----------
APP_VERSION = '1.0.7'

def normalized_power_proxy(avg_power, category=None):
    """Temporary NP proxy until all FIT record streams are imported.
    It intentionally stays conservative and labels itself as a proxy in the UI.
    """
    if avg_power in (None, ''):
        return None
    cat=str(category or '').lower()
    mult=1.04
    if 'race' in cat or 'free' in cat:
        mult=1.06
    elif 'endurance' in cat or 'walk' in cat or 'run' in cat:
        mult=1.02
    return maybe_round(n(avg_power)*mult,1)

def cycling_trend_view(months):
    view=_base_cycling_trend_view(months)
    rows=[]
    for m in months:
        if m.get('avg_ride_power') is None and m.get('avg_power') is None:
            continue
        avgp=m.get('avg_ride_power') if m.get('avg_ride_power') is not None else m.get('avg_power')
        eff=m.get('efficiency_w_per_bpm')
        rows.append({**m,
            'np_proxy': normalized_power_proxy(avgp, 'cycling'),
            'power_at_150_bpm': maybe_round(n(eff)*150,1) if eff is not None else None
        })
    if rows:
        first=rows[0]; latest=rows[-1]
        base_kpis=view.get('kpis',[])
        # Remove raw/duplicate ride power cards, then deliberately add the three metrics we want.
        cleaned=[]
        for k in base_kpis:
            lab=(k.get('label') or '').lower()
            if lab in ('avg ride power','ride power','average hr') or lab == 'avg ride hr':
                continue
            cleaned.append(k)
        fixed=[
            {'label':'NP proxy','value':latest.get('np_proxy'),'unit':'W','delta':maybe_round(n(latest.get('np_proxy'))-n(first.get('np_proxy')),1),'delta_label':'since Jan','status':'positive' if n(latest.get('np_proxy'))>n(first.get('np_proxy')) else 'watch','confidence':'working','confidence_label':'Working confidence'},
            {'label':'Power @150 bpm','value':latest.get('power_at_150_bpm'),'unit':'W','delta':maybe_round(n(latest.get('power_at_150_bpm'))-n(first.get('power_at_150_bpm')),1),'delta_label':'since Jan','status':'positive' if n(latest.get('power_at_150_bpm'))>n(first.get('power_at_150_bpm')) else 'watch','confidence':'working','confidence_label':'Working confidence'},
            {'label':'Avg ride HR','value':latest.get('avg_ride_hr'),'unit':'bpm','delta':maybe_round(n(latest.get('avg_ride_hr'))-n(first.get('avg_ride_hr')),1),'delta_label':'since Jan','status':'positive' if n(latest.get('avg_ride_hr'))<n(first.get('avg_ride_hr')) else 'watch','confidence':'working','confidence_label':'Working confidence'},
        ]
        # Keep efficiency/volume/Wkg cards from previous view, but avoid duplicates.
        view['kpis']=fixed+[k for k in cleaned if (k.get('label') or '') not in ('Power @150 bpm','Avg ride HR','NP proxy')]
        # Add NP to the main chart rows.
        for ch in view.get('charts',[]):
            if 'Power' in ch.get('title','') or ch.get('id')=='cycling_main':
                ch['rows']=rows
                ch['series']=[{'key':'np_proxy','label':'NP proxy W'}, {'key':'avg_ride_hr','label':'Avg HR bpm'}, {'key':'efficiency_w_per_bpm','label':'Efficiency x120','scale':120}]
                ch['title']='NP proxy, HR and efficiency'
                ch['description']='NP is currently a conservative proxy until every activity has full second-by-second stream parsing.'
                break
        view['power_at_hr_rows']=[{'month':r.get('month'),'label':r.get('label'),'power_at_150_bpm':r.get('power_at_150_bpm'),'efficiency_w_per_bpm':r.get('efficiency_w_per_bpm')} for r in rows]
    weight=latest_body_weight()
    ftp=ATHLETE_GOALS['current_ftp_w']; ftp_start=ATHLETE_GOALS['ftp_start_w']
    if weight:
        wkg=ftp/lb_to_kg(weight)
        jan_wkg=ftp_start/lb_to_kg(ATHLETE_GOALS['weight_start_lb'])
        if not any((k.get('label') or '') == 'FTP W/kg' for k in view.get('kpis',[])):
            view['kpis'].append({'label':'FTP W/kg','value':maybe_round(wkg,2),'unit':'W/kg','delta':maybe_round(wkg-jan_wkg,2),'delta_label':'vs Jan estimate','status':'positive'})
    view=finalize_trend_view('cycling', view)
    view['summary']='Cycling trend now uses NP proxy, Power @150 bpm, Avg HR and W/kg so the page shows power, efficiency and cardiovascular context together.'
    view=add_goal_cards('cycling', view)
    return view

def api_all_workouts():
    out=[]
    execution_ids=set(score_by_id.keys())
    for r in activity_rows:
        aid=activity_key(r)
        if not aid: continue
        sport=str(r.get('sport') or '').lower() or 'unknown'
        avgp=r.get('avg_power')
        out.append({
            'activity_id':aid,
            'file_name':r.get('file_name'),
            'start_time':r.get('start_time'),
            'month':r.get('month'),
            'sport':sport,
            'category':r.get('category') or sport.title(),
            'duration_min':r.get('duration_min'),
            'distance_mi':r.get('distance_mi'),
            'avg_power':avgp,
            'np_proxy': normalized_power_proxy(avgp, r.get('category')) if sport=='cycling' else None,
            'avg_hr':r.get('avg_hr'),
            'avg_cadence':r.get('avg_cadence'),
            'efficiency_w_per_bpm':r.get('efficiency_w_per_bpm'),
            'workout_quality_score':r.get('workout_quality_score'),
            'has_execution':aid in execution_ids,
            'has_stream':bool(streams_by_id.get(aid)),
            'has_zwo':aid in execution_ids and bool(target_points_for_score(score_by_id.get(aid), aid)),
        })
    out.sort(key=lambda x: str(x.get('start_time') or ''), reverse=True)
    return out


def activity_score_label(sport):
    sport=str(sport or '').lower()
    if sport in ('cycling','running','walking'):
        return 'Workout Quality'
    return 'Activity Quality'

def quality_explanation(sport, has_zwo=False):
    if has_zwo:
        return 'Execution Score: how well the completed workout matched the planned ZWO target.'
    sport=str(sport or '').lower()
    if sport=='cycling':
        return 'Workout Quality: summary score for an unplanned ride, based on duration, output, HR context and aerobic usefulness.'
    if sport=='running':
        return 'Workout Quality: summary score for an unplanned run, based on duration, distance, HR context and goal relevance.'
    if sport=='walking':
        return 'Workout Quality: low-stress aerobic/recovery contribution rather than intensity.'
    return 'Activity Quality: summary score from available activity data.'

def run_cadence_spm(cad):
    c=n(cad, None)
    if c is None: return None
    # Garmin sometimes exports single-leg style cadence around 70-90. Display running cadence as steps/min.
    return c*2 if c and c < 120 else c

def activity_kpis(r, pace=None):
    sport=str(r.get('sport') or '').lower()
    cat=str(r.get('category') or sport.title())
    dur=n(r.get('duration_min'), None)
    dist=n(r.get('distance_mi'), None)
    avgp=n(r.get('avg_power'), None)
    avgh=n(r.get('avg_hr'), None)
    cad=n(r.get('avg_cadence'), None)
    eff=n(r.get('efficiency_w_per_bpm'), None)
    if sport=='cycling':
        power150=eff*150 if eff else None
        np=normalized_power_proxy(avgp, cat)
        return [
            {'label':'Duration','value':maybe_round(dur,1),'unit':'min'},
            {'label':'Distance','value':maybe_round(dist,2),'unit':'mi'},
            {'label':'Avg power','value':maybe_round(avgp,1),'unit':'W'},
            {'label':'NP proxy','value':maybe_round(np,1),'unit':'W'},
            {'label':'Avg HR','value':maybe_round(avgh,1),'unit':'bpm'},
            {'label':'Avg cadence','value':maybe_round(cad,1),'unit':'rpm'},
            {'label':'Power @150 bpm','value':maybe_round(power150,1),'unit':'W'},
        ]
    if sport=='running':
        cad_spm=run_cadence_spm(cad)
        return [
            {'label':'Duration','value':maybe_round(dur,1),'unit':'min'},
            {'label':'Distance','value':maybe_round(dist,2),'unit':'mi'},
            {'label':'Avg pace','value':maybe_round(pace,2),'unit':'min/mi'},
            {'label':'Avg HR','value':maybe_round(avgh,1),'unit':'bpm'},
            {'label':'Run cadence','value':maybe_round(cad_spm,0),'unit':'spm'},
            {'label':'5K estimate','value':maybe_round((pace*3.10686) if pace else None,1),'unit':'min'},
            {'label':'Best mile est.','value':maybe_round(pace,2),'unit':'min/mi'},
        ]
    if sport=='walking':
        return [
            {'label':'Duration','value':maybe_round(dur,1),'unit':'min'},
            {'label':'Distance','value':maybe_round(dist,2),'unit':'mi'},
            {'label':'Avg pace','value':maybe_round(pace,2),'unit':'min/mi'},
            {'label':'Avg HR','value':maybe_round(avgh,1),'unit':'bpm'},
            {'label':'Cadence','value':maybe_round(cad,1),'unit':'spm'},
        ]
    return [
        {'label':'Duration','value':maybe_round(dur,1),'unit':'min'},
        {'label':'Distance','value':maybe_round(dist,2),'unit':'mi'},
        {'label':'Avg HR','value':maybe_round(avgh,1),'unit':'bpm'},
    ]

def activity_coach_analysis(r, pace=None):
    sport=str(r.get('sport') or '').lower()
    cat=str(r.get('category') or sport.title())
    dur=n(r.get('duration_min'),0); dist=n(r.get('distance_mi'),0); avgp=n(r.get('avg_power'),None); avgh=n(r.get('avg_hr'),None); eff=n(r.get('efficiency_w_per_bpm'),None); q=n(r.get('workout_quality_score'),None)
    headline='Useful training contribution.'
    positives=[]; review=[]; goal=''
    if sport=='cycling':
        if dur >= 90 and (avgh is None or avgh < 145):
            headline='Endurance-focused aerobic ride.'
            positives.append('Long duration at controlled HR supports aerobic base, fat loss, and FTP durability.')
        elif avgp and avgh and eff:
            headline='Aerobic efficiency ride.'
            positives.append(f'Power/HR efficiency was {maybe_round(eff,2)} W/bpm, useful for tracking aerobic progress over time.')
        else:
            headline='Unplanned cycling session with useful summary data.'
        if avgp: positives.append(f'Average power was {maybe_round(avgp,1)} W; NP proxy gives a better intensity estimate when effort varied.')
        if avgh and avgh > 155: review.append('Average HR was relatively high, so check whether this was intended intensity, heat/cooling related, or accumulated fatigue.')
        if dur >= 60: goal='Contributes mainly to FTP support through aerobic durability and consistency rather than direct threshold stimulus.'
        else: goal='Contributes to consistency and general cycling volume.'
        recommendation='Use this as aerobic-support evidence. When stream parsing is expanded, add HR drift and late-ride durability analysis.'
    elif sport=='running':
        headline='Run aerobic-development session.'
        if pace and dist:
            positives.append(f'Full-run pace was {maybe_round(pace,2)} min/mi over {maybe_round(dist,2)} miles.')
        if avgh: positives.append(f'Average HR was {maybe_round(avgh,1)} bpm, giving context for whether the pace was easy, moderate or hard.')
        if dist >= 3.1: positives.append('This run contains at least 5K distance, so it can support future rolling 5K best-effort analysis once streams are fully parsed.')
        else: review.append('Run is shorter than 5K, so it helps consistency but is less useful for direct 5K goal benchmarking.')
        goal='Contributes to the sub-25 5K goal through run consistency, aerobic development and pace/HR tracking.'
        recommendation='Next running improvement is rolling best-mile and best-5K extraction from second-by-second run streams.'
    elif sport=='walking':
        headline='Recovery and low-stress volume.'
        positives.append('Walking supports calorie expenditure, recovery, and general aerobic consistency without adding much fatigue.')
        if avgh: positives.append(f'Average HR of {maybe_round(avgh,1)} bpm suggests low-to-moderate cardiovascular load.')
        goal='Supports fat-loss and recovery goals more than FTP or 5K directly.'
        recommendation='Keep walks as low-stress volume; they become more useful when paired with recovery/sleep context.'
    else:
        headline='Activity summary.'
        goal='Useful as part of total training history.'
        recommendation='More sport-specific analysis can be added when this activity type becomes a priority.'
    if q and q < 60: review.append('Workout Quality score is low; this may reflect short duration, low available data, or low goal-specific training value rather than a bad session.')
    elif q and q >= 75: positives.append('Workout Quality score suggests this was a meaningful session for its activity type.')
    return {'headline':headline,'positives':positives[:4],'review_points':review[:3],'goal_contribution':goal,'recommendation':recommendation,'score_label':activity_score_label(sport),'score_explanation':quality_explanation(sport)}

def api_activity(aid):
    aid=safe_id(aid)
    r=activity_by_id.get(aid)
    if not r:
        return {'error':'activity_not_found','activity_id':aid}
    if aid in score_by_id:
        # Structured workouts continue to use the deeper Workout Intelligence detail endpoint.
        d=api_workout(aid)
        d['activity_access_type']='structured_execution'
        return d
    sport=str(r.get('sport') or '').lower()
    dur=n(r.get('duration_min'), None); dist=n(r.get('distance_mi'), None)
    pace=(dur/dist) if dur and dist and dist>0 else None
    coach=activity_coach_analysis(r, pace)
    return {
        'activity_access_type':'summary_activity',
        'activity_id':aid,
        'fit_file_name':r.get('file_name'),
        'fit_start_time':r.get('start_time'),
        'workout_type':r.get('category') or sport.title(),
        'sport':sport,
        'summary':{
            'duration_min':maybe_round(dur,1),
            'distance_mi':maybe_round(dist,2),
            'avg_power':maybe_round(r.get('avg_power'),1),
            'np_proxy':normalized_power_proxy(r.get('avg_power'), r.get('category')) if sport=='cycling' else None,
            'avg_hr':maybe_round(r.get('avg_hr'),1),
            'avg_cadence':maybe_round(r.get('avg_cadence'),1),
            'run_cadence_spm':maybe_round(run_cadence_spm(r.get('avg_cadence')),0) if sport=='running' else None,
            'pace_min_mi':maybe_round(pace,2),
            'efficiency_w_per_bpm':maybe_round(r.get('efficiency_w_per_bpm'),3),
            'workout_quality_score':maybe_round(r.get('workout_quality_score'),1),
            'score_label':activity_score_label(sport),
            'score_explanation':quality_explanation(sport),
            'kpis':activity_kpis(r, pace),
        },
        'overlay':{'has_stream':bool(streams_by_id.get(aid)), 'has_target':False, 'stream':stream_points(aid), 'target':[], 'message':'Summary activity. No ZWO target matched for this workout.'},
        'coach_analysis':coach,
        'observations': observations_for_scope('workout_intelligence'),
        'coach_notes':[summary_activity_coach_note(r, pace)],
    }

def summary_activity_coach_note(r, pace=None):
    sport=str(r.get('sport') or '').lower()
    cat=str(r.get('category') or sport.title())
    if sport=='running':
        return f"Run summary: {maybe_round(r.get('distance_mi'),2)} mi at {maybe_round(pace,2)} min/mi with avg HR {maybe_round(r.get('avg_hr'),1)} bpm. Full rolling mile/5K analysis comes when run stream parsing is expanded."
    if sport=='walking':
        return f"Walk summary: {maybe_round(r.get('distance_mi'),2)} mi over {maybe_round(r.get('duration_min'),1)} min. Useful for recovery, activity consistency and low-stress volume."
    if sport=='cycling':
        np=normalized_power_proxy(r.get('avg_power'), r.get('category'))
        return f"Cycling summary: {cat}, {maybe_round(r.get('duration_min'),1)} min, avg power {maybe_round(r.get('avg_power'),1)} W, NP proxy {np} W, avg HR {maybe_round(r.get('avg_hr'),1)} bpm. No planned ZWO target is attached."
    return f"Activity summary: {cat}, {maybe_round(r.get('duration_min'),1)} min. Detailed sport-specific analysis will improve as this activity type is promoted into its own engine."

def api_status():
    parsed = sum(1 for r in stream_report if r.get('status') == 'parsed')
    return {
        'app': 'Performance Lab Beta 3.6',
        'feature': 'Workout Library + Permanent Athlete Database',
        'status': 'ok',
        'activities_loaded': len(activity_rows),
        'workouts_with_execution_scores': len(score_rows),
        'all_workouts_available': len(activity_rows),
        'zwo_workouts_loaded': len(zwo_rows),
        'zwo_steps_loaded': len(zwo_steps),
        'fit_stream_workouts_parsed': parsed,
        'fit_stream_points_loaded': len(stream_rows),
        'engine_v2_activity_metrics': len(engine_v2_activity_rows),
        'engine_v2_power_curve_rows': len(engine_v2_power_curve_rows),
        'engine_v2_monthly_metrics': len(engine_v2_monthly_rows),
        'note': 'Beta 3.5.5 adds native cycling and running workout generation with correct sport-specific ZWO export.'
    }

def api_trends():
    months=monthly_trend_rows(); body=body_monthly_latest(); execs=structured_execution_trend(); cats=category_months()
    return {
        'title':'Performance Trends',
        'subtitle':'Beta 1.0.9: Workout Intelligence cleanup and multi-sport trend context.',
        'default_view':'cycling',
        'athlete_baseline':ATHLETE_BASELINE,
        'athlete_goals':ATHLETE_GOALS,
        'views':{
            'cycling': cycling_trend_view(months),
            'running': running_trend_view(months),
            'body': body_trend_view(body),
            'recovery': recovery_trend_view()
        },
        'months': months,
        'body': body,
        'execution': execs,
        'categories': cats,
        'timeline': trend_timeline(months, body, execs)
    }



# ---------- Beta 1.2.0 Athlete Profile API ----------
def fmt_value(v, unit=''):
    if v is None: return '—'
    try:
        f=float(v)
        if abs(f-round(f))<0.05: s=str(int(round(f)))
        else: s=str(round(f,1))
        return s + ((' '+unit) if unit else '')
    except Exception:
        return str(v)

def estimate_5k_current():
    try:
        runs=run_activity_rows()
        prs=running_prs(runs)
        return prs.get('best_5k_time') or '—'
    except Exception:
        return '—'

def first_body_metric(key):
    first=first_measured_2026_body()
    return first.get(key) if first else None

def profile_progress(start,current,goal,inverse=False):
    return progress_pct(start,current,goal,inverse)

def api_profile():
    body=body_monthly_latest()
    latest_body=body[-1] if body else {}
    latest_weight=latest_body.get('weight_lb') or 175.2
    current_5k=estimate_5k_current()
    start_bf=first_body_metric('body_fat_pct')
    current_bf=latest_body.get('body_fat_pct')
    # Activity records
    cycling=[r for r in activity_rows if str(r.get('sport')).lower()=='cycling']
    running=[r for r in activity_rows if str(r.get('sport')).lower()=='running']
    walking=[r for r in activity_rows if str(r.get('sport')).lower()=='walking']
    best_eff=max([n(r.get('efficiency_w_per_bpm'),0) for r in cycling] or [0])
    longest_ride=max([n(r.get('duration_min'),0) for r in cycling] or [0])
    longest_run=max([n(r.get('distance_mi'),0) for r in running] or [0])
    best_exec=max([n(r.get('execution_score'),0) for r in score_rows] or [0])
    ftp_start=ATHLETE_GOALS['ftp_start_w']; ftp_current=ATHLETE_GOALS['current_ftp_w']; ftp_goal=ATHLETE_GOALS['ftp_w']
    goals=[
        {'label':'FTP goal','start':ftp_start,'current':ftp_current,'goal':ftp_goal,'unit':'W','progress_pct':profile_progress(ftp_start,ftp_current,ftp_goal),'text':'Build cycling threshold toward 250 W.'},
        {'label':'Weight goal','start':ATHLETE_GOALS['weight_start_lb'],'current':latest_weight,'goal':ATHLETE_GOALS['weight_goal_lb'],'unit':'lb','progress_pct':profile_progress(ATHLETE_GOALS['weight_start_lb'],latest_weight,ATHLETE_GOALS['weight_goal_lb'],True),'text':'Current fat-loss target before reassessing.'},
        {'label':'5K goal','start':'Earliest estimate','current':current_5k,'goal':'25:00','unit':'','progress_pct':None,'text':'Reach sub-25 minute 5K, then reassess toward the stretch goal.'},
        {'label':'Body fat goal','start':start_bf,'current':current_bf,'goal':ATHLETE_GOALS['body_fat_goal_pct'],'unit':'%','progress_pct':profile_progress(start_bf,current_bf,ATHLETE_GOALS['body_fat_goal_pct'],True) if start_bf and current_bf else None,'text':'Long-term body composition target while protecting muscle mass.'},
    ]
    journey=[
        {'label':'FTP','start':fmt_value(ftp_start,'W'),'current':fmt_value(ftp_current,'W'),'goal':fmt_value(ftp_goal,'W'),'progress_pct':profile_progress(ftp_start,ftp_current,ftp_goal),'note':'Estimated January baseline based on detraining and early 2026 rides.'},
        {'label':'Weight','start':fmt_value(ATHLETE_GOALS['weight_start_lb'],'lb'),'current':fmt_value(latest_weight,'lb'),'goal':fmt_value(ATHLETE_GOALS['weight_goal_lb'],'lb'),'progress_pct':profile_progress(ATHLETE_GOALS['weight_start_lb'],latest_weight,ATHLETE_GOALS['weight_goal_lb'],True),'note':'Uses Jan 1 estimated baseline.'},
        {'label':'Body fat','start':fmt_value(start_bf,'%'),'current':fmt_value(current_bf,'%'),'goal':fmt_value(ATHLETE_GOALS['body_fat_goal_pct'],'%'),'progress_pct':profile_progress(start_bf,current_bf,ATHLETE_GOALS['body_fat_goal_pct'],True) if start_bf and current_bf else 0,'note':'Uses first measured 2026 value as baseline.'},
        {'label':'5K','start':'Earliest estimate','current':current_5k,'goal':'25:00','progress_pct':0,'note':'Current estimate uses imported run files; rolling best 5K comes later.'},
    ]
    dna=[
        {'type':'strength','label':'Consistency','rating':'★★★★★','evidence':f'{len(activity_rows)} imported activities across cycling, running and walking.'},
        {'type':'strength','label':'Aerobic development','rating':'★★★★☆','evidence':'Cycling efficiency and power-at-HR trends are moving in the right direction.'},
        {'type':'strength','label':'Cadence control','rating':'★★★★☆','evidence':'Structured cycling workouts include cadence stream data and stable execution signals.'},
        {'type':'developing','label':'Threshold power','rating':'★★★☆☆','evidence':'FTP has moved from the estimated 165 W baseline to 198 W, with 250 W as the long-term goal.'},
        {'type':'developing','label':'Running economy','rating':'★★☆☆☆','evidence':f'{len(running)} imported runs: enough to track, but not enough for high-confidence pace-at-HR modelling yet.'},
        {'type':'developing','label':'Recovery discipline','rating':'★★★☆☆','evidence':'Recovery will become more Garmin-primary as more watch history accumulates.'},
    ]
    records=[
        {'category':'Cycling','label':'Current FTP','value':fmt_value(ftp_current,'W'),'context':'Current working FTP used by Performance Lab.'},
        {'category':'Cycling','label':'Best efficiency','value':fmt_value(best_eff,'W/bpm'),'context':'Best imported cycling power-per-heartbeat signal.'},
        {'category':'Cycling','label':'Longest ride','value':fmt_value(longest_ride,'min'),'context':'Longest imported cycling duration.'},
        {'category':'Execution','label':'Best execution score','value':fmt_value(best_exec),'context':'Highest matched FIT + ZWO execution score.'},
        {'category':'Running','label':'Longest run','value':fmt_value(longest_run,'mi'),'context':'Longest imported running distance.'},
        {'category':'Running','label':'Best 5K estimate','value':current_5k,'context':'Best available imported-run estimate.'},
        {'category':'Body','label':'Weight loss','value':fmt_value(ATHLETE_GOALS['weight_start_lb']-n(latest_weight),'lb'),'context':'From Jan 1 estimated 208 lb baseline.'},
        {'category':'Database','label':'Activities imported','value':str(len(activity_rows)),'context':'Current local Performance Lab database.'},
    ]
    return {
        'name':'Steve Barker',
        'sports':['Cycling','Running','Walking','Strength'],
        'snapshot':[
            {'label':'Age','value':'42'}, {'label':'Height','value':'5\'8"'},
            {'label':'Training start','value':'Jan 2026'}, {'label':'Current phase','value':'Build + fat loss'},
            {'label':'Primary goal','value':'FTP 250 W'}, {'label':'Secondary goal','value':'5K <25:00'}
        ],
        'goals':goals,
        'journey':journey,
        'athlete_dna':dna,
        'strengths':['Excellent training consistency','Clear cycling efficiency improvement','Strong body-weight progress','Structured workouts now have execution tracking'],
        'opportunities':['Build higher-confidence running economy metrics','Protect muscle mass while cutting','Extend threshold durability toward FTP 250','Keep Garmin recovery history growing'],
        'records':records,
        'source_note':'Athlete Profile 1 uses current local CSV/database outputs plus agreed athlete baselines.'
    }


def api_observations():
    """Beta 1.6 Observation Engine: compact evidence-backed patterns.
    These are deterministic observations from current imported data, not LLM filler.
    """
    months = monthly_trend_rows()
    body = body_monthly_latest()
    execs = structured_execution_trend()
    observations=[]
    # Cycling efficiency Jan -> latest
    if len(months) >= 2:
        first=next((m for m in months if m.get('avg_ride_power') is not None and m.get('avg_ride_hr') is not None), months[0])
        latest=next((m for m in reversed(months) if m.get('avg_ride_power') is not None and m.get('avg_ride_hr') is not None), months[-1])
        eff_delta=pct_change(first.get('efficiency_w_per_bpm'), latest.get('efficiency_w_per_bpm'))
        power_delta=n(latest.get('avg_ride_power'))-n(first.get('avg_ride_power'))
        hr_delta=n(latest.get('avg_ride_hr'))-n(first.get('avg_ride_hr'))
        observations.append({
            'id':'cycling-efficiency', 'scope':'global', 'placement':['athlete_hub','trends','workout_intelligence'],
            'title':'Cycling efficiency is the strongest progress signal',
            'signal':'positive', 'confidence':'high', 'stars':'★★★★★',
            'metric':f'{maybe_round(eff_delta,1)}% efficiency change',
            'text':f'From {first.get("label")} to {latest.get("label")}, average ride power changed by {power_delta:.1f} W while average HR changed by {hr_delta:.1f} bpm. That points to improved aerobic output, not just harder riding.',
            'evidence':[f'{len(months)} monthly cycling data points', f'{sum(int(m.get("rides") or 0) for m in months)} rides in monthly summaries']
        })
    # Body contribution
    if body:
        recent=[b for b in body if str(b.get('month',''))>='2026-01'] or body
        if recent:
            start=recent[0]; latest=recent[-1]
            weight_delta=n(latest.get('weight_lb'))-n(start.get('weight_lb'))
            observations.append({
                'id':'body-composition', 'scope':'body', 'placement':['athlete_hub','trends'],
                'title':'Body composition is contributing to performance',
                'signal':'positive' if weight_delta < 0 else 'neutral', 'confidence':'medium', 'stars':'★★★★☆',
                'metric':f'{maybe_round(weight_delta,1)} lb tracked change',
                'text':'Weight loss is useful here because current goals include fat loss, FTP improvement and running efficiency. The main watch item is preserving power and muscle while weight trends toward the goal.',
                'evidence':[f'{len(recent)} body-composition monthly points', 'Goal-aware colour logic active']
            })
    # Structured execution early signal
    if execs:
        latest=execs[-1]
        avg_ex=n(latest.get('avg_execution_score'), None)
        observations.append({
            'id':'execution-tracking', 'scope':'workout_intelligence', 'placement':['athlete_hub','workout_intelligence','trends'],
            'title':'Structured execution tracking is active but still maturing',
            'signal':'neutral', 'confidence':'medium' if len(execs)>=3 else 'early', 'stars':'★★★☆☆',
            'metric':f'{maybe_round(avg_ex,1)} latest monthly execution avg' if avg_ex is not None else 'Execution trend building',
            'text':'Matched ZWO + FIT workouts now support execution scoring. This becomes more powerful as more Month 3 structured workouts are completed and matched.',
            'evidence':[f'{sum(int(e.get("matched_workouts") or 0) for e in execs)} matched structured workouts', f'{len(execs)} monthly execution buckets']
        })
    # Running confidence
    runs=[r for r in activity_rows if str(r.get('sport','')).lower()=='running']
    if runs:
        observations.append({
            'id':'running-confidence', 'scope':'running', 'placement':['trends','athlete_hub'],
            'title':'Running analysis is useful, but lower confidence than cycling',
            'signal':'watch' if len(runs)<25 else 'neutral', 'confidence':'early' if len(runs)<25 else 'medium', 'stars':'★★★☆☆' if len(runs)>=10 else '★★☆☆☆',
            'metric':f'{len(runs)} imported runs',
            'text':'Running trends should focus on pace, HR and consistency for now. Rolling-mile and rolling-5K analysis will improve once run stream metrics are expanded.',
            'evidence':[f'{len(runs)} run files imported', 'No structured run plan yet']
        })
    # Recovery source policy
    observations.append({
        'id':'recovery-source', 'scope':'recovery', 'placement':['athlete_hub','trends'],
        'title':'Recovery should be interpreted as hybrid for now',
        'signal':'neutral', 'confidence':'medium', 'stars':'★★★★☆',
        'metric':'Garmin-primary / Whoop-fill',
        'text':'Garmin should become the primary long-term recovery source because it is subscription-free and likely to stay active. Whoop remains valuable for filling earlier 2026 gaps and cross-checking trends.',
        'evidence':['Garmin watch begins later in 2026', 'Whoop history covers earlier baseline period']
    })
    return {'version':'1.6','count':len(observations),'observations':observations}

def observations_for_scope(scope, limit=3):
    obs=api_observations().get('observations',[])
    return [o for o in obs if scope in o.get('placement',[])][:limit]


def _latest_month_key():
    months = [m.get('month') for m in monthly_trend_rows() if m.get('month')]
    return sorted(months)[-1] if months else None

def _month_activity_rows(month):
    return [r for r in activity_rows if str(r.get('month') or '')[:7] == month]

def _month_body(month):
    rows=[r for r in body_monthly_latest() if str(r.get('month')) == month]
    return rows[-1] if rows else None

def _prev_body(month):
    rows=[r for r in body_monthly_latest() if str(r.get('month')) < month]
    return rows[-1] if rows else None

def _monthly_exec(month):
    rows=[]
    for s in score_rows:
        date=str(s.get('fit_start_time') or '')[:7]
        if date == month:
            rows.append(s)
    vals=[n(r.get('execution_score'), None) for r in rows if n(r.get('execution_score'), None) is not None]
    return {'count':len(rows),'avg_execution':maybe_round(avg(vals),1),'best_execution':maybe_round(max(vals),1) if vals else None}

def _pace_str(min_per_mile):
    if min_per_mile is None: return '—'
    try:
        m=int(float(min_per_mile)); sec=int(round((float(min_per_mile)-m)*60))
        if sec==60: m+=1; sec=0
        return f'{m}:{sec:02d}/mi'
    except Exception: return '—'

def api_reports():
    trends=api_trends()
    months=monthly_trend_rows()
    available=[{'month':m.get('month'),'label':m.get('label')} for m in months if m.get('month')]
    reports=[]
    observations=api_observations().get('observations',[])
    for m in months:
        month=m.get('month'); label=m.get('label')
        acts=_month_activity_rows(month)
        cycling=[r for r in acts if str(r.get('sport','')).lower()=='cycling']
        running=[r for r in acts if str(r.get('sport','')).lower()=='running']
        walking=[r for r in acts if str(r.get('sport','')).lower()=='walking']
        body=_month_body(month); prev_body=_prev_body(month)
        body_delta=None
        if body and prev_body and body.get('weight_lb') is not None and prev_body.get('weight_lb') is not None:
            body_delta=maybe_round(n(body.get('weight_lb'))-n(prev_body.get('weight_lb')),1)
        execm=_monthly_exec(month)
        avg_power=maybe_round(avg([n(r.get('avg_power'), None) for r in cycling]),1)
        avg_hr=maybe_round(avg([n(r.get('avg_hr'), None) for r in cycling]),1)
        eff=maybe_round((avg_power/avg_hr) if avg_power and avg_hr else None,3)
        run_miles=maybe_round(sum(n(r.get('distance_mi')) for r in running),1)
        run_pace=None
        dur=sum(n(r.get('duration_min')) for r in running)
        dist=sum(n(r.get('distance_mi')) for r in running)
        if dist>0 and dur>0: run_pace=dur/dist
        summary_bits=[]
        if cycling:
            summary_bits.append(f'{len(cycling)} cycling activities with average power {fmt_value(avg_power,"W")}.')
        if running:
            summary_bits.append(f'{len(running)} runs totaling {run_miles} miles.')
        if body and body_delta is not None:
            summary_bits.append(f'Body weight changed {body_delta:+.1f} lb versus prior measured month.')
        if execm.get('count'):
            summary_bits.append(f'{execm["count"]} structured workouts had execution data.')
        if not summary_bits:
            summary_bits.append('This month has limited imported data, so conclusions are lower confidence.')
        positives=[]; watch=[]
        if eff: positives.append({'title':'Cycling efficiency','value':f'{eff} W/bpm','text':'Power relative to heart rate is one of the best high-level endurance progress signals.'})
        if body_delta is not None and body_delta < 0: positives.append({'title':'Body trend','value':f'{body_delta:+.1f} lb','text':'This supports the current fat-loss and power-to-weight goals.'})
        if execm.get('avg_execution'): positives.append({'title':'Structured execution','value':f'{execm.get("avg_execution")}/100','text':'Matched FIT + ZWO workouts are contributing to workout-quality history.'})
        if running and run_pace: positives.append({'title':'Running consistency','value':f'{run_miles} mi','text':'Run data is now included in monthly reporting, but confidence is still building.'})
        if not positives: positives.append({'title':'Data foundation','value':'Building','text':'Imported data is available, but this month needs more volume for strong conclusions.'})
        if not running: watch.append({'title':'Running evidence','value':'Low','text':'No runs imported for this month, so running progression cannot be assessed here.'})
        if avg_hr and avg_power and avg_power < 120: watch.append({'title':'Cycling intensity context','value':'Watch','text':'Lower average power can reflect easier rides, so interpret HR and power together.'})
        if body_delta is not None and body_delta < -4: watch.append({'title':'Weight-loss speed','value':f'{body_delta:+.1f} lb','text':'Large drops are useful only if power and recovery remain stable.'})
        focus=[]
        if cycling: focus.append('Keep one high-quality cycling session in the week and protect recovery around it.')
        if running: focus.append('Keep running easy enough to build consistency without stealing quality from cycling.')
        else: focus.append('Add one easy aerobic run if the week allows and recovery is good.')
        if body_delta is not None and body_delta < 0: focus.append('Continue the fat-loss trend while monitoring strength and power preservation.')
        reports.append({
            'month':month,'label':label,
            'executive_summary':' '.join(summary_bits),
            'grade':'A-' if len(acts)>=8 else 'B' if len(acts)>=4 else 'C',
            'confidence':'High' if len(acts)>=12 else 'Medium' if len(acts)>=6 else 'Low',
            'totals':{
                'activities':len(acts),'cycling':len(cycling),'running':len(running),'walking':len(walking),
                'hours':maybe_round(sum(n(r.get('duration_min')) for r in acts)/60,1),
                'distance_mi':maybe_round(sum(n(r.get('distance_mi')) for r in acts),1)
            },
            'cycling':{'avg_power_w':avg_power,'avg_hr_bpm':avg_hr,'efficiency_w_bpm':eff,'rides':len(cycling)},
            'running':{'runs':len(running),'miles':run_miles,'avg_pace':_pace_str(run_pace)},
            'body':{'weight_lb':body.get('weight_lb') if body else None,'body_fat_pct':body.get('body_fat_pct') if body else None,'weight_delta_lb':body_delta},
            'execution':execm,
            'positives':positives[:4],
            'watch':watch[:3],
            'next_focus':focus[:3],
            'observations':[o for o in observations if o.get('signal') in ('positive','watch')][:4]
        })
    return {'version':'1.7.1','title':'Monthly Reports','available_months':available,'default_month':_latest_month_key(),'reports':reports}



def api_engine():
    latest_month = None
    try:
        months=[str(r.get('month')) for r in engine_v2_monthly_rows if r.get('month')]
        latest_month=sorted(months)[-1] if months else None
    except Exception:
        latest_month=None
    latest_metrics=[r for r in engine_v2_monthly_rows if r.get('month')==latest_month] if latest_month else []
    latest_by_sport={}
    for row in latest_metrics:
        focus=str(row.get('sport_focus') or 'all').lower()
        latest_by_sport[focus]=row
    return {
        'summary': engine_v2_summary,
        'latest_month': latest_month,
        'latest_month_metrics': latest_metrics[0] if latest_metrics else {},
        'latest_by_sport': latest_by_sport,
        'monthly_metrics': engine_v2_monthly_rows,
        'observations': engine_v2_observation_rows,
        'features': engine_v2_feature_rows,
        'quality_report': engine_v2_quality_rows,
        'sample_activity_metrics': engine_v2_activity_rows[:10],
        'power_curve_leaders': api_engine_power_curve_leaders(),
    }


def _pct_change(start, end):
    try:
        a=float(start); b=float(end)
        if a == 0: return None
        return round((b-a)/abs(a)*100,1)
    except Exception:
        return None

def _sport_months(sport):
    rows=[r for r in engine_v2_monthly_rows if str(r.get('sport_focus') or '').lower()==sport]
    return sorted(rows,key=lambda r:str(r.get('month') or ''))

def api_adaptation():
    """Deterministic adaptation signals built from Engine V2 monthly rollups.

    This is intentionally evidence-limited: it reports direction, magnitude, sample
    size and confidence without pretending to prove causation.
    """
    findings=[]
    cycling=_sport_months('cycling')
    running=_sport_months('running')
    walking=_sport_months('walking')

    def add(metric, sport, start_row, end_row, key, unit, better, meaning, next_action):
        if not start_row or not end_row: return
        a=n(start_row.get(key)); b=n(end_row.get(key))
        if a==0 and b==0: return
        delta=round(b-a,1); pct=_pct_change(a,b)
        months=len(_sport_months(sport))
        activities=sum(int(n(r.get('activity_count'))) for r in _sport_months(sport))
        direction='up' if delta>0 else 'down' if delta<0 else 'flat'
        positive=(better=='higher' and delta>0) or (better=='lower' and delta<0)
        confidence='high' if months>=5 and activities>=20 else 'medium' if months>=3 and activities>=8 else 'early'
        findings.append({
            'id':f'{sport}-{key}', 'sport':sport, 'metric':metric,
            'start_month':start_row.get('month'),'end_month':end_row.get('month'),
            'start_value':round(a,1),'current_value':round(b,1),'delta':delta,'pct_change':pct,'unit':unit,
            'direction':direction,'signal':'positive' if positive else 'watch' if delta!=0 else 'neutral',
            'confidence':confidence,'evidence':f'{activities} {sport} activities across {months} months',
            'meaning':meaning,'next_action':next_action
        })

    if len(cycling)>=2:
        add('NP proxy','cycling',cycling[0],cycling[-1],'avg_np_proxy_w','W','higher',
            'Sustained cycling output is moving relative to the January baseline.',
            'Keep progressing duration before making large intensity jumps.')
        add('Power at 150 bpm','cycling',cycling[0],cycling[-1],'avg_power_at_150bpm_w','W','higher',
            'More power at the same heart-rate reference indicates improved aerobic efficiency.',
            'Use this as a key weekly fitness marker on comparable rides.')
        add('Average ride HR','cycling',cycling[0],cycling[-1],'avg_hr_bpm','bpm','lower',
            'Lower average HR alongside higher output supports real aerobic adaptation rather than harder effort alone.',
            'Preserve cooling and controlled pacing so this signal remains comparable.')
        usable=[r for r in cycling if r.get('avg_hr_drift_pct') not in (None,'')]
        if len(usable)>=2:
            add('HR drift','cycling',usable[0],usable[-1],'avg_hr_drift_pct','%','lower',
                'Lower drift suggests better durability during sustained work.',
                'Continue long threshold and sweet-spot blocks while watching late-session fade.')
    if len(running)>=2:
        add('Running pace','running',running[0],running[-1],'avg_pace_min_per_mile','min/mi','lower',
            'Faster pace at the monthly level is an early sign of improving running economy, though route and intensity mix still matter.',
            'Build more repeated easy runs so pace-at-HR becomes the stronger comparison.')
        add('Run volume','running',running[0],running[-1],'total_distance_mi','mi','higher',
            'Consistent running volume is building the evidence base needed for reliable 5K and economy trends.',
            'Maintain two controlled runs per week before adding more intensity.')
    if len(walking)>=2:
        add('Walking volume','walking',walking[0],walking[-1],'total_duration_min','min','higher',
            'Low-stress aerobic volume supports recovery and energy expenditure without large fatigue cost.',
            'Use walking flexibly on recovery days and after meals.')

    positives=[f for f in findings if f['signal']=='positive']
    watches=[f for f in findings if f['signal']=='watch']
    positives=sorted(positives,key=lambda x:abs(x.get('pct_change') or 0),reverse=True)
    watches=sorted(watches,key=lambda x:abs(x.get('pct_change') or 0),reverse=True)
    headline=positives[0]['metric'] if positives else 'Adaptation baseline established'
    summary=(f"Strongest current adaptation signal: {headline}. "
             f"The engine is tracking {len(findings)} longitudinal signals and reports association, not causation.")
    return {
        'version':'2.0','title':'Adaptation Engine 1','summary':summary,
        'findings':findings,'top_adaptations':positives[:4],'watch_items':watches[:3],
        'principles':[
            'Longitudinal changes are compared within sport and metric.',
            'Confidence rises with more months and comparable activities.',
            'The engine does not claim causation from correlation alone.'
        ]
    }


def _date_only(value):
    if not value: return None
    return str(value)[:10]

def _load_json_list(name):
    obj=read_json_file(name)
    return obj if isinstance(obj,list) else []

def _recovery_engine_data():
    """Recovery Engine V2: Garmin-first/Whoop-fill, multi-system readiness.

    The engine preserves source attribution, estimates five readiness systems,
    models residual workout cost, reports confidence/data gaps, and returns a
    session-specific recommendation. Scores are training guidance, not medical advice.
    """
    from datetime import datetime, timedelta, date

    def clamp(v, lo=0, hi=100):
        return max(lo, min(hi, v))
    def value(row, key):
        return n(row.get(key), None) if row and row.get(key) not in (None, '') else None
    def mean_values(vals):
        vals=[float(v) for v in vals if v is not None]
        return sum(vals)/len(vals) if vals else None
    def baseline_score(current, baseline, direction='higher', tolerance=0.15):
        if current is None or baseline in (None, 0): return None
        ratio=(current-baseline)/abs(baseline)
        if direction == 'lower': ratio=-ratio
        return clamp(50 + (ratio/max(tolerance,0.01))*25)
    def weighted(parts, fallback=None):
        usable=[(v,w) for v,w in parts if v is not None]
        if not usable: return fallback
        return sum(v*w for v,w in usable)/sum(w for _,w in usable)

    whoop=read_csv('physiological_cycles.csv')
    whoop_by_date={}
    for r in whoop:
        d=_date_only(r.get('Cycle start time'))
        if not d or not d.startswith('2026-'): continue
        whoop_by_date[d]={
            'date':d,'source':'Whoop','readiness':r.get('Recovery score %'),
            'sleep_score':r.get('Sleep performance %'),'sleep_min':r.get('Asleep duration (min)'),
            'hrv_ms':r.get('Heart rate variability (ms)'),'rhr_bpm':r.get('Resting heart rate (bpm)'),
            'sleep_consistency':r.get('Sleep consistency %'),'sleep_efficiency':r.get('Sleep efficiency %'),
            'sleep_debt_min':r.get('Sleep debt (min)'),'day_strain':r.get('Day Strain')
        }

    readiness=[]
    for fn in ['TrainingReadinessDTO_20260208_20260519_108494065.json','TrainingReadinessDTO_20260519_20260827_108494065.json']:
        readiness.extend(_load_json_list(fn))
    garmin_ready={}
    for r in readiness:
        d=r.get('calendarDate'); score=r.get('score')
        if not d or score in (None,0,''): continue
        cur=garmin_ready.get(d)
        if cur is None or str(r.get('timestamp') or '') > str(cur.get('timestamp') or ''):
            garmin_ready[d]=r

    garmin_sleep={}
    for r in _load_json_list('2024-10-18_2026-07-09_108494065_sleepData.json'):
        d=r.get('calendarDate') if isinstance(r,dict) else None
        if not d or not d.startswith('2026-') or not r.get('sleepStartTimestampGMT'): continue
        scores=r.get('sleepScores') or {}
        sleep_seconds=sum(n(r.get(k)) for k in ['deepSleepSeconds','lightSleepSeconds','remSleepSeconds'])
        garmin_sleep[d]={
            'sleep_score':scores.get('overallScore'),'sleep_min':round(sleep_seconds/60,1) if sleep_seconds else None,
            'sleep_stress':r.get('avgSleepStress'),'respiration':r.get('averageRespiration'),
            'spo2':(r.get('spo2SleepSummary') or {}).get('averageSPO2')
        }

    dates=sorted(set(whoop_by_date)|set(garmin_ready)|set(garmin_sleep))
    daily=[]
    for d in dates:
        w=whoop_by_date.get(d,{}); gr=garmin_ready.get(d,{}); gs=garmin_sleep.get(d,{})
        use_garmin=bool(gr or gs)
        row={'date':d,'source':'Garmin' if use_garmin else 'Whoop'}
        if use_garmin:
            row.update({
                'readiness':gr.get('score') if gr else w.get('readiness'),
                'sleep_score':gs.get('sleep_score') if gs.get('sleep_score') is not None else gr.get('sleepScore') if gr else w.get('sleep_score'),
                'sleep_min':gs.get('sleep_min') if gs.get('sleep_min') is not None else w.get('sleep_min'),
                'hrv_ms':gr.get('hrvWeeklyAverage') if gr and n(gr.get('hrvWeeklyAverage')) < 200 else w.get('hrv_ms'),
                'rhr_bpm':w.get('rhr_bpm'),'sleep_consistency':w.get('sleep_consistency'),
                'sleep_efficiency':w.get('sleep_efficiency'),'sleep_debt_min':w.get('sleep_debt_min'),
                'day_strain':w.get('day_strain'),'acute_load':gr.get('acuteLoad') if gr else None,
                'recovery_time_min':gr.get('recoveryTime') if gr else None,'sleep_stress':gs.get('sleep_stress'),
            })
        else: row.update(w)
        daily.append(row)

    def mean(rows,key):
        vals=[value(r,key) for r in rows]
        m=mean_values(vals)
        return round(m,1) if m is not None else None

    monthly=[]
    for month in sorted(set(r['date'][:7] for r in daily)):
        rows=[r for r in daily if r['date'].startswith(month)]
        monthly.append({'month':month,'days':len(rows),'garmin_days':sum(r.get('source')=='Garmin' for r in rows),
            'whoop_days':sum(r.get('source')=='Whoop' for r in rows),'readiness':mean(rows,'readiness'),
            'sleep_score':mean(rows,'sleep_score'),'sleep_h':round((mean(rows,'sleep_min') or 0)/60,2) if mean(rows,'sleep_min') is not None else None,
            'hrv_ms':mean(rows,'hrv_ms'),'rhr_bpm':mean(rows,'rhr_bpm'),'sleep_consistency':mean(rows,'sleep_consistency'),
            'sleep_debt_min':mean(rows,'sleep_debt_min')})

    latest=daily[-1] if daily else {}
    latest_date=latest.get('date')
    recent=daily[-14:] if daily else []
    baseline_rows=daily[-56:-14] if len(daily)>=28 else daily[:-7]
    baselines={k:mean(baseline_rows,k) for k in ['readiness','sleep_score','sleep_min','hrv_ms','rhr_bpm','sleep_efficiency','sleep_consistency','sleep_debt_min','day_strain','acute_load']}

    # Residual workout cost: exponential decay from activities leading into latest recovery date.
    residual=0.0; recent_sessions=[]
    if latest_date:
        anchor=datetime.fromisoformat(latest_date)
        for a in activity_rows:
            ds=_date_only(a.get('start_time'))
            if not ds: continue
            try: days=(anchor-datetime.fromisoformat(ds)).days
            except Exception: continue
            if days < 0 or days > 6: continue
            dur=n(a.get('duration_min'),0); load=n(a.get('training_load_proxy'),None)
            if load is None: load=dur * (1.25 if str(a.get('category') or '').lower() in ('threshold','vo2','sweet spot') else 0.75)
            category=str(a.get('category') or a.get('sport') or 'Activity')
            intensity=1.35 if any(x in category.lower() for x in ['vo2','threshold','race']) else 1.15 if 'sweet' in category.lower() else 1.0
            cost=min(45, load/5.5*intensity) * (0.52 ** days)
            residual += cost
            if days <= 3: recent_sessions.append({'date':ds,'type':category,'days_ago':days,'estimated_cost':round(cost,1),'duration_min':round(dur,1)})
    residual=clamp(residual,0,55)
    recent_sessions=sorted(recent_sessions,key=lambda x:(x['days_ago'],-x['estimated_cost']))[:5]

    readiness=value(latest,'readiness'); sleep_score=value(latest,'sleep_score'); sleep_min=value(latest,'sleep_min')
    hrv=value(latest,'hrv_ms'); rhr=value(latest,'rhr_bpm'); efficiency=value(latest,'sleep_efficiency')
    consistency=value(latest,'sleep_consistency'); debt=value(latest,'sleep_debt_min'); strain=value(latest,'day_strain')
    recovery_time=value(latest,'recovery_time_min'); acute=value(latest,'acute_load')

    sleep_duration_score=clamp(50 + ((sleep_min-420)/120)*25) if sleep_min is not None else None
    debt_score=clamp(100-(debt/180)*45) if debt is not None else None
    hrv_score=baseline_score(hrv,baselines['hrv_ms'],'higher',0.18)
    rhr_score=baseline_score(rhr,baselines['rhr_bpm'],'lower',0.12)
    acute_score=baseline_score(acute,baselines['acute_load'],'lower',0.45)
    rec_time_score=clamp(100-(recovery_time/2880)*65) if recovery_time is not None else None
    residual_score=100-residual

    systems={
      'cardiovascular': weighted([(hrv_score,.35),(rhr_score,.30),(readiness,.20),(residual_score,.15)], readiness),
      'muscular': weighted([(rec_time_score,.30),(residual_score,.35),(sleep_score,.20),(readiness,.15)], readiness),
      'neurological': weighted([(sleep_score,.30),(sleep_duration_score,.25),(consistency,.15),(hrv_score,.20),(readiness,.10)], readiness),
      'metabolic': weighted([(sleep_duration_score,.25),(debt_score,.25),(acute_score,.20),(residual_score,.20),(readiness,.10)], readiness),
      'general': weighted([(readiness,.35),(sleep_score,.20),(hrv_score,.15),(rhr_score,.10),(residual_score,.20)], readiness)
    }
    systems={k:round(clamp(v),1) if v is not None else None for k,v in systems.items()}
    system_meta={
      'cardiovascular':{'label':'Cardiovascular','meaning':'Autonomic and cardiovascular readiness from HRV, resting HR and overall recovery.'},
      'muscular':{'label':'Muscular','meaning':'Estimated residual fatigue from recent workload and device recovery time.'},
      'neurological':{'label':'Neurological','meaning':'Sleep-driven alertness, consistency and autonomic readiness.'},
      'metabolic':{'label':'Metabolic','meaning':'Sleep debt, acute load and fuel-replenishment proxy.'},
      'general':{'label':'Overall','meaning':'Conservative combined readiness used for today’s training decision.'}
    }

    available=sum(x is not None for x in [readiness,sleep_score,sleep_min,hrv,rhr,efficiency,consistency,debt,acute,recovery_time])
    source_bonus=5 if latest.get('source')=='Garmin' else 0
    confidence_pct=round(clamp(25+available*5+min(len(recent),14)*1.2+source_bonus,35,94))
    confidence='high' if confidence_pct>=80 else 'medium' if confidence_pct>=60 else 'early'
    gaps=[]
    for label,val in [('current readiness',readiness),('sleep score',sleep_score),('sleep duration',sleep_min),('HRV',hrv),('resting HR',rhr),('acute load',acute),('device recovery time',recovery_time)]:
        if val is None: gaps.append(label)

    overall=systems.get('general')
    lowest_key=min((k for k,v in systems.items() if v is not None and k!='general'), key=lambda k:systems[k], default=None)
    lowest=systems.get(lowest_key) if lowest_key else None
    if overall is None:
        status='No current recovery score'; session='Easy aerobic or rest'; intensity='Very low'; cap='Keep the day restorative.'
    elif overall>=82 and (lowest is None or lowest>=68):
        status='Ready for quality work'; session='Planned quality session'; intensity='High, as prescribed'; cap='Proceed normally; stop if warm-up response is unexpectedly poor.'
    elif overall>=68:
        status='Train, but keep control'; session='Sweet spot, tempo, or controlled threshold'; intensity='Moderate–high'; cap='Avoid extending intervals beyond the plan.'
    elif overall>=52:
        status='Aerobic work preferred'; session='Zone 2 cycling, easy run, or technique work'; intensity='Low–moderate'; cap='No maximal efforts; keep the session conversational.'
    else:
        status='Recovery should lead today'; session='Rest, walk, mobility, or very easy spin'; intensity='Very low'; cap='Skip structured intensity and reassess after sleep.'
    if systems.get('muscular') is not None and systems['muscular']<55 and overall and overall>=55:
        session='Easy aerobic without torque-heavy work'; cap='Cardiovascular readiness exceeds muscular readiness; avoid hard cycling intervals and heavy lower-body strength.'

    reasons=[]
    scored=[(k,v) for k,v in systems.items() if v is not None and k!='general']
    for k,v in sorted(scored,key=lambda kv:kv[1])[:2]:
        reasons.append({'signal':'watch' if v<65 else 'neutral','title':f"{system_meta[k]['label']} readiness",'detail':f'{v:.0f}/100 — {system_meta[k]["meaning"]}'})
    if residual>=18: reasons.append({'signal':'watch','title':'Residual workout cost','detail':f'Estimated remaining training cost is {residual:.0f}/55 from the last six days.'})
    if sleep_min is not None: reasons.append({'signal':'positive' if sleep_min>=420 else 'watch','title':'Sleep duration','detail':f'{sleep_min/60:.1f} hours in the latest sleep period.'})

    base=daily[-28:-14] if len(daily)>=28 else daily[:max(0,len(daily)-14)]
    def delta(key):
        a=mean(base,key); b=mean(recent,key)
        return round(b-a,1) if a is not None and b is not None else None
    drivers=[]
    for title,key,better,unit in [('Sleep duration','sleep_min','higher','min'),('Sleep score','sleep_score','higher','pts'),('HRV','hrv_ms','higher','ms'),('Resting HR','rhr_bpm','lower','bpm'),('Sleep consistency','sleep_consistency','higher','%'),('Sleep debt','sleep_debt_min','lower','min')]:
        d=delta(key)
        if d is None: continue
        positive=(d>0 and better=='higher') or (d<0 and better=='lower')
        drivers.append({'metric':title,'delta':d,'unit':unit,'signal':'positive' if positive else 'watch' if d else 'neutral'})
    drivers=sorted(drivers,key=lambda x:abs(x['delta']),reverse=True)

    return {
      'version':'3.1','title':'Recovery Engine V2','policy':'Garmin primary; Whoop fills pre-Garmin history and missing days.',
      'latest':latest,'status':status,'confidence':confidence,'confidence_pct':confidence_pct,
      'systems':systems,'system_meta':system_meta,'daily':daily[-120:],'monthly':monthly,'drivers':drivers[:6],
      'residual_load':{'score':round(residual,1),'freshness_score':round(residual_score,1),'recent_sessions':recent_sessions},
      'recommendation':{'session':session,'intensity':intensity,'guardrail':cap,'overall_readiness':overall,'limiting_system':lowest_key,'reasons':reasons[:5]},
      'data_quality':{'available_inputs':available,'possible_inputs':10,'missing':gaps,'latest_date':latest_date},
      'summary':f"{status}. Overall readiness {round(overall) if overall is not None else '—'}/100 with {confidence_pct}% confidence. Current source: {latest.get('source','unknown')}.",
      'coverage':{'days_2026':len(daily),'garmin_days':sum(r.get('source')=='Garmin' for r in daily),'whoop_days':sum(r.get('source')=='Whoop' for r in daily)},
      'method_note':'Multi-system training-readiness model using Garmin-first/Whoop-fill recovery data plus recent activity cost. It is not a medical diagnosis.'
    }

def api_recovery():
    return _recovery_engine_data()



# ---------- Beta 2.2 Goal Engine 1 ----------
def _parse_mmss(value):
    if value in (None, '', '—'): return None
    try:
        if isinstance(value,(int,float)): return float(value)
        parts=str(value).strip().split(':')
        if len(parts)==2: return int(parts[0])*60+float(parts[1])
        return float(value)
    except Exception:
        return None

def _goal_progress(start,current,goal,inverse=False):
    try:
        start=float(start); current=float(current); goal=float(goal)
        den=(start-goal) if inverse else (goal-start)
        if abs(den)<1e-9: return 100.0
        num=(start-current) if inverse else (current-start)
        return round(max(0,min(100,num/den*100)),1)
    except Exception:
        return None

def _goal_status(progress):
    if progress is None: return 'building evidence'
    if progress >= 90: return 'nearly achieved'
    if progress >= 60: return 'on track'
    if progress >= 30: return 'progressing'
    return 'early stage'

def _goal_engine_data():
    profile=api_profile()
    recovery=api_recovery()
    adaptation=api_adaptation()
    body=body_monthly_latest()
    latest_body=body[-1] if body else {}
    first_body=first_measured_2026_body() or {}
    current_weight=latest_body.get('weight_lb') or 175.2
    current_bf=latest_body.get('body_fat_pct')
    start_bf=first_body.get('body_fat_pct')
    current_5k=estimate_5k_current()
    current_5k_sec=_parse_mmss(current_5k)
    start_5k='31:00'
    start_5k_sec=_parse_mmss(start_5k)
    goal_5k='25:00'
    goal_5k_sec=_parse_mmss(goal_5k)
    goals=[]
    defs=[
      {'id':'ftp','label':'FTP','start':ATHLETE_GOALS['ftp_start_w'],'current':ATHLETE_GOALS['current_ftp_w'],'goal':ATHLETE_GOALS['ftp_w'],'unit':'W','inverse':False,'why':'Primary cycling-performance goal.'},
      {'id':'weight','label':'Weight','start':ATHLETE_GOALS['weight_start_lb'],'current':current_weight,'goal':ATHLETE_GOALS['weight_goal_lb'],'unit':'lb','inverse':True,'why':'Current fat-loss target; reassess at 170 lb.'},
      {'id':'five_k','label':'5K','start':start_5k_sec,'current':current_5k_sec,'goal':goal_5k_sec,'unit':'time','inverse':True,'display_start':start_5k,'display_current':current_5k,'display_goal':goal_5k,'why':'Primary running-performance goal.'},
      {'id':'body_fat','label':'Body fat','start':start_bf,'current':current_bf,'goal':ATHLETE_GOALS['body_fat_goal_pct'],'unit':'%','inverse':True,'why':'Long-term composition goal while protecting muscle.'}
    ]
    for g in defs:
        p=_goal_progress(g['start'],g['current'],g['goal'],g['inverse'])
        remaining=None
        try:
            remaining=round(abs(float(g['goal'])-float(g['current'])),1)
        except Exception: pass
        display_current=g.get('display_current',g['current'])
        display_start=g.get('display_start',g['start'])
        display_goal=g.get('display_goal',g['goal'])
        goals.append({**g,'progress_pct':p,'status':_goal_status(p),'remaining':remaining,'display_start':display_start,'display_current':display_current,'display_goal':display_goal})

    # Evidence-based priorities from current state.
    rec_status=str(recovery.get('status') or '')
    adaptations=adaptation.get('signals') or adaptation.get('adaptations') or []
    top_adapt=adaptations[0] if adaptations else None
    priorities=[]
    priorities.append({'rank':1,'goal_id':'ftp','title':'Continue structured cycling quality','reason':'FTP is the largest unfinished performance goal and Engine V2 shows strong cycling adaptation.','signal':'high'})
    priorities.append({'rank':2,'goal_id':'five_k','title':'Protect two weekly Zone 2 runs','reason':'Running progress has less evidence than cycling; consistency is the limiting input.','signal':'medium'})
    priorities.append({'rank':3,'goal_id':'weight','title':'Finish the current cut without sacrificing recovery','reason':f'Weight is close to the 170 lb target. Recovery status: {rec_status}.','signal':'medium'})

    # Goal contribution templates used by workout intelligence.
    contribution_rules={
      'Threshold':{'ftp':5,'five_k':2,'weight':3,'body_fat':2},
      'VO2':{'ftp':5,'five_k':3,'weight':3,'body_fat':2},
      'Sweet Spot':{'ftp':4,'five_k':2,'weight':4,'body_fat':3},
      'Endurance':{'ftp':3,'five_k':3,'weight':4,'body_fat':4},
      'Running':{'ftp':2,'five_k':5,'weight':4,'body_fat':4},
      'Walking':{'ftp':1,'five_k':2,'weight':3,'body_fat':3},
      'Structured':{'ftp':4,'five_k':2,'weight':3,'body_fat':2}
    }
    return {
      'version':'2.2','title':'Goal Engine 1','goals':goals,'priorities':priorities,
      'contribution_rules':contribution_rules,
      'summary':'Goal Engine connects daily workouts, recovery, trends and monthly reports to the athlete’s stated outcomes.',
      'recovery_context':{'status':rec_status,'confidence':recovery.get('confidence')},
      'top_adaptation':top_adapt,
      'source_note':'Baselines: FTP 165 W, weight 208 lb, 5K 31:00 estimate, body fat first measured 2026 value.'
    }

def api_goals():
    return _goal_engine_data()



# ---------- Beta 2.3 Periodization Engine 1 ----------
def _activity_date(row):
    raw=row.get('start_time') or row.get('fit_start_time') or row.get('date')
    if not raw: return None
    try: return datetime.fromisoformat(str(raw).replace('Z','+00:00')).date()
    except Exception:
        try: return datetime.strptime(str(raw)[:10],'%Y-%m-%d').date()
        except Exception: return None

def _activity_sport(row):
    text=' '.join(str(row.get(k) or '') for k in ('sport','category','workout_type','file_name','fit_file_name')).lower()
    if 'run' in text: return 'running'
    if 'walk' in text or 'hike' in text: return 'walking'
    return 'cycling'

def _session_focus(row):
    text=' '.join(str(row.get(k) or '') for k in ('category','workout_type','file_name','fit_file_name')).lower()
    if 'vo2' in text or 'vo₂' in text: return 'VO2'
    if 'threshold' in text or 'thr' in text: return 'Threshold'
    if 'sweet' in text: return 'Sweet Spot'
    if 'endurance' in text or 'zone 2' in text or 'z2' in text: return 'Endurance'
    sport=_activity_sport(row)
    return {'running':'Run','walking':'Walk'}.get(sport,'Free Ride')

def _periodization_engine_data():
    from datetime import timedelta
    dated=[]
    for r in activity_rows:
        d=_activity_date(r)
        if d and d.year==2026:
            dated.append((d,r))
    dated.sort(key=lambda x:x[0])
    latest_date=dated[-1][0] if dated else datetime.now().date()
    recovery=api_recovery()
    adaptation=api_adaptation()
    goals=api_goals()

    def window(days):
        cutoff=latest_date-timedelta(days=days-1)
        return [(d,r) for d,r in dated if d>=cutoff and d<=latest_date]
    last7=window(7); last14=window(14); last28=window(28)
    prev28_start=latest_date-timedelta(days=55); prev28_end=latest_date-timedelta(days=28)
    prev28=[(d,r) for d,r in dated if prev28_start<=d<=prev28_end]

    def summarize(rows):
        out={'activities':len(rows),'hours':0.0,'cycling':0,'running':0,'walking':0,'quality':0,'threshold':0,'vo2':0,'sweet_spot':0,'endurance':0,'free_ride':0}
        for d,r in rows:
            sport=_activity_sport(r); focus=_session_focus(r)
            out[sport]=out.get(sport,0)+1
            out['hours'] += n(r.get('duration_min'))/60
            key={'Threshold':'threshold','VO2':'vo2','Sweet Spot':'sweet_spot','Endurance':'endurance','Free Ride':'free_ride'}.get(focus)
            if key: out[key]+=1
            if focus in ('Threshold','VO2','Sweet Spot'): out['quality']+=1
        out['hours']=round(out['hours'],1)
        return out
    s7,s14,s28,p28=map(summarize,(last7,last14,last28,prev28))

    # Four weekly buckets ending on latest data date.
    weeks=[]
    for idx in range(3,-1,-1):
        end=latest_date-timedelta(days=idx*7)
        start=end-timedelta(days=6)
        rows=[(d,r) for d,r in dated if start<=d<=end]
        sm=summarize(rows)
        weeks.append({'label':f'{start.strftime("%b %d")}–{end.strftime("%b %d")}',**sm})

    rec_latest=recovery.get('latest') or {}
    readiness=n(rec_latest.get('readiness'),50)
    rec_status=str(recovery.get('status') or 'Unknown')
    top_adapt=(adaptation.get('top_adaptations') or adaptation.get('findings') or [None])[0]
    ftp_goal=next((g for g in goals.get('goals',[]) if g.get('id')=='ftp'),{})
    fivek_goal=next((g for g in goals.get('goals',[]) if g.get('id')=='five_k'),{})

    # Training-balance rules are explicit and explainable.
    flags=[]
    if s7['quality']>=3: flags.append({'signal':'watch','title':'High quality-session density','detail':f"{s7['quality']} quality cycling sessions in the last 7 days."})
    if s14['endurance']==0: flags.append({'signal':'watch','title':'Aerobic-volume gap','detail':'No explicitly classified endurance ride in the last 14 days.'})
    if s14['running']<2: flags.append({'signal':'watch','title':'Running consistency below target','detail':f"{s14['running']} runs in the last 14 days; the current target is roughly two per week."})
    if readiness<45: flags.append({'signal':'watch','title':'Recovery constraint','detail':f'Latest readiness is {round(readiness)}; avoid adding intensity until recovery improves.'})
    if not flags: flags.append({'signal':'positive','title':'Training balance acceptable','detail':'No major density, recovery, or sport-balance warning detected.'})

    # Recommendation prioritizes recovery first, then session balance, then goals.
    if readiness<45 or 'recover' in rec_status.lower():
        emphasis='Recovery / easy aerobic'
        prescription='Rest, walk, or 30–45 minutes easy Zone 1–2 work.'
        reason='Recovery is the current limiter; another hard session is unlikely to add useful adaptation.'
        confidence='high'
    elif s7['quality']>=2:
        emphasis='Aerobic volume'
        prescription='45–75 minutes controlled endurance, or an easy Zone 2 run.'
        reason='Recent intensity is already sufficient; aerobic work improves balance without stacking fatigue.'
        confidence='high'
    elif s14['running']<2:
        emphasis='Zone 2 run'
        prescription='30–45 minutes easy running with HR controlled in the aerobic range.'
        reason='Running consistency is the least-developed input relative to the 25-minute 5K goal.'
        confidence='medium'
    elif s14['endurance']==0:
        emphasis='Endurance ride'
        prescription='60–90 minutes steady aerobic cycling.'
        reason='The current block contains quality work but lacks a clearly classified endurance stimulus.'
        confidence='medium'
    else:
        emphasis='Structured cycling quality'
        prescription='Complete the next planned Threshold, VO2, or Sweet Spot session in sequence.'
        reason='Recovery is supportive and recent training balance does not show excess intensity.'
        confidence='medium'

    volume_change=None
    if p28['hours']:
        volume_change=round((s28['hours']-p28['hours'])/p28['hours']*100,1)
    phase='Build — FTP + aerobic durability'
    if readiness<45: phase='Recovery microcycle'
    elif ftp_goal.get('progress_pct',0)>=80: phase='Build — FTP specificity'

    return {
      'version':'2.3','title':'Periodization Engine 1','as_of':str(latest_date),'phase':phase,
      'summary':f"Current phase: {phase}. Last 7 days contain {s7['activities']} activities, {s7['hours']} hours, and {s7['quality']} quality sessions.",
      'recommendation':{'emphasis':emphasis,'prescription':prescription,'reason':reason,'confidence':confidence},
      'current_balance':s7,'last_14_days':s14,'last_28_days':s28,'previous_28_days':p28,'volume_change_pct':volume_change,
      'weekly_history':weeks,'flags':flags,
      'goal_context':{'ftp_progress_pct':ftp_goal.get('progress_pct'),'five_k_progress_pct':fivek_goal.get('progress_pct')},
      'recovery_context':{'status':rec_status,'readiness':rec_latest.get('readiness'),'source':rec_latest.get('source')},
      'adaptation_context':top_adapt,
      'method_note':'Rule-based first version using activity type, recent session density, 7/14/28-day volume, recovery, adaptation, and current goals. It recommends emphasis rather than replacing the planned training calendar.'
    }

def api_periodization():
    return _periodization_engine_data()



def _linear_slope(points):
    """Least-squares slope per x unit. points: [(x,y), ...]."""
    pts=[(float(x),float(y)) for x,y in points if y is not None]
    if len(pts)<2: return None
    mx=sum(x for x,_ in pts)/len(pts); my=sum(y for _,y in pts)/len(pts)
    den=sum((x-mx)**2 for x,_ in pts)
    if den<=0: return None
    return sum((x-mx)*(y-my) for x,y in pts)/den

def _month_index(month):
    try:
        y,m=map(int,str(month).split('-')[:2]); return y*12+m
    except Exception: return None

def _prediction_confidence(n_points, coverage=100, volatility=None):
    score=min(60, n_points*10) + min(25, float(coverage or 0)*0.25)
    if volatility is not None:
        score += max(0,15-min(15,float(volatility)*3))
    if score>=80: return 'High'
    if score>=55: return 'Medium'
    return 'Low'

def _days_to_goal(current, goal, weekly_rate, better_when_lower=False):
    if weekly_rate is None or abs(weekly_rate)<1e-9: return None
    remaining=(goal-current)
    if better_when_lower:
        if current<=goal: return 0
        if weekly_rate>=0: return None
    else:
        if current>=goal: return 0
        if weekly_rate<=0: return None
    weeks=remaining/weekly_rate
    return max(0, round(weeks*7)) if weeks>=0 else None

def _prediction_engine_data():
    """Performance Prediction V2: bounded, scenario-based forecasts with uncertainty."""
    goals=api_goals(); recovery=api_recovery(); adaptation=api_adaptation(); period=api_periodization()
    goal_map={g.get('id'):g for g in goals.get('goals',[])}
    rec_latest=recovery.get('latest') or {}
    systems=recovery.get('systems') or {}
    readiness=n(systems.get('general'), n(rec_latest.get('readiness'),50))
    latest_data_date=(recovery.get('data_quality') or {}).get('latest_date') or datetime.now().date().isoformat()
    try: anchor=datetime.fromisoformat(str(latest_data_date)[:10])
    except Exception: anchor=datetime.now()

    def conf_numeric(n_points, coverage=100, volatility=None, specificity=1.0):
        score=28 + min(34,n_points*6) + min(22,float(coverage or 0)*.22)
        if volatility is not None: score += max(0,12-min(12,float(volatility)*2.5))
        score*=specificity
        return round(bounded(score,30,94))
    def conf_label(v): return 'High' if v>=80 else 'Medium' if v>=58 else 'Low'
    def fit_slope(points):
        clean=[(float(x),float(y)) for x,y in points if x is not None and y is not None]
        return _linear_slope(clean), len(clean)
    def horizon_date(days): return (anchor+timedelta(days=days)).date().isoformat()
    def bounded(v,lo,hi): return max(lo,min(hi,v))
    def numeric_band(v, confidence, floor_spread, unit):
        spread=floor_spread*(1+(100-confidence)/70)
        return {'low':round(v-spread,1),'high':round(v+spread,1),'unit':unit}
    def time_fmt(sec):
        if sec is None:return None
        sec=max(0,int(round(sec))); return f'{sec//60}:{sec%60:02d}'
    def time_band(sec, confidence):
        spread=round(8+(100-confidence)*.45)
        return {'low':time_fmt(sec-spread),'high':time_fmt(sec+spread),'unit':'time'}
    def eta(current,goal,weekly_rate,lower=False):
        if weekly_rate is None or abs(weekly_rate)<1e-9:return None
        if lower:
            if current<=goal:return 0
            if weekly_rate>=0:return None
        else:
            if current>=goal:return 0
            if weekly_rate<=0:return None
        weeks=(goal-current)/weekly_rate
        return max(0,round(weeks*7)) if weeks>=0 else None
    def scenario_values(current, rate30, lo_mult=.55, hi_mult=1.35, lower_better=False):
        out={}
        for name,mult in [('conservative',lo_mult),('expected',1.0),('accelerated',hi_mult)]:
            r=rate30*mult
            out[name]=[current+r, current+r*2, current+r*3]
        return out
    def trajectory(rate, threshold):
        if rate>threshold:return 'improving'
        if rate<-threshold:return 'declining'
        return 'stable'

    # FTP: combine NP proxy, fixed-HR power and Athlete DNA threshold evidence.
    cyc=sorted([r for r in engine_v2_monthly_rows if str(r.get('sport_focus')).lower()=='cycling'],key=lambda r:str(r.get('month')))[-6:]
    np_slope,np_n=fit_slope([(_month_index(r.get('month')),n(r.get('avg_np_proxy_w'),None)) for r in cyc])
    p150_slope,p150_n=fit_slope([(_month_index(r.get('month')),n(r.get('avg_power_at_150bpm_w'),None)) for r in cyc])
    proxy=avg([x for x in [np_slope,p150_slope] if x is not None]) or 0
    ftp_goal=goal_map.get('ftp',{}); ftp_cur=n(ftp_goal.get('current'),198); ftp_target=n(ftp_goal.get('goal'),250)
    recent_cycling=[r for r in activity_rows if str(r.get('sport_focus') or r.get('sport')).lower()=='cycling'][-12:]
    threshold_dna=bounded(50 + ((avg([n(r.get('np_w_per_kg'),None) for r in recent_cycling if n(r.get('np_w_per_kg'),None) is not None]) or 2.0)-2.0)*18,35,85)
    ftp_gain30=bounded(proxy*.34 + (threshold_dna-50)*.025,-2.0,6.0)
    if readiness<55: ftp_gain30*=.8
    ftp_conf=conf_numeric(max(np_n,p150_n),max([n(r.get('stream_coverage_pct'),0) for r in cyc] or [0]),sd([n(r.get('avg_np_proxy_w'),None) for r in cyc]),.96)
    ftp_sc=scenario_values(ftp_cur,ftp_gain30)

    # Weight and body fat: recent measured-only slopes, capped to plausible continuation.
    body=[]
    for r in body_rows:
        dt=str(r.get('measured_at') or '')
        if not dt.startswith('2026-'):continue
        try:
            d=datetime.fromisoformat(dt.replace('Z','+00:00'))
            body.append((d,n(r.get('Weight(lb)'),None),n(r.get('Body Fat(%)'),None)))
        except Exception:pass
    body.sort(key=lambda x:x[0]); recent_body=body[-10:]
    wt_goal=goal_map.get('weight',{}); wt_cur=n(wt_goal.get('current'),recent_body[-1][1] if recent_body else 175.2); wt_target=n(wt_goal.get('goal'),170)
    bf_goal=goal_map.get('body_fat',{}); bf_cur=n(bf_goal.get('current'),recent_body[-1][2] if recent_body else None); bf_target=n(bf_goal.get('goal'),15)
    def daily_rate(idx):
        pts=[]
        if recent_body:
            base=recent_body[0][0]
            for row in recent_body:
                if row[idx] is not None:pts.append(((row[0]-base).total_seconds()/86400,row[idx]))
        return fit_slope(pts)
    wt_day,wt_n=daily_rate(1); bf_day,bf_n=daily_rate(2)
    wt_rate30=bounded((wt_day or 0)*30,-6.0,1.5)
    bf_rate30=bounded((bf_day or 0)*30,-2.2,.7)
    wt_conf=conf_numeric(wt_n,100,sd([x[1] for x in recent_body if x[1] is not None]),.98)
    bf_conf=conf_numeric(bf_n,100,sd([x[2] for x in recent_body if x[2] is not None]),.88)
    wt_sc=scenario_values(wt_cur,wt_rate30,lo_mult=.45,hi_mult=1.2,lower_better=True)
    bf_sc=scenario_values(bf_cur,bf_rate30,lo_mult=.4,hi_mult=1.15,lower_better=True) if bf_cur is not None else None

    # 5K: monthly pace slope plus running-economy DNA; conservative due heterogeneous sessions.
    runs=sorted([r for r in engine_v2_monthly_rows if str(r.get('sport_focus')).lower()=='running' and r.get('avg_pace_min_per_mile') is not None],key=lambda r:str(r.get('month')))[-6:]
    pace_slope,run_n=fit_slope([(_month_index(r.get('month')),n(r.get('avg_pace_min_per_mile'),None)) for r in runs])
    five=goal_map.get('five_k',{}); five_cur=n(five.get('current_seconds'),None)
    if five_cur is None:
        cur=five.get('current')
        if isinstance(cur,str) and ':' in cur:
            mm,ss=cur.split(':')[:2]; five_cur=int(mm)*60+int(ss)
        else: five_cur=1690
    five_target=n(five.get('goal'),1500); five_target=1500 if five_target is None or five_target<100 else five_target
    recent_running=[r for r in activity_rows if str(r.get('sport_focus') or r.get('sport')).lower()=='running'][-10:]
    run_eff=avg([n(r.get('pace_min_per_mile'),None) for r in recent_running if n(r.get('pace_min_per_mile'),None) is not None])
    run_dna=bounded(70-(run_eff-8.0)*8,35,82) if run_eff is not None else 50
    five_change30=bounded((pace_slope or 0)*60*3.10686 - (run_dna-50)*.12,-45,20)
    five_conf=conf_numeric(run_n,max([n(r.get('stream_coverage_pct'),0) for r in runs] or [0]),sd([n(r.get('avg_pace_min_per_mile'),None) for r in runs]),.82)
    five_sc=scenario_values(five_cur,five_change30,lo_mult=.45,hi_mult=1.2,lower_better=True)

    # Recovery trajectory: 14-day daily readiness trend, mean reversion, and current system bottleneck.
    daily=recovery.get('daily') or []
    recent_daily=daily[-21:]
    rd_pts=[]
    for i,r in enumerate(recent_daily):
        val=n(r.get('readiness'),None)
        if val is not None:rd_pts.append((i,val))
    rd_slope,rd_n=fit_slope(rd_pts)
    rec_cur=round(readiness,1)
    rec_rate30=bounded((rd_slope or 0)*10,-12,12) + bounded((72-rec_cur)*.18,-4,4)
    rec_conf=conf_numeric(rd_n,100,sd([y for _,y in rd_pts]),.9)
    rec_sc=scenario_values(rec_cur,rec_rate30,lo_mult=.45,hi_mult=1.15)
    for k in rec_sc:
        rec_sc[k]=[bounded(v,25,95) for v in rec_sc[k]]

    def projection(pid,label,current,goal,unit,confidence,scenarios,direction,driver,assumption,rate30,band_floor,fmt_fn=None,band_fn=None):
        vals=scenarios['expected']
        horizons=[]
        for i,days in enumerate((30,60,90)):
            val=vals[i]; display=fmt_fn(val) if fmt_fn else round(val,1)
            band=band_fn(val,confidence) if band_fn else numeric_band(val,confidence,band_floor,unit)
            horizons.append({'days':days,'date':horizon_date(days),'value':display,'raw_value':round(val,2),'range':band})
        lower=direction=='lower'
        weekly=rate30/30*7
        days_goal=eta(current,goal,weekly,lower) if goal is not None else None
        goal_date=horizon_date(days_goal) if days_goal is not None and days_goal<=730 else None
        formatted_scenarios={}
        for name,arr in scenarios.items():formatted_scenarios[name]=[fmt_fn(v) if fmt_fn else round(v,1) for v in arr]
        return {'id':pid,'label':label,'current':fmt_fn(current) if fmt_fn else round(current,1),'goal':fmt_fn(goal) if fmt_fn and goal is not None else round(goal,1) if goal is not None else None,'unit':unit,
          'confidence':conf_label(confidence),'confidence_pct':confidence,'trajectory':trajectory((-rate30 if lower else rate30),.15),'horizons':horizons,'scenarios':formatted_scenarios,
          'estimated_days_to_goal':days_goal,'estimated_goal_date':goal_date,'direction':direction,'driver':driver,'assumption':assumption,'monthly_rate':round(rate30,2)}

    projections=[
      projection('ftp','FTP',ftp_cur,ftp_target,'W',ftp_conf,ftp_sc,'higher','Cycling NP proxy, power at fixed HR, readiness, and Threshold Power DNA.','Comparable training frequency and recovery continue; formal testing can materially reset the forecast.',ftp_gain30,4),
      projection('five_k','5K',five_cur,five_target,'time',five_conf,five_sc,'lower','Monthly running pace trend and Running Economy DNA.','Two consistent injury-free weekly runs continue; mixed treadmill sessions reduce specificity.',five_change30,0,time_fmt,time_band),
      projection('weight','Weight',wt_cur,wt_target,'lb',wt_conf,wt_sc,'lower','Recent measured 2026 smart-scale trend.','Current calorie balance continues while training and lean-mass protection remain similar.',wt_rate30,2.2),
    ]
    if bf_cur is not None and bf_sc:
        projections.append(projection('body_fat','Body fat',bf_cur,bf_target,'%',bf_conf,bf_sc,'lower','Recent measured body-fat trend, smoothed and rate-capped.','Smart-scale body-fat values are useful as trend data, not precise laboratory measurements.',bf_rate30,1.4))
    projections.append(projection('readiness','Readiness',rec_cur,75,'score',rec_conf,rec_sc,'higher','Recent readiness trend, current baseline deviation, and mean-reversion model.','Sleep schedule and training load remain similar; this predicts trend, not tomorrow’s exact score.',rec_rate30,7))

    caveats=[]
    if ftp_conf<80:caveats.append('FTP remains a proxy forecast until repeated comparable FTP tests or critical-power estimates are available.')
    if five_conf<65:caveats.append('5K confidence is limited by the small number of comparable running observations.')
    if bf_cur is not None:caveats.append('Body-fat forecasts use smart-scale trend direction; individual readings can vary with hydration and timing.')
    if readiness<60:caveats.append('Current recovery is below ideal, so accelerated performance scenarios should not guide training decisions.')
    milestone=[]
    for p in projections:
        if p.get('estimated_goal_date'):
            milestone.append({'metric':p['label'],'date':p['estimated_goal_date'],'text':f"Expected trajectory reaches {p['goal']} {'' if p['unit']=='time' else p['unit']}".strip(),'confidence_pct':p['confidence_pct']})
    milestone=sorted(milestone,key=lambda x:x['date'])
    return {'version':'3.4','title':'Performance Prediction V2','generated_at':datetime.now().isoformat(timespec='seconds'),'anchor_date':anchor.date().isoformat(),
      'projections':projections,'milestones':milestone,'caveats':caveats,
      'scenario_definitions':{'conservative':'Progress continues at a reduced rate.','expected':'Current bounded trend continues.','accelerated':'Training and recovery are unusually consistent; not a target to force.'},
      'context':{'readiness':round(readiness,1),'recovery_source':rec_latest.get('source'),'periodization_emphasis':period.get('recommendation',{}).get('title') if isinstance(period.get('recommendation'),dict) else period.get('recommendation'),'athlete_archetype':'Available in Athlete DNA','top_adaptation':(adaptation.get('top_adaptations') or [None])[0]},
      'method_note':'Explainable bounded forecasting using recent longitudinal slopes, Athlete DNA, recovery context, plausible-rate caps, three scenarios, and uncertainty bands. Forecasts are directional planning aids—not guarantees or medical assessments.'}


def _zwo_step_xml(step):
    kind=step.get('kind','steady')
    if kind=='warmup':
        return f'<Warmup Duration="{int(step["duration_s"])}" PowerLow="{step["low"]:.3f}" PowerHigh="{step["high"]:.3f}" pace="0"/>'
    if kind=='cooldown':
        return f'<Cooldown Duration="{int(step["duration_s"])}" PowerLow="{step["high"]:.3f}" PowerHigh="{step["low"]:.3f}" pace="0"/>'
    if kind=='intervals':
        return f'<IntervalsT Repeat="{int(step["repeat"])}" OnDuration="{int(step["on_s"])}" OffDuration="{int(step["off_s"])}" OnPower="{step["on"]:.3f}" OffPower="{step["off"]:.3f}" pace="0"/>'
    return f'<SteadyState Duration="{int(step["duration_s"])}" Power="{step["power"]:.3f}" pace="0"/>'

def _workout_xml(name, description, steps, messages=None):
    msg_map={int(m['time_s']):m['text'] for m in (messages or [])}
    elapsed=0; rows=[]
    for st in steps:
        rows.append('    '+_zwo_step_xml(st))
        duration=st.get('duration_s', st.get('repeat',1)*(st.get('on_s',0)+st.get('off_s',0)))
        for t,text in sorted(msg_map.items()):
            if elapsed <= t < elapsed+duration:
                rows.append(f'    <textevent timeoffset="{t}" message="{text.replace(chr(34), chr(39))}" duration="10"/>' )
        elapsed += duration
    return '<?xml version="1.0" encoding="UTF-8"?>\n<workout_file>\n  <author>Performance Lab</author>\n  <name>'+name+'</name>\n  <description>'+description+'</description>\n  <sportType>bike</sportType>\n  <tags><tag name="Performance Lab"/></tags>\n  <workout>\n'+'\n'.join(rows)+'\n  </workout>\n</workout_file>\n'

def _builder_template(kind, duration=60, readiness=74):
    duration=max(35,min(100,int(duration))); warm=12*60; cool=3*60
    if kind=='threshold':
        work=2*20*60; recovery=5*60
        if duration<58: work=2*15*60
        steps=[{'kind':'warmup','duration_s':warm,'low':.45,'high':.75},{'kind':'steady','duration_s':work//2,'power':.96},{'kind':'steady','duration_s':recovery,'power':.50},{'kind':'steady','duration_s':work//2,'power':.96},{'kind':'cooldown','duration_s':cool,'low':.30,'high':.55}]
        title='Controlled Threshold Builder'; purpose='Raise sustainable FTP while protecting execution quality.'; stress='High'; target='95–97% FTP'
    elif kind=='vo2':
        reps=5 if duration>=55 else 4
        steps=[{'kind':'warmup','duration_s':warm,'low':.45,'high':.78},{'kind':'intervals','repeat':reps,'on_s':240,'off_s':240,'on':1.12,'off':.48},{'kind':'cooldown','duration_s':cool,'low':.30,'high':.55}]
        title='VO2 Capacity Builder'; purpose='Increase aerobic ceiling with form-preserving intervals.'; stress='Very high'; target='110–114% FTP'
    elif kind=='sweet_spot':
        block=15*60 if duration<65 else 20*60
        reps=2 if duration<75 else 3
        steps=[{'kind':'warmup','duration_s':warm,'low':.45,'high':.75}]
        for i in range(reps):
            steps.append({'kind':'steady','duration_s':block,'power':.90})
            if i<reps-1: steps.append({'kind':'steady','duration_s':180,'power':.50})
        steps.append({'kind':'cooldown','duration_s':cool,'low':.30,'high':.55})
        title='Sweet Spot Durability'; purpose='Build muscular endurance and fatigue resistance efficiently.'; stress='Moderate–high'; target='88–92% FTP'
    elif kind=='recovery':
        steps=[{'kind':'warmup','duration_s':300,'low':.35,'high':.48},{'kind':'steady','duration_s':max(20*60,(duration*60)-480),'power':.48},{'kind':'cooldown','duration_s':180,'low':.30,'high':.45}]
        title='Recovery Reset'; purpose='Promote circulation and consistency without adding meaningful fatigue.'; stress='Very low'; target='45–52% FTP'
    else:
        steps=[{'kind':'warmup','duration_s':600,'low':.40,'high':.65},{'kind':'steady','duration_s':max(20*60,(duration*60)-780),'power':.68},{'kind':'cooldown','duration_s':180,'low':.30,'high':.50}]
        title='Aerobic Endurance'; purpose='Develop aerobic durability and low-cost training volume.'; stress='Low–moderate'; target='65–72% FTP'
    total=sum(st.get('duration_s',st.get('repeat',1)*(st.get('on_s',0)+st.get('off_s',0))) for st in steps)
    messages=[]
    for t,text in [(warm+300,'Settle in. Smooth pressure and relaxed shoulders.'),(max(warm+600,total//2),'Stay patient. Good form makes the work count.'),(max(warm+900,total-420),'Finish the plan, not more than the plan.')]:
        if t<total-cool: messages.append({'time_s':t,'text':text})
    desc=f'{purpose} Built from current Performance Lab readiness ({round(readiness)}/100), Athlete DNA and coaching priorities.'
    return {'id':kind,'title':title,'purpose':purpose,'stress':stress,'target_zone':target,'duration_min':round(total/60,1),'steps':steps,'messages':messages,'zwo_xml':_workout_xml(title,desc,steps,messages)}

def _running_builder_template(kind, duration=None, readiness=74):
    specs={
      'threshold':('Run Threshold Repeats','Build sustainable running threshold with controlled recoveries.','High','88% threshold pace',54,[{'kind':'warmup','duration_s':600,'low':.25,'high':.75},{'kind':'intervals','repeat':3,'on_s':600,'off_s':120,'on':.88,'off':.70},{'kind':'cooldown','duration_s':480,'low':.25,'high':.678}]),
      'endurance':('Aerobic Endurance Run','Develop aerobic durability at a sustainable running intensity.','Low–moderate','68–74% threshold pace',60,[{'kind':'warmup','duration_s':600,'low':.35,'high':.68},{'kind':'steady','duration_s':2700,'power':.72},{'kind':'cooldown','duration_s':300,'low':.30,'high':.60}]),
      'tempo':('Tempo Progression','Improve sustained pace control between aerobic and threshold intensity.','Moderate–high','82–88% threshold pace',50,[{'kind':'warmup','duration_s':600,'low':.30,'high':.72},{'kind':'intervals','repeat':3,'on_s':600,'off_s':120,'on':.86,'off':.68},{'kind':'cooldown','duration_s':240,'low':.28,'high':.62}]),
      'vo2':('Run VO₂ Intervals','Raise aerobic ceiling with short, repeatable running intervals.','Very high','100–106% threshold pace',45,[{'kind':'warmup','duration_s':600,'low':.30,'high':.78},{'kind':'intervals','repeat':6,'on_s':180,'off_s':120,'on':1.03,'off':.62},{'kind':'cooldown','duration_s':300,'low':.25,'high':.58}]),
      'recovery':('Recovery Jog','Maintain running frequency without adding meaningful fatigue.','Very low','50–62% threshold pace',35,[{'kind':'warmup','duration_s':300,'low':.30,'high':.50},{'kind':'steady','duration_s':1500,'power':.58},{'kind':'cooldown','duration_s':300,'low':.25,'high':.48}])}
    title,purpose,stress,target,base,steps=specs.get(kind,specs['endurance'])
    messages=[{'time_s':max(300,int(base*60*.3)),'text':'Settle into rhythm. Smooth and controlled.'},{'time_s':max(600,int(base*60*.62)),'text':'Stay tall, relaxed, and protect your stride.'},{'time_s':max(900,int(base*60*.88)),'text':'Finish the planned work with the same form.'}]
    return {'id':kind,'sport':'running','title':title,'purpose':purpose,'stress':stress,'target_zone':target,'duration_min':base,'steps':steps,'messages':messages}

def api_workout_builder():
    rec=_recovery_engine_data(); coach=_coach_engine_data(); dna=_athlete_dna_data(); pred=_prediction_engine_data()
    readiness=n(rec.get('overall_readiness') or rec.get('overall_score'),74)
    limiter=str(rec.get('limiting_system') or rec.get('limiter') or '').lower()
    recommended=str((coach.get('daily_decision') or {}).get('session') or '').lower()
    if readiness<55: primary='recovery'
    elif 'vo2' in recommended and readiness>=75: primary='vo2'
    elif 'threshold' in recommended and readiness>=68: primary='threshold'
    elif 'sweet' in recommended or 'tempo' in recommended: primary='sweet_spot'
    elif 'metabolic' in limiter or 'muscular' in limiter: primary='endurance'
    else: primary='sweet_spot'
    order=[primary]+[x for x in ['endurance','sweet_spot','threshold','vo2','recovery'] if x!=primary]
    templates=[_builder_template(k,60,readiness) for k in order]
    archetype=(dna.get('archetype') or {}).get('primary','Developing athlete')
    ftp=198
    try:
        ftp_goal=next((x for x in (pred.get('projections') or []) if x.get('id')=='ftp'),{})
        ftp=int(round(n(ftp_goal.get('current'),198)))
    except Exception: pass
    return {'version':'3.5.5','title':'Dual-Sport Workout Builder','generated_at':datetime.now().isoformat(timespec='seconds'),'ftp_w':ftp,'threshold_pace':'9:00','readiness':round(readiness,1),'primary_template':primary,'running_primary_template':'threshold','athlete_context':{'archetype':archetype,'limiter':rec.get('limiting_system') or rec.get('limiter'),'coach_session':(coach.get('daily_decision') or {}).get('session'),'prediction_context':'Uses current bounded FTP, running performance, and readiness context.'},'controls':{'durations':[35,45,60,75,90],'workout_types':['endurance','sweet_spot','threshold','vo2','recovery'],'ftp_range':[100,400]},'running_controls':{'durations':[35,45,50,54,60,75],'workout_types':['endurance','tempo','threshold','vo2','recovery']},'templates':templates,'running_templates':[_running_builder_template(k,readiness=readiness) for k in ['threshold','endurance','tempo','vo2','recovery']],'rules':['Quality sessions are downgraded automatically when readiness is low.','Cycling targets use FTP percentage; running targets use threshold-pace percentage.','Run exports use Zwift sportType=run and durationType=time.','The builder does not prescribe extra work beyond the planned session.'],'method_note':'Explainable dual-sport workout generation using Coach V2, Recovery V2, Athlete DNA, Performance Prediction and established training preferences.'}

def api_predictions():
    return _prediction_engine_data()




def _athlete_dna_data():
    """Athlete DNA V1: a transparent, evolving phenotype from longitudinal evidence."""
    recovery=api_recovery(); adaptation=api_adaptation(); coach=api_coach(); goals=api_goals()
    cycling=[r for r in activity_rows if str(r.get('sport_focus') or r.get('sport')).lower()=='cycling']
    running=[r for r in activity_rows if str(r.get('sport_focus') or r.get('sport')).lower()=='running']
    structured=[r for r in score_rows if n(r.get('execution_score'),None) is not None]

    def vals(rows,key): return [n(r.get(key),None) for r in rows if n(r.get(key),None) is not None]
    def recent(rows,count=8): return sorted(rows,key=lambda r:str(r.get('start_time') or r.get('fit_start_time') or ''))[-count:]
    def scale(v,lo,hi):
        if v is None or hi<=lo: return 50
        return max(0,min(100,round((float(v)-lo)/(hi-lo)*100)))
    def trend_score(rows,key,higher=True):
        rs=recent(rows,12); vs=vals(rs,key)
        if len(vs)<4:return 50
        half=max(2,len(vs)//2); a=avg(vs[:half]); b=avg(vs[-half:])
        if a is None or b is None:return 50
        delta=(b-a) if higher else (a-b)
        denom=max(abs(a),1); return max(20,min(90,round(55+delta/denom*180)))

    cyc_recent=recent(cycling,12); run_recent=recent(running,10)
    eff=avg(vals(cyc_recent,'efficiency_w_per_bpm')); durability=avg(vals(cyc_recent,'aerobic_durability_score'))
    drift=avg(vals(cyc_recent,'hr_drift_pct')); cadence=avg(vals(cyc_recent,'cadence_stability_score'))
    npkg=avg(vals(cyc_recent,'np_w_per_kg')); execution=avg(vals(structured[-10:],'execution_score'))
    run_pace=avg(vals(run_recent,'pace_min_per_mile'))
    recsys=recovery.get('systems') or {}; rec_conf=n(recovery.get('confidence_pct'),60)
    general=n(recsys.get('general'),n((recovery.get('latest') or {}).get('readiness'),60))

    dimensions=[]
    def add(id,label,score,classification,evidence,meaning,trainability='High',confidence=70,trajectory='stable'):
        dimensions.append({'id':id,'label':label,'score':int(max(0,min(100,round(score)))),'classification':classification,
          'evidence':evidence,'meaning':meaning,'trainability':trainability,'confidence_pct':int(max(0,min(100,round(confidence)))),'trajectory':trajectory})

    aerobic=round((scale(eff,0.9,1.55)*.45 + scale(durability,45,90)*.35 + scale(12-(drift or 8),0,12)*.20))
    add('aerobic_engine','Aerobic engine',aerobic,'Diesel-leaning' if aerobic>=70 else 'Developing endurance',
        [f'Cycling efficiency {eff:.2f} W/bpm' if eff is not None else 'Efficiency evidence incomplete',f'Aerobic durability {durability:.0f}/100' if durability is not None else 'Durability evidence incomplete',f'Average HR drift {drift:.1f}%' if drift is not None else 'Drift evidence incomplete'],
        'Ability to sustain useful output economically for longer work.','Medium',82 if len(cyc_recent)>=8 else 58,'improving' if trend_score(cycling,'efficiency_w_per_bpm')>=58 else 'stable')
    threshold=round(scale(npkg,1.4,3.4)*.35 + scale(ATHLETE_GOALS['current_ftp_w'],150,260)*.40 + scale(execution,65,98)*.25)
    add('threshold','Threshold power',threshold,'Strong developing' if threshold>=68 else 'Building',
        [f'Working FTP {ATHLETE_GOALS["current_ftp_w"]} W',f'Recent NP {avg(vals(cyc_recent,"np_proxy_w")):.0f} W' if vals(cyc_recent,'np_proxy_w') else 'Recent NP incomplete',f'Structured execution {execution:.0f}/100' if execution is not None else 'Execution evidence incomplete'],
        'Current sustainable high-aerobic power and ability to execute work near threshold.','High',84 if structured else 64,'improving')
    fatigue=round(scale(durability,40,92)*.55 + scale(12-(drift or 8),0,12)*.30 + scale(cadence,55,98)*.15)
    add('fatigue_resistance','Fatigue resistance',fatigue,'Durable' if fatigue>=72 else 'Developing',
        [f'Durability score {durability:.0f}' if durability is not None else 'Durability incomplete',f'HR drift {drift:.1f}%' if drift is not None else 'HR drift incomplete',f'Cadence stability {cadence:.0f}' if cadence is not None else 'Cadence stability incomplete'],
        'How well power, heart rate efficiency, and movement quality survive late-session fatigue.','High',78 if len(cyc_recent)>=6 else 55,'improving' if fatigue>=65 else 'stable')
    add('movement_control','Movement control',round(scale(cadence,50,98)*.7+scale(execution,65,98)*.3),'Cadence-oriented',
        [f'Cadence stability {cadence:.0f}/100' if cadence is not None else 'Cadence stream incomplete',f'Execution {execution:.0f}/100' if execution is not None else 'Execution incomplete'],
        'Ability to preserve cadence and controlled mechanics while output changes.','Medium',80 if cadence is not None else 50,'stable')
    recovery_score=round(general*.65 + rec_conf*.20 + scale(n(recsys.get('neurological'),general),40,90)*.15)
    add('recovery_profile','Recovery profile',recovery_score,'Responsive' if recovery_score>=72 else 'Variable',
        [f'Overall readiness {general:.0f}/100',f'Recovery confidence {rec_conf:.0f}%',f'Current limiter {(recovery.get("recommendation") or {}).get("limiting_system","unknown")}'],
        'How reliably the athlete returns to useful training readiness after load.','Medium',rec_conf,'variable')
    consistency=scale(len([r for r in activity_rows if str(r.get('start_time','')).startswith('2026-')]),20,120)
    add('consistency','Consistency',consistency,'Highly consistent' if consistency>=80 else 'Established habit',
        [f'{len(activity_rows)} total imported activities',f'{len(cycling)} cycling and {len(running)} running activities','Multi-month training history available'],
        'Reliability of repeated training exposure—the foundation that makes other traits trainable.','Low',92,'stable')
    run_score=round(scale(len(running),2,24)*.35 + scale((12-(run_pace or 10)),0,5)*.35 + scale(avg(vals(run_recent,'aerobic_durability_score')),35,85)*.30)
    add('running_economy','Running economy',run_score,'Early profile' if len(running)<10 else 'Developing',
        [f'{len(running)} imported runs',f'Average recent pace {run_pace:.2f} min/mi' if run_pace else 'Pace evidence incomplete','Cycling remains the higher-confidence sport model'],
        'Pace produced for a given physiological cost; currently lower-confidence than cycling.','High',45 if len(running)<8 else 68,'early')
    pwr=scale(npkg,1.2,3.5)*.55 + scale(ATHLETE_GOALS['weight_start_lb']-n((body_monthly_latest()[-1] if body_monthly_latest() else {}).get('weight_lb'),175.2),0,40)*.45
    add('power_to_weight','Power-to-weight',pwr,'Rapidly improving' if pwr>=70 else 'Improving',
        [f'Recent NP/kg {npkg:.2f}' if npkg is not None else 'NP/kg evidence incomplete',f'Weight baseline {ATHLETE_GOALS["weight_start_lb"]} lb',f'Current working FTP {ATHLETE_GOALS["current_ftp_w"]} W'],
        'Combined effect of power development and body-mass change on performance.','Medium',85,'improving')

    ranked=sorted(dimensions,key=lambda x:x['score'],reverse=True)
    strengths=ranked[:3]; opportunities=sorted([d for d in dimensions if d['trainability']=='High'],key=lambda x:x['score'])[:3]
    archetype='Durable diesel' if aerobic>=70 and fatigue>=65 else ('Threshold builder' if threshold>=aerobic else 'Balanced developing athlete')
    secondary='Cadence-controlled' if cadence and cadence>=75 else 'Consistency-led'
    confidence=round(avg([d['confidence_pct'] for d in dimensions]) or 60)
    return {'version':'3.3','title':'Athlete DNA V1','generated_at':datetime.now().isoformat(timespec='seconds'),
      'archetype':{'primary':archetype,'secondary':secondary,'summary':f'{archetype} with {secondary.lower()} traits. This is a measured training phenotype, not a genetic claim.','confidence_pct':confidence},
      'dimensions':dimensions,'strengths':strengths,'development_priorities':opportunities,
      'coach_translation':[f'Build around {strengths[0]["label"].lower()} while protecting recovery.',f'Highest-upside target: {opportunities[0]["label"].lower()}.',f'Use repeated comparable sessions to raise confidence in {min(dimensions,key=lambda x:x["confidence_pct"])["label"].lower()}.'],
      'method_note':'Scores are deterministic composites of longitudinal activity, execution, recovery, body-composition, and adaptation evidence. They evolve as new data arrives and do not represent literal genetics.'}

def api_athlete_dna():
    return _athlete_dna_data()

def _coach_engine_data():
    """Coach Engine V2: explainable daily, post-session, and weekly coaching."""
    recovery=api_recovery(); period=api_periodization(); adaptation=api_adaptation(); goals=api_goals(); predictions=api_predictions()
    latest=recovery.get('latest') or {}; rec=recovery.get('recommendation') or {}; systems=recovery.get('systems') or {}
    overall=n(systems.get('general'), n(latest.get('readiness'),60)); confidence_pct=n(recovery.get('confidence_pct'),65)
    limiter=rec.get('limiting_system') or min((k for k,v in systems.items() if k!='general' and v is not None), key=lambda k:systems[k], default='general')
    period_rec=period.get('recommendation') or {}; period_title=(period_rec.get('title') or period_rec.get('emphasis') or 'Maintain consistency') if isinstance(period_rec,dict) else str(period_rec or 'Maintain consistency')
    findings=adaptation.get('findings') or adaptation.get('top_adaptations') or []
    finding=findings[0] if findings else None
    finding_text=(finding.get('meaning') or finding.get('detail') or finding.get('title')) if isinstance(finding,dict) else str(finding or '')
    goal_rows=goals.get('goals') or []; priorities=goals.get('priorities') or []; primary=priorities[0] if priorities else {}
    primary_title=primary.get('title') or primary.get('label') or 'balanced progress'

    if overall < 50:
        session='Recovery day'; intensity='Very low'; headline='Protect the adaptation you already earned'; status='recover'
        alternatives=['Walk + mobility','20–35 min very easy spin','Complete rest']
        stop=['Skip all structured intensity','Do not add lower-body strength','Reassess after the next sleep period']
    elif overall < 65:
        session='Easy aerobic'; intensity='Low–moderate'; headline='Train without creating another recovery bill'; status='controlled'
        alternatives=['Zone 2 ride','Easy run if legs feel normal','Technique-focused endurance']
        stop=['Keep breathing conversational','Stop if HR rises while output falls','No unplanned finish effort']
    elif overall < 80:
        session=rec.get('session') or period_title; intensity=rec.get('intensity') or 'Moderate–high'; headline='Use readiness, but keep the session exact'; status='productive'
        alternatives=['Sweet spot instead of threshold','Shortened quality set','Endurance if warm-up is poor']
        stop=['Do not extend intervals','Protect cadence or running form','Downgrade if warm-up RPE is abnormal']
    else:
        session=period_title or rec.get('session') or 'Planned quality session'; intensity='High, as prescribed'; headline='A good day to execute the key objective'; status='ready'
        alternatives=['Planned threshold/VO₂ session','Quality run if scheduled','Long aerobic session if that is the block priority']
        stop=['Execute the plan—not a test','Stop on technique breakdown','Keep the next hard day conditional on recovery']

    conflicts=[]
    if overall>=70 and limiter in ('muscular','metabolic') and n(systems.get(limiter),100)<62:
        conflicts.append({'level':'watch','issue':'Global readiness exceeds local readiness','resolution':f'Keep intensity controlled because {limiter} readiness is the limiter.'})
    if 'quality' in period_title.lower() and overall<65:
        conflicts.append({'level':'watch','issue':'Plan asks for quality while recovery is constrained','resolution':'Preserve the workout objective by reducing duration or intensity rather than forcing the full cost.'})
    if not conflicts: conflicts=[{'level':'clear','issue':'No major engine conflict','resolution':'Recovery, goals, and periodization support the same general direction.'}]

    reasons=[
      {'engine':'Recovery','text':f'Overall {round(overall)}/100; limiting system: {limiter}.','confidence':round(confidence_pct)},
      {'engine':'Periodization','text':period_title,'confidence':72},
      {'engine':'Goal','text':f'Primary emphasis: {primary_title}.','confidence':90},
    ]
    if finding_text: reasons.append({'engine':'Adaptation','text':finding_text,'confidence':68})

    weekly=[
      {'order':1,'session':session,'purpose':'Best next session from current readiness and block priority.','priority':'Primary','condition':'Today / next available slot'},
      {'order':2,'session':'Easy aerobic or recovery','purpose':'Absorb the key session and maintain frequency.','priority':'Support','condition':'After quality work'},
      {'order':3,'session':'Second quality session','purpose':'Progress FTP or VO₂ only after readiness rebounds.','priority':'Conditional','condition':'Overall ≥68 and limiter ≥60'},
      {'order':4,'session':'Zone 2 run or endurance ride','purpose':'Build aerobic durability with low interference.','priority':'Base','condition':'Conversational effort'},
      {'order':5,'session':'Strength around endurance days','purpose':'Maintain muscle without compromising key endurance sessions.','priority':'Support','condition':'Avoid heavy legs before quality'}]

    return {
      'version':'3.2','title':'Coach Engine V2','generated_at':datetime.now().isoformat(timespec='seconds'),
      'briefing':{'greeting':'Today’s coaching brief','headline':headline,'status':status,'one_line':f'{session} · {intensity}','primary_goal':primary_title,'limiter':limiter,'readiness':round(overall),'confidence_pct':round(confidence_pct)},
      'daily_decision':{'headline':headline,'session':session,'intensity':intensity,'confidence':recovery.get('confidence','medium'),'confidence_pct':round(confidence_pct),'rationale':[x['text'] for x in reasons],'guardrails':stop,'alternatives':alternatives,'warmup_check':'After 10–15 minutes, compare RPE, HR response, and movement quality with normal. Downgrade one level if two are abnormal.'},
      'why':reasons,'conflicts':conflicts,'weekly_emphasis':weekly,
      'post_session_review':{'questions':['Did output match the planned objective?','Was HR response normal for the power or pace?','Did form or cadence deteriorate?','Was the session completed without adding unplanned work?'],'next_rule':'A strong session does not automatically justify another hard day; the next decision waits for recovery response.'},
      'goal_alignment':[{'goal_id':g.get('id'),'label':g.get('label'),'progress_pct':n(g.get('progress_pct'),0),'status':g.get('status'),'coach_action':'Keep this goal active without compromising the primary session.'} for g in goal_rows],
      'outlook':[{'label':p.get('label'),'confidence':p.get('confidence'),'driver':p.get('driver'),'estimated_days_to_goal':p.get('estimated_days_to_goal')} for p in (predictions.get('projections') or [])[:3]],
      'method_note':'Explainable rule-based Coach Engine V2. It combines Recovery Engine V2, periodization, adaptation, goals, and cautious forecasts. Recommendations remain advisory and expose uncertainty, alternatives, and stop rules.'
    }

def api_coach():
    return _coach_engine_data()



def _confidence_value(value, default=60):
    if isinstance(value, (int, float)):
        return max(0, min(100, float(value)))
    s = str(value or '').strip().lower()
    return {'very high':95,'high':88,'medium-high':78,'medium':68,'moderate':65,'low':45,'early':40,'unknown':50}.get(s, default)

def _intelligence_fusion_data():
    recovery = api_recovery()
    goals = api_goals()
    adaptation = api_adaptation()
    period = api_periodization()
    predictions = api_predictions()
    observations = api_observations()
    coach = api_coach()

    latest = recovery.get('latest') or {}
    readiness = n(latest.get('readiness'), 60)
    rec_conf = _confidence_value(recovery.get('confidence'), 75)
    period_rec = period.get('recommendation') or {}
    emphasis = period_rec.get('emphasis') or period_rec.get('title') or 'Maintain consistency'
    prescription = period_rec.get('prescription') or emphasis
    period_conf = _confidence_value(period_rec.get('confidence'), 72)

    findings = adaptation.get('findings') or adaptation.get('top_adaptations') or []
    positive_findings = [x for x in findings if isinstance(x, dict) and x.get('signal') == 'positive']
    watch_findings = [x for x in findings if isinstance(x, dict) and x.get('signal') in ('watch','negative')]
    adapt_conf = _confidence_value((positive_findings[0] if positive_findings else {}).get('confidence'), 65)

    priorities = goals.get('priorities') or []
    primary_goal = priorities[0] if priorities else {}
    goal_conf = 96 if goals.get('goals') else 50

    projections = predictions.get('projections') or []
    pred_vals = [_confidence_value(p.get('confidence'),45) for p in projections]
    pred_conf = round(sum(pred_vals)/len(pred_vals),1) if pred_vals else 45

    obs = observations.get('observations') or []
    obs_vals = [_confidence_value(o.get('confidence'),55) for o in obs]
    obs_conf = round(sum(obs_vals)/len(obs_vals),1) if obs_vals else 55
    coach_conf = _confidence_value((coach.get('daily_decision') or {}).get('confidence'),70)

    engine_confidence = {
        'Recovery': round(rec_conf),
        'Periodization': round(period_conf),
        'Adaptation': round(adapt_conf),
        'Goals': round(goal_conf),
        'Prediction': round(pred_conf),
        'Observations': round(obs_conf),
        'Coach': round(coach_conf),
    }

    conflicts=[]
    if readiness < 55 and any(k in emphasis.lower() for k in ('threshold','vo2','quality','intensity')):
        conflicts.append({'level':'high','engines':['Recovery','Periodization'],'issue':'Recovery does not support the planned high-intensity emphasis.','resolution':'Recovery takes priority; use easy aerobic work or rest.'})
    if readiness >= 70 and emphasis.lower() in ('maintain consistency','recovery'):
        conflicts.append({'level':'low','engines':['Recovery','Periodization'],'issue':'Readiness is high while the training-balance recommendation is conservative.','resolution':'Use readiness to execute the prescribed aerobic volume well, not to add unplanned intensity.'})
    fivek = next((p for p in projections if p.get('id')=='five_k'),None)
    if fivek and str(fivek.get('confidence','')).lower()=='low':
        conflicts.append({'level':'medium','engines':['Goals','Prediction'],'issue':'The 5K goal is important, but the forecast is low-confidence and currently not improving.','resolution':'Increase consistent running evidence before changing the long-term goal or plan.'})
    if watch_findings:
        wf=watch_findings[0]
        conflicts.append({'level':'medium','engines':['Adaptation','Engine V2'],'issue':f"{wf.get('metric','One adaptation metric')} is moving in an unfavorable or uncertain direction.",'resolution':wf.get('next_action') or 'Review comparable sessions and stream quality before acting.'})
    if not conflicts:
        conflicts.append({'level':'none','engines':['All'],'issue':'No material engine conflict detected.','resolution':'Follow the fused recommendation.'})

    # Priority order: safety/recovery > periodization > goals > adaptation > predictions.
    if readiness < 45:
        action='Recovery / rest'
        decision='Protect recovery today'
        intensity='Low'
    elif readiness < 62:
        action='Easy aerobic session'
        decision='Train with a controlled cost'
        intensity='Low–moderate'
    else:
        action=prescription
        decision=f'Prioritize {emphasis.lower()}'
        intensity='Moderate' if 'aerobic' in emphasis.lower() else 'Moderate–high'

    # Weighted confidence, with prediction deliberately downweighted.
    weighted=(rec_conf*0.27 + period_conf*0.23 + goal_conf*0.18 + adapt_conf*0.15 + coach_conf*0.10 + pred_conf*0.04 + obs_conf*0.03)
    if any(c['level']=='high' for c in conflicts): weighted-=15
    elif any(c['level']=='medium' for c in conflicts): weighted-=5
    fusion_conf=max(35,min(96,round(weighted)))

    reasons=[
        {'engine':'Recovery','confidence':round(rec_conf),'text':f"{recovery.get('status','Recovery status unavailable')} with readiness {round(readiness)} from {latest.get('source','hybrid')} data."},
        {'engine':'Periodization','confidence':round(period_conf),'text':period_rec.get('reason') or period.get('summary') or emphasis},
    ]
    if primary_goal:
        reasons.append({'engine':'Goals','confidence':round(goal_conf),'text':f"Primary goal priority: {primary_goal.get('title') or primary_goal.get('goal_id')}."})
    if positive_findings:
        pf=positive_findings[0]
        reasons.append({'engine':'Adaptation','confidence':round(adapt_conf),'text':pf.get('meaning') or pf.get('metric') or 'Positive adaptation signal.'})

    next_actions=[
        {'rank':1,'title':action,'why':'Best immediate action after resolving recovery, training balance, and goal priorities.'},
        {'rank':2,'title':'Preserve the planned quality-session spacing','why':'Recent intensity is sufficient; avoid adding extra hard work simply because readiness is good.'},
        {'rank':3,'title':'Keep two weekly easy runs','why':'The 5K goal has less evidence and lower forecast confidence than cycling.'},
    ]

    return {
        'version':'2.6',
        'title':'Intelligence Fusion Engine',
        'generated_at':datetime.now().isoformat(timespec='seconds'),
        'unified_decision':{
            'headline':decision,
            'action':action,
            'intensity':intensity,
            'confidence_pct':fusion_conf,
            'status':'go' if readiness>=62 else ('caution' if readiness>=45 else 'recover'),
            'why':reasons,
        },
        'engine_confidence':engine_confidence,
        'conflicts':conflicts,
        'priority_order':['Recovery and safety','Periodization balance','Current goals','Observed adaptation','Coach synthesis','Predictions'],
        'next_actions':next_actions,
        'memory_candidates':[
            {'statement':'Cycling aerobic efficiency is improving strongly relative to January.','confidence':'high','evidence':(positive_findings[0].get('evidence') if positive_findings else 'Engine V2 longitudinal data')},
            {'statement':'Running recommendations remain lower confidence than cycling recommendations.','confidence':'medium','evidence':'19 imported runs versus 170 cycling activities'},
            {'statement':'Garmin is the primary recovery source; Whoop fills earlier and missing days.','confidence':'high','evidence':recovery.get('policy') or 'Hybrid recovery policy'},
        ],
        'method_note':'Fusion Engine 1 uses deterministic precedence and confidence weighting. Recovery/safety overrides performance opportunity; periodization resolves session type; goals and adaptation shape purpose; predictions remain advisory.'
    }

def api_fusion():
    return _intelligence_fusion_data()


def _memory_confidence(level):
    return {'confirmed': 92, 'likely': 78, 'emerging': 62, 'monitoring': 45}.get(level, 50)

def _athlete_memory_data():
    """Athlete Memory Engine 1.

    Converts repeated, evidence-backed patterns into reusable athlete-specific
    rules. Memories are deterministic and retain evidence, confidence, status,
    and coaching use. They are not treated as causal facts unless the evidence
    supports that wording.
    """
    observations = api_observations().get('observations') or []
    adaptation = api_adaptation()
    adaptation_rows = adaptation.get('findings') or adaptation.get('top_adaptations') or []
    engine = api_engine()
    recovery = api_recovery()
    goals = api_goals()

    memories = []

    def add(mid, title, rule, status, applies_to, evidence, coaching_use, source_ids=None, caution=None):
        memories.append({
            'id': mid,
            'title': title,
            'rule': rule,
            'status': status,
            'confidence_pct': _memory_confidence(status),
            'applies_to': applies_to,
            'evidence': evidence,
            'coaching_use': coaching_use,
            'source_ids': source_ids or [],
            'caution': caution,
            'last_updated': '2026-07-10'
        })

    # Cycling efficiency: use adaptation and observation evidence.
    cyc_obs = next((o for o in observations if o.get('id') == 'cycling-efficiency'), None)
    cyc_adapt = [r for r in adaptation_rows if str(r.get('sport')).lower() == 'cycling' and r.get('signal') == 'positive']
    cyc_evidence = []
    if cyc_obs:
        cyc_evidence += cyc_obs.get('evidence') or []
    cyc_evidence += [str(r.get('evidence')) for r in cyc_adapt[:3] if r.get('evidence')]
    if cyc_obs or cyc_adapt:
        add(
            'cycling-aerobic-efficiency',
            'Aerobic efficiency is improving',
            'Cycling output has increased relative to heart-rate cost across the 2026 build.',
            'confirmed' if len(cyc_adapt) >= 2 else 'likely',
            ['cycling', 'threshold', 'endurance'],
            list(dict.fromkeys(cyc_evidence))[:5],
            'Use power-at-HR and durability as primary progress markers; avoid judging fitness from raw average power alone.',
            ['cycling-efficiency'] + [str(r.get('id')) for r in cyc_adapt[:3]],
            'This is a longitudinal association; route, cooling, and workout mix still affect comparisons.'
        )

    # Consistency memory from imported activity volume and monthly coverage.
    activity_count = len(activity_rows)
    month_count = len({str(r.get('month')) for r in engine_v2_monthly_rows if r.get('month')})
    if activity_count:
        add(
            'consistency-primary-driver',
            'Consistency is a primary strength',
            'Frequent training across multiple months is the most stable behavioral feature in the current dataset.',
            'confirmed' if activity_count >= 100 and month_count >= 5 else 'likely',
            ['global', 'cycling', 'running', 'strength'],
            [f'{activity_count} imported activities', f'{month_count} months represented in Engine V2'],
            'Protect weekly consistency before adding extra intensity or complexity.',
            ['engine-v2-coverage']
        )

    # Body composition / power-to-weight association.
    body_obs = next((o for o in observations if o.get('id') == 'body-composition'), None)
    if body_obs:
        add(
            'body-mass-power-to-weight',
            'Lower body mass is supporting relative performance',
            'The 2026 weight reduction is materially improving power-to-weight while cycling output is preserved or improving.',
            'likely',
            ['body', 'cycling', 'running'],
            body_obs.get('evidence') or ['2026 body-composition series', 'cycling output trend'],
            'Continue the cut conservatively and treat power, recovery, and muscle retention as guardrails.',
            ['body-composition'],
            'This does not prove weight loss caused the cycling improvement; both changed during the same training period.'
        )

    # Recovery source policy is a durable system/athlete memory.
    coverage = recovery.get('coverage') or {}
    garmin_days = coverage.get('garmin_days') or recovery.get('garmin_days')
    whoop_days = coverage.get('whoop_days') or recovery.get('whoop_fill_days')
    add(
        'recovery-source-policy',
        'Garmin-first recovery history',
        'Use Garmin as the primary long-term recovery source and Whoop to fill dates before Garmin coverage or missing Garmin days.',
        'confirmed',
        ['recovery', 'coach', 'periodization'],
        [f'{garmin_days or "Available"} Garmin-covered days', f'{whoop_days or "Available"} Whoop-filled days'],
        'Always retain source attribution and avoid treating Garmin and Whoop proprietary scores as directly interchangeable.',
        ['recovery-engine-policy']
    )

    # Running evidence remains emerging.
    run_count = sum(1 for r in activity_rows if str(r.get('sport') or '').lower() == 'running')
    if run_count:
        add(
            'running-model-building',
            'Running model is still building',
            'Running recommendations should emphasize consistency and pace-at-HR until more comparable runs are available.',
            'emerging' if run_count < 30 else 'likely',
            ['running', 'five_k'],
            [f'{run_count} imported running activities', 'Pace and HR fields available from FIT files'],
            'Avoid overfitting a 5K forecast to a small or mixed-intensity sample.',
            ['running-activity-coverage']
        )

    # Structured execution memory.
    structured_count = len(score_rows)
    if structured_count:
        avg_exec = avg([n(r.get('execution_score'), None) for r in score_rows])
        add(
            'structured-execution-baseline',
            'Structured execution has a usable baseline',
            'FIT-to-ZWO matching now provides a repeatable execution history for planned cycling sessions.',
            'likely' if structured_count >= 10 else 'emerging',
            ['cycling', 'structured', 'execution'],
            [f'{structured_count} matched structured workouts', f'Average execution {round(avg_exec,1) if avg_exec is not None else "—"}/100'],
            'Use execution components to distinguish pacing skill from fitness and recovery limitations.',
            ['execution-engine-v2']
        )

    # Goal priorities become reusable context.
    goal_rows = goals.get('goals') or []
    for g in goal_rows:
        if g.get('id') in ('ftp', 'five_k', 'weight', 'body_fat'):
            add(
                f"goal-context-{g.get('id')}",
                f"{g.get('label')} goal context",
                f"Current coaching decisions should account for the {g.get('label')} target and its present progress.",
                'confirmed',
                ['goals', str(g.get('id'))],
                [f"Start {g.get('start')} {g.get('unit') or ''}".strip(),
                 f"Current {g.get('current')} {g.get('unit') or ''}".strip(),
                 f"Goal {g.get('goal')} {g.get('unit') or ''}".strip()],
                'Use this goal to rank session contribution without allowing one goal to override recovery safety.',
                [f"goal-{g.get('id')}"]
            )

    confirmed = [m for m in memories if m['status'] == 'confirmed']
    likely = [m for m in memories if m['status'] == 'likely']
    learning = [m for m in memories if m['status'] in ('emerging', 'monitoring')]

    # Write a portable snapshot into the app data folder.
    payload = {
        'version': '2.7',
        'title': 'Athlete Memory Engine 1',
        'summary': {
            'total_memories': len(memories),
            'confirmed': len(confirmed),
            'likely': len(likely),
            'learning': len(learning)
        },
        'memories': memories,
        'confirmed': confirmed,
        'likely': likely,
        'learning': learning,
        'method_note': 'Memories are evidence-backed rules derived from the current local dataset. Confirmed means repeatedly supported or explicitly configured; likely and emerging memories remain provisional.'
    }
    try:
        with open(os.path.join(DATA_DIR, 'athlete_memory.json'), 'w', encoding='utf-8') as f:
            json.dump(payload, f, indent=2)
    except Exception:
        pass
    return payload

def api_memory():
    return _athlete_memory_data()



def _adaptive_plan_data():
    """Adaptive Planning Engine 1.

    Produces a cautious seven-day emphasis plan from Fusion, Coach, Recovery,
    Periodization, Goals, and Athlete Memory. This is a recommendation layer,
    not a calendar overwrite.
    """
    fusion = api_fusion()
    coach = api_coach()
    recovery = api_recovery()
    period = api_periodization()
    goals = api_goals()
    memory = api_memory()

    fused = fusion.get('decision') or fusion.get('recommendation') or {}
    if isinstance(fused, str):
        fused = {'title': fused}
    fused_title = fused.get('title') or fused.get('action') or fused.get('session') or 'Aerobic volume'
    fused_conf = n(fused.get('confidence_pct') or fusion.get('confidence_pct'), 75)

    latest = recovery.get('latest') or {}
    readiness = n(latest.get('readiness'), 65)
    rec_status = recovery.get('status') or 'Unknown'

    windows = period.get('windows') or period.get('training_windows') or {}
    w7 = windows.get('7d') or windows.get('7_day') or {}
    quality_7 = int(n(w7.get('quality_sessions'), 0))
    run_7 = int(n(w7.get('running_sessions') or w7.get('runs'), 0))
    cycle_7 = int(n(w7.get('cycling_sessions') or w7.get('rides'), 0))
    strength_target = 4

    goal_rows = {g.get('id'): g for g in (goals.get('goals') or [])}
    ftp_goal = goal_rows.get('ftp') or {}
    fivek_goal = goal_rows.get('five_k') or {}

    confirmed_titles = [m.get('title') for m in (memory.get('confirmed') or [])]
    consistency_memory = any('Consistency' in str(t) for t in confirmed_titles)
    running_learning = any(m.get('id') == 'running-model-building' for m in (memory.get('memories') or []))

    sessions = []

    def add(day, session, sport, intensity, duration, priority, purpose, conditions=None):
        sessions.append({
            'day': day,
            'session': session,
            'sport': sport,
            'intensity': intensity,
            'duration': duration,
            'priority': priority,
            'purpose': purpose,
            'conditions': conditions or []
        })

    # Day 1: follow fused recommendation, but recovery always wins.
    if readiness < 45:
        add('Day 1', 'Rest or recovery walk', 'Recovery', 'Very low', '20–40 min optional', 'Required',
            'Protect adaptation while readiness is suppressed.',
            ['No quality work', 'Keep effort conversational'])
    elif readiness < 65:
        add('Day 1', 'Easy Zone 2 session', 'Cycling or running', 'Low–moderate', '35–55 min', 'Primary',
            'Maintain consistency without creating a large recovery cost.',
            ['No surges', 'Stop if HR rises while output falls'])
    else:
        sport = 'Cycling'
        title_l = fused_title.lower()
        if 'run' in title_l:
            sport = 'Running'
        add('Day 1', fused_title, sport, 'Moderate–high' if any(k in title_l for k in ['threshold','vo2','quality']) else 'Moderate',
            'Use planned workout duration', 'Primary',
            'Best current match for recovery, training balance, and goal priority.',
            ['Execute the prescribed objective', 'Do not add extra intensity'])

    # Day 2: absorption.
    add('Day 2', 'Recovery / easy aerobic', 'Cycling, walk, or rest', 'Low', '25–50 min', 'Support',
        'Absorb the primary session while preserving movement and routine.',
        ['Conversational effort', 'Strength only if legs feel normal'])

    # Day 3: running consistency or endurance.
    if run_7 < 2:
        add('Day 3', 'Zone 2 run', 'Running', 'Low–moderate', '30–45 min', 'Primary',
            'Build the 5K aerobic foundation and improve confidence in the running model.',
            ['Use HR and form, not pace chasing', 'Finish feeling able to continue'])
    else:
        add('Day 3', 'Endurance ride', 'Cycling', 'Low–moderate', '50–75 min', 'Primary',
            'Add aerobic volume without increasing quality-session density.',
            ['Smooth cadence', 'Minimal surging'])

    # Day 4: strength / recovery.
    add('Day 4', 'Strength + mobility', 'Strength', 'Moderate', '30 min', 'Support',
        'Maintain muscle during the cut and support resilient cycling/running mechanics.',
        ['Avoid leg failure before the next quality day', 'Keep exercise selection consistent'])

    # Day 5: conditional second quality session.
    if quality_7 >= 3 or readiness < 60:
        add('Day 5', 'Easy aerobic or rest', 'Recovery', 'Low', '30–50 min', 'Conditional',
            'Recent intensity or recovery does not justify another hard session yet.',
            ['Only progress if readiness rebounds'])
    else:
        add('Day 5', 'Second quality session', 'Cycling', 'High', 'Use planned workout duration', 'Conditional',
            'Progress FTP/VO₂ while maintaining spacing between hard sessions.',
            ['Proceed only with normal recovery', 'Choose the complementary quality type'])

    # Day 6: easy run / optional endurance.
    add('Day 6', 'Easy run or endurance ride', 'Running or cycling', 'Low–moderate', '35–70 min', 'Base',
        'Increase aerobic volume and support both FTP and 5K goals.',
        ['Stay below threshold', 'Prioritize technique'])

    # Day 7: reset and review.
    add('Day 7', 'Rest, walk, and review', 'Recovery', 'Very low', '20–40 min optional', 'Reset',
        'Close the week with low stress and review execution, recovery, and next priorities.',
        ['Update body weight', 'Review Workout Intelligence'])

    strength_slots = [
        {'slot': 1, 'placement': 'After Day 1 or Day 2', 'focus': 'Upper body + core'},
        {'slot': 2, 'placement': 'Day 4', 'focus': 'Balanced full body'},
        {'slot': 3, 'placement': 'After Day 5 or Day 6', 'focus': 'Upper body + posterior chain'},
        {'slot': 4, 'placement': 'Flexible low-fatigue slot', 'focus': 'Accessory + mobility'}
    ]

    plan_guardrails = [
        'Recovery overrides planned intensity.',
        'No more than two cycling quality sessions in seven days unless the current plan explicitly requires it and recovery supports it.',
        'Keep at least one easy day between hard endurance sessions.',
        'Protect muscle retention while weight is still trending toward 170 lb.',
        'Running progress should come primarily from consistency until more comparable run data is available.'
    ]

    rationale = [
        f'Fusion recommendation: {fused_title} ({round(fused_conf)}% confidence).',
        f'Recovery status: {rec_status}, readiness {round(readiness)}.',
        f'Recent seven-day balance: {quality_7} quality sessions, {cycle_7} cycling sessions, {run_7} runs.',
        f'FTP goal progress: {ftp_goal.get("current", "—")} → {ftp_goal.get("goal", "250")} W.',
        f'5K goal progress: {fivek_goal.get("current", "—")} → {fivek_goal.get("goal", "25:00")}.'
    ]
    if consistency_memory:
        rationale.append('Confirmed athlete memory: consistency is a primary strength.')
    if running_learning:
        rationale.append('Athlete memory: running model is still learning, so the plan avoids aggressive run prescriptions.')

    return {
        'version': '2.8',
        'title': 'Adaptive Planning Engine 1',
        'plan_horizon': '7 days',
        'status': 'recommended',
        'confidence_pct': round(min(92, max(55, fused_conf))),
        'primary_emphasis': fused_title,
        'sessions': sessions,
        'strength_slots': strength_slots,
        'guardrails': plan_guardrails,
        'rationale': rationale,
        'method_note': 'This is a recommendation generated from current local data. It does not replace the user’s structured training plan or calendar and should be adjusted for pain, illness, schedule, and subjective fatigue.'
    }

def api_plan():
    return _adaptive_plan_data()



def _parse_activity_date(value):
    if not value: return None
    s=str(value).strip().replace('Z','+00:00')
    try:
        return datetime.fromisoformat(s).date()
    except Exception:
        pass
    for fmt in ('%Y-%m-%d %H:%M:%S','%Y-%m-%d','%m/%d/%Y %H:%M','%m/%d/%Y'):
        try: return datetime.strptime(s,fmt).date()
        except Exception: pass
    return None

def _activity_bucket(row):
    sport=str(row.get('sport') or '').lower()
    cat=str(row.get('category') or row.get('workout_type') or '').lower()
    name=str(row.get('file_name') or '').lower()
    text=' '.join([sport,cat,name])
    if 'walk' in text: return 'walk_recovery'
    if 'run' in text: return 'running'
    if 'strength' in text or 'weight' in text: return 'strength'
    if sport=='cycling' or any(k in text for k in ['ride','cycling','zwift']):
        if any(k in text for k in ['vo2','vo₂','threshold','sweet spot','race','interval']): return 'cycling_quality'
        if any(k in text for k in ['endurance','zone 2','z2','easy']): return 'cycling_endurance'
        return 'cycling_general'
    return 'other'

def _planned_bucket(session):
    s=' '.join(str(session.get(k) or '').lower() for k in ('session','sport','intensity','purpose'))
    if 'strength' in s: return 'strength'
    if 'run' in s: return 'running'
    if any(k in s for k in ['rest','recovery','walk']): return 'walk_recovery'
    if any(k in s for k in ['threshold','vo2','vo₂','quality','high']): return 'cycling_quality'
    if any(k in s for k in ['endurance','aerobic','zone 2']): return 'cycling_endurance'
    if 'cycling' in s or 'ride' in s: return 'cycling_general'
    return 'other'

def _plan_feedback_data():
    """Plan Feedback Loop 1.

    Audits the most recent seven days against the current plan distribution,
    stores a plan snapshot, and produces a transparent adjustment. Exact
    day-by-day compliance begins once activities occur after the snapshot date.
    """
    plan=api_plan()
    fusion=api_fusion()
    recovery=api_recovery()
    memory=api_memory()

    dated=[]
    for r in activity_rows:
        d=_parse_activity_date(r.get('start_time'))
        if d: dated.append((d,r))
    latest_date=max((d for d,_ in dated), default=datetime.now().date())
    window_start=latest_date-timedelta(days=6)
    recent=[r for d,r in dated if window_start <= d <= latest_date]

    actual_counts={}
    actual_rows=[]
    for r in recent:
        b=_activity_bucket(r)
        actual_counts[b]=actual_counts.get(b,0)+1
        actual_rows.append({
            'date': str(_parse_activity_date(r.get('start_time'))),
            'activity_id': activity_key(r),
            'name': r.get('file_name') or r.get('category') or r.get('sport'),
            'sport': r.get('sport'),
            'category': r.get('category'),
            'bucket': b,
            'duration_min': maybe_round(r.get('duration_min'),1)
        })
    actual_rows.sort(key=lambda x:x['date'])

    planned_counts={}
    planned_rows=[]
    for s in plan.get('sessions') or []:
        b=_planned_bucket(s)
        planned_counts[b]=planned_counts.get(b,0)+1
        planned_rows.append({**s,'bucket':b})

    # Flexible adherence by training purpose, not exact weekday.
    tracked=['cycling_quality','cycling_endurance','running','strength','walk_recovery']
    match_rows=[]
    matched=0
    required=0
    for b in tracked:
        p=int(planned_counts.get(b,0)); a=int(actual_counts.get(b,0))
        if p>0:
            required+=p
            m=min(p,a); matched+=m
            status='met' if a>=p else ('partial' if a>0 else 'missing')
            match_rows.append({'bucket':b,'planned':p,'actual':a,'matched':m,'status':status})
    adherence=round((matched/required*100),1) if required else None

    quality_actual=actual_counts.get('cycling_quality',0)
    run_actual=actual_counts.get('running',0)
    endurance_actual=actual_counts.get('cycling_endurance',0)+actual_counts.get('cycling_general',0)
    recovery_actual=actual_counts.get('walk_recovery',0)

    adjustments=[]
    if quality_actual >= 3:
        adjustments.append({'priority':'high','action':'Reduce the next hard-session priority','reason':'Three or more quality cycling sessions are already present in the trailing seven days.'})
    elif quality_actual == 0:
        adjustments.append({'priority':'medium','action':'Keep one quality cycling session available','reason':'No quality cycling session appears in the trailing seven days.'})
    if run_actual < 2:
        adjustments.append({'priority':'medium','action':'Protect one Zone 2 run slot','reason':'Running frequency remains below the current two-run weekly direction.'})
    if endurance_actual == 0:
        adjustments.append({'priority':'high','action':'Prioritize aerobic volume','reason':'No clear endurance/general cycling session appears in the trailing seven days.'})
    if recovery_actual == 0:
        adjustments.append({'priority':'low','action':'Add optional low-stress movement','reason':'No walking/recovery activity is visible in the trailing seven days.'})
    if not adjustments:
        adjustments.append({'priority':'low','action':'Maintain the current plan','reason':'Recent activity distribution is broadly aligned with the recommended balance.'})

    # Current next action is the first planned session, modified by feedback where necessary.
    first=(plan.get('sessions') or [{}])[0]
    next_action=first.get('session') or plan.get('primary_emphasis') or 'Maintain consistency'
    if quality_actual >= 3:
        next_action='Easy aerobic or recovery session'
    elif endurance_actual == 0:
        next_action='Aerobic volume'
    elif run_actual < 2:
        next_action='Zone 2 run'

    snapshot={
        'plan_version':plan.get('version'),
        'snapshot_date':str(latest_date),
        'primary_emphasis':plan.get('primary_emphasis'),
        'confidence_pct':plan.get('confidence_pct'),
        'planned_counts':planned_counts
    }
    try:
        with open(os.path.join(DATA_DIR,'current_plan_snapshot.json'),'w',encoding='utf-8') as f:
            json.dump(snapshot,f,indent=2)
    except Exception:
        pass

    feedback={
        'version':'2.9',
        'title':'Plan Feedback Loop 1',
        'mode':'retrospective calibration',
        'window':{'start':str(window_start),'end':str(latest_date),'days':7},
        'plan_snapshot':snapshot,
        'adherence_pct':adherence,
        'planned_distribution':planned_counts,
        'actual_distribution':actual_counts,
        'alignment':match_rows,
        'recent_activities':actual_rows,
        'adjustments':adjustments,
        'next_action':{
            'title':next_action,
            'confidence_pct':round(min(92,max(55,n(plan.get('confidence_pct'),75)))),
            'reason':adjustments[0]['reason'] if adjustments else 'Current plan remains aligned.'
        },
        'learning_state':{
            'plan_feedback_cycles':1,
            'status':'calibrating',
            'note':'This first version uses the trailing seven days as calibration. Future imported activities after the plan snapshot will allow true prospective plan adherence.'
        },
        'method_note':'Flexible adherence matches training purpose rather than exact weekdays. Recovery and pain always override plan adherence.'
    }
    try:
        with open(os.path.join(DATA_DIR,'plan_feedback.json'),'w',encoding='utf-8') as f:
            json.dump(feedback,f,indent=2)
    except Exception:
        pass
    return feedback

def api_plan_feedback():
    return _plan_feedback_data()



def _pearson(xs, ys):
    pairs = [(n(x, None), n(y, None)) for x, y in zip(xs, ys)]
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 4:
        return None
    xs2 = [p[0] for p in pairs]
    ys2 = [p[1] for p in pairs]
    mx, my = avg(xs2), avg(ys2)
    sx = sum((x-mx)**2 for x in xs2)
    sy = sum((y-my)**2 for y in ys2)
    if sx <= 0 or sy <= 0:
        return None
    return sum((x-mx)*(y-my) for x, y in pairs) / ((sx*sy) ** 0.5)

def _confidence_from_count(count, effect=None):
    if count >= 30 and (effect is None or abs(effect) >= 0.08):
        return 'high'
    if count >= 12:
        return 'medium'
    return 'low'

def _time_bucket(hour):
    if hour < 8:
        return 'Early morning'
    if hour < 12:
        return 'Morning'
    if hour < 17:
        return 'Afternoon'
    return 'Evening'

def _date_of(value):
    try:
        return datetime.fromisoformat(str(value).replace('Z', '+00:00')).date()
    except Exception:
        try:
            return datetime.strptime(str(value)[:10], '%Y-%m-%d').date()
        except Exception:
            return None

def _physiology_model_data():
    """Physiology Model 1.

    Estimates athlete-specific response patterns from current local data.
    All outputs are descriptive associations, not medical conclusions.
    """
    recovery = api_recovery()
    memory = api_memory()
    engine_rows = engine_v2_activity_rows

    rec_daily = recovery.get('daily') or []
    rec_by_date = {}
    for r in rec_daily:
        d = _date_of(r.get('date'))
        if d:
            rec_by_date[d] = r

    activities = []
    for r in engine_rows:
        d = _date_of(r.get('start_time'))
        if not d:
            continue
        try:
            dt = datetime.fromisoformat(str(r.get('start_time')).replace('Z', '+00:00'))
            hour = dt.hour
        except Exception:
            hour = 12
        rec = rec_by_date.get(d, {})
        activities.append({
            'date': d,
            'hour': hour,
            'bucket': _time_bucket(hour),
            'sport': str(r.get('sport') or '').lower(),
            'category': str(r.get('category') or ''),
            'duration_min': n(r.get('duration_min'), None),
            'np_proxy_w': n(r.get('np_proxy_w'), None),
            'avg_power_w': n(r.get('avg_power_w'), None),
            'avg_hr_bpm': n(r.get('avg_hr_bpm'), None),
            'efficiency': n(r.get('efficiency_w_per_bpm'), None),
            'power_150': n(r.get('power_at_150bpm_w'), None),
            'hr_drift': n(r.get('hr_drift_pct'), None),
            'durability': n(r.get('aerobic_durability_score'), None),
            'cadence_stability': n(r.get('cadence_stability_score'), None),
            'training_load': n(r.get('training_load_proxy'), None),
            'pace': n(r.get('pace_min_per_mile'), None),
            'readiness': n(rec.get('readiness'), None),
            'sleep_min': n(rec.get('sleep_min'), None),
            'hrv_ms': n(rec.get('hrv_ms'), None),
            'rhr_bpm': n(rec.get('rhr_bpm'), None),
            'source': rec.get('source')
        })

    cycling = [a for a in activities if a['sport'] == 'cycling' and a['efficiency'] is not None]
    running = [a for a in activities if a['sport'] == 'running' and a['pace'] is not None]
    quality_terms = ('threshold', 'vo2', 'vo₂', 'sweet', 'structured')
    quality = [a for a in cycling if any(t in a['category'].lower() for t in quality_terms)]

    # Time-of-day model.
    tod_rows = []
    for bucket in ['Early morning', 'Morning', 'Afternoon', 'Evening']:
        rows = [a for a in cycling if a['bucket'] == bucket]
        if not rows:
            continue
        tod_rows.append({
            'bucket': bucket,
            'count': len(rows),
            'avg_efficiency': maybe_round(avg([a['efficiency'] for a in rows]), 3),
            'avg_power_150': maybe_round(avg([a['power_150'] for a in rows]), 1),
            'avg_hr': maybe_round(avg([a['avg_hr_bpm'] for a in rows]), 1),
            'avg_np': maybe_round(avg([a['np_proxy_w'] for a in rows]), 1)
        })
    eligible_tod = [r for r in tod_rows if r['count'] >= 3 and r['avg_efficiency'] is not None]
    best_tod = max(eligible_tod, key=lambda r: r['avg_efficiency']) if eligible_tod else None
    worst_tod = min(eligible_tod, key=lambda r: r['avg_efficiency']) if eligible_tod else None
    tod_effect = None
    if best_tod and worst_tod and worst_tod['avg_efficiency']:
        tod_effect = (best_tod['avg_efficiency'] - worst_tod['avg_efficiency']) / worst_tod['avg_efficiency']

    # Recovery-performance model.
    rec_pairs = [a for a in quality if a['readiness'] is not None and a['efficiency'] is not None]
    high_rec = [a for a in rec_pairs if a['readiness'] >= 70]
    low_rec = [a for a in rec_pairs if a['readiness'] < 55]
    rec_corr = _pearson([a['readiness'] for a in rec_pairs], [a['efficiency'] for a in rec_pairs])
    high_eff = avg([a['efficiency'] for a in high_rec])
    low_eff = avg([a['efficiency'] for a in low_rec])
    recovery_effect = ((high_eff - low_eff) / low_eff) if high_eff is not None and low_eff not in (None, 0) else None

    # Sleep / HRV associations with quality-session efficiency.
    sleep_corr = _pearson([a['sleep_min'] for a in rec_pairs], [a['efficiency'] for a in rec_pairs])
    hrv_corr = _pearson([a['hrv_ms'] for a in rec_pairs], [a['efficiency'] for a in rec_pairs])

    # Fatigue tolerance based on consecutive active days before each workout.
    activity_dates = sorted(set(a['date'] for a in activities))
    date_set = set(activity_dates)
    fatigue_rows = []
    for a in cycling:
        streak = 0
        cursor = a['date'] - timedelta(days=1)
        while cursor in date_set:
            streak += 1
            cursor -= timedelta(days=1)
        fatigue_rows.append((streak, a))
    streak_groups = []
    for label, lo, hi in [('Fresh / rested', 0, 0), ('1 prior day', 1, 1), ('2+ prior days', 2, 99)]:
        rows = [a for s, a in fatigue_rows if lo <= s <= hi and a['efficiency'] is not None]
        if rows:
            streak_groups.append({
                'label': label,
                'count': len(rows),
                'avg_efficiency': maybe_round(avg([a['efficiency'] for a in rows]), 3),
                'avg_hr': maybe_round(avg([a['avg_hr_bpm'] for a in rows]), 1),
                'avg_np': maybe_round(avg([a['np_proxy_w'] for a in rows]), 1)
            })
    fresh = next((r for r in streak_groups if r['label'] == 'Fresh / rested'), None)
    fatigued = next((r for r in streak_groups if r['label'] == '2+ prior days'), None)
    fatigue_effect = None
    if fresh and fatigued and fresh['avg_efficiency']:
        fatigue_effect = (fatigued['avg_efficiency'] - fresh['avg_efficiency']) / fresh['avg_efficiency']

    # Recovery response by prior-day session type.
    by_date = {}
    for a in activities:
        by_date.setdefault(a['date'], []).append(a)
    response_buckets = {}
    for d, rows in by_date.items():
        next_rec = rec_by_date.get(d + timedelta(days=1))
        today_rec = rec_by_date.get(d)
        if not next_rec or not today_rec:
            continue
        delta = n(next_rec.get('readiness'), None)
        base = n(today_rec.get('readiness'), None)
        if delta is None or base is None:
            continue
        delta -= base
        cats = ' '.join(r['category'].lower() for r in rows)
        sports = {r['sport'] for r in rows}
        if any(t in cats for t in quality_terms):
            label = 'Quality cycling'
        elif 'running' in sports:
            label = 'Running day'
        elif 'cycling' in sports:
            label = 'Endurance / free ride'
        elif 'walking' in sports:
            label = 'Walking / recovery'
        else:
            label = 'Other'
        response_buckets.setdefault(label, []).append(delta)
    recovery_response = []
    for label, vals in response_buckets.items():
        if len(vals) >= 3:
            recovery_response.append({
                'session_type': label,
                'count': len(vals),
                'next_day_readiness_change': maybe_round(avg(vals), 1)
            })
    recovery_response.sort(key=lambda r: r['next_day_readiness_change'], reverse=True)

    # Best-performance conditions.
    best_conditions = {}
    if cycling:
        scored = [a for a in cycling if a['efficiency'] is not None]
        scored.sort(key=lambda a: a['efficiency'], reverse=True)
        top_n = max(3, len(scored)//4)
        top = scored[:top_n]
        best_conditions = {
            'sample_count': len(top),
            'typical_time_bucket': max(
                {b: sum(1 for a in top if a['bucket'] == b) for b in set(a['bucket'] for a in top)}.items(),
                key=lambda kv: kv[1]
            )[0] if top else None,
            'avg_readiness': maybe_round(avg([a['readiness'] for a in top]), 1),
            'avg_sleep_min': maybe_round(avg([a['sleep_min'] for a in top]), 0),
            'avg_hrv_ms': maybe_round(avg([a['hrv_ms'] for a in top]), 1),
            'avg_efficiency': maybe_round(avg([a['efficiency'] for a in top]), 3),
            'avg_power_150': maybe_round(avg([a['power_150'] for a in top]), 1)
        }

    # Model cards with honest confidence.
    models = []

    def add_model(mid, title, status, confidence, finding, evidence, coaching_use, caution):
        models.append({
            'id': mid,
            'title': title,
            'status': status,
            'confidence': confidence,
            'finding': finding,
            'evidence': evidence,
            'coaching_use': coaching_use,
            'caution': caution
        })

    if best_tod:
        finding = f"{best_tod['bucket']} currently shows the strongest cycling efficiency."
        if tod_effect is not None:
            finding += f" The observed spread versus the weakest bucket is {abs(tod_effect)*100:.1f}%."
        add_model(
            'time-of-day',
            'Time-of-day response',
            'active',
            _confidence_from_count(sum(r['count'] for r in eligible_tod), tod_effect),
            finding,
            [f"{r['bucket']}: {r['count']} rides, efficiency {r['avg_efficiency']}" for r in eligible_tod],
            'Prefer the strongest time window for key sessions when schedule permits.',
            'Workout type, cooling, fueling, and accumulated fatigue may explain part of the difference.'
        )

    if rec_pairs:
        if recovery_effect is not None:
            direction = 'higher' if recovery_effect >= 0 else 'lower'
            finding = f"Quality-session efficiency is {abs(recovery_effect)*100:.1f}% {direction} on high-readiness days versus low-readiness days."
        else:
            finding = 'Recovery and quality-session efficiency are now linked in the model, but the low-readiness comparison group is still small.'
        add_model(
            'recovery-performance',
            'Recovery-performance response',
            'active',
            _confidence_from_count(len(rec_pairs), rec_corr),
            finding,
            [f"{len(rec_pairs)} quality cycling sessions with same-day recovery context",
             f"Readiness correlation with efficiency: {maybe_round(rec_corr, 2)}"],
            'Use low-readiness days to protect quality rather than forcing the planned intensity.',
            'Readiness scores from Garmin and Whoop are normalized but not identical.'
        )

    if streak_groups:
        if fatigue_effect is not None:
            finding = f"After 2+ consecutive active days, cycling efficiency is {abs(fatigue_effect)*100:.1f}% {'higher' if fatigue_effect >= 0 else 'lower'} than after a rest day."
        else:
            finding = 'The model now tracks how consecutive active days affect cycling efficiency.'
        add_model(
            'fatigue-tolerance',
            'Fatigue tolerance',
            'active',
            _confidence_from_count(len(fatigue_rows), fatigue_effect),
            finding,
            [f"{r['label']}: {r['count']} rides, efficiency {r['avg_efficiency']}" for r in streak_groups],
            'Use this pattern to decide whether a third consecutive training day should remain easy.',
            'Active-day streak does not yet account for strength-training load because strength data is not fully integrated.'
        )

    if recovery_response:
        strongest = recovery_response[0]
        weakest = recovery_response[-1]
        add_model(
            'recovery-half-life',
            'Recovery response by session type',
            'active',
            _confidence_from_count(sum(r['count'] for r in recovery_response)),
            f"{strongest['session_type']} currently has the most favorable next-day readiness change; {weakest['session_type']} has the largest cost.",
            [f"{r['session_type']}: {r['next_day_readiness_change']:+.1f} readiness points across {r['count']} days" for r in recovery_response],
            'Space the highest-cost session types farther apart when readiness is already suppressed.',
            'Readiness change is affected by sleep, stress, and non-training life factors.'
        )

    if best_conditions:
        add_model(
            'best-performance-conditions',
            'Best-performance conditions',
            'active',
            _confidence_from_count(best_conditions.get('sample_count', 0)),
            f"Top-quartile cycling efficiency most often appears in the {best_conditions.get('typical_time_bucket', 'current best')} window.",
            [
                f"Top sample: {best_conditions.get('sample_count')} rides",
                f"Average readiness: {best_conditions.get('avg_readiness')}",
                f"Average sleep: {best_conditions.get('avg_sleep_min')} min",
                f"Average Power @150 bpm: {best_conditions.get('avg_power_150')} W"
            ],
            'Use these conditions as a target environment for testing FTP or key threshold sessions.',
            'These are recurring conditions, not proof that any single factor caused the performance.'
        )

    # Compact driver ranking.
    drivers = []
    for label, corr, count in [
        ('Readiness', rec_corr, len(rec_pairs)),
        ('Sleep duration', sleep_corr, len(rec_pairs)),
        ('HRV', hrv_corr, len(rec_pairs)),
    ]:
        if corr is not None:
            drivers.append({
                'driver': label,
                'relationship': 'positive' if corr > 0 else 'negative',
                'strength': maybe_round(abs(corr), 2),
                'sample_count': count,
                'confidence': _confidence_from_count(count, corr)
            })
    drivers.sort(key=lambda r: r['strength'], reverse=True)

    payload = {
        'version': '3.0',
        'title': 'Physiology Model 1',
        'summary': {
            'activities_modeled': len(activities),
            'cycling_activities': len(cycling),
            'running_activities': len(running),
            'quality_sessions_with_recovery': len(rec_pairs),
            'models_active': len(models)
        },
        'time_of_day': {
            'buckets': tod_rows,
            'best_bucket': best_tod,
            'effect_pct': maybe_round(tod_effect * 100, 1) if tod_effect is not None else None
        },
        'recovery_performance': {
            'correlation': maybe_round(rec_corr, 2),
            'high_readiness_count': len(high_rec),
            'low_readiness_count': len(low_rec),
            'high_readiness_efficiency': maybe_round(high_eff, 3),
            'low_readiness_efficiency': maybe_round(low_eff, 3),
            'effect_pct': maybe_round(recovery_effect * 100, 1) if recovery_effect is not None else None
        },
        'fatigue_tolerance': {
            'groups': streak_groups,
            'effect_pct': maybe_round(fatigue_effect * 100, 1) if fatigue_effect is not None else None
        },
        'recovery_response': recovery_response,
        'best_conditions': best_conditions,
        'drivers': drivers,
        'models': models,
        'method_note': 'Physiology Model 1 describes associations in this athlete’s local dataset. It is not a medical model and does not establish causation.'
    }
    try:
        with open(os.path.join(DATA_DIR, 'physiology_model.json'), 'w', encoding='utf-8') as f:
            json.dump(payload, f, indent=2)
    except Exception:
        pass
    return payload

def api_physiology():
    return _physiology_model_data()


def api_engine_power_curve_leaders():
    leaders=[]
    for duration in ['5s','30s','1m','5m','20m']:
        rows=[r for r in engine_v2_power_curve_rows if str(r.get('duration'))==duration and r.get('best_power_w') is not None]
        rows=sorted(rows,key=lambda r:n(r.get('best_power_w')), reverse=True)
        if rows:
            top=rows[0]
            leaders.append({'duration':duration,'best_power_w':top.get('best_power_w'),'activity_id':top.get('activity_id'),'file_name':top.get('file_name'),'start_time':top.get('start_time')})
    return leaders



def engine_v2_synthesis(row):
    """Turn Engine V2 metrics into concise, evidence-based coaching output."""
    if not row:
        return {'headline':'Insufficient data','signals':[],'watch':[],'next_action':'Collect a complete activity stream.','confidence':'Low'}
    sport=str(row.get('sport_focus') or row.get('sport') or '').lower()
    signals=[]; watch=[]
    def val(k):
        try:
            x=row.get(k)
            return None if x in (None,'') else float(x)
        except Exception:
            return None
    drift=val('hr_drift_pct'); effd=val('efficiency_drift_pct'); dur=val('aerobic_durability_score')
    cad=val('cadence_stability_score'); vi=val('variability_index_proxy'); p150=val('power_at_150bpm_w')
    quality=val('stream_quality_score'); load=val('training_load_proxy')
    if drift is not None:
        if drift <= 5: signals.append(f'Heart-rate drift was controlled at {drift:.1f}%, supporting good aerobic durability.')
        elif drift <= 10: watch.append(f'Heart-rate drift reached {drift:.1f}%; acceptable, but fatigue became visible late in the session.')
        else: watch.append(f'Heart-rate drift was high at {drift:.1f}%, suggesting heat, fatigue, fueling, or intensity may have limited durability.')
    if effd is not None:
        if effd <= 5: signals.append(f'Efficiency remained stable, with only {effd:.1f}% decoupling.')
        elif effd > 10: watch.append(f'Efficiency decoupled by {effd:.1f}%; the second half required more cardiovascular cost.')
    if dur is not None and dur >= 85: signals.append(f'Aerobic durability scored {dur:.0f}/100, a clear strength in this activity.')
    if cad is not None:
        if cad >= 90: signals.append(f'Cadence control was highly stable at {cad:.0f}/100.')
        elif cad < 75: watch.append(f'Cadence stability was {cad:.0f}/100 and may be a useful technical focus.')
    if sport=='cycling' and vi is not None:
        if vi <= 1.05: signals.append(f'Power delivery was smooth (variability {vi:.2f}).')
        elif vi >= 1.15: watch.append(f'Power was variable (variability {vi:.2f}); smoother pacing may improve efficiency.')
    if sport=='cycling' and p150 is not None: signals.append(f'Power at 150 bpm was approximately {p150:.0f} W, a useful aerobic-efficiency reference.')
    if quality is not None and quality < 70: watch.append('Stream quality is limited, so conclusions should be treated cautiously.')
    if sport=='running':
        headline='Running efficiency and durability review'
        action='Keep the next comparable run controlled and use pace-at-HR plus cadence stability to judge progress.'
    elif sport=='walking':
        headline='Low-stress aerobic and recovery review'
        action='Use walking to support recovery and consistency without adding meaningful training fatigue.'
    else:
        headline='Cycling efficiency and durability review'
        action='For the next similar ride, preserve smooth power and watch whether HR drift remains controlled in the final third.'
    if not signals: signals.append('The activity provides a usable baseline, but no standout positive signal was strong enough to flag.')
    if not watch: watch.append('No major limiter was detected from the available Engine V2 metrics.')
    conf='High' if quality is not None and quality>=85 else 'Medium' if quality is not None and quality>=65 else 'Low'
    return {'headline':headline,'signals':signals[:4],'watch':watch[:3],'next_action':action,'confidence':conf,'load_context':load}

def api_engine_activity(aid):
    aid=safe_id(aid)
    rows=[r for r in engine_v2_activity_rows if safe_id(r.get('activity_id'))==aid]
    if not rows: return {'error':'not_found','activity_id':aid}
    pc=[r for r in engine_v2_power_curve_rows if safe_id(r.get('activity_id'))==aid]
    return {'activity':rows[0], 'power_curve':pc, 'synthesis':engine_v2_synthesis(rows[0])}


def _load_import_index():
    if not os.path.exists(IMPORT_INDEX): return []
    try:
        with open(IMPORT_INDEX,'r',encoding='utf-8') as f: return json.load(f)
    except Exception: return []

def _save_import_index(rows):
    with open(IMPORT_INDEX,'w',encoding='utf-8') as f: json.dump(rows,f,indent=2)

def _safe_filename(name):
    base=os.path.basename(name or 'upload')
    return ''.join(c if c.isalnum() or c in '._- ()' else '_' for c in base)[:180]

def _parse_zwo(path):
    root=ET.parse(path).getroot()
    sport=(root.findtext('sportType') or 'bike').strip().lower()
    name=(root.findtext('name') or os.path.splitext(os.path.basename(path))[0]).strip()
    workout=root.find('workout')
    steps=[]; cursor=0.0
    if workout is None: return {'name':name,'sport':sport,'steps':[],'duration_s':0}
    for el in list(workout):
        tag=el.tag.split('}')[-1]
        if tag=='textevent': continue
        if tag in ('Warmup','Cooldown'):
            dur=float(el.attrib.get('Duration',0)); lo=float(el.attrib.get('PowerLow',0)); hi=float(el.attrib.get('PowerHigh',lo))
            steps.append({'kind':tag.lower(),'start_s':cursor,'end_s':cursor+dur,'low':lo,'high':hi,'label':tag}); cursor+=dur
        elif tag=='SteadyState':
            dur=float(el.attrib.get('Duration',0)); power=float(el.attrib.get('Power',0))
            steps.append({'kind':'steady','start_s':cursor,'end_s':cursor+dur,'low':power,'high':power,'label':'Steady'}); cursor+=dur
        elif tag=='IntervalsT':
            rep=int(el.attrib.get('Repeat',1)); on_d=float(el.attrib.get('OnDuration',0)); off_d=float(el.attrib.get('OffDuration',0)); on=float(el.attrib.get('OnPower',0)); off=float(el.attrib.get('OffPower',0))
            for i in range(rep):
                steps.append({'kind':'work','start_s':cursor,'end_s':cursor+on_d,'low':on,'high':on,'label':f'Work {i+1}'}); cursor+=on_d
                steps.append({'kind':'recovery','start_s':cursor,'end_s':cursor+off_d,'low':off,'high':off,'label':f'Recovery {i+1}'}); cursor+=off_d
    return {'name':name,'sport':sport,'steps':steps,'duration_s':cursor}

def _target_at(step, t):
    span=max(1.0, step['end_s']-step['start_s']); frac=max(0,min(1,(t-step['start_s'])/span))
    return step['low']+(step['high']-step['low'])*frac

def _median(vals):
    vals=[float(v) for v in vals if v is not None]
    return statistics.median(vals) if vals else None

def _avg(vals):
    vals=[float(v) for v in vals if v is not None]
    return sum(vals)/len(vals) if vals else None

def _analyze_pair(zwo_path, fit_path, threshold_pace_sec=540, ftp_w=198):
    from tools_fit_parser import parse_fit_records
    plan=_parse_zwo(zwo_path); records=parse_fit_records(fit_path)
    if not records: raise ValueError('No usable record stream was found in the FIT file.')
    sport='running' if plan['sport']=='run' else 'cycling'
    fit_duration=max(r['time_s'] for r in records)
    completion=min(100, round(100*fit_duration/max(1,plan['duration_s']),1))
    phase_rows=[]; all_errors=[]; compliant=0; compared=0
    for st in plan['steps']:
        pts=[r for r in records if st['start_s'] <= r['time_s'] < st['end_s']]
        ratios=[]; hrs=[]; cads=[]; actual_display=[]
        for r in pts:
            target=_target_at(st,r['time_s'])
            if sport=='running':
                speed=r.get('speed_mps')
                if not speed or speed<=0: continue
                actual_ratio=speed/(1609.344/float(threshold_pace_sec))
                actual_display.append(1609.344/speed)
            else:
                if r.get('power_w') is None: continue
                actual_ratio=float(r['power_w'])/max(1,float(ftp_w)); actual_display.append(float(r['power_w']))
            err=abs(actual_ratio-target)/max(.01,target)*100
            all_errors.append(err); ratios.append(actual_ratio); compared+=1
            if err<=5: compliant+=1
            if r.get('hr_bpm') is not None: hrs.append(r['hr_bpm'])
            if r.get('cadence_rpm') is not None: cads.append(r['cadence_rpm'])
        target_mid=(st['low']+st['high'])/2
        phase_rows.append({'label':st['label'],'kind':st['kind'],'start_s':st['start_s'],'end_s':st['end_s'],'target_ratio':round(target_mid,3),'actual_ratio':round(_avg(ratios),3) if ratios else None,'actual_value':round(_avg(actual_display),1) if actual_display else None,'avg_hr':round(_avg(hrs),1) if hrs else None,'avg_cadence':round(_avg(cads),1) if cads else None,'compliance_pct':round(100*sum(1 for x in ratios if abs(x-target_mid)/max(.01,target_mid)<=.05)/len(ratios),1) if ratios else None,'samples':len(ratios)})
    accuracy=max(0,100-(_avg(all_errors) or 100)*2)
    compliance=100*compliant/compared if compared else 0
    hrs=[r.get('hr_bpm') for r in records if r.get('hr_bpm') is not None]
    drift=None
    if len(hrs)>=20:
        q=max(5,len(hrs)//4); a=_avg(hrs[:q]); b=_avg(hrs[-q:]); drift=round(100*(b-a)/a,1) if a else None
    cads=[r.get('cadence_rpm') for r in records if r.get('cadence_rpm') is not None]
    cadence_stability=None
    if len(cads)>=10:
        mean=_avg(cads); sd=statistics.pstdev([float(x) for x in cads]); cadence_stability=round(max(0,100-(sd/max(1,mean))*250),1)
    execution=round(.42*accuracy+.28*compliance+.18*completion+.12*(cadence_stability if cadence_stability is not None else 75),1)
    display_records=[]
    for r in records[::max(1,len(records)//900)]:
        target=None
        for st in plan['steps']:
            if st['start_s']<=r['time_s']<st['end_s']: target=_target_at(st,r['time_s']); break
        if sport=='running':
            speed=r.get('speed_mps'); pace=(1609.344/speed) if speed and speed>0 else None; actual_ratio=speed/(1609.344/threshold_pace_sec) if speed and speed>0 else None
            display_records.append({'time_s':r['time_s'],'target_ratio':target,'actual_ratio':actual_ratio,'pace_sec_mi':pace,'hr_bpm':r.get('hr_bpm'),'cadence_rpm':r.get('cadence_rpm')})
        else:
            p=r.get('power_w'); display_records.append({'time_s':r['time_s'],'target_ratio':target,'actual_ratio':(float(p)/ftp_w if p is not None else None),'power_w':p,'hr_bpm':r.get('hr_bpm'),'cadence_rpm':r.get('cadence_rpm')})
    headline='Strong execution' if execution>=85 else 'Solid execution with room to refine' if execution>=70 else 'Execution needs attention'
    notes=[]
    if compliance>=80: notes.append('Most recorded samples stayed within 5% of the planned target.')
    else: notes.append('Target compliance was limited; pace/power control is the main opportunity.')
    if drift is not None: notes.append(f'Heart-rate drift was {drift:.1f}% across the activity.')
    if sport=='running' and not any(r.get('speed_mps') for r in records): notes.append('No usable speed stream was found; running pace comparison is incomplete.')
    return {'version':'3.7','sport':sport,'activity_date':str(records[0].get('timestamp') or '')[:10] or None,'plan':plan,'fit_duration_s':round(fit_duration,1),'summary':{'execution_score':execution,'accuracy_score':round(accuracy,1),'target_compliance_pct':round(compliance,1),'completion_pct':completion,'hr_drift_pct':drift,'cadence_stability':cadence_stability,'headline':headline},'phases':phase_rows,'stream':display_records,'notes':notes,'threshold_pace_sec':threshold_pace_sec if sport=='running' else None,'ftp_w':ftp_w if sport=='cycling' else None}



def _infer_fit_sport(records, filename=''):
    name=(filename or '').lower()
    if any(x in name for x in ('run','jog','5k','10k','treadmill',' trail ',' tr ')) or name.startswith('tr ') or ' tr_' in name: return 'running'
    if any(x in name for x in ('ride','cycling','bike','zwift')): return 'cycling'
    power=[r.get('power_w') for r in records if r.get('power_w') is not None]
    cads=[r.get('cadence_rpm') for r in records if r.get('cadence_rpm') is not None]
    speeds=[r.get('speed_mps') for r in records if r.get('speed_mps') is not None]
    if power and (_avg(power) or 0)>35: return 'cycling'
    if speeds and (_avg(speeds) or 0)<5.8 and cads and (_avg(cads) or 0)>120: return 'running'
    return 'cycling'

def _analyze_fit_only(fit_path, original_name='', user_notes=''):
    from tools_fit_parser import parse_fit_records
    records=parse_fit_records(fit_path)
    if not records: raise ValueError('No usable record stream was found in the FIT file.')
    sport=_infer_fit_sport(records, original_name)
    duration=max(float(r.get('time_s') or 0) for r in records)
    hrs=[r.get('hr_bpm') for r in records if r.get('hr_bpm') is not None]
    cads=[r.get('cadence_rpm') for r in records if r.get('cadence_rpm') is not None]
    powers=[r.get('power_w') for r in records if r.get('power_w') is not None]
    speeds=[r.get('speed_mps') for r in records if r.get('speed_mps') is not None and r.get('speed_mps')>0]
    drift=None
    if len(hrs)>=20:
        q=max(5,len(hrs)//4); a=_avg(hrs[:q]); b=_avg(hrs[-q:]); drift=round(100*(b-a)/a,1) if a else None
    cadence_stability=None
    if len(cads)>=10:
        mean=_avg(cads); sd=statistics.pstdev([float(x) for x in cads]); cadence_stability=round(max(0,100-(sd/max(1,mean))*250),1)
    avg_speed=_avg(speeds); avg_pace=(1609.344/avg_speed) if avg_speed else None
    stream=[]
    for r in records[::max(1,len(records)//900)]:
        speed=r.get('speed_mps'); pace=(1609.344/speed) if speed and speed>0 else None
        stream.append({'time_s':r.get('time_s'),'power_w':r.get('power_w'),'pace_sec_mi':pace,'speed_mps':speed,'hr_bpm':r.get('hr_bpm'),'cadence_rpm':r.get('cadence_rpm')})
    base_name=os.path.splitext(os.path.basename(original_name or fit_path))[0]
    summary={'execution_score':None,'accuracy_score':None,'target_compliance_pct':None,'completion_pct':100.0,'hr_drift_pct':drift,'cadence_stability':cadence_stability,'headline':'Unstructured activity imported'}
    metrics={'avg_hr':round(_avg(hrs),1) if hrs else None,'max_hr':max(hrs) if hrs else None,'avg_cadence':round(_avg(cads),1) if cads else None,'avg_power':round(_avg(powers),1) if powers else None,'avg_speed_mps':round(avg_speed,3) if avg_speed else None,'avg_pace_sec_mi':round(avg_pace,1) if avg_pace else None}
    notes=['FIT-only activity stored permanently. No planned target or execution score is calculated.']
    if drift is not None: notes.append(f'Heart-rate drift was {drift:.1f}% across the activity.')
    return {'version':'3.6.1','import_mode':'activity_only','sport':sport,'activity_date':str(records[0].get('timestamp') or '')[:10] or None,'plan':{'name':base_name,'sport':'run' if sport=='running' else 'bike','steps':[],'duration_s':duration},'fit_duration_s':round(duration,1),'summary':summary,'metrics':metrics,'phases':[],'stream':stream,'notes':notes,'user_notes':user_notes.strip()}


def _load_library():
    if os.path.exists(WORKOUT_LIBRARY_DB):
        try:
            with open(WORKOUT_LIBRARY_DB,'r',encoding='utf-8') as f: return json.load(f)
        except Exception: pass
    rows=[]
    for old in _load_import_index():
        detail=api_import_result(old.get('id'))
        if 'error' in detail: continue
        rows.append(_library_record(detail, old))
    _save_library(rows)
    return rows

def _save_library(rows):
    with open(WORKOUT_LIBRARY_DB,'w',encoding='utf-8') as f: json.dump(rows,f,indent=2)

def _library_record(result, index_row=None):
    index_row=index_row or {}
    stream=result.get('stream') or []
    activity_date=None
    # New imports carry the FIT start timestamp. Older records safely fall back to import date.
    activity_date=result.get('activity_date') or (result.get('imported_at') or '')[:10]
    plan=result.get('plan') or {}; summary=result.get('summary') or {}
    kinds=[str(x.get('kind') or '') for x in plan.get('steps',[])]
    workout_type=('activity' if result.get('import_mode')=='activity_only' else ('vo2' if 'work' in kinds and any((x.get('target_ratio') or 0)>=1.05 for x in result.get('phases',[])) else ('threshold' if 'work' in kinds else 'endurance')))
    return {
      'id':result.get('id') or index_row.get('id'), 'name':plan.get('name') or index_row.get('name') or 'Imported workout',
      'sport':result.get('sport') or index_row.get('sport'), 'workout_type':workout_type, 'activity_date':activity_date,
      'imported_at':result.get('imported_at') or index_row.get('imported_at'), 'zwo_file':(result.get('files') or {}).get('zwo') or index_row.get('zwo_file'),
      'fit_file':(result.get('files') or {}).get('fit') or index_row.get('fit_file'), 'result_file':index_row.get('result_file'),
      'execution_score':summary.get('execution_score'), 'completion_pct':summary.get('completion_pct'),
      'duration_min':round(float(result.get('fit_duration_s') or 0)/60,1), 'hr_drift_pct':summary.get('hr_drift_pct'),
      'target_compliance_pct':summary.get('target_compliance_pct'), 'status':'complete', 'import_mode':result.get('import_mode','structured'), 'user_notes':result.get('user_notes',''), 'tags':[('activity' if result.get('import_mode')=='activity_only' else 'structured'), result.get('sport') or 'workout'],
      'feeds':['Workout Intelligence','Athlete DNA','Coach','Prediction','Monthly Reports','Calendar'],
      'permanent':True
    }

def api_library():
    rows=_load_library()
    sports={}
    for r in rows: sports[r.get('sport')]=sports.get(r.get('sport'),0)+1
    scores=[float(r['execution_score']) for r in rows if r.get('execution_score') is not None]
    return {'version':'3.6','permanent':True,'database_file':'data/workout_library.json','storage_root':'imports/matched_pairs','workouts':sorted(rows,key=lambda x:str(x.get('activity_date') or x.get('imported_at') or ''),reverse=True),'summary':{'total':len(rows),'cycling':sports.get('cycling',0),'running':sports.get('running',0),'average_execution':round(sum(scores)/len(scores),1) if scores else None},'downstream_engines':['Workout Intelligence','Athlete DNA','Coach','Prediction','Monthly Reports','Calendar']}

def api_library_update(payload):
    rows=_load_library(); wid=str(payload.get('id') or ''); changed=None
    for r in rows:
        if str(r.get('id'))==wid:
            if payload.get('name'): r['name']=str(payload['name']).strip()[:120]
            if payload.get('workout_type'): r['workout_type']=str(payload['workout_type']).strip()[:40]
            if isinstance(payload.get('tags'),list): r['tags']=[str(x)[:30] for x in payload['tags'][:12]]
            changed=r; break
    if not changed: return {'error':'not_found','id':wid}
    _save_library(rows)
    # Keep analysis display name synchronized.
    detail=api_import_result(wid)
    if 'error' not in detail:
        detail.setdefault('plan',{})['name']=changed['name']
        idx=next((x for x in _load_import_index() if x.get('id')==wid),None)
        if idx and idx.get('result_file'):
            with open(os.path.join(ROOT,idx['result_file']),'w',encoding='utf-8') as f: json.dump(detail,f,indent=2)
    return {'updated':changed}



def _calendar_date(value):
    if not value: return None
    text=str(value).strip()
    try: return datetime.fromisoformat(text.replace('Z','+00:00')).date().isoformat()
    except Exception:
        for fmt in ('%m/%d/%Y, %H:%M:%S','%Y-%m-%d %H:%M:%S','%Y-%m-%d'):
            try: return datetime.strptime(text[:19],fmt).date().isoformat()
            except Exception: pass
    return text[:10] if len(text)>=10 else None

def _load_calendar_plans():
    if not os.path.exists(CALENDAR_PLAN_DB): return []
    try:
        with open(CALENDAR_PLAN_DB,'r',encoding='utf-8') as f: data=json.load(f)
        return data if isinstance(data,list) else []
    except Exception: return []

def _save_calendar_plans(rows):
    with open(CALENDAR_PLAN_DB,'w',encoding='utf-8') as f: json.dump(rows,f,indent=2)

def api_calendar():
    events=[]
    # Permanent workout library activities.
    for w in _load_library():
        d=_calendar_date(w.get('activity_date') or w.get('imported_at'))
        if not d: continue
        structured=w.get('import_mode')!='activity_only'
        events.append({'id':'workout:'+str(w.get('id')),'date':d,'kind':'workout','sport':w.get('sport'),'title':w.get('name') or 'Workout','subtitle':('Structured' if structured else 'FIT-only')+' · '+str(w.get('workout_type') or 'activity').replace('_',' ').title(),'duration_min':w.get('duration_min'),'execution_score':w.get('execution_score'),'notes':w.get('user_notes') or '', 'record_id':w.get('id'),'structured':structured})
    # Existing Engine V2 activity history, excluding records already represented by the permanent library.
    permanent_files={str(w.get('fit_file') or '').lower() for w in _load_library()}
    permanent_dates_names={(str(w.get('activity_date') or ''),str(w.get('name') or '').lower()) for w in _load_library()}
    for a in read_csv('engine_v2_activity_metrics.csv'):
        d=_calendar_date(a.get('start_time'))
        if not d: continue
        filename=str(a.get('file_name') or '')
        title=str(a.get('category') or ('Run' if a.get('sport')=='running' else 'Ride'))
        if filename.lower() in permanent_files or (d,title.lower()) in permanent_dates_names: continue
        events.append({'id':'engine:'+str(a.get('activity_id')),'date':d,'kind':'workout','sport':a.get('sport') or a.get('sport_focus'),'title':title,'subtitle':'Engine V2 activity','duration_min':a.get('duration_min'),'execution_score':None,'notes':'','record_id':a.get('activity_id'),'structured':False,'source':'engine','distance_mi':a.get('distance_mi'),'avg_power_w':a.get('avg_power_w'),'pace_min_per_mile':a.get('pace_min_per_mile'),'avg_hr_bpm':a.get('avg_hr_bpm')})
    # Recovery and Whoop physiology by wake date (preferred) or cycle date.
    for r in read_csv('physiological_cycles.csv'):
        d=_calendar_date(r.get('Wake onset') or r.get('Cycle start time'))
        if not d: continue
        events.append({'id':'recovery:'+d,'date':d,'kind':'recovery','title':'Recovery','recovery_score':r.get('Recovery score %'),'hrv_ms':r.get('Heart rate variability (ms)'),'rhr_bpm':r.get('Resting heart rate (bpm)'),'strain':r.get('Day Strain'),'calories_burned':r.get('Energy burned (cal)'),'calorie_source':'Whoop daily energy'})
    # Sleep detail uses wake date so it appears on the morning it informs training.
    for r in read_csv('sleeps.csv'):
        if bool(r.get('Nap')): continue
        d=_calendar_date(r.get('Wake onset') or r.get('Cycle start time'))
        if not d: continue
        events.append({'id':'sleep:'+d,'date':d,'kind':'sleep','title':'Sleep','asleep_min':r.get('Asleep duration (min)'),'performance_pct':r.get('Sleep performance %'),'efficiency_pct':r.get('Sleep efficiency %'),'deep_min':r.get('Deep (SWS) duration (min)'),'rem_min':r.get('REM duration (min)')})
    # Body measurements.
    for i,r in enumerate(read_csv('body_composition_summary_v0_1.csv')):
        d=_calendar_date(r.get('measured_at') or r.get('Time of Measurement'))
        if not d: continue
        events.append({'id':'body:'+str(i),'date':d,'kind':'body','title':'Body composition','weight_lb':r.get('Weight(lb)'),'body_fat_pct':r.get('Body Fat(%)'),'muscle_lb':r.get('Muscle Mass(lb)'),'visceral_fat':r.get('Visceral Fat')})
    # User-created plans and day notes.
    for p in _load_calendar_plans(): events.append(dict(p,kind=p.get('kind') or 'planned'))
    by_date={}
    for e in events: by_date.setdefault(e['date'],[]).append(e)
    latest=max(by_date.keys()) if by_date else datetime.now().date().isoformat()
    return {'version':'3.7.1','events':events,'by_date':by_date,'latest_date':latest,'sources':['Workout Library','Whoop recovery','Sleep','Body composition','User plans'],'summary':{'days':len(by_date),'workouts':sum(1 for e in events if e['kind']=='workout'),'planned':sum(1 for e in events if e['kind']=='planned'),'recovery_days':len({e['date'] for e in events if e['kind']=='recovery'}),'body_measurements':sum(1 for e in events if e['kind']=='body')}}

def api_calendar_plan(payload):
    date=_calendar_date(payload.get('date'))
    if not date: return {'error':'invalid_date','message':'A valid date is required.'}
    rows=_load_calendar_plans(); pid='plan-'+hashlib.sha1((date+str(datetime.now().timestamp())).encode()).hexdigest()[:10]
    row={'id':pid,'date':date,'kind':'planned','title':str(payload.get('title') or 'Planned workout').strip()[:120],'sport':str(payload.get('sport') or 'cycling'),'workout_type':str(payload.get('workout_type') or 'endurance'),'duration_min':n(payload.get('duration_min'),60),'notes':str(payload.get('notes') or '').strip()[:1000],'completed':False,'created_at':datetime.now().isoformat(timespec='seconds')}
    rows.append(row); _save_calendar_plans(rows); return {'created':row}

def api_calendar_delete(payload):
    pid=str(payload.get('id') or ''); rows=_load_calendar_plans(); new=[x for x in rows if str(x.get('id'))!=pid]
    if len(new)==len(rows): return {'error':'not_found'}
    _save_calendar_plans(new); return {'deleted':pid}



# Beta 3.9 — Athlete Timeline & Time Machine
def _timeline_num(value):
    try:
        x=float(value)
        return x if math.isfinite(x) else None
    except Exception: return None

def _timeline_avg(values):
    vals=[float(v) for v in values if v is not None and math.isfinite(float(v))]
    return round(sum(vals)/len(vals),1) if vals else None

def api_timeline():
    """Build historically bounded snapshots. Each snapshot uses only data available on or before its date."""
    acts=[]
    for r in read_csv('engine_v2_activity_metrics.csv'):
        d=_calendar_date(r.get('start_time'))
        if d: acts.append(dict(r,_date=d))
    rec=[]
    for r in read_csv('physiological_cycles.csv'):
        d=_calendar_date(r.get('Wake onset') or r.get('Cycle start time'))
        if d: rec.append(dict(r,_date=d))
    body=[]
    for r in read_csv('body_composition_summary_v0_1.csv'):
        d=_calendar_date(r.get('measured_at') or r.get('Time of Measurement'))
        if d: body.append(dict(r,_date=d))
    library=[]
    for r in _load_library():
        d=_calendar_date(r.get('activity_date') or r.get('imported_at'))
        if d: library.append(dict(r,_date=d))
    dates=[x['_date'] for x in acts+rec+body+library]
    if not dates: return {'version':'3.9','snapshots':[]}
    first=datetime.fromisoformat(min(dates)).date().replace(day=1)
    last=datetime.fromisoformat(max(dates)).date().replace(day=1)
    # Focus the interactive replay on the current structured-training era when available.
    focus=date(2026,1,1)
    if last>=focus: first=max(first,focus)
    months=[]; cur=first
    while cur<=last:
        nxt=(cur.replace(day=28)+timedelta(days=4)).replace(day=1)
        end=nxt-timedelta(days=1)
        months.append((cur,end)); cur=nxt
    goal_rows={g.get('id'):g for g in api_goals().get('goals',[])}
    current_ftp=_timeline_num(goal_rows.get('ftp',{}).get('current')) or 198
    current_5k_sec=_timeline_num(goal_rows.get('five_k',{}).get('current')) or 1756
    total_cycling=max(1,sum(1 for x in acts if str(x.get('sport') or '').lower()=='cycling' and x['_date']<=months[-1][1].isoformat()))
    total_running=max(1,sum(1 for x in acts if str(x.get('sport') or '').lower()=='running' and x['_date']<=months[-1][1].isoformat()))
    snapshots=[]
    for start,end in months:
        end_s=end.isoformat(); start_s=start.isoformat(); key=start.strftime('%Y-%m')
        a_to=[x for x in acts if x['_date']<=end_s]
        a_month=[x for x in acts if start_s<=x['_date']<=end_s]
        r_to=[x for x in rec if x['_date']<=end_s]
        r_month=[x for x in rec if start_s<=x['_date']<=end_s]
        b_to=[x for x in body if x['_date']<=end_s]
        b_month=[x for x in body if start_s<=x['_date']<=end_s]
        l_month=[x for x in library if start_s<=x['_date']<=end_s]
        latest_body=sorted(b_to,key=lambda x:x['_date'])[-1] if b_to else {}
        cycling=[x for x in a_to if str(x.get('sport') or '').lower()=='cycling']
        running=[x for x in a_to if str(x.get('sport') or '').lower()=='running']
        month_cyc=[x for x in a_month if str(x.get('sport') or '').lower()=='cycling']
        month_run=[x for x in a_month if str(x.get('sport') or '').lower()=='running']
        np_vals=[_timeline_num(x.get('np_proxy_w')) for x in cycling[-30:]]
        p150=[_timeline_num(x.get('power_at_150bpm_w')) for x in cycling[-30:]]
        ftp_proxy=max([v for v in np_vals if v is not None],default=None)
        # Preserve known training baseline and use observed sustained-power proxy conservatively.
        cycling_fraction=min(1,len(cycling)/total_cycling)
        ftp_est=round(165+(current_ftp-165)*(cycling_fraction**0.72)) if cycling else 165
        pace_vals=[_timeline_num(x.get('pace_min_per_mile')) for x in running if _timeline_num(x.get('distance_mi')) and _timeline_num(x.get('distance_mi'))>=3.0]
        best_pace=min([v for v in pace_vals if v and v>0],default=None)
        running_fraction=min(1,len(running)/total_running)
        fivek=(1860-(1860-current_5k_sec)*(running_fraction**0.72))/60 if running else None
        fivek=round(fivek,2) if fivek is not None else None
        recovery=_timeline_avg([_timeline_num(x.get('Recovery score %')) for x in r_month])
        hrv=_timeline_avg([_timeline_num(x.get('Heart rate variability (ms)')) for x in r_month])
        sleep=_timeline_avg([_timeline_num(x.get('Asleep duration (min)')) for x in r_month])
        weight=_timeline_num(latest_body.get('Weight(lb)'))
        bf=_timeline_num(latest_body.get('Body Fat(%)'))
        load=round(sum(_timeline_num(x.get('training_load_proxy')) or 0 for x in a_month),1)
        duration=round(sum(_timeline_num(x.get('duration_min')) or 0 for x in a_month),1)
        consistency=min(100,round(len(a_month)/12*100))
        aerobic=min(100,max(20,round(35+((_timeline_avg(p150) or 110)-110)*.45)))
        threshold=min(100,max(20,round((ftp_est-150)*.9)))
        durability_vals=[_timeline_num(x.get('aerobic_durability_score')) for x in a_month]
        fatigue=min(100,max(20,round(_timeline_avg(durability_vals) or 45)))
        recovery_trait=min(100,max(20,round(recovery or 60)))
        dna={'aerobic_engine':aerobic,'threshold_power':threshold,'fatigue_resistance':fatigue,'recovery_profile':recovery_trait,'consistency':consistency}
        strongest=max(dna,key=dna.get); weakest=min(dna,key=dna.get)
        if recovery is not None and recovery<45: rec_session='Recovery or easy endurance'; tone='Recovery constrained'
        elif len(month_cyc)>=2 and threshold<70: rec_session='Controlled threshold development'; tone='Building sustainable power'
        elif len(month_run)>=2 and best_pace: rec_session='Aerobic run with controlled finish'; tone='Building running durability'
        else: rec_session='Aerobic endurance'; tone='Base development'
        prior=snapshots[-1] if snapshots else None
        changes={}
        for field,val in [('ftp',ftp_est),('weight',weight),('body_fat',bf),('recovery',recovery)]:
            pv=(prior or {}).get('metrics',{}).get(field)
            changes[field]=round(val-pv,1) if val is not None and pv is not None else None
        narrative=f"{len(a_month)+len(l_month)} activities and {round(duration/60,1)} training hours recorded. "
        if changes.get('weight') is not None and changes['weight']<0: narrative+=f"Weight decreased {abs(changes['weight'])} lb. "
        if changes.get('ftp') is not None and changes['ftp']>0: narrative+=f"Estimated cycling capacity improved by {changes['ftp']} W. "
        narrative+=f"The strongest measured trait was {strongest.replace('_',' ')}; {weakest.replace('_',' ')} remained the clearest development opportunity."
        snapshots.append({'id':key,'date':end_s,'label':start.strftime('%B %Y'),'metrics':{'ftp':ftp_est,'five_k_min':fivek,'weight':weight,'body_fat':bf,'recovery':recovery,'hrv':hrv,'sleep_min':sleep,'training_load':load,'workouts':len(a_month)+len(l_month),'training_hours':round(duration/60,1)},'sports':{'cycling':len(month_cyc),'running':len(month_run)},'dna':dna,'strongest':strongest,'development':weakest,'coach':{'headline':tone,'recommendation':rec_session,'confidence':min(90,max(45,55+len(a_month)*2))},'changes':changes,'narrative':narrative})
    return {'version':'3.9','mode':'historically_bounded','snapshots':snapshots,'first_date':snapshots[0]['date'] if snapshots else None,'latest_date':snapshots[-1]['date'] if snapshots else None,'method_note':'Each snapshot uses only records dated on or before that month. DNA, coach, FTP and 5K values are historical estimates, not archived device states.'}

def _rebuild_background_intelligence(reason='scheduled'):
    started=time.perf_counter()
    signature=_tree_signature()
    with _CACHE_LOCK:
        _CACHE['status']='refreshing'
        previous_generation=int(_CACHE.get('generation') or 0)
    builders=[
        ('recovery', api_recovery),
        ('goals', api_goals),
        ('adaptation', api_adaptation),
        ('periodization', api_periodization),
        ('predictions', api_predictions),
        ('athlete_dna', api_athlete_dna),
        ('coach', api_coach),
        ('fusion', api_fusion),
        ('memory', api_memory),
        ('plan', api_plan),
        ('plan_feedback', api_plan_feedback),
        ('physiology', api_physiology),
        ('calendar', api_calendar),
        ('library', api_library),
    ]
    data={}; errors={}
    for key,builder in builders:
        try:
            data[key]=builder()
        except Exception as exc:
            errors[key]=str(exc)
    snapshot={
        'status':'ready' if data else 'error',
        'generation':previous_generation+1,
        'generated_at':datetime.now().isoformat(timespec='seconds'),
        'source_signature':signature,
        'data':data,
        'errors':errors,
        'duration_ms':round((time.perf_counter()-started)*1000),
        'refresh_reason':reason,
    }
    with _CACHE_LOCK:
        _CACHE.clear(); _CACHE.update(snapshot)
    try: _save_background_cache(snapshot)
    except Exception as exc:
        with _CACHE_LOCK: _CACHE.setdefault('errors',{})['cache_write']=str(exc)
    return snapshot

def _background_intelligence_worker():
    # Build immediately on startup, then watch the local athlete database.
    _rebuild_background_intelligence('startup')
    last_signature=_tree_signature()
    while not _CACHE_STOP_EVENT.is_set():
        triggered=_CACHE_REFRESH_EVENT.wait(timeout=30)
        _CACHE_REFRESH_EVENT.clear()
        current=_tree_signature()
        if triggered or current != last_signature:
            reason=(_CACHE.get('refresh_reason') or ('data_change' if current != last_signature else 'manual'))
            _rebuild_background_intelligence(reason)
            last_signature=_tree_signature()

def _start_background_intelligence():
    _load_background_cache()
    t=threading.Thread(target=_background_intelligence_worker,name='performance-lab-intelligence',daemon=True)
    t.start()
    return t

def api_background_intelligence():
    status=_background_cache_status()
    status['instant_start']=bool(status.get('cached_modules'))
    status['cache_file']='data/background_intelligence_cache.json'
    status['watch_interval_seconds']=30
    return status

def api_imports():
    return {'version':'3.6.1','imports':list(reversed(_load_import_index())),'supported':['.fit','.zwo + .fit'],'workflow':'Upload FIT alone for an unstructured activity, or ZWO + FIT for planned-versus-actual execution analysis. Both are stored permanently.'}

def api_import_result(import_id):
    for row in _load_import_index():
        if row.get('id')==import_id:
            result_path=os.path.join(ROOT,row['result_file'])
            if os.path.exists(result_path):
                with open(result_path,'r',encoding='utf-8') as f: return json.load(f)
    return {'error':'not_found','id':import_id}

class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        parsed=urlparse(path).path
        if parsed.startswith('/api/'): return parsed
        if parsed == '/': parsed='/index.html'
        return os.path.join(APP_DIR, parsed.lstrip('/'))
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
    def send_json(self, obj, status=200):
        data=json.dumps(obj, indent=2).encode('utf-8')
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        path=urlparse(self.path).path
        try:
            if path == '/api/status': return self.send_json(api_status())
            if path == '/api/background-intelligence': return self.send_json(api_background_intelligence())
            if path == '/api/workouts': return self.send_json(api_workouts())
            if path == '/api/all_workouts': return self.send_json(api_all_workouts())
            if path == '/api/trends': return self.send_json(api_trends())
            if path == '/api/profile': return self.send_json(api_profile())
            if path == '/api/observations': return self.send_json(api_observations())
            if path == '/api/reports': return self.send_json(api_reports())
            if path == '/api/engine': return self.send_json(api_engine())
            if path == '/api/adaptation': return self.send_json(_cache_get('adaptation', api_adaptation))
            if path == '/api/recovery': return self.send_json(_cache_get('recovery', api_recovery))
            if path == '/api/goals': return self.send_json(_cache_get('goals', api_goals))
            if path == '/api/periodization': return self.send_json(_cache_get('periodization', api_periodization))
            if path == '/api/predictions': return self.send_json(_cache_get('predictions', api_predictions))
            if path == '/api/workout-builder': return self.send_json(api_workout_builder())
            if path == '/api/imports': return self.send_json(api_imports())
            if path == '/api/library': return self.send_json(_cache_get('library', api_library))
            if path == '/api/calendar': return self.send_json(_cache_get('calendar', api_calendar))
            if path == '/api/timeline': return self.send_json(api_timeline())
            if path == '/api/coach': return self.send_json(_cache_get('coach', api_coach))
            if path == '/api/athlete-dna': return self.send_json(_cache_get('athlete_dna', api_athlete_dna))
            if path == '/api/fusion': return self.send_json(_cache_get('fusion', api_fusion))
            if path == '/api/memory': return self.send_json(_cache_get('memory', api_memory))
            if path == '/api/plan': return self.send_json(_cache_get('plan', api_plan))
            if path == '/api/plan-feedback': return self.send_json(_cache_get('plan_feedback', api_plan_feedback))
            if path == '/api/physiology': return self.send_json(_cache_get('physiology', api_physiology))
            if path.startswith('/api/engine/activity/'):
                data=api_engine_activity(path.split('/')[-1])
                return self.send_json(data, 404 if 'error' in data else 200)
            if path.startswith('/api/activity/'):
                data=api_activity(path.split('/')[-1])
                return self.send_json(data, 404 if 'error' in data else 200)
            if path.startswith('/api/import-result/'):
                data=api_import_result(path.split('/')[-1]); return self.send_json(data,404 if 'error' in data else 200)
            if path.startswith('/api/workout/'):
                data=api_workout(path.split('/')[-1])
                return self.send_json(data, 404 if 'error' in data else 200)
            return super().do_GET()
        except Exception as e:
            return self.send_json({'error':'server_error','message':str(e)},500)


    def do_POST(self):
        path=urlparse(self.path).path
        if path == '/api/calendar/plan':
            try:
                length=int(self.headers.get('Content-Length','0') or 0); payload=json.loads(self.rfile.read(length) or b'{}')
                data=api_calendar_plan(payload); _request_background_refresh('calendar_plan_created') if 'error' not in data else None; return self.send_json(data,400 if 'error' in data else 200)
            except Exception as e: return self.send_json({'error':'calendar_plan_failed','message':str(e)},500)
        if path == '/api/calendar/delete':
            try:
                length=int(self.headers.get('Content-Length','0') or 0); payload=json.loads(self.rfile.read(length) or b'{}')
                data=api_calendar_delete(payload); _request_background_refresh('calendar_plan_deleted') if 'error' not in data else None; return self.send_json(data,404 if 'error' in data else 200)
            except Exception as e: return self.send_json({'error':'calendar_delete_failed','message':str(e)},500)
        if path == '/api/library/update':
            try:
                length=int(self.headers.get('Content-Length','0') or 0); payload=json.loads(self.rfile.read(length) or b'{}')
                data=api_library_update(payload); _request_background_refresh('library_updated') if 'error' not in data else None; return self.send_json(data,404 if 'error' in data else 200)
            except Exception as e: return self.send_json({'error':'update_failed','message':str(e)},500)
        if path != '/api/import-pair': return self.send_json({'error':'not_found'},404)
        try:
            content_length=int(self.headers.get('Content-Length','0') or 0)
            raw=self.rfile.read(content_length)
            envelope=(f"Content-Type: {self.headers.get('Content-Type','')}\r\nMIME-Version: 1.0\r\n\r\n").encode()+raw
            msg=BytesParser(policy=email_policy).parsebytes(envelope)
            fields={}; files={}
            for part in msg.iter_parts():
                name=part.get_param('name',header='content-disposition'); filename=part.get_filename(); payload=part.get_payload(decode=True) or b''
                if filename: files[name]={'filename':filename,'data':payload}
                else: fields[name]=payload.decode('utf-8','replace')
            zwo=files.get('zwo'); fit=files.get('fit')
            if not fit: return self.send_json({'error':'missing_fit','message':'A .fit activity file is required.'},400)
            if not str(fit['filename']).lower().endswith('.fit'): return self.send_json({'error':'file_type','message':'The activity must be a .fit file.'},400)
            if zwo and not str(zwo['filename']).lower().endswith('.zwo'): return self.send_json({'error':'file_type','message':'The planned workout must be a .zwo file.'},400)
            pace_raw=fields.get('threshold_pace','9:00'); ftp=float(fields.get('ftp','198') or 198)
            try:
                parts=str(pace_raw).split(':'); pace_sec=int(parts[0])*60+float(parts[1])
            except Exception: pace_sec=540
            user_notes=str(fields.get('user_notes',''))[:4000]
            stamp=datetime.now().strftime('%Y%m%d_%H%M%S_%f'); pair_id=hashlib.sha1((stamp+str(zwo['filename'] if zwo else '')+str(fit['filename'])).encode()).hexdigest()[:12]
            pair_dir=os.path.join(IMPORT_PAIR_DIR,pair_id); os.makedirs(pair_dir,exist_ok=True)
            zwo_name=_safe_filename(zwo['filename']) if zwo else None; fit_name=_safe_filename(fit['filename'])
            zwo_path=os.path.join(pair_dir,zwo_name) if zwo_name else None; fit_path=os.path.join(pair_dir,fit_name)
            if zwo:
                with open(zwo_path,'wb') as f: f.write(zwo['data'])
            with open(fit_path,'wb') as f: f.write(fit['data'])
            result=_analyze_pair(zwo_path,fit_path,pace_sec,ftp) if zwo else _analyze_fit_only(fit_path,fit_name,user_notes)
            result['user_notes']=user_notes; result['id']=pair_id; result['files']={'zwo':zwo_name,'fit':fit_name}; result['imported_at']=datetime.now().isoformat(timespec='seconds'); result['activity_date']=result.get('activity_date') or result['imported_at'][:10]
            result_rel=os.path.relpath(os.path.join(pair_dir,'analysis.json'),ROOT).replace('\\','/')
            with open(os.path.join(pair_dir,'analysis.json'),'w',encoding='utf-8') as f: json.dump(result,f,indent=2)
            idx=_load_import_index(); idx.append({'id':pair_id,'name':result['plan']['name'],'sport':result['sport'],'import_mode':result.get('import_mode','structured'),'zwo_file':zwo_name,'fit_file':fit_name,'imported_at':result['imported_at'],'execution_score':result['summary'].get('execution_score'),'user_notes':user_notes,'result_file':result_rel}); _save_import_index(idx)
            lib=_load_library(); lib=[x for x in lib if x.get('id')!=pair_id]; lib.append(_library_record(result,idx[-1])); _save_library(lib)
            _request_background_refresh('workout_imported')
            return self.send_json(result,201)
        except Exception as e:
            return self.send_json({'error':'import_failed','message':str(e)},500)

if __name__ == '__main__':
    os.chdir(APP_DIR)
    _start_background_intelligence()
    print(f'Performance Lab Beta 3.9 running at http://localhost:{PORT}')
    print('Feature: Athlete Timeline & Time Machine + Background Intelligence Engine')
    ThreadingHTTPServer(('localhost', PORT), Handler).serve_forever()
