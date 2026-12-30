"""Kamerayi shot.txt'deki konuma koyar ve HighResShot ister. shot.txt: 'ad x y z pitch yaw'"""
import unreal as u, pathlib
W = pathlib.Path(__file__).parent
ad, x, y, z, p, yaw = (W / 'shot.txt').read_text().split()
out = W / 'shots'; out.mkdir(exist_ok=True)
ue = u.get_editor_subsystem(u.UnrealEditorSubsystem)
ue.set_level_viewport_camera_info(u.Vector(float(x), float(y), float(z)), u.Rotator(pitch=float(p), yaw=float(yaw), roll=0))
world = ue.get_editor_world()
u.SystemLibrary.execute_console_command(world, 'HighResShot 1 filename=' + str(out / (ad + '.png')))
print('SHOT_REQUESTED', out / (ad + '.png'))
