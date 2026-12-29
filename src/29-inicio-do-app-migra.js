/* ---------- início do app: migra dados antigos, desenha a tela, liga o voltar e o Abrir do Android ---------- */
S.trips.forEach(x=>{try{migrate(x);migrate3(x)}catch(e){console.error(e)}});
if(S.car&&S.car.exemplo){S.car=clone(DEF.car);save()}/* carro gravado pela viagem de exemplo em versões antigas */
/* internet voltou: o que falhou por falta de sinal (lugar, trecho) é tentado de novo na hora */
window.addEventListener('online',()=>{Object.keys(autoFail).forEach(k=>delete autoFail[k]);Object.keys(geoMiss).forEach(k=>delete geoMiss[k]);photonDown=0;render()});
render();
try{const cap=window.Capacitor;if(isNative()&&cap.nativeCallback&&cap.PluginHeaders&&cap.PluginHeaders.some(h=>h.name==='App'))cap.nativeCallback('App','addListener',{eventName:'backButton'},()=>{if(softClose())return;if(route()!=='viagens'){goBack('viagens');return}cap.nativePromise('App','exitApp',{}).catch(()=>{})})}catch(e){}
/* abrir um .viajo pelo "Abrir" do WhatsApp/Arquivos: o Android entrega o endereço do arquivo ao app */
try{const cap=window.Capacitor;if(isNative()&&cap.nativePromise&&cap.PluginHeaders&&cap.PluginHeaders.some(h=>h.name==='App')){
  const openUrl=async u=>{if(!u||!/^(content|file):/i.test(u))return;if(ui.lastOpenUrl===u&&Date.now()-(ui.lastOpenAt||0)<5000)return;ui.lastOpenUrl=u;ui.lastOpenAt=Date.now();
    try{const r=await cap.nativePromise('Filesystem','readFile',{path:u,encoding:'utf8'});const v=parseTripFile(r&&r.data);if(location.hash.replace('#','')!=='viagens')location.hash='viagens';setTimeout(()=>impSheet(v),250)}catch(e){toast(e&&e.message&&/viagem|backup/.test(e.message)?e.message:'Não deu para abrir o arquivo. Salve-o e use "Importar viagem".')}};
  cap.nativeCallback('App','addListener',{eventName:'appUrlOpen'},d=>openUrl(d&&d.url));
  cap.nativePromise('App','getLaunchUrl',{}).then(r=>openUrl(r&&r.url)).catch(()=>{})}}catch(e){}
}
</script>
</body>
</html>
