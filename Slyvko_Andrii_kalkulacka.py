"""
Zadanie 2 – Python
Kalkulačka krútiaceho momentu elektromotora

Autor:   Slyvko Andrii
Škola:   TUKE, Fakulta výrobných technológií v Prešove
Odbor:   Strojárstvo (STvP), skupina sk2

Program:
  1. vygeneruje pole N náhodných hodnôt výkonu motora P [kW] (N >= 50),
  2. s poľom pracuje – zoradenie (bublinkové triedenie), priemer, minimum,
     maximum, medián,
  3. pre každú hodnotu vypočíta krútiaci moment podľa vzorca zo zadania
     v Mendixe (PohonCalc):  M = 9550 · P / n   [N·m],
  4. v jednom grafe zobrazí pôvodné (P) aj vypočítané (M) hodnoty,
  5. v GUI (Tkinter) umožňuje vypočítať M pre ľubovoľný zadaný výkon.
"""

import random
import tkinter as tk
from tkinter import ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402


# ---------------------------------------------------------------------------
# 1. POLE VSTUPNÝCH HODNÔT
# ---------------------------------------------------------------------------
P_MIN = 0.37   # najmenší bežný výkon asynchrónneho motora [kW]
P_MAX = 75.0   # najväčší výkon v našom poli [kW]


def generuj_pole(pocet):
    """Vráti zoznam `pocet` náhodných výkonov P [kW] zaokrúhlených na 2 des. miesta."""
    return [round(random.uniform(P_MIN, P_MAX), 2) for _ in range(pocet)]


# ---------------------------------------------------------------------------
# 2. PRÁCA S POĽOM HODNÔT (vlastné funkcie – dajú sa vysvetliť na obhajobe)
# ---------------------------------------------------------------------------
def bublinkove_triedenie(pole):
    """Zoradí kópiu poľa od najmenšej po najväčšiu hodnotu (bubble sort)."""
    a = list(pole)                     # pôvodné pole nemeníme
    n = len(a)
    for i in range(n - 1):
        vymena = False
        for j in range(n - 1 - i):     # posledných i prvkov je už na mieste
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                vymena = True
        if not vymena:                 # nič sa nevymenilo -> pole je zoradené
            break
    return a


def priemer(pole):
    sucet = 0.0
    for x in pole:
        sucet += x
    return sucet / len(pole)


def minimum(pole):
    m = pole[0]
    for x in pole:
        if x < m:
            m = x
    return m


def maximum(pole):
    m = pole[0]
    for x in pole:
        if x > m:
            m = x
    return m


def median(zoradene_pole):
    n = len(zoradene_pole)
    stred = n // 2
    if n % 2 == 1:
        return zoradene_pole[stred]
    return (zoradene_pole[stred - 1] + zoradene_pole[stred]) / 2


# ---------------------------------------------------------------------------
# 3. VÝPOČET – vzorec zo zadania v Mendixe
# ---------------------------------------------------------------------------
def krutiaci_moment(p_kw, n_ot_min):
    """M = 9550 · P / n   ->   M [N·m], P [kW], n [ot/min]."""
    if n_ot_min <= 0:
        raise ValueError("Otáčky musia byť väčšie ako 0.")
    return 9550 * p_kw / n_ot_min


# ---------------------------------------------------------------------------
# 4. GRAF A GUI
# ---------------------------------------------------------------------------
FARBA_HLAVICKA = "#1f2a44"
FARBA_AKCENT = "#f2a900"
FARBA_POZADIE = "#f3f5f9"
FARBA_KARTA = "#ffffff"
FARBA_P = "#1f77b4"      # pôvodné hodnoty
FARBA_M = "#d62728"      # vypočítané hodnoty
FARBA_CHYBA = "#c0392b"


