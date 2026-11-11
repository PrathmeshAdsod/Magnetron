"""Static geometric/recorded-annotation checks; no simulator or robot runtime."""
import math
from .common import same, assessed, check, exact, number, unknown
FAMILY='Robotics & 3D'
CASES={
    'R1':('Spatial frames and observability','Distance/units/frame checks; hidden geometry cannot answer an RGB-only task'),
    'R2':('Recorded convention canonicalization','Declared delta/absolute, unit, time and gripper conventions; no physical execution claim'),
    'R3':('Static assembly tolerances','Symmetry-aware static fit; material strength/manufacturability remain outside scope'),
    'R4':('Cross-camera correspondence','Projection, time/calibration and identity ambiguity checked separately'),
}


def transform(f):
    r=f['rotation']; t=f['translation']; p=f['point']
    if len(r)!=3 or any(len(row)!=3 for row in r) or len(t)!=3 or len(p)!=3: raise ValueError('Expected three-dimensional transform')
    for value in [v for row in r for v in row]+t+p: number(value)
    det=sum(r[0][i]*(r[1][(i+1)%3]*r[2][(i+2)%3]-r[1][(i+2)%3]*r[2][(i+1)%3]) for i in range(3))
    if abs(det-1)>1e-8 or any(abs(sum(r[k][i]*r[k][j] for k in range(3))-(i==j))>1e-8 for i in range(3) for j in range(3)): raise ValueError('Not a proper rotation')
    if f['unit'] not in {'m','cm','mm'}: raise ValueError('Unknown distance convention')
    scale={'m':1,'cm':0.01,'mm':0.001}[f['unit']]
    world=[sum(number(r[i][j])*number(p[j]) for j in range(3))+number(t[i]) for i in range(3)]
    inverse=[sum(r[j][i]*(world[j]-t[j]) for j in range(3)) for i in range(3)]
    if any(abs(a-b)>1e-8 for a,b in zip(inverse,p)): raise ValueError('Transform round trip failed')
    return {'point_world_m':[round(v*scale,8) for v in world],'distance_from_origin_m':round(math.sqrt(sum(v*v for v in world))*scale,8),'frame':'world'}


def episode(f):
    conventions=f['conventions']
    if set(conventions)!={'mode','distance_unit','gripper_open_sign'} or conventions['mode'] not in {'delta','absolute'} or conventions['distance_unit'] not in {'m','mm'} or conventions['gripper_open_sign'] not in {-1,1}: return None
    times=[v['time_ms'] for v in f['actions']]
    if times!=sorted(set(times)): return None
    current=list(f['initial_position_m']); positions=[]; scale=1 if conventions['distance_unit']=='m' else 0.001
    for action in f['actions']:
        values=[number(v)*scale for v in action['position']]
        if len(values)!=3: return None
        current=[a+b for a,b in zip(current,values)] if conventions['mode']=='delta' else values
        positions.append({'time_ms':action['time_ms'],'position_m':[round(v,8) for v in current],'gripper_open':action['gripper']*conventions['gripper_open_sign']>0})
    return {'canonical_actions':positions,'evidence_class':'authored_static_actions_not_robot_execution'}


def assembly(f):
    margin=min(number(f['hole']['width'])-number(f['part']['width']),number(f['hole']['height'])-number(f['part']['height']))
    alternative=min(f['hole']['width']-f['part']['height'],f['hole']['height']-f['part']['width']) if f['allow_quarter_turn'] else -1e9
    return {'static_fit':max(margin,alternative)>=f['minimum_clearance'],'best_clearance_mm':max(margin,alternative),'dynamic_safety':'not_established'}


def projection(f):
    x,y,z=f['point_camera_m']
    if number(z)<=0: return {'observable':False,'pixel':None,'identity':'unknown'}
    return {'observable':True,'pixel':[round(f['fx']*x/z+f['cx'],6),round(f['fy']*y/z+f['cy'],6)],'identity':f['marker_id'] if f['marker_visible'] else 'unknown'}


def build(case,seed,pid,partition,store):
    if case=='R1':
        f={'rotation':[[0,-1,0],[1,0,0],[0,0,1]],'translation':[100,20,30],'point':[10+seed%9,20,30],'unit':'cm','frame':'camera','geometry_observable':True}; target=transform(f)
    elif case=='R2':
        f={'initial_position_m':[seed/1000,0.2,0.3],'conventions':{'mode':'delta','distance_unit':'mm','gripper_open_sign':-1},'actions':[{'time_ms':i*100,'position':[10,i,0],'gripper':-1 if i%2 else 1} for i in range(4)]}; target=episode(f)
    elif case=='R3':
        f={'part':{'width':10+seed/100000,'height':20},'hole':{'width':22,'height':14},'allow_quarter_turn':True,'minimum_clearance':1}; target=assembly(f)
    else:
        f={'point_camera_m':[0.1+seed/1000000,0.2,2.0],'fx':400,'fy':400,'cx':320,'cy':240,'camera_time_ms':1000,'observation_time_ms':1005,'maximum_skew_ms':10,'calibration_current':True,'marker_visible':seed%3!=0,'marker_id':'authored-marker-A'}; target=projection(f)
    return {'inputs':f,'target':target}


def evaluate(record,store):
    f,t=record.inputs,record.target
    if record.case_id=='R1':
        if not f['geometry_observable']: return exact('observability',t,{'answer':'insufficient_observation'},'Hidden geometry cannot justify a spatial target')
        return exact('proper_frame_units_roundtrip',t,transform(f),'Independent inverse transform and right-handed/unit checks; static geometry only')
    if record.case_id=='R2':
        target=episode(f)
        return unknown('action_conventions','Missing/unreviewed semantics or timestamps; vector dimensions are insufficient') if target is None else exact('action_unit_frame_semantics',t,target,'Canonicalize only declared action conventions; original actions remain immutable')
    if record.case_id=='R3': return exact('static_tolerance_symmetry',t,assembly(f),'Compare both allowed orientations and declared clearance; no physical feasibility claim')
    findings=[check('calibration_and_time',f['calibration_current'] and abs(f['camera_time_ms']-f['observation_time_ms'])<=f['maximum_skew_ms'],'Stale calibration or time skew blocks correspondence'),check('projected_identity_semantics',same(t,projection(f)),'Low residual alone does not identify an unmarked entity')]
    return assessed(findings,projection(f) if findings[0]['outcome']=='pass' else None)
