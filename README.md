# Viajô

App para planejar, acompanhar e comparar (planejado × realizado) viagens de carro. Canal Carvalhos na Estrada.

## Como gerar o APK
1. Aba **Actions** › **Gerar APK** › **Run workflow** (também roda sozinho a cada alteração enviada para `main`).
2. Em 5 a 10 minutos o APK aparece em **Releases** (`Viajo-vX.Y.Z.apk`) e em **Artifacts** da execução.

## Estrutura
- `www/index.html` — o app inteiro (HTML/JS). A versão fica na constante `APPV`.
- `android-res/` — ícones e tela de abertura do Viajô (copiados para o projeto Android a cada build).
- `scripts/prepare-android.mjs` — versão, permissões de GPS, cores e tela de abertura.
- `.github/workflows/gerar-apk.yml` — compila e assina o APK.

## Assinatura
O APK é assinado com a chave guardada nos segredos do repositório (`VIAJO_KEYSTORE_B64` e `VIAJO_KEYSTORE_PASSWORD`). A mesma chave permite instalar por cima das versões anteriores sem perder os dados. Nunca coloque a chave no código.
