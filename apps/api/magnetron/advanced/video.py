"""Whole-sequence decoded evidence, including one-frame and ambiguity failures."""
import json
import shutil
import subprocess
from .common import asset, assessed, check, exact, read, unknown
FAMILY='Video'
CASES={
    'V1':('Order and brief violations','Inspect every frame of the authored visual-state signal; no natural procedure recognition'),
    'V2':('Occlusion and identity uncertainty','Ambiguous identity after unmarked occlusion remains unknown rather than a smooth invented track'),
    'V3':('Procedure observations versus narration','Compare actual decoded states with supplied transcript/manual assertions'),
    'V4':('Shot continuity and caption timing','Whole-sequence state and declared caption intervals; no long-form/native generation claim'),
}


def encode(states):
    executable=shutil.which('ffmpeg')
    if not executable: raise ValueError('Reviewed FFmpeg is unavailable')
    raw=b''.join(bytes([v])*(96*64) for v in states)
    command=[executable,'-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','gray','-video_size','96x64','-framerate','12','-i','pipe:0','-an','-c:v','libx264','-crf','0','-threads','1','-pix_fmt','yuv420p','-movflags','frag_keyframe+empty_moov','-f','mp4','pipe:1']
    result=subprocess.run(command,input=raw,capture_output=True,timeout=20,check=False)
    if result.returncode or not 0<len(result.stdout)<1_000_000: raise ValueError('Bounded authored video encoding failed')
    return result.stdout


def decode(raw):
    probe=shutil.which('ffprobe'); ffmpeg=shutil.which('ffmpeg')
    if not probe or not ffmpeg: raise ValueError('Reviewed video tools unavailable')
    result=subprocess.run([probe,'-v','error','-protocol_whitelist','pipe','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,nb_read_frames,r_frame_rate','-of','json','pipe:0'],input=raw,capture_output=True,timeout=10,check=False)
    if result.returncode or len(result.stdout)>20000: raise ValueError('Video inspection failed')
    streams=json.loads(result.stdout).get('streams',[])
    if len(streams)!=1 or streams[0].get('width')!=96 or streams[0].get('height')!=64 or streams[0].get('r_frame_rate')!='12/1' or not 1<=int(streams[0].get('nb_read_frames',0))<=48: raise ValueError('Outside reviewed video frame/time/size envelope')
    count=int(streams[0]['nb_read_frames'])
    result=subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-threads','1','-protocol_whitelist','pipe','-i','pipe:0','-frames:v','49','-an','-pix_fmt','gray','-f','rawvideo','pipe:1'],input=raw,capture_output=True,timeout=10,check=False)
    if result.returncode or len(result.stdout)!=count*96*64: raise ValueError('Decoded frame bytes differ from inspection')
    states=[]
    for i in range(count):
        pixels=result.stdout[i*6144:(i+1)*6144]
        if max(pixels)-min(pixels)>8: raise ValueError('Nonuniform video is outside the declared visual-state signal profile')
        mean=sum(pixels)/len(pixels); nearest=min((20,80,140,220),key=lambda v:abs(v-mean))
        if abs(mean-nearest)>4: raise ValueError('Outside authored visual-state codebook')
        states.append(nearest)
    return states


def summarize(case,f,states):
    observed=[]
    for state in states:
        if not observed or state!=observed[-1]: observed.append(state)
    if case=='V1':
        return {'observed_order':observed,'violation_frames':[i for i,v in enumerate(states) if v==220],'procedure_compliant':observed==[20,80,140]}
    if case=='V2':
        occluded=[i for i,v in enumerate(states) if v==220]
        return {'occluded_frames':occluded,'identity_after_occlusion':'ambiguous' if occluded and not f['distinctive_marker_observed'] else 'marker_A','visible_states':observed}
    if case=='V3':
        return {'observed_states':sorted(set(states)),'unsupported_narrated_states':sorted(set(f['narrated_states'])-set(states)),'source_class':'authored_video_and_supplied_transcript'}
    mismatches=[i for i,v in enumerate(states) if not any(c['start_frame']<=i<c['end_frame'] and c['state']==v for c in f['captions'])]
    shot=f['shot_boundary_frame']
    return {'caption_mismatch_frames':mismatches,'boundary_state_continuity':states[shot-1]==states[shot],'frame_count':len(states)}


def build(case,seed,pid,partition,store):
    first=4+seed%7; second=first+5+seed%5
    states=[20]*first+[80]*(second-first)+[140]*(24-second); f={'codebook':{'20':'stage_A','80':'stage_B','140':'stage_C','220':'occluded_or_prohibited_by_task'},'fps':12,'task_scope':'Authored visual-state signal; not industrial recorded evidence'}
    if case=='V1' and seed%2: states[11]=220
    elif case=='V2':
        begin=3+seed%6; length=3+seed%5; states[begin:begin+length]=[220]*length; f['distinctive_marker_observed']=False
    elif case=='V3': f['narrated_states']=[20,80,140,220]
    elif case=='V4':
        f['shot_boundary_frame']=first+2; f['captions']=[{'start_frame':0,'end_frame':first,'state':20},{'start_frame':first,'end_frame':second,'state':80},{'start_frame':second,'end_frame':24,'state':140}]
    raw=encode(states)
    return {'inputs':f,'target':summarize(case,f,states),'artifacts':{'video':asset(store,pid,partition,raw,'video/mp4')}}


def evaluate(record,store):
    states=decode(read(store,record,'video')); f=record.inputs
    if record.case_id=='V2' and f.get('distinctive_marker_observed'):
        return unknown('marker_identity_evidence','This decoder does not verify a natural marker; an asserted marker flag cannot certify identity')
    return exact('whole_sequence_temporal_semantics',record.target,summarize(record.case_id,f,states),'Inspect every decoded frame, including brief violations and ambiguity; no sparse-frame absence claim')
