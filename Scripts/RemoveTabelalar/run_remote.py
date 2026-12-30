"""Send a python file to the open Unreal Editor via PythonScriptPlugin remote execution."""
import sys, time
sys.path.insert(0, r'D:\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python')
import remote_execution as re_
path = sys.argv[1]
rex = re_.RemoteExecution(); rex.start()
try:
    for _ in range(50):
        if rex.remote_nodes: break
        time.sleep(0.2)
    print('NODES', rex.remote_nodes)
    if not rex.remote_nodes: sys.exit('No Unreal node found')
    rex.open_command_connection(rex.remote_nodes[0]['node_id'])
    res = rex.run_command(path, unattended=True, exec_mode=re_.MODE_EXEC_FILE)
    for o in res.get('output', []): print(o.get('output', '').rstrip())
    print('SUCCESS', res.get('success'), res.get('result'))
finally:
    rex.stop()
