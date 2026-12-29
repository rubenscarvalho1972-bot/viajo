import os
APP=os.environ.get('VIAJO_APP') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','www','index.html')
s=open(APP).read()
k=s.rindex("S.trips.forEach(x=>{try{migrate(x);migrate3(x)}")
inj="window.__V={S:()=>S,setS:x=>{S=x},calc,simulate,payers,planNow,prevCat,applySug,syncOrigins,syncDays,newTrip,pn,pmin,fmin,clk,r15,fixDayHours,findStop,waText,mealFor,daysCalc,dayMeals,dayEnd,hospCost,lockPlan,migrate,migrate3,uid,LONG,dayPend,sugCount,dayMeals,isLong,curDay,regDay,placeByTime,splitInsert,pointAt,render,openDest,faltaList,refCopied,ic,mirrorRoute,roadRoute,dayEnd,geoNow,tripExport,tripImport,parseTripFile,routeMissing,isSimple,lateOf,dayPend};\n"
s=s[:k]+inj+s[k:]
open('/tmp/test.html','w').write(s)
