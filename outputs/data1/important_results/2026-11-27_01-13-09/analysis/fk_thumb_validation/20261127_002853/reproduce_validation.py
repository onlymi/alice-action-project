from pathlib import Path
import sys,json,subprocess
from datetime import datetime
import numpy as np,pandas as pd
sys.path.insert(0,'src')
from dataclasses import replace
from features.config import FeatureConfig
from features.episode import load_episode
from features.events import detect_opening,calculate_opening_progress
from robot.kinematics import forward_positions
from robot.joints import load_joint_info
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
ROOT=Path.cwd();out=ROOT/'outputs/analysis/fk_thumb_validation'/datetime.now().strftime('%Y%m%d_%H%M%S');out.mkdir(parents=True)
base=ROOT/'outputs/baseline/custom/5_features/rbf_svm/cv_20261126_025515_716535'
text=(base/'experiment_log.md').read_text();cfg=json.JSONDecoder().raw_decode(text.split('\n설정:\n')[1].lstrip())[0];c=FeatureConfig(**cfg)
manifest=pd.read_csv('data/splits/development.csv');dev={str(Path(v).resolve()) for v in manifest.path};pairs=json.loads(Path(__file__).with_name('pairs.json').read_text());paths=list(dict.fromkeys([str(ROOT/'data/raw/fail/episode_000001.csv')]+[p[k] for p in pairs for k in ['fail_path','success_path']]))
for p in paths:assert str(Path(p).resolve()) in dev
records={};joints=load_joint_info()
for path in paths:
 ep=load_episode(Path(path),c);df=pd.read_csv(path);t=ep.timestamps;prog=calculate_opening_progress(ep.get_positions(c.finger_columns),c);event=detect_opening(t,ep.get_positions(c.finger_columns),c);s,f=event.start_time,event.complete_time;assert s is not None and f is not None
 values={f'l_{j}':df[f'state.l_{j}'].to_numpy() for j in ('sh_p','sh_r','sh_y','el_p','wr_y','wr_p','wr_r')}
 elbow=forward_positions(values,joints['l_el_p'].child_link);wrist=forward_positions(values,joints['l_wr_y'].child_link)
 # independent geometric FK for this URDF's zero-RPY upper arm/forearm chain
 from scipy.spatial.transform import Rotation
 expected_e=[];expected_w=[]
 for i in range(len(t)):
  q={j:float(values['l_'+j][i]) for j in ('sh_p','sh_r','sh_y','el_p')}
  R=Rotation.from_rotvec([0,q['sh_p'],0]).as_matrix()@Rotation.from_rotvec([q['sh_r'],0,0]).as_matrix()@Rotation.from_rotvec([0,0,q['sh_y']]).as_matrix()
  e=np.array([0,.24,0])+R@np.array([0,0,-.26]);w=e+R@Rotation.from_rotvec([0,q['el_p'],0]).as_matrix()@np.array([0,0,-.255]);expected_e.append(e);expected_w.append(w)
 assert np.allclose(elbow,expected_e,atol=1e-12) and np.allclose(wrist,expected_w,atol=1e-12)
 thumb=prog[:,c.finger_joint_suffixes.index('hand_thumb_p')];ts=None;tc=None;candidate=None
 for i in np.flatnonzero(t>=s-1e-9):
  if ts is None and thumb[i]>.1:ts=float(t[i])
  if thumb[i]<.9:candidate=None
  elif candidate is None:candidate=float(t[i])
  if candidate is not None and t[i]-candidate>=.1-1e-9:tc=candidate;break
 name=('F' if '/fail/' in path else 'S')+'-'+Path(path).stem.removeprefix('episode_');p0=float(np.interp(s,t,thumb));p1=float(np.interp(f,t,thumb))
 summary={'episode':name,'path':path,'global_start':s,'global_complete':f,'global_duration':f-s,'thumb_start':ts,'thumb_complete':tc,'thumb_onset_delay':None if ts is None else ts-s,'thumb_complete_offset':None if tc is None else tc-f,'thumb_progress_at_start':p0,'thumb_progress_at_complete':p1,'thumb_progress_rate':(p1-p0)/(f-s),'fk_max_error_m':float(max(np.max(np.abs(elbow-expected_e)),np.max(np.abs(wrist-expected_w))))}
 records[path]={'summary':summary,'t':t,'progress':prog,'elbow':elbow,'wrist':wrist,'df':df}
 fig,axes=plt.subplots(3,1,figsize=(11,9),layout='constrained')
 axes[0].plot(t,elbow[:,2],label='elbow Z');axes[0].plot(t,wrist[:,2],label='wrist Z');axes[0].set_ylabel('torso-relative Z (m)')
 for j,suffix in enumerate(c.finger_joint_suffixes):axes[1].plot(t-s,prog[:,j],label=suffix,alpha=.8)
 axes[1].set_xlim(-.6,max(1.,f-s+.4));axes[1].axhline(.1,c='grey',ls=':');axes[1].axhline(.9,c='grey',ls=':');axes[1].set_ylabel('Opening progress');axes[1].set_xlabel('Time from global opening start (s)')
 axes[2].plot(t,df['state.l_hand_thumb_p'],label='thumb_p');axes[2].plot(t,df['state.l_hand_thumb_y'],label='thumb_y (uncalibrated)');axes[2].set_xlabel('Episode time (s)');axes[2].set_ylabel('Joint position (rad)')
 for ax in [axes[0],axes[2]]:ax.axvspan(s,f,color='orange',alpha=.18);ax.axvline(s,c='black',ls='--');ax.axvline(f,c='black',ls=':')
 for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=7)
 fig.suptitle(name+f' / opening {s:.3f}-{f:.3f}s / Development');fig.savefig(out/f'{name}_signals.png',dpi=130);plt.close(fig)
