/* ---------- arquivos: salvar/enviar (APK com plugins Filesystem + Share) ou baixar (navegador) ---------- */
async function shareFile(name,text,mime,onReady){const cap=window.Capacitor;
  if(isNative()&&cap.nativePromise){const w=await cap.nativePromise('Filesystem','writeFile',{path:name,data:text,directory:'CACHE',encoding:'utf8',recursive:true});
    if(onReady)onReady();/* o Android pode fechar o app enquanto o WhatsApp/Drive está aberto: marca antes de abrir a escolha */
    try{await cap.nativePromise('Share','share',{title:name,files:[w.uri],dialogTitle:'Salvar ou enviar o arquivo'})}catch(e){if(!/cancel/i.test(e&&e.message||''))throw e;return 'cancel'}return}
  if(onReady)onReady();
  const b=new Blob([text],{type:mime});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},800)}
