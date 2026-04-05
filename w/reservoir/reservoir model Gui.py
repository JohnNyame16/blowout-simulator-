# “””
reservoir_gui.py

Tkinter + Matplotlib GUI for the Petroleum Reservoir Simulator.
Run: python reservoir_gui.py
Requires: reservoir_core.py in the same directory.
“””

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json, math, traceback
import numpy as np
import matplotlib
matplotlib.use(“TkAgg”)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from reservoir_core import (
ReservoirGeometry, RockProperties, FluidProperties,
ReservoirConditions, PVTCorrelations, WellParameters,
IPRModel_Calculator, BoundaryConditions, OuterBoundaryConditions,
ReservoirSimulator, ScenarioManager,
LengthUnit, PressureUnit, CompletionType,
BubblePointCorrelation, BOCorrelation, OilViscosityCorrelation,
ZFactorCorrelation, IPRModel, BoundaryCondition, OuterBoundary,
ScenarioType,
)

# ─── Colour palette ───────────────────────────────────────────

DARK_BG = “#1a1a2e”
PANEL_BG = “#16213e”
ACCENT = “#0f3460”
HIGHLIGHT = “#e94560”
TEXT_FG = “#e0e0e0”
ENTRY_BG = “#0d2137”
BUTTON_BG = “#0f3460”
PLOT_BG = “#0d1b2a”
GRID_COLOR = “#2a4060”
FONT_TITLE = (“Segoe UI”, 11, “bold”)
FONT_LABEL = (“Segoe UI”, 9)
FONT_SMALL = (“Segoe UI”, 8)

# ─── Helper: labelled entry row ───────────────────────────────

def make_entry(parent, row: int, label: str, default, col_offset=0,
                width=10, tip: str = ""):
    tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG,
             font=FONT_LABEL, anchor="w").grid(
        row=row, column=col_offset, sticky="w", padx=(8, 2), pady=3)
    var = tk.StringVar(value=str(default))
    e = tk.Entry(parent, textvariable=var, width=width,
                 bg=ENTRY_BG, fg=TEXT_FG, insertbackground=TEXT_FG,
                 relief="flat", bd=4, font=FONT_SMALL)
    e.grid(row=row, column=col_offset + 1, padx=(0, 8), pady=3, sticky="w")
    return var

def make_combo(parent, row: int, label: str, values: list, default,
               col_offset=0, width=18):
    tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG,
             font=FONT_LABEL, anchor="w").grid(
        row=row, column=col_offset, sticky="w", padx=(8, 2), pady=3)
    var = tk.StringVar(value=str(default))
    cb = ttk.Combobox(parent, textvariable=var, values=values, width=width,
                      state="readonly", font=FONT_SMALL)
    cb.grid(row=row, column=col_offset + 1, padx=(0, 8), pady=3, sticky="w")
    return var

def section_label(parent, row: int, text: str, cols: int = 4):
    lbl = tk.Label(parent, text=f" {text} ",
                   bg=ACCENT, fg=HIGHLIGHT, font=FONT_TITLE,
                   relief="flat", pady=4)
    lbl.grid(row=row, column=0, columnspan=cols, sticky="ew",
             padx=4, pady=(10, 4))

# ─── Main Application ─────────────────────────────────────────

class ReservoirApp(tk.Tk):

