# frame measurement: slate post-tick for N frames; writes _olc_<tag>.json
import unreal, json, time
D = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/cim5'
TAG = open(D + '/_olc_tag.txt').read().strip()
L = unreal.LevelEditorSubsystem and unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
L.editor_set_viewport_realtime(True)
AL = unreal.AutomationLibrary
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); AL.enable_stat_group(W, 'GPU')
st = dict(dt=[], gpu=[], n=0, t0=time.time())
NAMES = ['Stat_GPU_Total', 'STAT_GPU_Total', 'Stat_GPU_Foliage', 'Stat_GPU_BasePass', 'Stat_GPU_Prepass', 'Stat_GPU_ShadowDepths', 'Stat_GPU_Nanite']
def tick(dt):
    st['n'] += 1; st['dt'].append(dt)
    if st['n'] > 30:
        st['gpu'].append({k: AL.get_stat_inc_average(k) for k in NAMES})
    if st['n'] >= 200:
        unreal.unregister_slate_post_tick_callback(st['h'])
        g = st['gpu']
        res = dict(tag=TAG, frames=st['n'], wall=time.time() - st['t0'], dt_med=sorted(st['dt'][30:])[len(st['dt'][30:])//2],
                   gpu_med={k: sorted(x[k] for x in g)[len(g)//2] for k in NAMES})
        json.dump(res, open(D + '/_olc_%s.json' % TAG, 'w'), indent=1)
        AL.disable_stat_group(W, 'GPU')
st['h'] = unreal.register_slate_post_tick_callback(tick)
print('started', TAG)
