import sys,os,subprocess,runpy
subprocess.run(['xdotool','windowfocus',sys.argv[3]],check=True)
subprocess.run(['xdotool','keydown','space'],check=True)
try:runpy.run_path('development/r5/size_fixture_agent.py',run_name='__main__')
finally:subprocess.run(['xdotool','keyup','space'],check=True)
