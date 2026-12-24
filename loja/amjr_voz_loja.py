# -*- coding: utf-8 -*-
"""
AMJR Voz (versão Microsoft Store) - gerador de narração com as vozes do Windows
Prof. Álvaro Machado Júnior

Cole o roteiro, escolha a voz, ajuste velocidade/tom e gere MP3 (+ legenda .srt).
Usa o sintetizador de voz do próprio Windows (Windows.Media.SpeechSynthesis):
funciona sem internet e não envia o seu texto para nenhum servidor.
"""
import asyncio
import io
import os
import re
import sys
import threading
import wave

APP = "AMJR Voz"
SITE = "https://prof.alvaromjunior.com/amjr-voz"

# ---------------------------------------------------------------- motor de voz
from winrt.windows.media.speechsynthesis import SpeechSynthesizer, VoiceGender
from winrt.windows.storage.streams import DataReader
import lameenc

PAUSA_FRASE = 0.25   # segundos entre frases
PAUSA_CENA = 0.70    # segundos entre cenas (parágrafos)


def listar_vozes():
    """Vozes instaladas no Windows; português do Brasil primeiro."""
    vozes = list(SpeechSynthesizer.all_voices)

    def chave(v):
        lang = v.language.lower()
        return (0 if lang == "pt-br" else 1 if lang.startswith("pt") else 2, lang, v.display_name)
    return sorted(vozes, key=chave)


def rotulo_voz(v):
    nome = v.display_name.replace("Microsoft ", "").split(" - ")[0]
    gen = "feminina" if v.gender == VoiceGender.FEMALE else "masculina"
    return f"{nome} — {gen}, {v.language}"


def dividir_cenas(texto):
    return [p.strip() for p in re.split(r"\n\s*\n", texto) if p.strip()]


def dividir_frases(cena):
    partes = re.split(r"(?<=[.!?…])\s+", " ".join(cena.split()))
    return [p for p in partes if p.strip()]


async def _wav_da_frase(sint, frase):
    stream = await sint.synthesize_text_to_stream_async(frase)
    tam = int(stream.size)
    leitor = DataReader(stream.get_input_stream_at(0))
    await leitor.load_async(tam)
    buf = bytearray(tam)
    leitor.read_bytes(buf)
    return bytes(buf)


def _pcm(wav_bytes):
    with wave.open(io.BytesIO(wav_bytes)) as w:
        return w.getframerate(), w.getnchannels(), w.getsampwidth(), w.readframes(w.getnframes())


class Audio:
    """PCM 16 bits + legendas (início, fim, texto)."""

    def __init__(self):
        self.taxa = self.canais = None
        self.largura = 2
        self.pcm = bytearray()
        self.legendas = []

    @property
    def segundos(self):
        if not self.taxa:
            return 0.0
        return len(self.pcm) / (self.taxa * self.canais * self.largura)

    def silencio(self, seg):
        if self.taxa:
            n = int(self.taxa * seg) * self.canais * self.largura
            self.pcm += b"\x00" * n

    def adicionar(self, wav_bytes, texto):
        taxa, canais, largura, pcm = _pcm(wav_bytes)
        if self.taxa is None:
            self.taxa, self.canais, self.largura = taxa, canais, largura
        ini = self.segundos
        self.pcm += pcm
        self.legendas.append((ini, self.segundos, texto))

    def wav(self):
        b = io.BytesIO()
        with wave.open(b, "wb") as w:
            w.setnchannels(self.canais or 1)
            w.setsampwidth(self.largura)
            w.setframerate(self.taxa or 16000)
            w.writeframes(bytes(self.pcm))
        return b.getvalue()

    def mp3(self):
        enc = lameenc.Encoder()
        enc.set_bit_rate(128)
        enc.set_in_sample_rate(self.taxa)
        enc.set_channels(self.canais)
        enc.set_quality(2)
        return enc.encode(bytes(self.pcm)) + enc.flush()

    def srt(self):
        def t(s):
            ms = int(round(s * 1000))
            h, ms = divmod(ms, 3600000)
            m, ms = divmod(ms, 60000)
            s_, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
        linhas = []
        for i, (a, b, txt) in enumerate(self.legendas, 1):
            linhas += [str(i), f"{t(a)} --> {t(b)}", txt, ""]
        return "\n".join(linhas)


