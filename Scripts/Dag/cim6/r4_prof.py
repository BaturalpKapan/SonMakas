import unreal
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(gw, 'r.ProfileGPU.ShowUI 0')
S = dict(n=0)
def tick(dt):
    S['n'] += 1
    if S['n'] == 3: unreal.SystemLibrary.execute_console_command(gw, 'ProfileGPU')
    if S['n'] >= 8: unreal.unregister_slate_post_tick_callback(S['h'])
S['h'] = unreal.register_slate_post_tick_callback(tick)
print('pg armed')
