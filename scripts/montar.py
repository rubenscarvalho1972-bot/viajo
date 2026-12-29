# Monta www/index.html juntando as partes de src/ em ordem (29/12/2026).
# O app continua sendo um arquivo só no APK; as partes existem só para editar e revisar melhor.
# Uso: python3 scripts/montar.py            → grava www/index.html
#      python3 scripts/montar.py --conferir → só confere se www/index.html está igual às partes (sai com erro se não)
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S=os.path.join(R,'src');W=os.path.join(R,'www','index.html')
partes=sorted(f for f in os.listdir(S) if f[:2].isdigit())
txt=''.join(open(os.path.join(S,f),encoding='utf-8').read() for f in partes)
if '--conferir' in sys.argv:
    ok=open(W,encoding='utf-8').read()==txt;print('igual' if ok else 'DIFERENTE: rode python3 scripts/montar.py');sys.exit(0 if ok else 1)
open(W,'w',encoding='utf-8').write(txt);print('www/index.html montado com',len(partes),'partes,',len(txt),'caracteres')