def sintetizar(cenas, voz, velocidade=0, tom=0, volume=100, progresso=None):
    """Gera um Audio para a lista de cenas. velocidade/tom em %, volume 0-100."""
    async def _run():
        sint = SpeechSynthesizer()
        if voz is not None:
            sint.voice = voz
        sint.options.speaking_rate = max(0.5, min(6.0, 1 + velocidade / 100))
        sint.options.audio_pitch = max(0.0, min(2.0, 1 + tom / 100))
        sint.options.audio_volume = max(0.0, min(1.0, volume / 100))
        audio = Audio()
        for ci, cena in enumerate(cenas):
            if ci:
                audio.silencio(PAUSA_CENA)
            frases = dividir_frases(cena)
            for fi, frase in enumerate(frases):
                if fi:
                    audio.silencio(PAUSA_FRASE)
                if progresso:
                    progresso(ci, len(cenas))
                audio.adicionar(await _wav_da_frase(sint, frase), frase)
        return audio
    return asyncio.run(_run())


# ---------------------------------------------------------------- teste sem janela
def teste(pasta):
    """Usado na compilação: lista vozes, gera um MP3 e uma legenda."""
    os.makedirs(pasta, exist_ok=True)
    registro = open(os.path.join(pasta, "teste.log"), "w", encoding="utf-8")

    def print(*a):  # funciona também no .exe sem console
        registro.write(" ".join(str(x) for x in a) + "\n"); registro.flush()
    vozes = listar_vozes()
    print("Vozes:", [rotulo_voz(v) for v in vozes])
    assert vozes, "nenhuma voz instalada"
    audio = sintetizar(["Hello from AMJR Voz. This is a test.", "Second scene."], vozes[0], 10, 0, 100)
    assert audio.segundos > 1, audio.segundos
    mp3 = audio.mp3()
    assert len(mp3) > 2000, len(mp3)
    with open(os.path.join(pasta, "teste.mp3"), "wb") as f:
        f.write(mp3)
    with open(os.path.join(pasta, "teste.srt"), "w", encoding="utf-8") as f:
        f.write(audio.srt())
    print(f"OK: {audio.segundos:.1f}s, {len(mp3)} bytes de MP3, {len(audio.legendas)} legendas")


