// Ajusta o projeto Android gerado pelo Capacitor: versão, permissões, ícones, tela de abertura e cores do Viajô.
import fs from 'node:fs';
import path from 'node:path';

const MAIN = 'android/app/src/main';
const RES = path.join(MAIN, 'res');
const read = f => fs.readFileSync(f, 'utf8');
const write = (f, s) => fs.writeFileSync(f, s);

// 1) versão: vem da constante APPV do app (www/index.html)
const html = read('www/index.html');
const m = html.match(/APPV='(\d+)\.(\d+)\.(\d+)'/);
if (!m) throw new Error('APPV não encontrada em www/index.html');
const V = `${m[1]}.${m[2]}.${m[3]}`;
const CODE = (+m[1]) * 10000 + (+m[2]) * 100 + (+m[3]); // 0.9.2 -> 902 ; 1.0.0 -> 10000
const gradle = 'android/app/build.gradle';
let g = read(gradle);
if (!/versionCode\s+\d+/.test(g) || !/versionName\s+"[^"]*"/.test(g)) throw new Error('versionCode/versionName não encontrados no build.gradle');
g = g.replace(/versionCode\s+\d+/, `versionCode ${CODE}`).replace(/versionName\s+"[^"]*"/, `versionName "${V}"`);
write(gradle, g);

// 2) permissões de localização (plugin de GPS)
const manPath = path.join(MAIN, 'AndroidManifest.xml');
let man = read(manPath);
for (const p of ['ACCESS_COARSE_LOCATION', 'ACCESS_FINE_LOCATION', 'RECORD_AUDIO', 'VIBRATE']) {
  if (!man.includes(`android.permission.${p}`)) man = man.replace('</manifest>', `    <uses-permission android:name="android.permission.${p}" />\n</manifest>`);
}
/* 23/12: o botão Falar usa o reconhecimento de voz do Android (Android 11+ precisa ver o serviço) */
if (!man.includes('android.speech.RecognitionService')) man = man.replace('</manifest>', '    <queries>\n        <intent>\n            <action android:name="android.speech.RecognitionService" />\n        </intent>\n    </queries>\n</manifest>');
if (!man.includes('android.hardware.microphone')) man = man.replace('</manifest>', '    <uses-feature android:name="android.hardware.microphone" android:required="false" />\n</manifest>');
if (!man.includes('android.hardware.location.gps')) man = man.replace('</manifest>', '    <uses-feature android:name="android.hardware.location.gps" android:required="false" />\n</manifest>');
// 2b) abrir arquivos .viajo pelo "Abrir" do WhatsApp/Arquivos (o Android vê o .viajo como arquivo genérico)
if (!man.includes('application/octet-stream')) {
  const re = /(<category android:name="android\.intent\.category\.LAUNCHER"\s*\/>\s*<\/intent-filter>)/;
  if (!re.test(man)) throw new Error('intent-filter LAUNCHER não encontrado no AndroidManifest');
  man = man.replace(re, `$1
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="content" />
                <data android:scheme="file" />
                <data android:mimeType="application/octet-stream" />
                <data android:mimeType="application/json" />
            </intent-filter>`);
}
write(manPath, man);

// 3) ícones e tela de abertura (android-res/ sobrescreve os padrões do Capacitor)
const copyDir = (src, dst) => {
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    if (e.isDirectory()) { fs.mkdirSync(d, { recursive: true }); copyDir(s, d); } else fs.copyFileSync(s, d);
  }
};
copyDir('android-res', RES);
// o modelo do Capacitor também traz ícones em vetor; removidos para não competir com os PNG do Viajô
for (const f of ['drawable/ic_launcher_background.xml', 'drawable-v24/ic_launcher_foreground.xml']) {
  const p = path.join(RES, f); if (fs.existsSync(p)) fs.rmSync(p);
}

// 4) cores do tema
const want = { colorPrimary: '#0E0E0E', colorPrimaryDark: '#0E0E0E', colorAccent: '#F5B215' };
const valueFiles = fs.readdirSync(RES).filter(d => d.startsWith('values')).flatMap(d => fs.readdirSync(path.join(RES, d)).map(f => path.join(RES, d, f))).filter(f => f.endsWith('.xml'));
const missing = { ...want };
for (const f of valueFiles) {
  let s = read(f), changed = false;
  for (const [k, v] of Object.entries(want)) {
    const re = new RegExp(`(<color name="${k}">)[^<]*(</color>)`);
    if (re.test(s)) { s = s.replace(re, `$1${v}$2`); changed = true; delete missing[k]; }
  }
  if (changed) write(f, s);
}
if (Object.keys(missing).length) {
  write(path.join(RES, 'values', 'viajo_colors.xml'), '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' +
    Object.entries(missing).map(([k, v]) => `    <color name="${k}">${v}</color>`).join('\n') + '\n</resources>\n');
}

// 5) tela de abertura do Android 12+ (fundo preto e ícone do Viajô)
const stylesPath = path.join(RES, 'values', 'styles.xml');
if (fs.existsSync(stylesPath)) {
  let st = read(stylesPath);
  st = st.replace(/(<style name="AppTheme\.NoActionBarLaunch"[^>]*parent="Theme\.SplashScreen"[^>]*>)([\s\S]*?)(<\/style>)/, (all, a, body, c) => {
    if (body.includes('windowSplashScreenBackground')) return all;
    return a + body + '    <item name="windowSplashScreenBackground">#0E0E0E</item>\n        <item name="windowSplashScreenAnimatedIcon">@mipmap/ic_launcher_foreground</item>\n    ' + c;
  });
  write(stylesPath, st);
}

// 6) barras do sistema: o app não desenha por baixo da barra de status (Android 15 força "edge-to-edge")
//    sem isto o relógio e a bateria ficam em cima do logo e do botão +
if (fs.existsSync(stylesPath)) {
  let st = read(stylesPath);
  st = st.replace(/(<style name="AppTheme\.NoActionBar"[^>]*>)([\s\S]*?)(<\/style>)/, (all, a, body, c) => {
    if (body.includes('windowOptOutEdgeToEdgeEnforcement')) return all;
    return a + body + '    <item name="android:windowOptOutEdgeToEdgeEnforcement">true</item>\n        <item name="android:statusBarColor">#0E0E0E</item>\n        <item name="android:navigationBarColor">#0E0E0E</item>\n        <item name="android:windowLightStatusBar">false</item>\n    ' + c;
  });
  if (!st.includes('windowOptOutEdgeToEdgeEnforcement')) throw new Error('Tema AppTheme.NoActionBar não encontrado em styles.xml');
  write(stylesPath, st);
}

console.log(`Viajô ${V} (versionCode ${CODE}) preparado.`);
