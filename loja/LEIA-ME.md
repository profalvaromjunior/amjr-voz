# AMJR Voz — versão Microsoft Store

Versão do AMJR Voz feita para a Microsoft Store. Usa as **vozes do próprio Windows** (`Windows.Media.SpeechSynthesis`):
funciona **sem internet** e o texto **não sai do computador**.

- `amjr_voz_loja.py` — o programa (Tkinter + vozes do Windows + MP3 com `lameenc`)
- `identidade.json` — identidade do app no Partner Center (Name, Publisher, versão)
- `AppxManifest.template.xml` — modelo do manifesto MSIX
- `Assets/`, `app.ico` — ícones

O GitHub Actions (`.github/workflows/loja-msix.yml`) compila o `.exe`, testa a voz, monta o **MSIX** e publica em *Releases*.
A Microsoft assina o pacote na certificação da Store.

A versão com vozes neurais online continua em [`amjr_voz.py`](../amjr_voz.py) e em https://prof.alvaromjunior.com/amjr-voz