# paired thumb curves aligned to the global opening start
fig,axes=plt.subplots(5,1,figsize=(11,14),layout='constrained')
rows=[]
for pair,ax in zip(pairs,axes):
 for key,color in [('fail_path','#c44938'),('success_path','#1976b8')]:
  r=records[pair[key]];sm=r['summary'];x=r['t']-sm['global_start'];thumb=r['progress'][:,c.finger_joint_suffixes.index('hand_thumb_p')];ax.plot(x,thumb,c=color,label=sm['episode']);ax.axvline(sm['global_duration'],c=color,ls=':');rows.append({**sm,'pair_failure':Path(pair['fail_path']).stem,'distance':pair['standardized_distance']})
 ax.set_xlim(-.3,1.1);ax.set_ylim(-.1,1.25);ax.axhline(.1,c='grey',ls=':');ax.axhline(.9,c='grey',ls=':');ax.grid(alpha=.2);ax.legend();ax.set_xlabel('Seconds from global opening start');ax.set_ylabel('Thumb_p progress')
fig.savefig(out/'thumb_pairs.png',dpi=130);plt.close(fig)
pd.DataFrame(rows).to_csv(out/'thumb_pair_metrics.csv',index=False)
# time-aligned video contact sheets; use frame index, not a guessed time offset
video_summaries=[]
for path in [paths[0],pairs[-1]['fail_path'],pairs[-1]['success_path']]:
 r=records[path];sm=r['summary'];video=ROOT/'data/raw/video'/Path(path).with_suffix('.mp4').name
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(video)]));st=probe['streams'][0];num,den=map(float,st['r_frame_rate'].split('/'));fps=num/den
 times=[0,4,6,8,sm['global_start']-.3,sm['global_start'],sm['global_complete'],sm['global_complete']+.4,r['t'][-1]]
 frames=[max(0,min(int(st['nb_frames'])-1,round(v*fps))) for v in times]
 images=[]
 for k,idx in enumerate(frames):
  frame=out/f'{sm["episode"]}_frame_{k}.png';subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-vf',f'select=eq(n\\,{idx})','-frames:v','1',str(frame)],check=True)
  image=Image.open(frame).convert('RGB');image.thumbnail((420,237));images.append(image)
 canvas=Image.new('RGB',(1260,3*270),'white');draw=ImageDraw.Draw(canvas)
 for k,(idx,image) in enumerate(zip(frames,images)):
  x=k%3*420;y=k//3*270;canvas.paste(image,(x,y+26));row_idx=min(idx,len(r['t'])-1);draw.text((x+4,y+3),f'{sm["episode"]} t={idx/fps:.3f}s  E_z={r["elbow"][row_idx,2]:.3f} W_z={r["wrist"][row_idx,2]:.3f}',fill='black')
 canvas.save(out/f'{sm["episode"]}_video_contact.png');video_summaries.append({'episode':sm['episode'],'video':str(video),'video_frames':st['nb_frames'],'csv_rows':len(r['t']),'fps':fps,'alignment':'frame counts/rates match; synchronization offset not independently calibrated'})
# FK stick visualization in a physically defined reference, not fitted to camera pixels
r=records[paths[0]];sm=r['summary'];fig=plt.figure(figsize=(12,7),layout='constrained')
for k,time in enumerate([0,6,sm['global_start'],sm['global_complete']]):
 ax=fig.add_subplot(1,4,k+1,projection='3d');idx=int(np.argmin(np.abs(r['t']-time)));points=np.vstack([[0,.24,0],r['elbow'][idx],r['wrist'][idx]]);ax.plot(*points.T,'o-',lw=3);ax.set_xlim(-.6,.6);ax.set_ylim(-.1,.7);ax.set_zlim(-.6,.2);ax.set_xlabel('X');ax.set_ylabel('Y');ax.set_zlabel('Z');ax.set_title(f'{r["t"][idx]:.3f}s');ax.view_init(20,-60)
fig.savefig(out/'F-000001_fk_sticks.png',dpi=150);plt.close(fig)
(out/'validation.json').write_text(json.dumps({'baseline':str(base),'pairs':pairs,'episodes':[r['summary'] for r in records.values()],'videos':video_summaries,'coordinate_frame':'torso_link; no world/box coordinates; camera extrinsics unavailable'},ensure_ascii=False,indent=2))
Path('/private/tmp/alice-validation/output.txt').write_text(str(out));print(out);print(pd.DataFrame(rows)[['episode','global_duration','thumb_onset_delay','thumb_complete_offset','thumb_progress_at_start','thumb_progress_rate']].to_string(index=False))
