// Embaralha o código do app antes de ir para o APK: tira comentários e espaços e troca os nomes internos por letras.
// O app funciona igual; quem abrir o APK não lê mais o código direto. Uso: node scripts/ofuscar.mjs [arquivo]
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let esbuild;
try { esbuild = require('esbuild'); } catch { esbuild = require(process.env.ESBUILD_PATH); }
const f = process.argv[2] || 'www/index.html';
let html = fs.readFileSync(f, 'utf8');
const ver = (html.match(/APPV='(\d+\.\d+\.\d+)'/) || [])[1];
if (!ver) throw new Error('APPV não encontrada em ' + f);
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) throw new Error('script do app não encontrado em ' + f);
const js = esbuild.transformSync(m[1], { minify: true, legalComments: 'none', target: 'es2020', charset: 'utf8' }).code;
const cssM = html.match(/<style>([\s\S]*?)<\/style>/);
if (cssM) html = html.replace(cssM[0], () => '<style>' + esbuild.transformSync(cssM[1], { loader: 'css', minify: true, charset: 'utf8' }).code.trim() + '</style>');
html = html.replace(m[0], () => '<script>' + js + '</script>');
html = html.replace(/<!--[\s\S]*?-->/g, '');
if (!html.includes('"' + ver + '"')) throw new Error('a versão ' + ver + ' sumiu na ofuscação');
fs.writeFileSync(f, html);
console.log(`Código embaralhado: ${f} (${(m[1].length / 1024).toFixed(0)} KB → ${(js.length / 1024).toFixed(0)} KB)`);
