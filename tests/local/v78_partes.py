# 29/12: o www/index.html tem que ser exatamente a junção das partes de src/
import subprocess,sys,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
r=subprocess.run([sys.executable,os.path.join(R,'scripts','montar.py'),'--conferir'],capture_output=True,text=True)
print(('ok  ' if r.returncode==0 else 'FALHOU ')+'www/index.html igual às partes de src/',r.stdout.strip())
print('1/1' if r.returncode==0 else '0/1')
