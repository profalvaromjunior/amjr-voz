# -*- coding: utf-8 -*-
"""
AMJR Voz - gerador de narração com vozes neurais (estilo Speechify)
Prof. Álvaro Machado Júnior

Cole o roteiro, escolha a voz, ajuste velocidade/tom e gere MP3 (+ legenda .srt).
Usa o motor gratuito edge-tts (vozes neurais da Microsoft). Precisa de internet.
"""
import asyncio
import os
import re
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import edge_tts
except ImportError:  # instala sozinho na primeira vez
    subprocess.check_call([sys.executable, "-m", "pip", "install", "edge-tts"])
    import edge_tts

APP = "AMJR Voz"

# Cores "Cyber Ops"
BG = "#0b1426"
PANEL = "#111f38"
FIELD = "#0e1a30"
TEAL = "#19c3b4"
AMBER = "#ffb02e"
TEXT = "#e6edf7"
MUTED = "#8aa0bf"
FONT = ("Consolas", 10)

# Vozes que funcionam bem em português (aparecem primeiro)
VOZES_FAVORITAS = [
    ("pt-BR-FranciscaNeural", "Francisca — feminina, Brasil"),
    ("pt-BR-AntonioNeural", "Antônio — masculina, Brasil"),
    ("pt-BR-ThalitaMultilingualNeural", "Thalita — feminina, Brasil (multilíngue)"),
    ("pt-PT-RaquelNeural", "Raquel — feminina, Portugal"),
    ("pt-PT-DuarteNeural", "Duarte — masculina, Portugal"),
    ("en-US-AndrewMultilingualNeural", "Andrew — masculina, multilíngue (fala PT)"),
    ("en-US-BrianMultilingualNeural", "Brian — masculina, multilíngue (fala PT)"),
    ("en-US-AvaMultilingualNeural", "Ava — feminina, multilíngue (fala PT)"),
    ("en-US-EmmaMultilingualNeural", "Emma — feminina, multilíngue (fala PT)"),
]

EXEMPLO = (
    "Você sabia que dá pra aprender Excel sem decorar fórmula, usando IA?\n\n"
    "Descreva o que você quer como se falasse com um colega, e cole na IA.\n\n"
    "A IA escreve a fórmula e explica cada parte. Veja este exemplo.\n\n"
    "Três dicas. Um: cole uma amostra da planilha. Dois: peça o passo a passo. "
    "Três: peça para testar.\n\n"
    "Comente EXCEL que eu te envio o PDF grátis no seu Direct."
)


def dividir_paragrafos(texto):
    """Separa o roteiro em cenas (blocos separados por linha em branco)."""
    partes = [p.strip() for p in re.split(r"\n\s*\n", texto) if p.strip()]
    return partes


def sinal(valor, unidade):
    v = int(round(valor))
    return f"{'+' if v >= 0 else ''}{v}{unidade}"


