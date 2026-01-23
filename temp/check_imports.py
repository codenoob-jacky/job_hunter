import sys, importlib, traceback, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
try:
    m = importlib.import_module('src.tools')
    print('OK', hasattr(m, 'JobSearchTool'))
    if hasattr(m, 'JobSearchTool') and m.JobSearchTool:
        print('JobSearchTool available:', m.JobSearchTool)
    else:
        print('JobSearchTool is None or not available')
except Exception:
    traceback.print_exc()
    print('IMPORT_FAILED')