```
def __init__(self):
super().__init__()
self.title("⛽ Petroleum Reservoir Simulator")
self.configure(bg=DARK_BG)
self.geometry("1540x960")
self.resizable(True, True)

# scenario manager
self.sm = ScenarioManager()
self._last_result = None

# style
style = ttk.Style(self)
style.theme_use("clam")
style.configure("TCombobox",
fieldbackground=ENTRY_BG, background=ENTRY_BG,
foreground=TEXT_FG, selectforeground=TEXT_FG,
selectbackground=ACCENT, arrowcolor=HIGHLIGHT)
style.configure("TNotebook", background=DARK_BG, borderwidth=0)
style.configure("TNotebook.Tab", background=ACCENT,
foreground=TEXT_FG, padding=(12, 5), font=FONT_LABEL)
style.map("TNotebook.Tab",
background=[("selected", HIGHLIGHT)],
foreground=[("selected", "#ffffff")])
style.configure("TScrollbar", background=ACCENT, troughcolor=DARK_BG)

self._build_ui()

# ─── UI layout ────────────────────────────────────────────

def _build_ui(self):
# top banner
banner = tk.Frame(self, bg=ACCENT, height=48)
banner.pack(fill="x")
tk.Label(banner, text="⛽ PETROLEUM RESERVOIR SIMULATOR",
bg=ACCENT, fg=HIGHLIGHT, font=("Segoe UI", 14, "bold"),
pady=10).pack(side="left", padx=16)

# scenario buttons in banner
for lbl, sc in [("Light Oil", ScenarioType.LIGHT_OIL),
("Heavy Oil", ScenarioType.HEAVY_OIL),
("Gas Condensate", ScenarioType.GAS_CONDENSATE)]:
tk.Button(banner, text=lbl, bg=DARK_BG, fg=HIGHLIGHT,
font=FONT_SMALL, relief="flat", cursor="hand2",
command=lambda s=sc: self._load_scenario(s)
).pack(side="left", padx=6, pady=8)

# save / load
for lbl, cmd in [("💾 Save", self._save_inputs),
("📂 Load", self._load_inputs)]:
tk.Button(banner, text=lbl, bg=DARK_BG, fg=TEXT_FG,
font=FONT_SMALL, relief="flat", cursor="hand2",
command=cmd).pack(side="right", padx=6, pady=8)

# main paned window
pw = tk.PanedWindow(self, orient="horizontal",
bg=DARK_BG, sashwidth=6, sashrelief="flat")
pw.pack(fill="both", expand=True, padx=4, pady=4)

# ─ left panel: inputs ─────────────────────────────────
left_frame = tk.Frame(pw, bg=DARK_BG, width=480)
pw.add(left_frame, minsize=460)

# scrollable canvas for inputs
canvas = tk.Canvas(left_frame, bg=DARK_BG, highlightthickness=0)
vsb = ttk.Scrollbar(left_frame, orient="vertical",
command=canvas.yview)
canvas.configure(yscrollcommand=vsb.set)
vsb.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

self.input_frame = tk.Frame(canvas, bg=DARK_BG)
canvas_window = canvas.create_window((0, 0), window=self.input_frame,
anchor="nw")

def _on_frame_configure(e):
canvas.configure(scrollregion=canvas.bbox("all"))
def _on_canvas_configure(e):
canvas.itemconfig(canvas_window, width=e.width)

self.input_frame.bind("<Configure>", _on_frame_configure)
canvas.bind("<Configure>", _on_canvas_configure)
canvas.bind_all("<MouseWheel>",
lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

self._build_inputs(self.input_frame)

# Run button
run_btn = tk.Button(left_frame, text="▶ RUN SIMULATION",
bg=HIGHLIGHT, fg="#ffffff",
font=("Segoe UI", 11, "bold"),
relief="flat", cursor="hand2",
pady=10, command=self._run_simulation)
run_btn.pack(fill="x", padx=8, pady=8)

# ─ right panel: plots ─────────────────────────────────
right_frame = tk.Frame(pw, bg=DARK_BG)
pw.add(right_frame, minsize=800)

self.notebook = ttk.Notebook(right_frame)
self.notebook.pack(fill="both", expand=True, padx=4, pady=4)

# status bar
self.status_var = tk.StringVar(value="Ready – load a scenario or enter parameters and run.")
tk.Label(self, textvariable=self.status_var, bg=ACCENT, fg=TEXT_FG,
font=FONT_SMALL, anchor="w", padx=8).pack(fill="x")

self._build_plot_tabs()

# ─── Input sections ───────────────────────────────────────

def _build_inputs(self, parent):
f = parent # shorthand

# ── 1. Geometry ───────────────────────────────────────
section_label(f, 0, "1 · RESERVOIR GEOMETRY")
self.v_rw = make_entry(f, 1, "Wellbore radius (ft)", 0.35)
self.v_re = make_entry(f, 2, "Drainage radius (ft)", 2000)
self.v_h = make_entry(f, 3, "Net pay thickness (ft)", 50)
self.v_area = make_entry(f, 4, "Drainage area (acres)", 80)
self.v_dev = make_entry(f, 5, "Wellbore deviation (°)", 0)

# ── 2. Rock ───────────────────────────────────────────
section_label(f, 6, "2 · RESERVOIR ROCK PROPERTIES")
self.v_k = make_entry(f, 7, "Permeability k (md)", 50)
self.v_phi = make_entry(f, 8, "Porosity φ (frac)", 0.20)
self.v_swc = make_entry(f, 9, "Connate water Swc", 0.20)
self.v_sw = make_entry(f, 10, "Water saturation Sw", 0.30)
self.v_sor = make_entry(f, 11, "Residual oil Sor", 0.20)
self.v_cf = make_entry(f, 12, "Formation compress. (psi⁻¹)", 5e-6)
self.v_nw = make_entry(f, 13, "Corey exp. water nw", 2.0)
self.v_no = make_entry(f, 14, "Corey exp. oil no", 3.0)

# ── 3. Fluid ──────────────────────────────────────────
section_label(f, 15, "3 · FLUID PROPERTIES")
self.v_api = make_entry(f, 16, "API gravity (°)", 35)
self.v_gor = make_entry(f, 17, "Solution GOR (SCF/STB)", 500)
self.v_yg = make_entry(f, 18, "Gas specific gravity", 0.65)

# ── 4. Reservoir conditions ───────────────────────────
section_label(f, 19, "4 · RESERVOIR CONDITIONS")
self.v_pi = make_entry(f, 20, "Initial pressure (psi)", 3000)
self.v_T = make_entry(f, 21, "Temperature (°F)", 180)
self.v_muw = make_entry(f, 22, "Water viscosity (cp)", 0.7)
self.v_cw = make_entry(f, 23, "Water compress. (psi⁻¹)", 3e-6)
self.v_bw = make_entry(f, 24, "Water FVF Bw", 1.02)

# ── 5. PVT ────────────────────────────────────────────
section_label(f, 25, "5 · PVT CORRELATIONS")
self.v_pb_corr = make_combo(f, 26, "Bubble-point",
["standing", "vazquez_beggs"], "standing")
self.v_bo_corr = make_combo(f, 27, "Oil FVF Bo",
["standing", "vazquez_beggs"], "standing")
self.v_visc_corr = make_combo(f, 28, "Oil viscosity",
["beal"], "beal")
self.v_z_corr = make_combo(f, 29, "Z-factor",
["hall_yarborough", "beggs_brill"], "hall_yarborough")

# ── 6. Well parameters ────────────────────────────────
section_label(f, 30, "6 · WELL PARAMETERS")
self.v_skin = make_entry(f, 31, "Skin S", 0)
self.v_hp = make_entry(f, 32, "Perforated interval hp (ft)", 50)
self.v_perf_den = make_entry(f, 33, "Perf. density (shots/ft)", 12)
self.v_comp = make_combo(f, 34, "Completion type",
["open_hole", "perforation", "fracking"],
"perforation")

# ── 7. IPR ────────────────────────────────────────────
section_label(f, 35, "7 · IPR MODEL")
self.v_ipr = make_combo(f, 36, "IPR model",
["linear", "vogel", "composite"],
"composite")

# ── 8. Inner BC ───────────────────────────────────────
section_label(f, 37, "8 · BOUNDARY CONDITIONS (inner)")
self.v_ibc = make_combo(f, 38, "Inner BC",
["constant_bhp", "pressure_controlled"],
"constant_bhp")
self.v_bhp_tgt = make_entry(f, 39, "Target BHP (psi)", 500)
self.v_kill_p = make_entry(f, 40, "Kill-phase press. (psi)", 100)

# ── 9. Outer BC ───────────────────────────────────────
section_label(f, 41, "9 · OUTER BOUNDARY")
self.v_obc = make_combo(f, 42, "Outer BC",
["infinite_acting", "constant_pressure"],
"infinite_acting")
self.v_supp_p = make_entry(f, 43, "Support pressure (psi)", 3000)

# ── Simulation duration ───────────────────────────────
section_label(f, 44, "⏱ SIMULATION")
self.v_tmax = make_entry(f, 45, "Duration (days)", 3650)
self.v_nsteps = make_entry(f, 46, "Time steps", 365)

# ─── Plot tabs ────────────────────────────────────────────

def _make_fig(self, n_subplots=1, figsize=(9, 5)):
fig = Figure(figsize=figsize, facecolor=PLOT_BG)
axes = [fig.add_subplot(1, n_subplots, i + 1) for i in range(n_subplots)]
for ax in axes:
ax.set_facecolor(PLOT_BG)
ax.tick_params(colors=TEXT_FG, labelsize=8)
ax.xaxis.label.set_color(TEXT_FG)
ax.yaxis.label.set_color(TEXT_FG)
ax.title.set_color(HIGHLIGHT)
for spine in ax.spines.values():
spine.set_edgecolor(GRID_COLOR)
ax.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.5)
return fig, axes

def _add_tab(self, title: str, fig: Figure) -> ttk.Frame:
tab = ttk.Frame(self.notebook)
self.notebook.add(tab, text=title)
canvas = FigureCanvasTkAgg(fig, master=tab)
canvas.draw()
canvas.get_tk_widget().pack(fill="both", expand=True)
toolbar = NavigationToolbar2Tk(canvas, tab)
toolbar.update()
canvas.get_tk_widget().pack(fill="both", expand=True)
return tab

def _build_plot_tabs(self):
"""Create (empty) placeholder tabs that get populated after a run."""
self.figs: dict = {}
self.axes_map: dict = {}

# Tab 1: BHP vs time
f1, a1 = self._make_fig(1, (9, 5))
a1[0].set_title("BHP vs Time (run simulation to populate)")
self.figs["bhp"] = f1; self.axes_map["bhp"] = a1[0]
self._add_tab("📉 BHP vs Time", f1)

# Tab 2: Rate vs time
f2, a2 = self._make_fig(1, (9, 5))
a2[0].set_title("Flow Rate vs Time")
self.figs["rate"] = f2; self.axes_map["rate"] = a2[0]
self._add_tab("📈 Flow Rate vs Time", f2)

# Tab 3: IPR curve
f3, a3 = self._make_fig(1, (9, 5))
a3[0].set_title("IPR Curve")
self.figs["ipr"] = f3; self.axes_map["ipr"] = a3[0]
self._add_tab("🔄 IPR Curve", f3)

# Tab 4: Pressure profile
f4, a4 = self._make_fig(1, (9, 5))
a4[0].set_title("Radial Pressure Profile")
self.figs["pprof"] = f4; self.axes_map["pprof"] = a4[0]
self._add_tab("🌡 Pressure Profile", f4)

# Tab 5: Cumulative production
f5, a5 = self._make_fig(1, (9, 5))
a5[0].set_title("Cumulative Production")
self.figs["cum"] = f5; self.axes_map["cum"] = a5[0]
self._add_tab("📦 Cumulative Production", f5)

# ─── Collect inputs ───────────────────────────────────────

def _collect(self) -> dict:
def fv(var): return float(var.get())
def sv(var): return var.get().strip()
return {
# Geometry
"wellbore_radius": fv(self.v_rw),
"drainage_radius": fv(self.v_re),
"net_pay_thickness": fv(self.v_h),
"drainage_area": fv(self.v_area),
"wellbore_deviation": fv(self.v_dev),
# Rock
"permeability": fv(self.v_k),
"porosity": fv(self.v_phi),
"connate_water_saturation": fv(self.v_swc),
"water_saturation": fv(self.v_sw),
"residual_oil_saturation": fv(self.v_sor),
"formation_compressibility": fv(self.v_cf),
"corey_exponent_water": fv(self.v_nw),
"corey_exponent_oil": fv(self.v_no),
# Fluid
"api_gravity": fv(self.v_api),
"solution_gor": fv(self.v_gor),
"gas_specific_gravity": fv(self.v_yg),
# Conditions
"initial_pressure": fv(self.v_pi),
"temperature": fv(self.v_T),
"water_viscosity": fv(self.v_muw),
"water_compressibility": fv(self.v_cw),
"water_fvf": fv(self.v_bw),
# PVT
"bubble_point_corr": sv(self.v_pb_corr),
"bo_corr": sv(self.v_bo_corr),
"viscosity_corr": sv(self.v_visc_corr),
"zfactor_corr": sv(self.v_z_corr),
# Well
"skin": sv(self.v_skin), # float string OK
"perforated_interval": fv(self.v_hp),
"perforation_density": fv(self.v_perf_den),
"completion_type": sv(self.v_comp),
# IPR
"ipr_model": sv(self.v_ipr),
# Inner BC
"inner_bc": sv(self.v_ibc),
"target_bhp": fv(self.v_bhp_tgt),
"kill_phase_pressure":fv(self.v_kill_p),
# Outer BC
"outer_bc": sv(self.v_obc),
"support_pressure": fv(self.v_supp_p),
}

def _set_values(self, d: dict):
"""Populate entry/combo widgets from a dict."""
mapping = {
"wellbore_radius": self.v_rw,
"drainage_radius": self.v_re,
"net_pay_thickness": self.v_h,
"drainage_area": self.v_area,
"wellbore_deviation": self.v_dev,
"permeability": self.v_k,
"porosity": self.v_phi,
"connate_water_saturation": self.v_swc,
"water_saturation": self.v_sw,
"residual_oil_saturation":self.v_sor,
"formation_compressibility": self.v_cf,
"corey_exponent_water": self.v_nw,
"corey_exponent_oil": self.v_no,
"api_gravity": self.v_api,
"solution_gor": self.v_gor,
"gas_specific_gravity": self.v_yg,
"initial_pressure": self.v_pi,
"temperature": self.v_T,
"water_viscosity": self.v_muw,
"water_compressibility": self.v_cw,
"water_fvf": self.v_bw,
"bubble_point_corr": self.v_pb_corr,
"bo_corr": self.v_bo_corr,
"viscosity_corr": self.v_visc_corr,
"zfactor_corr": self.v_z_corr,
"skin": self.v_skin,
"perforated_interval": self.v_hp,
"perforation_density": self.v_perf_den,
"completion_type": self.v_comp,
"ipr_model": self.v_ipr,
"inner_bc": self.v_ibc,
"target_bhp": self.v_bhp_tgt,
"kill_phase_pressure": self.v_kill_p,
"outer_bc": self.v_obc,
"support_pressure": self.v_supp_p,
}
for key, var in mapping.items():
if key in d:
var.set(str(d[key]))

# ─── Run simulation ───────────────────────────────────────

def _run_simulation(self):
self.status_var.set("⏳ Running simulation …")
self.update_idletasks()
try:
d = self._collect()
# override skin as float
d["skin"] = float(d["skin"])
t_max = float(self.v_tmax.get())
n_steps = int(self.v_nsteps.get())

sim = ScenarioManager.build_simulator_from_dict(d)
result = sim.run(t_max_days=t_max, n_steps=n_steps)

self._last_result = result
self._update_plots(result, d)

self.status_var.set(
f"✅ Done | Pb={result['Pb_psi']:.0f} psi "
f"| Bo={result['Bo']:.4f} "
f"| μo={result['mu_o_cp']:.3f} cp "
f"| J={result['J_stb_day_psi']:.4f} STB/d/psi "
f"| Cum.={result['cum_prod_stb'][-1]:,.0f} STB"
)
except Exception as ex:
self.status_var.set(f"❌ Error: {ex}")
messagebox.showerror("Simulation Error",
traceback.format_exc())

def _update_plots(self, r: dict, d: dict):
colors = ["#e94560", "#00b4d8", "#90e0ef", "#48cae4", "#0077b6"]

# helper to redraw an axis
def redraw(key):
ax = self.axes_map[key]
ax.cla()
ax.set_facecolor(PLOT_BG)
ax.tick_params(colors=TEXT_FG, labelsize=8)
ax.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.5)
for spine in ax.spines.values():
spine.set_edgecolor(GRID_COLOR)
return ax

# ── BHP vs time ──────────────────────────────────────
ax = redraw("bhp")
ax.plot(r["time_days"], r["bhp_psi"], color=colors[0], lw=2, label="BHP")
ax.plot(r["time_days"], r["avg_pressure_psi"],
color=colors[1], lw=1.5, ls="--", label="Avg. Reservoir Pressure")
ax.axhline(r["Pb_psi"], color=colors[2], ls=":", lw=1.2, label=f"Pb={r['Pb_psi']:.0f} psi")
ax.set_xlabel("Time (days)"); ax.set_ylabel("Pressure (psi)")
ax.set_title("BHP & Reservoir Pressure vs Time", color=HIGHLIGHT)
leg = ax.legend(fontsize=8, facecolor=PANEL_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_FG)
self.figs["bhp"].tight_layout()
self.figs["bhp"].canvas.draw()

# ── Rate vs time ─────────────────────────────────────
ax = redraw("rate")
ax.plot(r["time_days"], r["rate_stb_day"], color=colors[1], lw=2)
ax.set_xlabel("Time (days)"); ax.set_ylabel("Oil Rate (STB/day)")
ax.set_title("Oil Flow Rate vs Time", color=HIGHLIGHT)
ax.fill_between(r["time_days"], r["rate_stb_day"],
alpha=0.15, color=colors[1])
self.figs["rate"].tight_layout()
self.figs["rate"].canvas.draw()

# ── IPR curve ────────────────────────────────────────
ax = redraw("ipr")
ax.plot(r["ipr_q"], r["ipr_pwf"], color=colors[0], lw=2.5)
# Mark operating point (initial)
q_op = r["rate_stb_day"][0]
ax.axhline(r["bhp_psi"][0], color=colors[2], ls="--", lw=1,
label=f"BHP={r['bhp_psi'][0]:.0f} psi")
ax.axvline(q_op, color=colors[3], ls="--", lw=1,
label=f"q={q_op:.0f} STB/d")
ax.set_xlabel("Oil Rate (STB/day)"); ax.set_ylabel("Flowing BHP (psi)")
ax.set_title("IPR Curve (Composite Linear + Vogel)", color=HIGHLIGHT)
leg = ax.legend(fontsize=8, facecolor=PANEL_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_FG)
self.figs["ipr"].tight_layout()
self.figs["ipr"].canvas.draw()

# ── Pressure profile ─────────────────────────────────
ax = redraw("pprof")
ax.semilogx(r["r_ft"], r["pressure_profile"], color=colors[4], lw=2.5)
ax.set_xlabel("Radial distance r (ft)"); ax.set_ylabel("Pressure (psi)")
ax.set_title("Radial Pressure Profile (Steady-State Snapshot)", color=HIGHLIGHT)
ax.axvline(float(d.get("wellbore_radius", 0.35)),
color=HIGHLIGHT, ls=":", lw=1, label="rw")
ax.axvline(float(d.get("drainage_radius", 2000)),
color=colors[2], ls=":", lw=1, label="re")
leg = ax.legend(fontsize=8, facecolor=PANEL_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_FG)
self.figs["pprof"].tight_layout()
self.figs["pprof"].canvas.draw()

# ── Cumulative production ─────────────────────────────
ax = redraw("cum")
ax.plot(r["time_days"], r["cum_prod_stb"] / 1_000,
color=colors[0], lw=2.5)
ax.set_xlabel("Time (days)"); ax.set_ylabel("Cumulative Production (MSTB)")
ax.set_title("Cumulative Oil Production vs Time", color=HIGHLIGHT)
ax.fill_between(r["time_days"], r["cum_prod_stb"] / 1_000,
alpha=0.15, color=colors[0])
self.figs["cum"].tight_layout()
self.figs["cum"].canvas.draw()

# Switch to BHP tab
self.notebook.select(0)

# ─── Scenario / file actions ──────────────────────────────

def _load_scenario(self, sc: ScenarioType):
d = self.sm.load_default(sc)
self._set_values(d)
self.status_var.set(f"Loaded scenario: {sc.value}")

def _save_inputs(self):
try:
d = self._collect()
except Exception as ex:
messagebox.showerror("Save Error", str(ex)); return
fp = filedialog.asksaveasfilename(
defaultextension=".json",
filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
title="Save reservoir inputs")
if fp:
self.sm.save_inputs(fp, d)
self.status_var.set(f"Inputs saved → {fp}")

def _load_inputs(self):
fp = filedialog.askopenfilename(
filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
title="Load reservoir inputs")
if fp:
d = self.sm.load_inputs(fp)
self._set_values(d)
self.status_var.set(f"Inputs loaded ← {fp}")
```

# ─────────────────────────────────────────────────────────────

if **name** == “**main**”:
app = ReservoirApp()
app.mainloop()