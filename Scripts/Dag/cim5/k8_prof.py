# ProfileGPU while forcing the CIM5_OLCUM capture to render for a few ticks
import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cap = [a for a in sub.get_all_level_actors() if a.get_actor_label() == 'CIM5_OLCUM'][0]
c = cap.capture_component2d
unreal.SystemLibrary.execute_console_command(None, 'r.ProfileGPU.ShowUI 0')
S = dict(n=0)
def tick(dt):
    S['n'] += 1
    c.capture_scene()
    if S['n'] == 3: unreal.SystemLibrary.execute_console_command(None, 'ProfileGPU')
    if S['n'] >= 8: unreal.unregister_slate_post_tick_callback(S['h'])
S['h'] = unreal.register_slate_post_tick_callback(tick)
print('pg armed')
