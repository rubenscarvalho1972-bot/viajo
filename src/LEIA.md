# Partes do app (29/12/2026)

O Viajô continua sendo **um arquivo só** no APK (`www/index.html`). Estas partes existem para editar e revisar por assunto.

- Edite aqui, em `src/`, e depois rode `python3 scripts/montar.py` para gerar `www/index.html`.
- `python3 scripts/montar.py --conferir` confere se o `www/index.html` está igual às partes (o teste v78 faz isso).
- A ordem é a do nome do arquivo (00, 01, … 12a, 12b, …). Juntar as partes em ordem dá exatamente o arquivo do app.

| Parte | Assunto |
| --- | --- |
| 00–01 | cabeçalho, estilos, ajustes para letra grande |
| 02–05 | ícones, constantes, utilidades, estado salvo |
| 06 | mapa e busca de lugares (serviços públicos) |
| 07–09 | contas do plano, cálculos, planejamento automático |
| 10–11 | componentes e telas do planejamento |
| 12a–12h | mapa da viagem, voz (Falar), O que falta, PARADA/SAÍ, GPS automático, Contar o dia, Diário, Resultado e Acerto |
| 13–18 | planilhas, PDF, arquivos, backup, .viajo, formato simples |
| 19–22 | checklist, GPS, início da viagem, manual |
| 23–27 | rotas das telas, folha (sheet), formulários, exemplo, ações dos botões |
| 28–29 | migração de dados antigos e início do app |