async def sintetizar(texto, voz, rate, pitch, volume, mp3_path, srt_path=None):
    com = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch, volume=volume)
    sub = edge_tts.SubMaker()
    with open(mp3_path, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                sub.feed(chunk)
    if srt_path:
        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(sub.get_srt())


def abrir_arquivo(caminho):
    if sys.platform.startswith("win"):
        os.startfile(caminho)  # noqa
    elif sys.platform == "darwin":
        subprocess.Popen(["open", caminho])
    else:
        subprocess.Popen(["xdg-open", caminho])


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} — gerador de narração com IA")
        self.geometry("900x680")
        try:  # abre maximizada no Windows
            self.state("zoomed")
        except tk.TclError:
            pass
        self.minsize(760, 560)
        self.configure(bg=BG)
        self.vozes = list(VOZES_FAVORITAS)
        self._estilo()
        self._montar()
        threading.Thread(target=self._carregar_todas_vozes, daemon=True).start()

    # ---------- visual ----------
    def _estilo(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=TEXT, font=FONT)
        s.configure("TLabel", background=BG, foreground=TEXT)
        s.configure("Muted.TLabel", background=BG, foreground=MUTED)
        s.configure("Title.TLabel", background=BG, foreground=TEAL, font=("Consolas", 16, "bold"))
        s.configure("TCheckbutton", background=BG, foreground=TEXT)
        s.map("TCheckbutton", background=[("active", BG)])
        s.configure("TCombobox", fieldbackground=FIELD, background=PANEL, foreground=TEXT,
                    arrowcolor=TEAL, bordercolor=TEAL)
        s.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)])
        s.configure("Horizontal.TScale", background=BG, troughcolor=PANEL)
        s.configure("Big.TButton", background=TEAL, foreground="#04121c",
                    font=("Consolas", 11, "bold"), padding=(14, 8), borderwidth=0)
        s.map("Big.TButton", background=[("active", "#2fe0d0"), ("disabled", "#2b3b55")])
        s.configure("Amber.TButton", background=AMBER, foreground="#1a1200",
                    font=("Consolas", 11, "bold"), padding=(14, 8), borderwidth=0)
        s.map("Amber.TButton", background=[("active", "#ffc65e"), ("disabled", "#2b3b55")])
        s.configure("Ghost.TButton", background=PANEL, foreground=TEXT, padding=(10, 6), borderwidth=0)
        s.map("Ghost.TButton", background=[("active", "#1a2d4f")])
        s.configure("TProgressbar", background=TEAL, troughcolor=PANEL, borderwidth=0)
        self.option_add("*TCombobox*Listbox.background", FIELD)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", TEAL)
        self.option_add("*TCombobox*Listbox.font", FONT)

    def _montar(self):
        topo = ttk.Frame(self, padding=(16, 12, 16, 4))
        topo.pack(fill="x")
        ttk.Label(topo, text="▶ AMJR VOZ", style="Title.TLabel").pack(side="left")
        ttk.Label(topo, text="  cole o roteiro • escolha a voz • gere o MP3",
                  style="Muted.TLabel").pack(side="left", pady=(6, 0))

        # Texto
        # Os controles são posicionados primeiro (de baixo para cima),
        # assim a caixa de texto só usa o espaço que sobrar.
        rod = ttk.Frame(self, padding=(16, 0, 16, 12))
        rod.pack(side="bottom", fill="x")
        bot = ttk.Frame(self, padding=(16, 8, 16, 6))
        bot.pack(side="bottom", fill="x")
        ctl = ttk.Frame(self, padding=(16, 6))
        ctl.pack(side="bottom", fill="x")
        corpo = ttk.Frame(self, padding=(16, 4))
        corpo.pack(fill="both", expand=True)
        dica = ttk.Label(corpo, style="Muted.TLabel",
                         text="Deixe uma linha em branco entre as cenas (vira uma pausa natural, "
                              "ou uma faixa separada).")
        dica.pack(anchor="w")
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

        # Controles

        ttk.Label(ctl, text="Voz").grid(row=0, column=0, sticky="w")
        self.cb_voz = ttk.Combobox(ctl, state="readonly", width=52)
        self.cb_voz.grid(row=0, column=1, columnspan=3, sticky="we", padx=(8, 0))
        self._atualizar_lista_vozes()
        self.cb_voz.current(0)

        self.vel = tk.DoubleVar(value=0)
        self.tom = tk.DoubleVar(value=0)
        self.vol = tk.DoubleVar(value=0)
        self._slider(ctl, 1, "Velocidade", self.vel, -50, 100, "%")
        self._slider(ctl, 2, "Tom", self.tom, -50, 50, "Hz")
        self._slider(ctl, 3, "Volume", self.vol, -50, 50, "%")

        self.por_cena = tk.BooleanVar(value=False)
        self.gerar_srt = tk.BooleanVar(value=True)
        ttk.Checkbutton(ctl, text="Uma faixa MP3 por cena (cena_01.mp3, cena_02.mp3...)",
                        variable=self.por_cena).grid(row=4, column=1, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Checkbutton(ctl, text="Gerar legenda .srt junto (para CapCut / Reels)",
                        variable=self.gerar_srt).grid(row=5, column=1, columnspan=3, sticky="w")
        ctl.columnconfigure(1, weight=1)

        # Botões
        self.b_ouvir = ttk.Button(bot, text="▶ Ouvir", style="Big.TButton", command=self.ouvir)
        self.b_ouvir.pack(side="left")
        self.b_salvar = ttk.Button(bot, text="⬇ Salvar MP3", style="Amber.TButton", command=self.salvar)
        self.b_salvar.pack(side="left", padx=8)
        ttk.Button(bot, text="Abrir .txt", style="Ghost.TButton", command=self.abrir_txt).pack(side="left")
        ttk.Button(bot, text="Limpar", style="Ghost.TButton",
                   command=lambda: self.txt.delete("1.0", "end")).pack(side="left", padx=6)
        ttk.Button(bot, text="Padrão", style="Ghost.TButton", command=self.resetar).pack(side="right")

        self.prog = ttk.Progressbar(rod, mode="indeterminate")
        self.prog.pack(fill="x")
        self.lbl_status = ttk.Label(rod, text="Pronto.", style="Muted.TLabel")
        self.lbl_status.pack(anchor="w", pady=(4, 0))
        ttk.Label(rod, text="Prof. Álvaro Machado Júnior • prof.alvaromjunior.com",
                  style="Muted.TLabel").pack(anchor="e")
        self._contar()

    def _slider(self, pai, linha, nome, var, mn, mx, un):
        ttk.Label(pai, text=nome).grid(row=linha, column=0, sticky="w", pady=(6, 0))
        lbl = ttk.Label(pai, text=sinal(0, un), width=7, foreground=AMBER)
        esc = ttk.Scale(pai, from_=mn, to=mx, variable=var, orient="horizontal",
                        command=lambda v: lbl.configure(text=sinal(float(v), un)))
        esc.grid(row=linha, column=1, columnspan=2, sticky="we", padx=(8, 8), pady=(6, 0))
        lbl.grid(row=linha, column=3, sticky="w", pady=(6, 0))
        setattr(self, f"_lbl_{nome}", (lbl, un))

    # ---------- vozes ----------
    def _atualizar_lista_vozes(self):
        self.cb_voz["values"] = [f"{rot}   [{vid}]" for vid, rot in self.vozes]

    def _carregar_todas_vozes(self):
        try:
            todas = asyncio.run(edge_tts.list_voices())
        except Exception:
            return
        conhecidas = {v for v, _ in self.vozes}
        extras = []
        for v in sorted(todas, key=lambda x: x["ShortName"]):
            nome = v["ShortName"]
            if nome in conhecidas:
                continue
            gen = "feminina" if v.get("Gender") == "Female" else "masculina"
            extras.append((nome, f"{nome.split('-')[-1].replace('Neural', '')} — {gen}, {v['Locale']}"))
        atual = self.cb_voz.current()
        self.vozes += extras
        self.after(0, lambda: (self._atualizar_lista_vozes(), self.cb_voz.current(max(atual, 0))))

    def voz_atual(self):
        return self.vozes[max(self.cb_voz.current(), 0)][0]

    # ---------- utilidades ----------
    def _contar(self, *_):
        self.txt.edit_modified(False)
        t = self.txt.get("1.0", "end").strip()
        palavras = len(t.split())
        seg = palavras / 2.5 if palavras else 0  # ~150 palavras/min
        self.lbl_info.configure(
            text=f"{len(dividir_paragrafos(t))} cenas • {palavras} palavras • ~{int(seg)} s de áudio")

    def resetar(self):
        for v in (self.vel, self.tom, self.vol):
            v.set(0)
        for nome in ("Velocidade", "Tom", "Volume"):
            lbl, un = getattr(self, f"_lbl_{nome}")
            lbl.configure(text=sinal(0, un))
        self.cb_voz.current(0)

    def abrir_txt(self):
        p = filedialog.askopenfilename(filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
        if p:
            with open(p, encoding="utf-8", errors="replace") as f:
                self.txt.delete("1.0", "end")
                self.txt.insert("1.0", f.read())

    def _params(self):
        return dict(voz=self.voz_atual(), rate=sinal(self.vel.get(), "%"),
                    pitch=sinal(self.tom.get(), "Hz"), volume=sinal(self.vol.get(), "%"))

    def _ocupado(self, sim, msg=""):
        estado = "disabled" if sim else "normal"
        self.b_ouvir.configure(state=estado)
        self.b_salvar.configure(state=estado)
        (self.prog.start(12) if sim else self.prog.stop())
        if msg:
            self.lbl_status.configure(text=msg)

    def _rodar(self, trabalho, ao_terminar):
        def alvo():
            try:
                resultado = trabalho()
                self.after(0, lambda: (self._ocupado(False), ao_terminar(resultado)))
            except Exception as e:
                erro = str(e) or e.__class__.__name__
                self.after(0, lambda: (self._ocupado(False, "Erro."), messagebox.showerror(
                    APP, f"Não consegui gerar o áudio.\n\nVerifique a internet e tente de novo.\n\n{erro}")))
        threading.Thread(target=alvo, daemon=True).start()

    # ---------- ações ----------
    def ouvir(self):
        texto = self.txt.get("1.0", "end").strip()
        if not texto:
            return
        p = self._params()
        destino = os.path.join(tempfile.gettempdir(), "amjr_voz_previa.mp3")
        self._ocupado(True, f"Gerando prévia com {p['voz']}...")
        self._rodar(lambda: asyncio.run(sintetizar(texto, p["voz"], p["rate"], p["pitch"],
                                                   p["volume"], destino)) or destino,
                    lambda d: (self.lbl_status.configure(text="Tocando prévia no seu player."),
                               abrir_arquivo(d)))

    def salvar(self):
        texto = self.txt.get("1.0", "end").strip()
        if not texto:
            return
        p = self._params()
        srt = self.gerar_srt.get()

        if self.por_cena.get():
            pasta = filedialog.askdirectory(title="Escolha a pasta para as cenas")
            if not pasta:
                return
            cenas = dividir_paragrafos(texto)

            def trabalho():
                for i, cena in enumerate(cenas, 1):
                    base = os.path.join(pasta, f"cena_{i:02d}")
                    self.after(0, lambda i=i: self.lbl_status.configure(
                        text=f"Gerando cena {i} de {len(cenas)}..."))
                    asyncio.run(sintetizar(cena, p["voz"], p["rate"], p["pitch"], p["volume"],
                                           base + ".mp3", base + ".srt" if srt else None))
                return pasta
            self._ocupado(True, "Gerando cenas...")
            self._rodar(trabalho, lambda d: (
                self.lbl_status.configure(text=f"{len(cenas)} cenas salvas em {d}"), abrir_arquivo(d)))
        else:
            arq = filedialog.asksaveasfilename(defaultextension=".mp3", initialfile="narracao.mp3",
                                               filetypes=[("Áudio MP3", "*.mp3")])
            if not arq:
                return
            srt_path = os.path.splitext(arq)[0] + ".srt" if srt else None
            self._ocupado(True, "Gerando MP3...")
            self._rodar(lambda: asyncio.run(sintetizar(texto, p["voz"], p["rate"], p["pitch"],
                                                       p["volume"], arq, srt_path)) or arq,
                        lambda a: (self.lbl_status.configure(text=f"Salvo: {a}"),
                                   abrir_arquivo(os.path.dirname(a))))


if __name__ == "__main__":
    App().mainloop()
