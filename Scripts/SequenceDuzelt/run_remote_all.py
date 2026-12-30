"""Run a python file on every Unreal node (editor and -game) found."""
import sys, time
sys.path.insert(0, r'D:\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python')
import remote_execution as re_
path = sys.argv[1]
rex = re_.RemoteExecution(); rex.start()
try:
    time.sleep(1.2)
    nodes = list(rex.remote_nodes)
    print('NODES', [n['node_id'] for n in nodes])
    only = sys.argv[2] if len(sys.argv)>2 else ''
    for n in nodes:
        if only and not n['node_id'].startswith(only): continue
        rex.open_command_connection(n['node_id'])
        res = rex.run_command(path, unattended=True, exec_mode=re_.MODE_EXEC_FILE)
        for o in res.get('output', []): print(n['node_id'][:6], o.get('output', '').rstrip())
        rex.close_command_connection()
finally:
    rex.stop()
