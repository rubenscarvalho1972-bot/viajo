# Copia do app para a bateria: expõe as funções internas que as regras usam (window.__B). Uso: python3 prep.py <index.html> <saida.html>
import sys
s=open(sys.argv[1]).read()
inj="window.__B={S:()=>S,calc,simulate,crit,isDest,isEst,dayEnd,typedH,hm,absH,has,dayIssues,userTouched,clk,r15,legMin,DWELL,dayPend,geoMiss,autoFail};\n"
import os
if os.environ.get('MAPA')!='real':s=s.replace('const dl=1100-(Date.now()-lastReq)','const dl=0')  # mapa simulado: sem espera entre chamadas
k=s.rindex("S.trips.forEach(x=>{try{migrate(x);migrate3(x)}")  # depois do replace (o replace muda as posições)
open(sys.argv[2],'w').write(s[:k]+inj+s[k:])
