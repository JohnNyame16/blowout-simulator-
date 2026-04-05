import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import importlib.util

# Dynamic import - handle spaces in filename
spec = importlib.util.spec_from_file_location("well_params", "well parameter.py")
well_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(well_module)
WellParameters = well_module.WellParameters

# Color Scheme
DARK_BG = "#1a1a2e"
PANEL_BG = "#16213e"
ACCENT = "#0f3460"
HIGHLIGHT = "#e94560"
TEXT_FG = "#e0e0e0"
ENTRY_BG = "#0d2137"
BUTTON_BG = "#0f3460"
PLOT_BG = "#0d1b2a"

class WellParametersGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Well Parameters Calculator")
        self.root.geometry("1600x1000")
        self.root.configure(bg=DARK_BG)
        
        # Main container
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Controls
        self.control_frame = ttk.LabelFrame(main_frame, text="Well Parameters", padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=380)
        
        # Right panel - Plots
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Initialize
        self.setup_controls()
        self.setup_plot_area()
        self.well = WellParameters()
        self.update_plots()
    
    def setup_controls(self):
        """Setup control panel"""
        canvas = tk.Canvas(self.control_frame, bg=PANEL_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.control_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.entries = {}
        self.sliders = {}
        
        # Unit Selection
        tk.Label(scrollable_frame, text="Unit System:", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(0, 5))
        
        self.units_var = tk.StringVar(value="imperial")
        units_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        units_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 15))
        
        for unit in ["imperial", "metric"]:
            ttk.Radiobutton(units_frame, text=unit.capitalize(), variable=self.units_var, 
                          value=unit, command=self.on_units_change).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Completion Type Selection
        self.section_label(scrollable_frame, "Completion Type")
        
        self.comp_var = tk.StringVar(value="perforated")
        comp_types = ["openhole", "perforated", "frac"]
        
        for ctype in comp_types:
            ttk.Radiobutton(scrollable_frame, text=ctype.capitalize(), 
                          variable=self.comp_var, value=ctype, 
                          command=self.on_completion_change).pack(anchor=tk.W, padx=15, pady=2)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Perf Parameters Section
        self.section_label(scrollable_frame, "Perforation Parameters")
        
        self.make_slider_entry(scrollable_frame, "Perforation Interval (ft):", "perf_interval_ft", 
                              100, 1, 1000, decimals=0)
        
        self.make_slider_entry(scrollable_frame, "Perforation Density (shots/ft):", "perf_density_spf", 
                              12, 4, 30, decimals=1)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Skin Factor
        self.section_label(scrollable_frame, "Skin Factor")
        
        self.make_slider_entry(scrollable_frame, "Skin Factor:", "skin_factor", 
                              0, -5, 40, decimals=1)
        
        # Rock kh for Calculation
        tk.Label(scrollable_frame, text="Rock kh (md-ft):", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        self.rock_kh_var = tk.DoubleVar(value=5000)
        rock_kh_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        rock_kh_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 15))
        
        rock_kh_slider = tk.Scale(rock_kh_frame, from_=100, to=20000, orient=tk.HORIZONTAL, 
                                 bg=ENTRY_BG, fg=HIGHLIGHT, troughcolor=PANEL_BG, length=200,
                                 command=lambda v: self.rock_kh_var.set(float(v)))
        rock_kh_slider.set(5000)
        rock_kh_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Entry(rock_kh_frame, textvariable=self.rock_kh_var, width=12).pack(side=tk.LEFT, padx=5)
        
        # Results Display
        tk.Label(scrollable_frame, text="Well Summary:", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        self.result_text = tk.Text(scrollable_frame, height=14, width=40, 
                                   bg=ENTRY_BG, fg=HIGHLIGHT, font=("Courier", 8))
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.result_text.config(state=tk.DISABLED)
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        button_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Update Plots", 
                  command=self.update_plots).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Reset", command=self.reset_values).pack(side=tk.LEFT, padx=2)
        
        # Pack scrollable area
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def section_label(self, parent, text):
        """Create section label"""
        lbl = tk.Label(parent, text=f" {text} ", bg=ACCENT, fg=HIGHLIGHT, 
                      font=("Arial", 10, "bold"), relief="flat", pady=5)
        lbl.pack(fill=tk.X, padx=5, pady=(10, 5))
    
    def make_slider_entry(self, parent, label, var_name, default, min_val, max_val, decimals=1):
        """Create labeled slider with entry"""
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG).pack(anchor=tk.W, padx=10, pady=(5, 2))
        
        frame = tk.Frame(parent, bg=PANEL_BG)
        frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 8))
        
        var = tk.DoubleVar(value=default)
        self.entries[var_name] = var
        
        slider = tk.Scale(frame, from_=min_val, to=max_val, orient=tk.HORIZONTAL, 
                        bg=ENTRY_BG, fg=HIGHLIGHT, troughcolor=PANEL_BG, length=200,
                        command=lambda v: self._on_slider(var, float(v), decimals))
        slider.set(default)
        slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        entry = ttk.Entry(frame, textvariable=var, width=12)
        entry.pack(side=tk.LEFT, padx=5)
        
        self.sliders[var_name] = slider
        
        return var, slider
    
    def _on_slider(self, var, value, decimals):
        """Update variable from slider"""
        var.set(round(value, decimals))
        self.update_plots()
    
    def on_units_change(self):
        """Handle unit system change"""
        self.update_plots()
    
    def on_completion_change(self):
        """Handle completion type change"""
        self.update_plots()
    
    def setup_plot_area(self):
        """Setup matplotlib plots"""
        self.fig = plt.figure(figsize=(12, 9), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        
        self.ax1 = self.fig.add_subplot(2, 2, 1)  # Skin Effect
        self.ax2 = self.fig.add_subplot(2, 2, 2)  # Perf Efficiency
        self.ax3 = self.fig.add_subplot(2, 2, 3)  # Completion Comparison
        self.ax4 = self.fig.add_subplot(2, 2, 4)  # kh Multiplier
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_plots(self):
        """Update all plots"""
        try:
            # Create well instance
            self.well = WellParameters(
                skin_factor=self.entries["skin_factor"].get(),
                perf_interval_ft=self.entries["perf_interval_ft"].get(),
                perf_density_spf=self.entries["perf_density_spf"].get(),
                completion_type=self.comp_var.get(),
                units=self.units_var.get()
            )
            
            # Plot updates
            self._plot_skin_effect()
            self._plot_perf_efficiency()
            self._plot_completion_comparison()
            self._plot_kh_multiplier()
            
            self.fig.tight_layout()
            self.canvas.draw()
            
            # Update results
            self.display_results()
            
        except Exception as e:
            messagebox.showerror("Error", f"Plot update failed: {str(e)}")
    
    def _plot_skin_effect(self):
        """Plot skin factor effect"""
        self.ax1.clear()
        
        skin_range = np.linspace(-5, 40, 100)
        skin_effects = [1 / np.exp(2 * np.pi * s / 100) for s in skin_range]
        
        self.ax1.plot(skin_range, skin_effects, 'b-', linewidth=2.5)
        self.ax1.plot(self.well.skin, self.well.skin_effect(), 'ro', markersize=12, label='Current')
        
        self.ax1.axhline(y=1, color='g', linestyle='--', linewidth=1, alpha=0.5, label='No Skin')
        self.ax1.fill_between(skin_range, 0, skin_effects, alpha=0.2)
        
        self.ax1.set_xlabel('Skin Factor', fontsize=10, color=TEXT_FG)
        self.ax1.set_ylabel('Skin Effect Multiplier', fontsize=10, color=TEXT_FG)
        self.ax1.set_title('Skin Factor Impact on Productivity', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax1.grid(True, alpha=0.3, color='gray')
        self.ax1.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax1.set_facecolor(PLOT_BG)
        self._style_axes(self.ax1)
    
    def _plot_perf_efficiency(self):
        """Plot perforation efficiency"""
        self.ax2.clear()
        
        density_range = np.linspace(4, 30, 100)
        
        if self.well.comp_type == 'perforated':
            efficiency_range = []
            for density in density_range:
                density_factor = min(density / 12, 2.5)
                interval_factor = min(self.well.perf_interval / 100, 1.5)
                eff = 0.85 * density_factor * interval_factor
                efficiency_range.append(eff)
        else:
            efficiency_range = [0 if self.well.comp_type == 'openhole' else 1.8 
                              for _ in density_range]
        
        self.ax2.plot(density_range, efficiency_range, 'g-', linewidth=2.5)
        self.ax2.plot(self.well.perf_density, self.well.perf_efficiency(), 'ro', markersize=12, label='Current')
        
        self.ax2.axhline(y=1, color='b', linestyle='--', linewidth=1, alpha=0.5, label='Perfect Completion')
        
        self.ax2.set_xlabel('Perforation Density (shots/ft)', fontsize=10, color=TEXT_FG)
        self.ax2.set_ylabel('Efficiency Factor', fontsize=10, color=TEXT_FG)
        self.ax2.set_title('Perforation Efficiency vs Density', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax2.grid(True, alpha=0.3, color='gray')
        self.ax2.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax2.set_facecolor(PLOT_BG)
        self._style_axes(self.ax2)
    
    def _plot_completion_comparison(self):
        """Compare completion types"""
        self.ax3.clear()
        
        comp_types = ['Openhole', 'Perforated', 'Frac']
        
        # Calculate efficiency for each type
        efficiencies = []
        for ctype in ['openhole', 'perforated', 'frac']:
            temp_well = WellParameters(
                skin_factor=self.well.skin,
                perf_interval_ft=self.well.perf_interval,
                perf_density_spf=self.well.perf_density,
                completion_type=ctype,
                units=self.well.units
            )
            efficiencies.append(temp_well.perf_efficiency())
        
        colors = ['#00d4ff', '#ffa500' if self.well.comp_type == 'perforated' else '#888888', '#00ff88']
        bars = self.ax3.bar(comp_types, efficiencies, color=colors, edgecolor=TEXT_FG, linewidth=1.5)
        
        # Highlight current
        current_idx = ['openhole', 'perforated', 'frac'].index(self.well.comp_type)
        bars[current_idx].set_edgecolor(HIGHLIGHT)
        bars[current_idx].set_linewidth(3)
        
        # Add value labels
        for bar, val in zip(bars, efficiencies):
            height = bar.get_height()
            self.ax3.text(bar.get_x() + bar.get_width()/2., height,
                         f'{val:.3f}', ha='center', va='bottom', fontsize=10, color=TEXT_FG)
        
        self.ax3.set_ylabel('Efficiency Factor', fontsize=10, color=TEXT_FG)
        self.ax3.set_title('Completion Type Comparison', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax3.set_ylim(0, max(efficiencies) * 1.2)
        self.ax3.grid(True, alpha=0.3, axis='y', color='gray')
        self.ax3.set_facecolor(PLOT_BG)
        self._style_axes(self.ax3)
    
    def _plot_kh_multiplier(self):
        """Plot overall kh multiplier"""
        self.ax4.clear()
        
        skin_range = np.linspace(-5, 40, 50)
        
        kh_multipliers = []
        for skin in skin_range:
            temp_well = WellParameters(
                skin_factor=skin,
                perf_interval_ft=self.well.perf_interval,
                perf_density_spf=self.well.perf_density,
                completion_type=self.well.comp_type,
                units=self.well.units
            )
            rock_kh = self.rock_kh_var.get()
            eff_kh = temp_well.effective_kh(rock_kh)
            multiplier = eff_kh / rock_kh
            kh_multipliers.append(multiplier)
        
        self.ax4.plot(skin_range, kh_multipliers, 'purple', linewidth=2.5)
        self.ax4.plot(self.well.skin, self.well.effective_kh(self.rock_kh_var.get()) / self.rock_kh_var.get(), 
                     'ro', markersize=12, label='Current')
        
        self.ax4.axhline(y=1, color='g', linestyle='--', linewidth=1, alpha=0.5, label='No effect')
        
        self.ax4.fill_between(skin_range, 0, kh_multipliers, alpha=0.2, color='purple')
        
        self.ax4.set_xlabel('Skin Factor', fontsize=10, color=TEXT_FG)
        self.ax4.set_ylabel('kh Multiplier', fontsize=10, color=TEXT_FG)
        self.ax4.set_title('Overall Effective kh Multiplier', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax4.grid(True, alpha=0.3, color='gray')
        self.ax4.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax4.set_facecolor(PLOT_BG)
        self._style_axes(self.ax4)
    
    def _style_axes(self, ax):
        """Apply styling to axes"""
        ax.spines['bottom'].set_color(TEXT_FG)
        ax.spines['left'].set_color(TEXT_FG)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors=TEXT_FG)
    
    def display_results(self):
        """Display well parameters summary"""
        try:
            rock_kh = self.rock_kh_var.get()
            eff_kh = self.well.effective_kh(rock_kh)
            
            result = f"""
Well Parameters Summary
{'='*35}

Basic Properties:
  Unit System: {self.units_var.get().upper()}
  Completion: {self.well.comp_type.title()}

Well Condition:
  Skin: {self.well.skin:.2f}
  Skin Effect: {self.well.skin_effect():.4f}
  
Perforation:
  Interval: {self.well.perf_interval:.1f} {'ft' if self.units_var.get() == 'imperial' else 'm'}
  Density: {self.well.perf_density:.1f} {'spf' if self.units_var.get() == 'imperial' else 'spm'}
  Efficiency: {self.well.perf_efficiency():.4f}

Productivity:
  Rock kh: {rock_kh:.0f} md-ft
  Effective kh: {eff_kh:.0f} md-ft
  kh Multiplier: {eff_kh/rock_kh:.4f}
  
Performance Rating:
  Status: {'EXCELLENT' if eff_kh/rock_kh > 1 else 'GOOD' if eff_kh/rock_kh > 0.9 else 'FAIR' if eff_kh/rock_kh > 0.7 else 'POOR'}
  Loss Factor: {(1-eff_kh/rock_kh)*100:.1f}%
            """
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Display failed: {str(e)}")
    
    def reset_values(self):
        """Reset to default values"""
        defaults = {
            "skin_factor": 0,
            "perf_interval_ft": 100,
            "perf_density_spf": 12,
        }
        
        for var_name, value in defaults.items():
            self.entries[var_name].set(value)
            self.sliders[var_name].set(value)
        
        self.comp_var.set("perforated")
        self.units_var.set("imperial")
        self.rock_kh_var.set(5000)
        
        self.update_plots()
        messagebox.showinfo("Reset", "All values reset to defaults")


class WellComparisonGUI:
    """GUI for comparing multiple well scenarios"""
    def __init__(self, root):
        self.root = root
        self.root.title("Well Scenarios Comparison")
        self.root.geometry("1500x950")
        self.root.configure(bg=DARK_BG)
        
        self.scenarios = {}
        self.colors = ['#e94560', '#00d4ff', '#00ff88', '#ffaa00', '#ff00ff']
        
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="Scenario Manager", padding=10)
        control_frame.pack(fill=tk.X, padx=0, pady=(0, 10))
        
        ttk.Button(control_frame, text="Add Well Scenario", command=self.add_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Remove Scenario", command=self.remove_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Compare All", command=self.compare_scenarios).pack(side=tk.LEFT, padx=5)
        
        # Scenario list
        list_frame = ttk.LabelFrame(main_frame, text="Well Scenarios", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 10))
        
        self.scenario_list = tk.Listbox(list_frame, height=8, bg=ENTRY_BG, fg=TEXT_FG)
        self.scenario_list.pack(fill=tk.BOTH, expand=True)
        
        # Plot area
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 6), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def add_scenario(self):
        """Add new well scenario"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Well Scenario")
        dialog.geometry("280x350")
        dialog.configure(bg=PANEL_BG)
        
        ttk.Label(dialog, text="Well Name:").pack(pady=5)
        name_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=name_var, width=30).pack(pady=5)
        
        params = {}
        
        ttk.Label(dialog, text="Skin Factor:").pack(pady=2)
        skin_var = tk.DoubleVar(value=0)
        ttk.Entry(dialog, textvariable=skin_var).pack(pady=2)
        params['skin_factor'] = skin_var
        
        ttk.Label(dialog, text="Perf Interval (ft):").pack(pady=2)
        perf_int_var = tk.DoubleVar(value=100)
        ttk.Entry(dialog, textvariable=perf_int_var).pack(pady=2)
        params['perf_interval_ft'] = perf_int_var
        
        ttk.Label(dialog, text="Perf Density (spf):").pack(pady=2)
        perf_den_var = tk.DoubleVar(value=12)
        ttk.Entry(dialog, textvariable=perf_den_var).pack(pady=2)
        params['perf_density_spf'] = perf_den_var
        
        ttk.Label(dialog, text="Completion Type:").pack(pady=2)
        comp_var = tk.StringVar(value="perforated")
        comp_frame = tk.Frame(dialog, bg=PANEL_BG)
        comp_frame.pack(pady=5)
        for ctype in ['openhole', 'perforated', 'frac']:
            ttk.Radiobutton(comp_frame, text=ctype.capitalize(), variable=comp_var, 
                          value=ctype).pack(anchor=tk.W)
        params['completion_type'] = comp_var
        
        ttk.Label(dialog, text="Rock kh (md-ft):").pack(pady=2)
        kh_var = tk.DoubleVar(value=5000)
        ttk.Entry(dialog, textvariable=kh_var).pack(pady=2)
        params['rock_kh'] = kh_var
        
        def save_scenario():
            well_name = name_var.get()
            if well_name:
                self.scenarios[well_name] = {k: (v.get() if hasattr(v, 'get') else v) 
                                            for k, v in params.items()}
                self.scenario_list.insert(tk.END, well_name)
                dialog.destroy()
        
        ttk.Button(dialog, text="Save", command=save_scenario).pack(pady=10)
    
    def remove_scenario(self):
        """Remove selected scenario"""
        selection = self.scenario_list.curselection()
        if selection:
            name = self.scenario_list.get(selection)
            del self.scenarios[name]
            self.scenario_list.delete(selection)
    
    def compare_scenarios(self):
        """Compare all well scenarios"""
        if not self.scenarios:
            messagebox.showwarning("Warning", "No scenarios to compare")
            return
        
        skin_range = np.linspace(-5, 40, 100)
        
        self.ax1.clear()
        self.ax2.clear()
        
        for idx, (name, params) in enumerate(self.scenarios.items()):
            well = WellParameters(
                skin_factor=params['skin_factor'],
                perf_interval_ft=params['perf_interval_ft'],
                perf_density_spf=params['perf_density_spf'],
                completion_type=params['completion_type'],
                units='imperial'
            )
            
            rock_kh = params.get('rock_kh', 5000)
            
            # Plot 1: Skin Effect Comparison
            skin_effects = [1 / np.exp(2 * np.pi * s / 100) for s in skin_range]
            color = self.colors[idx % len(self.colors)]
            self.ax1.plot(skin_range, skin_effects, color=color, linewidth=2, label=name)
        
        self.ax1.set_xlabel('Skin Factor', fontsize=10, color=TEXT_FG)
        self.ax1.set_ylabel('Skin Effect Multiplier', fontsize=10, color=TEXT_FG)
        self.ax1.set_title('Skin Factor Comparison', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax1.grid(True, alpha=0.3, color='gray')
        self.ax1.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax1.set_facecolor(PLOT_BG)
        self._style_axes(self.ax1)
        
        # Plot 2: Effective kh Comparison
        scenario_names = list(self.scenarios.keys())
        eff_khs = []
        
        for name, params in self.scenarios.items():
            well = WellParameters(
                skin_factor=params['skin_factor'],
                perf_interval_ft=params['perf_interval_ft'],
                perf_density_spf=params['perf_density_spf'],
                completion_type=params['completion_type'],
                units='imperial'
            )
            rock_kh = params.get('rock_kh', 5000)
            eff_kh = well.effective_kh(rock_kh)
            eff_khs.append(eff_kh)
        
        colors_bar = [self.colors[i % len(self.colors)] for i in range(len(scenario_names))]
        bars = self.ax2.bar(scenario_names, eff_khs, color=colors_bar, edgecolor=TEXT_FG, linewidth=1.5)
        
        # Add value labels
        for bar, val in zip(bars, eff_khs):
            height = bar.get_height()
            self.ax2.text(bar.get_x() + bar.get_width()/2., height,
                         f'{val:.0f}', ha='center', va='bottom', fontsize=9, color=TEXT_FG)
        
        self.ax2.set_ylabel('Effective kh (md-ft)', fontsize=10, color=TEXT_FG)
        self.ax2.set_title('Effective kh Comparison', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax2.grid(True, alpha=0.3, axis='y', color='gray')
        self.ax2.set_facecolor(PLOT_BG)
        self._style_axes(self.ax2)
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def _style_axes(self, ax):
        """Apply styling to axes"""
        ax.spines['bottom'].set_color(TEXT_FG)
        ax.spines['left'].set_color(TEXT_FG)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors=TEXT_FG)


# Main Application
def main():
    root = tk.Tk()
    
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    # Tab 1: Well Parameters Calculator
    frame1 = ttk.Frame(notebook)
    notebook.add(frame1, text="Well Parameters")
    gui1 = WellParametersGUI(frame1)
    
    # Tab 2: Scenario Comparison
    frame2 = ttk.Frame(notebook)
    notebook.add(frame2, text="Scenario Comparison")
    gui2 = WellComparisonGUI(frame2)
    
    root.mainloop()


if __name__ == "__main__":
    main()