class Aplikacia(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kalkulačka krútiaceho momentu – Zadanie 2 (Python)")
        self.geometry("1180x720")
        self.minsize(980, 620)
        self.configure(bg=FARBA_POZADIE)

        self.pole_p = []          # pôvodné hodnoty P [kW]
        self.pole_m = []          # vypočítané hodnoty M [N·m]

        self._styly()
        self._hlavicka()

        telo = tk.Frame(self, bg=FARBA_POZADIE)
        telo.pack(fill="both", expand=True, padx=14, pady=(10, 14))

        lavy = tk.Frame(telo, bg=FARBA_POZADIE, width=330)
        lavy.pack(side="left", fill="y")
        lavy.pack_propagate(False)

        pravy = tk.Frame(telo, bg=FARBA_POZADIE)
        pravy.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self._panel_pole(lavy)
        self._panel_statistika(lavy)
        self._panel_jednotlivy(lavy)
        self._panel_graf_tabulka(pravy)

        self.generuj()

    # ---------- vzhľad ----------
    def _styly(self):
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("TNotebook", background=FARBA_POZADIE, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(16, 6), font=("Segoe UI", 10))
        s.configure("Treeview", rowheight=24, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        s.configure("Akcia.TButton", font=("Segoe UI", 10, "bold"), padding=(10, 6),
                    background=FARBA_AKCENT, foreground="#1a1a1a")
        s.map("Akcia.TButton", background=[("active", "#ffbf2e")])
        s.configure("TButton", font=("Segoe UI", 10), padding=(10, 6))

    def _hlavicka(self):
        h = tk.Frame(self, bg=FARBA_HLAVICKA, height=64)
        h.pack(fill="x")
        tk.Frame(self, bg=FARBA_AKCENT, height=3).pack(fill="x")
        tk.Label(h, text="Kalkulačka krútiaceho momentu elektromotora",
                 bg=FARBA_HLAVICKA, fg="white",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=18, pady=(12, 0), anchor="n")
        tk.Label(h, text="M = 9550 · P / n", bg=FARBA_HLAVICKA, fg=FARBA_AKCENT,
                 font=("Consolas", 14, "bold")).pack(side="right", padx=18)

    def _karta(self, rodic, nadpis):
        k = tk.Frame(rodic, bg=FARBA_KARTA, highlightbackground="#dde2ea",
                     highlightthickness=1)
        k.pack(fill="x", pady=(0, 10))
        tk.Label(k, text=nadpis, bg=FARBA_KARTA, fg=FARBA_HLAVICKA,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        vnutro = tk.Frame(k, bg=FARBA_KARTA)
        vnutro.pack(fill="x", padx=12, pady=(0, 12))
        return vnutro

    def _popis(self, rodic, text, r):
        tk.Label(rodic, text=text, bg=FARBA_KARTA, fg="#444",
                 font=("Segoe UI", 10)).grid(row=r, column=0, sticky="w", pady=3)

    # ---------- panel 1: pole ----------
    def _panel_pole(self, rodic):
        k = self._karta(rodic, "1. Pole vstupných hodnôt")
        k.columnconfigure(1, weight=1)

        self._popis(k, "Počet hodnôt (50 – 500):", 0)
        self.var_pocet = tk.StringVar(value="60")
        tk.Spinbox(k, from_=50, to=500, increment=10, width=8,
                   textvariable=self.var_pocet,
                   font=("Segoe UI", 10)).grid(row=0, column=1, sticky="e")

        self._popis(k, "Otáčky motora n [ot/min]:", 1)
        self.var_n = tk.StringVar(value="1450")
        tk.Entry(k, width=10, textvariable=self.var_n, justify="right",
                 font=("Segoe UI", 10)).grid(row=1, column=1, sticky="e")

        ttk.Button(k, text="Generovať nové pole", style="Akcia.TButton",
                   command=self.generuj).grid(row=2, column=0, columnspan=2,
                                              sticky="ew", pady=(8, 0))
        self.lbl_chyba_pole = tk.Label(k, text="", bg=FARBA_KARTA, fg=FARBA_CHYBA,
                                       font=("Segoe UI", 9), wraplength=290, justify="left")
        self.lbl_chyba_pole.grid(row=3, column=0, columnspan=2, sticky="w")

    # ---------- panel 2: štatistika ----------
    def _panel_statistika(self, rodic):
        k = self._karta(rodic, "2. Práca s poľom (výkon P)")
        self.stat = {}
        polozky = [("pocet", "Počet hodnôt"), ("priemer", "Priemer"),
                   ("min", "Minimum"), ("max", "Maximum"), ("median", "Medián")]
        for r, (kluc, text) in enumerate(polozky):
            tk.Label(k, text=text + ":", bg=FARBA_KARTA, fg="#444",
                     font=("Segoe UI", 10)).grid(row=r, column=0, sticky="w", pady=1)
            lbl = tk.Label(k, text="–", bg=FARBA_KARTA, fg=FARBA_HLAVICKA,
                           font=("Segoe UI", 10, "bold"))
            lbl.grid(row=r, column=1, sticky="e", padx=(20, 0))
            self.stat[kluc] = lbl
        k.columnconfigure(1, weight=1)
        tk.Label(k, text="Zoradenie: bublinkové triedenie (vzostupne)",
                 bg=FARBA_KARTA, fg="#777", font=("Segoe UI", 9, "italic")
                 ).grid(row=len(polozky), column=0, columnspan=2, sticky="w", pady=(6, 0))

    # ---------- panel 3: výpočet pre ľubovoľné číslo ----------
    def _panel_jednotlivy(self, rodic):
        k = self._karta(rodic, "3. Výpočet pre ľubovoľné číslo")
        k.columnconfigure(1, weight=1)

        self._popis(k, "Výkon P [kW]:", 0)
        self.var_p = tk.StringVar(value="7.5")
        self.entry_p = tk.Entry(k, width=10, textvariable=self.var_p,
                                justify="right", font=("Segoe UI", 10))
        self.entry_p.grid(row=0, column=1, sticky="e")
        self.entry_p.bind("<Return>", lambda e: self.vypocitaj_jeden())

        tk.Label(k, text="(otáčky n sa berú z bodu 1)", bg=FARBA_KARTA, fg="#777",
                 font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=2, sticky="w")

        ttk.Button(k, text="Vypočítať M", style="Akcia.TButton",
                   command=self.vypocitaj_jeden).grid(row=2, column=0, columnspan=2,
                                                      sticky="ew", pady=(8, 6))
        self.lbl_vysledok = tk.Label(k, text="M = – N·m", bg="#fff6dd", fg=FARBA_HLAVICKA,
                                     font=("Segoe UI", 13, "bold"), pady=8)
        self.lbl_vysledok.grid(row=3, column=0, columnspan=2, sticky="ew")

    # ---------- panel 4: graf + tabuľka ----------
    def _panel_graf_tabulka(self, rodic):
        nb = ttk.Notebook(rodic)
        nb.pack(fill="both", expand=True)

        # záložka Graf
        tab_graf = tk.Frame(nb, bg=FARBA_KARTA)
        nb.add(tab_graf, text="Graf")

        prepinac = tk.Frame(tab_graf, bg=FARBA_KARTA)
        prepinac.pack(fill="x", padx=10, pady=(8, 0))
        self.var_zoradene = tk.BooleanVar(value=False)
        tk.Checkbutton(prepinac, text="Zobraziť zoradené hodnoty",
                       variable=self.var_zoradene, bg=FARBA_KARTA,
                       activebackground=FARBA_KARTA, font=("Segoe UI", 10),
                       command=self.prekresli_graf).pack(side="left")

        self.fig = Figure(figsize=(7, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=tab_graf)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

        # záložka Tabuľka
        tab_tab = tk.Frame(nb, bg=FARBA_KARTA)
        nb.add(tab_tab, text="Tabuľka hodnôt")
        stlpce = ("i", "p", "m", "p_zor", "m_zor")
        self.tabulka = ttk.Treeview(tab_tab, columns=stlpce, show="headings")
        nadpisy = {"i": "#", "p": "P [kW]", "m": "M [N·m]",
                   "p_zor": "P zoradené [kW]", "m_zor": "M zoradené [N·m]"}
        for s in stlpce:
            self.tabulka.heading(s, text=nadpisy[s])
            self.tabulka.column(s, width=50 if s == "i" else 140, anchor="e")
        sb = ttk.Scrollbar(tab_tab, orient="vertical", command=self.tabulka.yview)
        self.tabulka.configure(yscrollcommand=sb.set)
        self.tabulka.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)
        sb.pack(side="left", fill="y", pady=6)

    # ---------- logika ----------
    def _nacitaj_cislo(self, text, nazov, min_hodnota=None):
        try:
            hodnota = float(text.replace(",", "."))
        except ValueError:
            raise ValueError(f"{nazov}: zadajte číslo.")
        if min_hodnota is not None and hodnota <= min_hodnota:
            raise ValueError(f"{nazov}: hodnota musí byť väčšia ako {min_hodnota:g}.")
        return hodnota

    def generuj(self):
        """Tlačidlo 'Generovať nové pole' – body 1, 2, 3 a 4 zadania."""
        try:
            pocet = int(self._nacitaj_cislo(self.var_pocet.get(), "Počet hodnôt"))
            if not 50 <= pocet <= 500:
                raise ValueError("Počet hodnôt musí byť od 50 do 500.")
            n = self._nacitaj_cislo(self.var_n.get(), "Otáčky n", 0)
        except ValueError as chyba:
            self.lbl_chyba_pole.config(text=str(chyba))
            return
        self.lbl_chyba_pole.config(text="")

        # 1. pole
        self.pole_p = generuj_pole(pocet)
        # 2. práca s poľom
        self.zoradene_p = bublinkove_triedenie(self.pole_p)
        # 3. výpočet
        self.pole_m = [krutiaci_moment(p, n) for p in self.pole_p]
        self.zoradene_m = [krutiaci_moment(p, n) for p in self.zoradene_p]
        self.n = n

        self.stat["pocet"].config(text=f"{len(self.pole_p)}")
        self.stat["priemer"].config(text=f"{priemer(self.pole_p):.2f} kW")
        self.stat["min"].config(text=f"{minimum(self.pole_p):.2f} kW")
        self.stat["max"].config(text=f"{maximum(self.pole_p):.2f} kW")
        self.stat["median"].config(text=f"{median(self.zoradene_p):.2f} kW")

        self.napln_tabulku()
        self.prekresli_graf()
        self.vypocitaj_jeden(ticho=True)

    def napln_tabulku(self):
        self.tabulka.delete(*self.tabulka.get_children())
        for i in range(len(self.pole_p)):
            self.tabulka.insert("", "end", values=(
                i + 1,
                f"{self.pole_p[i]:.2f}", f"{self.pole_m[i]:.2f}",
                f"{self.zoradene_p[i]:.2f}", f"{self.zoradene_m[i]:.2f}"))

    def prekresli_graf(self):
        """4. Jeden graf – pôvodné hodnoty P aj vypočítané hodnoty M na spoločnej osi."""
        if self.var_zoradene.get():
            p, m, popis = self.zoradene_p, self.zoradene_m, "zoradené"
        else:
            p, m, popis = self.pole_p, self.pole_m, "pôvodné poradie"
        x = list(range(1, len(p) + 1))

        ax = self.ax
        ax.clear()
        ax.plot(x, p, "o-", color=FARBA_P, markersize=4, linewidth=1.4,
                label="Pôvodné hodnoty – výkon P [kW]")
        ax.plot(x, m, "s-", color=FARBA_M, markersize=3.5, linewidth=1.4,
                label="Vypočítané hodnoty – moment M [N·m]")
        prem_p = priemer(p)
        prem_m = priemer(m)
        ax.axhline(prem_p, color=FARBA_P, linestyle=":", linewidth=1,
                   label=f"Priemer P = {prem_p:.2f} kW")
        ax.axhline(prem_m, color=FARBA_M, linestyle=":", linewidth=1,
                   label=f"Priemer M = {prem_m:.2f} N·m")

        ax.set_xlabel("Poradové číslo hodnoty v poli")
        ax.set_ylabel("Hodnota  (P v kW,  M v N·m)")
        ax.set_title(f"Porovnanie pôvodných a vypočítaných hodnôt  "
                     f"(n = {self.n:g} ot/min, {popis})")
        ax.set_xlim(0, len(p) + 1)
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2,
                  fontsize=9, frameon=False)
        self.fig.tight_layout()
        self.canvas.draw()

    def vypocitaj_jeden(self, ticho=False):
        """Tlačidlo 'Vypočítať M' – výpočet vzorca pre ľubovoľné číslo."""
        try:
            p = self._nacitaj_cislo(self.var_p.get(), "Výkon P")
            if p < 0:
                raise ValueError("Výkon P nemôže byť záporný.")
            n = self._nacitaj_cislo(self.var_n.get(), "Otáčky n", 0)
            m = krutiaci_moment(p, n)
        except ValueError as chyba:
            if not ticho:
                self.lbl_vysledok.config(text=str(chyba), fg=FARBA_CHYBA,
                                         font=("Segoe UI", 10, "bold"))
            return
        self.lbl_vysledok.config(text=f"M = {m:.2f} N·m", fg=FARBA_HLAVICKA,
                                 font=("Segoe UI", 13, "bold"))


def main():
    # ostré písmo na Windows s HiDPI monitorom
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    Aplikacia().mainloop()


if __name__ == "__main__":
    main()
