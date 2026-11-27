# AMJR Voz

**Gerador de narração com vozes neurais em português — gratuito e para fins educacionais.**
*A free text-to-speech narrator with natural neural voices, made for teachers and content creators.* ([English below](#english))

![AMJR Voz](docs/capa.jpg)

Cole o seu roteiro, escolha a voz e gere um **MP3** pronto para Reels, aulas e vídeos, com a **legenda `.srt` sincronizada** para o CapCut.

**Prof. Álvaro Machado Júnior** · Professor de Informática, Tecnologia Educacional e IA
🌐 [prof.alvaromjunior.com/amjr-voz](https://prof.alvaromjunior.com/amjr-voz) (com vídeo do passo a passo)

![Tela do AMJR Voz](docs/app.png)

### 🎬 Vídeo do passo a passo

[![Vídeo: como instalar e usar o AMJR Voz](docs/reel.jpg)](https://prof.alvaromjunior.com/videos/video13-amjr-voz.mp4)

*Clique na imagem para ver o vídeo (1min15s). A narração foi feita com o próprio AMJR Voz.*

---

## ⬇️ Como baixar e usar

1. Baixe o **`AMJR-Voz.zip`** pelo [**meu site**](https://prof.alvaromjunior.com/amjr-voz) (ou clique em **Code › Download ZIP** aqui no GitHub).
2. Clique com o botão direito no arquivo e escolha **Extrair tudo** (por exemplo em `C:\AMJR`).
3. Dê dois cliques em **`Abrir AMJR Voz.bat`**.
   - Sem Python no computador? Aperte **S** e ele instala pelo `winget`. Depois abra o `.bat` de novo.
   - Prefere o site [python.org](https://www.python.org/downloads/)? Marque **Add python.exe to PATH** no instalador.
4. Na primeira vez ele instala o motor de voz e abre o programa.
5. Cole o roteiro, escolha a voz, ajuste a velocidade e clique em **▶ Ouvir** ou **⬇ Salvar MP3**.

**Requisitos:** Windows 10 ou 11, Python 3.9 ou mais novo e internet.

## ✨ O que ele faz

| Recurso | Detalhe |
|---|---|
| **Vozes em português** | Francisca e Antônio (Brasil), Thalita (multilíngue), Raquel e Duarte (Portugal), e vozes multilíngues que falam português |
| **+300 vozes** | A lista completa, em vários idiomas, carrega sozinha |
| **Ajustes** | Velocidade, tom e volume |
| **Uma faixa por cena** | Cada parágrafo vira `cena_01.mp3`, `cena_02.mp3`... para encaixar no vídeo |
| **Legenda `.srt`** | Sincronizada com o áudio, para importar no CapCut |
| **Contador** | Cenas, palavras e duração aproximada do áudio |

💡 **Dica para Reels:** velocidade entre **+5% e +15%** deixa a fala mais dinâmica. Deixe uma linha em branco entre as cenas para uma pausa natural.

## 🤖 Como eu desenvolvi

Criei o AMJR Voz conversando com o **Claude** (Anthropic), em português. Eu precisava gravar a narração dos meus Reels sem pagar assinatura, então pedi um programa simples: colar o texto, escolher a voz e salvar o MP3. Depois vieram a faixa por cena, a legenda `.srt` e o instalador que cuida do Python sozinho.

O programa é **um único arquivo Python** (`amjr_voz.py`) com interface em Tkinter, no visual *Cyber Ops* que uso nas minhas aulas. As vozes vêm da biblioteca de código aberto [**edge-tts**](https://github.com/rany2/edge-tts), que usa as vozes neurais do Microsoft Edge.

## 📄 Licença

Código sob a licença [MIT](LICENSE). Uso gratuito e educacional, fornecido "como está", sem garantias. As vozes são um serviço da Microsoft acessado pela biblioteca edge-tts; para uso comercial, confira os termos da Microsoft.

---

<a id="english"></a>
## English

**AMJR Voz** is a free, open-source text-to-speech narrator for Windows. Paste your script, pick a natural neural voice and export an **MP3**, plus a synced **`.srt` subtitle** file for video editors such as CapCut.

### How to use

1. Download **`AMJR-Voz.zip`** from [my website](https://prof.alvaromjunior.com/amjr-voz) (or **Code › Download ZIP** here).
2. Right-click › **Extract All**.
3. Double-click **`Abrir AMJR Voz.bat`**. If Python is missing, press **S** to install it with `winget`, then run the `.bat` again. (Installing from python.org? Tick **Add python.exe to PATH**.)
4. On first run it installs the voice engine and opens the app.
5. Paste your script, choose a voice, adjust the speed and click **Ouvir** (preview) or **Salvar MP3** (save).

### Features

- Brazilian and European Portuguese voices, plus 300+ voices in many languages
- Speed, pitch and volume controls
- One MP3 per scene (each paragraph becomes `cena_01.mp3`, `cena_02.mp3`...)
- Synced `.srt` subtitles
- Word count and estimated audio length

### How I built it

I built AMJR Voz by talking to **Claude** (Anthropic) in Portuguese. It is a single Python file with a Tkinter interface, using the open-source [edge-tts](https://github.com/rany2/edge-tts) library for Microsoft Edge's neural voices.

**Requirements:** Windows 10/11, Python 3.9+ and an internet connection.
**License:** [MIT](LICENSE). Free and educational, provided "as is", without warranty.

**Prof. Álvaro Machado Júnior** · Computer Science Teacher | AI in Education & Online Learning