# ---------------------------------------------------------------- janela
def principal():
    import tkinter as tk
    import winsound
    from tkinter import ttk, filedialog, messagebox

    BG, PANEL, FIELD = "#0b1426", "#111f38", "#0e1a30"
    TEAL, AMBER, TEXT, MUTED = "#19c3b4", "#ffb02e", "#e6edf7", "#8aa0bf"
    FONT = ("Consolas", 10)

    EXEMPLO = (
        "Você sabia que dá pra aprender Excel sem decorar fórmula, usando IA?\n\n"
        "Descreva o que você quer como se falasse com um colega, e cole na IA.\n\n"
        "A IA escreve a fórmula e explica cada parte. Veja este exemplo.\n\n"
        "Comente EXCEL que eu te envio o PDF grátis no seu Direct."
    )

    def sinal(v, un):
        v = int(round(v))
        return f"{'+' if v >= 0 and un != '%v' else ''}{v}{un.replace('v', '')}"

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title(f"{APP} — gerador de narração")
            self.geometry("960x720")
            self.minsize(780, 600)
            self.configure(bg=BG)
            try:
                self.iconbitmap(os.path.join(os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__), "app.ico"))
            except Exception:
                pass
            self.vozes = listar_vozes()
            self._estilo()
            self._montar()
            # A janela não muda de tamanho quando um texto muda (evita sair do maximizado)
            self.pack_propagate(False)
            self.after(60, self._maximizar)

        def _maximizar(self):
            try:
                self.state("zoomed")
            except tk.TclError:
                pass

        def _status(self, texto):
            maximizada = self.state() == "zoomed"
            self.lbl_status.configure(text=texto)
            if maximizada:
                self.after(0, lambda: self.state() != "zoomed" and self._maximizar())

        def _estilo(self):
            s = ttk.Style(self)
            s.theme_use("clam")
            s.configure(".", background=BG, foreground=TEXT, font=FONT)
            s.configure("TLabel", background=BG, foreground=TEXT)
            s.configure("Muted.TLabel", background=BG, foreground=MUTED)
            s.configure("Warn.TLabel", background=BG, foreground=AMBER)
            s.configure("Title.TLabel", background=BG, foreground=TEAL, font=("Consolas", 16, "bold"))
            s.configure("TCheckbutton", background=BG, foreground=TEXT)
            s.map("TCheckbutton", background=[("active", BG)])
            s.configure("TCombobox", fieldbackground=FIELD, background=PANEL, foreground=TEXT, arrowcolor=TEAL)
            s.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)])
            s.configure("Horizontal.TScale", background=BG, troughcolor=PANEL)
            for nome, cor, ativo in (("Big", TEAL, "#2fe0d0"), ("Amber", AMBER, "#ffc65e")):
                s.configure(f"{nome}.TButton", background=cor, foreground="#04121c",
                            font=("Consolas", 11, "bold"), padding=(14, 8), borderwidth=0)
                s.map(f"{nome}.TButton", background=[("active", ativo), ("disabled", "#2b3b55")])
            s.configure("Ghost.TButton", background=PANEL, foreground=TEXT, padding=(10, 6), borderwidth=0)
            s.map("Ghost.TButton", background=[("active", "#1a2d4f")])
            s.configure("TProgressbar", background=TEAL, troughcolor=PANEL, borderwidth=0)
            self.option_add("*TCombobox*Listbox.background", FIELD)
            self.option_add("*TCombobox*Listbox.foreground", TEXT)
            self.option_add("*TCombobox*Listbox.selectBackground", TEAL)

        def _montar(self):
            topo = ttk.Frame(self, padding=(16, 12, 16, 4))
            topo.pack(fill="x")
            ttk.Label(topo, text="▶ AMJR VOZ", style="Title.TLabel").pack(side="left")
            ttk.Label(topo, text="  cole o roteiro • escolha a voz • gere o MP3",
                      style="Muted.TLabel").pack(side="left", pady=(6, 0))

            rod = ttk.Frame(self, padding=(16, 0, 16, 12)); rod.pack(side="bottom", fill="x")
            bot = ttk.Frame(self, padding=(16, 8, 16, 6)); bot.pack(side="bottom", fill="x")
            ctl = ttk.Frame(self, padding=(16, 6)); ctl.pack(side="bottom", fill="x")
            corpo = ttk.Frame(self, padding=(16, 4)); corpo.pack(fill="both", expand=True)

            ttk.Label(corpo, style="Muted.TLabel",
                      text="Deixe uma linha em branco entre as cenas (vira uma pausa, ou uma faixa separada).").pack(anchor="w")
            moldura = tk.Frame(corpo, bg=TEAL, padx=1, pady=1)
            moldura.pack(fill="both", expand=True, pady=(4, 0))
            self.txt = tk.Text(moldura, wrap="word", bg=FIELD, fg=TEXT, insertbackground=AMBER,
                               font=("Consolas", 12), relief="flat", padx=12, pady=10,
                               selectbackground=TEAL, undo=True, height=6)
            sb = ttk.Scrollbar(moldura, command=self.txt.yview)
            self.txt.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            self.txt.pack(fill="both", expand=True)
            self.txt.insert("1.0", EXEMPLO)
            self.txt.bind("<<Modified>>", self._contar)
            self.lbl_info = ttk.Label(corpo, style="Muted.TLabel")
            self.lbl_info.pack(anchor="e", pady=(4, 0))

            ttk.Label(ctl, text="Voz").grid(row=0, column=0, sticky="w")
            self.cb_voz = ttk.Combobox(ctl, state="readonly", width=52,
                                       values=[rotulo_voz(v) for v in self.vozes])
            self.cb_voz.grid(row=0, column=1, columnspan=2, sticky="we", padx=(8, 8))
            if self.vozes:
                self.cb_voz.current(0)
            ttk.Button(ctl, text="+ Vozes", style="Ghost.TButton",
                       command=lambda: os.startfile("ms-settings:speech")).grid(row=0, column=3, sticky="w")
            if not any(v.language.lower().startswith("pt") for v in self.vozes):
                ttk.Label(ctl, style="Warn.TLabel",
                          text="Nenhuma voz em português instalada. Clique em \"+ Vozes\" › Adicionar vozes › Português (Brasil)."
                          ).grid(row=1, column=1, columnspan=3, sticky="w", pady=(4, 0))

            self.vel = tk.DoubleVar(value=0)
            self.tom = tk.DoubleVar(value=0)
            self.vol = tk.DoubleVar(value=100)
            self._lbls = {}
            self._slider(ctl, 2, "Velocidade", self.vel, -50, 100, "%")
            self._slider(ctl, 3, "Tom", self.tom, -50, 50, "%")
            self._slider(ctl, 4, "Volume", self.vol, 10, 100, "%v")

            self.por_cena = tk.BooleanVar(value=False)
            self.gerar_srt = tk.BooleanVar(value=True)
            ttk.Checkbutton(ctl, text="Uma faixa MP3 por cena (cena_01.mp3, cena_02.mp3...)",
                            variable=self.por_cena).grid(row=5, column=1, columnspan=3, sticky="w", pady=(6, 0))
            ttk.Checkbutton(ctl, text="Gerar legenda .srt junto (para CapCut / Reels)",
                            variable=self.gerar_srt).grid(row=6, column=1, columnspan=3, sticky="w")
            ctl.columnconfigure(1, weight=1)

            self.b_ouvir = ttk.Button(bot, text="▶ Ouvir", style="Big.TButton", command=self.ouvir)
            self.b_ouvir.pack(side="left")
            ttk.Button(bot, text="■ Parar", style="Ghost.TButton", command=self.parar).pack(side="left", padx=(6, 0))
            self.b_salvar = ttk.Button(bot, text="⬇ Salvar MP3", style="Amber.TButton", command=self.salvar)
            self.b_salvar.pack(side="left", padx=8)
            ttk.Button(bot, text="Abrir .txt", style="Ghost.TButton", command=self.abrir_txt).pack(side="left")
            ttk.Button(bot, text="Limpar", style="Ghost.TButton",
                       command=lambda: self.txt.delete("1.0", "end")).pack(side="left", padx=6)
            ttk.Button(bot, text="Padrão", style="Ghost.TButton", command=self.resetar).pack(side="right")

            self.prog = ttk.Progressbar(rod, mode="indeterminate")
            self.prog.pack(fill="x")
            self.lbl_status = ttk.Label(rod, text="Pronto. As vozes são do Windows e funcionam sem internet.",
                                        style="Muted.TLabel")
            self.lbl_status.pack(anchor="w", pady=(4, 0))
            link = ttk.Label(rod, text="Prof. Álvaro Machado Júnior • prof.alvaromjunior.com/amjr-voz",
                             style="Muted.TLabel", cursor="hand2")
            link.pack(anchor="e")
            link.bind("<Button-1>", lambda e: os.startfile(SITE))
            self._contar()

        def _slider(self, pai, linha, nome, var, mn, mx, un):
            ttk.Label(pai, text=nome).grid(row=linha, column=0, sticky="w", pady=(6, 0))
            lbl = ttk.Label(pai, text=sinal(var.get(), un), width=7, foreground=AMBER)
            ttk.Scale(pai, from_=mn, to=mx, variable=var, orient="horizontal",
                      command=lambda v: lbl.configure(text=sinal(float(v), un))
                      ).grid(row=linha, column=1, columnspan=2, sticky="we", padx=(8, 8), pady=(6, 0))
            lbl.grid(row=linha, column=3, sticky="w", pady=(6, 0))
            self._lbls[nome] = (lbl, un, var)

        def _contar(self, *_):
            self.txt.edit_modified(False)
            t = self.txt.get("1.0", "end").strip()
            p = len(t.split())
            self.lbl_info.configure(text=f"{len(dividir_cenas(t))} cenas • {p} palavras • ~{int(p / 2.5)} s de áudio")

        def resetar(self):
            for nome, (lbl, un, var) in self._lbls.items():
                var.set(100 if nome == "Volume" else 0)
                lbl.configure(text=sinal(var.get(), un))
            if self.vozes:
                self.cb_voz.current(0)

        def abrir_txt(self):
            p = filedialog.askopenfilename(filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
            if p:
                with open(p, encoding="utf-8", errors="replace") as f:
                    self.txt.delete("1.0", "end")
                    self.txt.insert("1.0", f.read())

        def _voz(self):
            i = self.cb_voz.current()
            return self.vozes[i] if self.vozes and i >= 0 else None

        def _ocupado(self, sim, msg=""):
            estado = "disabled" if sim else "normal"
            self.b_ouvir.configure(state=estado)
            self.b_salvar.configure(state=estado)
            (self.prog.start(12) if sim else self.prog.stop())
            if msg:
                self._status(msg)

        def _rodar(self, trabalho, fim):
            def alvo():
                try:
                    r = trabalho()
                    self.after(0, lambda: (self._ocupado(False), fim(r)))
                except Exception as e:
                    erro = str(e) or e.__class__.__name__
                    self.after(0, lambda: (self._ocupado(False, "Erro."),
                                           messagebox.showerror(APP, f"Não consegui gerar o áudio.\n\n{erro}")))
            threading.Thread(target=alvo, daemon=True).start()

        def _gerar(self, cenas):
            return sintetizar(cenas, self._voz(), self.vel.get(), self.tom.get(), self.vol.get(),
                              lambda i, n: self.after(0, lambda: self.lbl_status.configure(
                                  text=f"Gerando cena {i + 1} de {n}...")))

        def ouvir(self):
            cenas = dividir_cenas(self.txt.get("1.0", "end"))
            if not cenas:
                return
            self._ocupado(True, "Gerando prévia...")

            def trabalho():
                wav = self._gerar(cenas).wav()
                self.after(0, lambda: self._status("Tocando a prévia... (■ Parar para interromper)"))
                self.after(0, lambda: self._ocupado(False))
                winsound.PlaySound(wav, winsound.SND_MEMORY)
            self._rodar(trabalho, lambda _: self._status("Pronto."))

        def parar(self):
            winsound.PlaySound(None, winsound.SND_PURGE)
            self._status("Prévia interrompida.")

        def salvar(self):
            cenas = dividir_cenas(self.txt.get("1.0", "end"))
            if not cenas:
                return
            srt = self.gerar_srt.get()
            if self.por_cena.get():
                pasta = filedialog.askdirectory(title="Escolha onde salvar as cenas")
                if not pasta:
                    return

                def trabalho():
                    for i, cena in enumerate(cenas, 1):
                        a = self._gerar([cena])
                        base = os.path.join(pasta, f"cena_{i:02d}")
                        with open(base + ".mp3", "wb") as f:
                            f.write(a.mp3())
                        if srt:
                            with open(base + ".srt", "w", encoding="utf-8") as f:
                                f.write(a.srt())
                    return pasta
                self._ocupado(True, "Gerando cenas...")
                self._rodar(trabalho, lambda d: (self._status(f"{len(cenas)} cenas salvas em {d}"),
                                                  os.startfile(d)))
            else:
                arq = filedialog.asksaveasfilename(title="Escolha onde salvar o MP3", defaultextension=".mp3",
                                                   initialfile="narracao.mp3", filetypes=[("Áudio MP3", "*.mp3")])
                if not arq:
                    return

                def trabalho():
                    a = self._gerar(cenas)
                    with open(arq, "wb") as f:
                        f.write(a.mp3())
                    if srt:
                        with open(os.path.splitext(arq)[0] + ".srt", "w", encoding="utf-8") as f:
                            f.write(a.srt())
                    return arq
                self._ocupado(True, "Gerando MP3...")
                self._rodar(trabalho, lambda a: (self._status(f"Salvo: {a}"),
                                                  os.startfile(os.path.dirname(a))))

    App().mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--teste":
        teste(sys.argv[2])
    else:
        principal()
