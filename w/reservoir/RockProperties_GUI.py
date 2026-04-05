import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import importlib.util

# Dynamic import - handle spaces in filename
spec = importlib.util.spec_from_file_location("rock_props", "rock properties.py")
rock_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rock_module)
ReservoirRock = rock_module.ReservoirRock

# Color Scheme
DARK_BG = "#1a1a2e"
PANEL_BG = "#16213e"
ACCENT = "#0f3460"
HIGHLIGHT = "#e94560"
TEXT_FG = "#e0e0e0"
ENTRY_BG = "#0d2137"
BUTTON_BG = "#0f3460"
PLOT_BG = "#0d1b2a"

class RockPropertiesGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Reservoir Rock Properties Calculator")
        self.root.geometry("1600x1000")
        self.root.configure(bg=DARK_BG)
        
        # Main container
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Controls
        self.control_frame = ttk.LabelFrame(main_frame, text="Rock Properties", padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=380)
        
        # Right panel - Plots
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Initialize
        self.setup_controls()
        self.setup_plot_area()
        self.rock = ReservoirRock()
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
        
        # Section: Permeability
        self.section_label(scrollable_frame, "Permeability & Porosity")
        
        self.make_slider_entry(scrollable_frame, "Permeability (md):", "k_md", 
                              100, 0.01, 5000, is_log=True)
        
        self.make_slider_entry(scrollable_frame, "Porosity Fraction:", "phi", 
                              0.2, 0.05, 0.4, decimals=3)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Section: Saturation
        self.section_label(scrollable_frame, "Saturation")
        
        self.make_slider_entry(scrollable_frame, "Current Water Sat. (Sw):", "Sw", 
                              0.3, 0.15, 0.6, decimals=3)
        
        self.make_slider_entry(scrollable_frame, "Connate Water (Swc):", "Swc", 
                              0.25, 0.1, 0.35, decimals=3)
        
        self.make_slider_entry(scrollable_frame, "Residual Oil (Sor):", "Sor", 
                              0.25, 0.1, 0.35, decimals=3)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Section: Corey Exponents
        self.section_label(scrollable_frame, "Corey Exponents")
        
        self.make_slider_entry(scrollable_frame, "Oil Exponent (n_o):", "n_o", 
                              2.5, 1.0, 5.0, decimals=2)
        
        self.make_slider_entry(scrollable_frame, "Water Exponent (n_w):", "n_w", 
                              2.0, 1.0, 5.0, decimals=2)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Section: Compressibility
        self.section_label(scrollable_frame, "Compressibility")
        
        self.make_slider_entry(scrollable_frame, "Cf (1/psi):", "cf_1psi", 
                              3e-6, 1e-6, 1e-5, is_scientific=True)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Pressure for Porosity Calculation
        tk.Label(scrollable_frame, text="Pressure Drop (psi):", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(5, 2))
        
        self.pressure_var = tk.DoubleVar(value=500)
        pressure_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        pressure_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 15))
        
        ttk.Entry(pressure_frame, textvariable=self.pressure_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(pressure_frame, text="Calculate", 
                  command=self.calculate_properties).pack(side=tk.LEFT, padx=5)
        
        # Results Display
        tk.Label(scrollable_frame, text="Rock Properties Summary:", bg=PANEL_BG, 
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
    
    def make_slider_entry(self, parent, label, var_name, default, min_val, max_val, 
                         decimals=1, is_log=False, is_scientific=False):
        """Create labeled slider with entry"""
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG).pack(anchor=tk.W, padx=10, pady=(5, 2))
        
        frame = tk.Frame(parent, bg=PANEL_BG)
        frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 8))
        
        var = tk.DoubleVar(value=default)
        self.entries[var_name] = var
        
        # Slider
        if is_log:
            slider = tk.Scale(frame, from_=np.log10(min_val), to=np.log10(max_val), 
                            orient=tk.HORIZONTAL, bg=ENTRY_BG, fg=HIGHLIGHT, 
                            troughcolor=PANEL_BG, length=200,
                            command=lambda v: self._on_slider_log(var, float(v), decimals))
            slider.set(np.log10(default))
        else:
            slider = tk.Scale(frame, from_=min_val, to=max_val, orient=tk.HORIZONTAL, 
                            bg=ENTRY_BG, fg=HIGHLIGHT, troughcolor=PANEL_BG, length=200,
                            command=lambda v: self._on_slider(var, float(v), decimals))
            slider.set(default)
        
        slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Entry field
        entry = ttk.Entry(frame, textvariable=var, width=12)
        entry.pack(side=tk.LEFT, padx=5)
        
        # Value display
        display_lbl = tk.Label(frame, text=self._format_value(default, decimals, is_scientific), 
                              bg=PANEL_BG, fg=HIGHLIGHT, width=12, font=("Courier", 9))
        display_lbl.pack(side=tk.LEFT, padx=2)
        
        self.sliders[var_name] = (slider, display_lbl, decimals, is_scientific)
        
        # Bind entry updates
        var.trace_add("write", lambda *args: self._update_slider_display(var_name, decimals, is_scientific))
        
        return var, slider
    
    def _on_slider(self, var, value, decimals):
        """Update variable from slider"""
        var.set(round(value, decimals))
        self.update_plots()
    
    def _on_slider_log(self, var, value, decimals):
        """Update variable from log slider"""
        actual_value = 10 ** value
        var.set(round(actual_value, decimals))
        self.update_plots()
    
    def _format_value(self, value, decimals, is_scientific):
        """Format value for display"""
        if is_scientific and value < 0.001:
            return f"{value:.2e}"
        return f"{value:.{decimals}f}"
    
    def _update_slider_display(self, var_name, decimals, is_scientific):
        """Update slider display label"""
        if var_name in self.sliders:
            value = self.entries[var_name].get()
            _, display_lbl, _, _ = self.sliders[var_name]
            display_lbl.config(text=self._format_value(value, decimals, is_scientific))
    
    def setup_plot_area(self):
        """Setup matplotlib plots"""
        self.fig = plt.figure(figsize=(12, 9), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        
        # Create subplots
        self.ax1 = self.fig.add_subplot(2, 2, 1)  # Relative Permeability
        self.ax2 = self.fig.add_subplot(2, 2, 2)  # Porosity vs Pressure
        self.ax3 = self.fig.add_subplot(2, 2, 3)  # Saturation Distribution
        self.ax4 = self.fig.add_subplot(2, 2, 4)  # Summary Data
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_plots(self):
        """Update all plots"""
        try:
            # Create rock instance with current parameters
            self.rock = ReservoirRock(
                k_md=self.entries["k_md"].get(),
                phi=self.entries["phi"].get(),
                Sw=self.entries["Sw"].get(),
                Swc=self.entries["Swc"].get(),
                Sor=self.entries["Sor"].get(),
                n_o=self.entries["n_o"].get(),
                n_w=self.entries["n_w"].get(),
                cf_1psi=self.entries["cf_1psi"].get()
            )
            
            # Plot 1: Relative Permeability Curves
            self._plot_rel_perm()
            
            # Plot 2: Porosity Compression
            self._plot_porosity_compression()
            
            # Plot 3: Saturation Distribution
            self._plot_saturation()
            
            # Plot 4: Summary Table
            self._plot_summary()
            
            self.fig.tight_layout()
            self.canvas.draw()
            
            # Update results text
            self.calculate_properties()
            
        except Exception as e:
            messagebox.showerror("Error", f"Plot update failed: {str(e)}")
    
    def _plot_rel_perm(self):
        """Plot relative permeability curves"""
        self.ax1.clear()
        
        # Saturation range
        Sw_range = np.linspace(self.rock.Swc, 1 - self.rock.Sor, 100)
        
        # Calculate relative permeabilities
        krw_vals = []
        kro_vals = []
        
        for Sw in Sw_range:
            temp_rock = ReservoirRock(
                k_md=self.rock.k_md, phi=self.rock.phi, Sw=Sw, 
                Swc=self.rock.Swc, Sor=self.rock.Sor, 
                n_o=self.rock.n_o, n_w=self.rock.n_w, cf_1psi=self.rock.cf
            )
            krw_vals.append(temp_rock.krw_corey())
            kro_vals.append(temp_rock.kro_corey())
        
        self.ax1.plot(Sw_range, kro_vals, 'r-', linewidth=2.5, label=f'kro (n_o={self.rock.n_o:.2f})')
        self.ax1.plot(Sw_range, krw_vals, 'b-', linewidth=2.5, label=f'krw (n_w={self.rock.n_w:.2f})')
        
        # Mark current point
        self.ax1.plot(self.rock.Sw, self.rock.kro_corey(), 'ro', markersize=10, label='Current Sw')
        self.ax1.plot(self.rock.Sw, self.rock.krw_corey(), 'bo', markersize=10)
        
        self.ax1.set_xlabel('Water Saturation (Sw)', fontsize=10, color=TEXT_FG)
        self.ax1.set_ylabel('Relative Permeability', fontsize=10, color=TEXT_FG)
        self.ax1.set_title('Corey Relative Permeability Curves', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax1.grid(True, alpha=0.3, color='gray')
        self.ax1.legend(fontsize=9, loc='center right', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax1.set_facecolor(PLOT_BG)
        self._style_axes(self.ax1)
    
    def _plot_porosity_compression(self):
        """Plot porosity vs pressure"""
        self.ax2.clear()
        
        pressure_range = np.linspace(0, 2000, 50)
        phi_range = [self.rock.porosity_compress(p) for p in pressure_range]
        
        self.ax2.plot(pressure_range, phi_range, 'g-', linewidth=2.5)
        
        # Mark initial point
        self.ax2.plot(0, self.rock.phi, 'go', markersize=10, label='Initial porosity')
        
        self.ax2.set_xlabel('Pressure Drop (psi)', fontsize=10, color=TEXT_FG)
        self.ax2.set_ylabel('Porosity (φ)', fontsize=10, color=TEXT_FG)
        self.ax2.set_title('Porosity Compression vs Pressure', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax2.grid(True, alpha=0.3, color='gray')
        self.ax2.legend(fontsize=9, facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax2.set_facecolor(PLOT_BG)
        self._style_axes(self.ax2)
    
    def _plot_saturation(self):
        """Plot saturation distribution"""
        self.ax3.clear()
        
        sat_labels = ['Sw', 'Swc', 'Sor', 'So_mobile']
        sat_values = [
            self.rock.Sw,
            self.rock.Swc,
            self.rock.Sor,
            1 - self.rock.Sw - self.rock.Sor
        ]
        
        colors = ['#00d4ff', '#0088ff', '#ff6b6b', '#ffa500']
        bars = self.ax3.bar(sat_labels, sat_values, color=colors, edgecolor=TEXT_FG, linewidth=1.5)
        
        # Add value labels on bars
        for bar, val in zip(bars, sat_values):
            height = bar.get_height()
            self.ax3.text(bar.get_x() + bar.get_width()/2., height,
                         f'{val:.3f}', ha='center', va='bottom', fontsize=9, color=TEXT_FG)
        
        self.ax3.set_ylabel('Saturation Fraction', fontsize=10, color=TEXT_FG)
        self.ax3.set_title('Saturation Distribution', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax3.set_ylim(0, 1)
        self.ax3.grid(True, alpha=0.3, axis='y', color='gray')
        self.ax3.set_facecolor(PLOT_BG)
        self._style_axes(self.ax3)
    
    def _plot_summary(self):
        """Plot summary table"""
        self.ax4.clear()
        self.ax4.axis('off')
        
        # Create summary data
        summary_data = [
            ["Property", "Value", "Unit"],
            ["Permeability", f"{self.rock.k_md:.2f}", "md"],
            ["Porosity", f"{self.rock.phi:.4f}", "fraction"],
            ["Swc", f"{self.rock.Swc:.4f}", "fraction"],
            ["Sor", f"{self.rock.Sor:.4f}", "fraction"],
            ["Sw (current)", f"{self.rock.Sw:.4f}", "fraction"],
            ["kro", f"{self.rock.kro_corey():.4f}", "-"],
            ["krw", f"{self.rock.krw_corey():.4f}", "-"],
            ["n_o", f"{self.rock.n_o:.2f}", "-"],
            ["n_w", f"{self.rock.n_w:.2f}", "-"],
            ["Cf", f"{self.rock.cf:.2e}", "1/psi"],
        ]
        
        table = self.ax4.table(cellText=summary_data, cellLoc='center', loc='center',
                              colWidths=[0.4, 0.35, 0.25])
        
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 2)
        
        # Style header
        for i in range(3):
            table[(0, i)].set_facecolor(ACCENT)
            table[(0, i)].set_text_props(weight='bold', color=HIGHLIGHT)
        
        # Style data rows
        for i in range(1, len(summary_data)):
            for j in range(3):
                table[(i, j)].set_facecolor(PANEL_BG)
                table[(i, j)].set_text_props(color=TEXT_FG)
                table[(i, j)].set_edgecolor(ACCENT)
    
    def _style_axes(self, ax):
        """Apply styling to axes"""
        ax.spines['bottom'].set_color(TEXT_FG)
        ax.spines['left'].set_color(TEXT_FG)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors=TEXT_FG)
    
    def calculate_properties(self):
        """Calculate and display rock properties"""
        try:
            pressure = self.pressure_var.get()
            phi_compressed = self.rock.porosity_compress(pressure)
            
            result = f"""
Rock Properties Analysis
{'='*35}

Permeability:
  k: {self.rock.k_md:.2f} md

Porosity:
  Φ0: {self.rock.phi:.4f}
  Φ @ ΔP={pressure:.0f} psi:
    {phi_compressed:.4f}
  Change: {(phi_compressed-self.rock.phi)/self.rock.phi*100:+.2f}%

Saturation:
  Sw: {self.rock.Sw:.4f}
  Swc: {self.rock.Swc:.4f}
  Sor: {self.rock.Sor:.4f}
  So(mobile): {1-self.rock.Sw-self.rock.Sor:.4f}

Relative Permeability:
  kro: {self.rock.kro_corey():.4f}
  krw: {self.rock.krw_corey():.4f}
  kro/krw: {self.rock.kro_corey()/self.rock.krw_corey():.2f}

Corey Exponents:
  n_o: {self.rock.n_o:.2f}
  n_w: {self.rock.n_w:.2f}

Compressibility:
  Cf: {self.rock.cf:.2e} 1/psi
            """
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Calculation failed: {str(e)}")
    
    def reset_values(self):
        """Reset to default values"""
        defaults = {
            "k_md": 100,
            "phi": 0.2,
            "Sw": 0.3,
            "Swc": 0.25,
            "Sor": 0.25,
            "n_o": 2.5,
            "n_w": 2.0,
            "cf_1psi": 3e-6
        }
        
        for var_name, value in defaults.items():
            self.entries[var_name].set(value)
            
            # Update slider if log scale
            if var_name == "k_md":
                self.sliders[var_name][0].set(np.log10(value))
        
        self.pressure_var.set(500)
        self.update_plots()
        messagebox.showinfo("Reset", "All values reset to defaults")


class RockComparisonGUI:
    """GUI for comparing multiple rock scenarios"""
    def __init__(self, root):
        self.root = root
        self.root.title("Rock Properties Comparison")
        self.root.geometry("1500x950")
        self.root.configure(bg=DARK_BG)
        
        self.scenarios = {}
        self.colors = ['#e94560', '#00d4ff', '#00ff88', '#ffaa00', '#ff00ff']
        
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="Scenario Manager", padding=10)
        control_frame.pack(fill=tk.X, padx=0, pady=(0, 10))
        
        ttk.Button(control_frame, text="Add Scenario", command=self.add_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Remove Scenario", command=self.remove_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Compare All", command=self.compare_scenarios).pack(side=tk.LEFT, padx=5)
        
        # Scenario list
        list_frame = ttk.LabelFrame(main_frame, text="Scenarios", padding=5)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 10))
        
        self.scenario_list = tk.Listbox(list_frame, height=8, bg=ENTRY_BG, fg=TEXT_FG)
        self.scenario_list.pack(fill=tk.BOTH, expand=True)
        
        # Plot area
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 6), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def add_scenario(self):
        """Add new scenario"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Rock Scenario")
        dialog.geometry("280x400")
        dialog.configure(bg=PANEL_BG)
        
        ttk.Label(dialog, text="Scenario Name:").pack(pady=5)
        name_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=name_var, width=30).pack(pady=5)
        
        params = {}
        param_list = [
            ("Permeability (md):", "k_md", 100),
            ("Porosity:", "phi", 0.2),
            ("Sw:", "Sw", 0.3),
            ("Swc:", "Swc", 0.25),
            ("Sor:", "Sor", 0.25),
            ("n_o:", "n_o", 2.5),
            ("n_w:", "n_w", 2.0),
        ]
        
        for label, key, default in param_list:
            ttk.Label(dialog, text=label).pack(pady=2)
            var = tk.DoubleVar(value=default)
            ttk.Entry(dialog, textvariable=var).pack(pady=2)
            params[key] = var
        
        def save_scenario():
            name = name_var.get()
            if name:
                self.scenarios[name] = {k: v.get() for k, v in params.items()}
                self.scenario_list.insert(tk.END, name)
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
        """Compare all scenarios"""
        if not self.scenarios:
            messagebox.showwarning("Warning", "No scenarios to compare")
            return
        
        Sw_range = np.linspace(0.2, 0.6, 100)
        
        self.ax1.clear()
        self.ax2.clear()
        
        for idx, (name, params) in enumerate(self.scenarios.items()):
            rock = ReservoirRock(**params)
            
            # Plot 1: Relative Permeability
            kro_vals = []
            krw_vals = []
            for Sw in Sw_range:
                temp_rock = ReservoirRock(Sw=Sw, **{k: v for k, v in params.items() if k != 'Sw'})
                kro_vals.append(temp_rock.kro_corey())
                krw_vals.append(temp_rock.krw_corey())
            
            color = self.colors[idx % len(self.colors)]
            self.ax1.plot(Sw_range, kro_vals, color=color, linewidth=2, label=f"{name} (kro)")
            self.ax1.plot(Sw_range, krw_vals, color=color, linewidth=2, linestyle='--', 
                         label=f"{name} (krw)", alpha=0.7)
        
        self.ax1.set_xlabel('Water Saturation (Sw)', fontsize=10, color=TEXT_FG)
        self.ax1.set_ylabel('Relative Permeability', fontsize=10, color=TEXT_FG)
        self.ax1.set_title('Relative Permeability Comparison', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax1.grid(True, alpha=0.3, color='gray')
        self.ax1.legend(fontsize=8, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        self.ax1.set_facecolor(PLOT_BG)
        self._style_axes(self.ax1)
        
        # Plot 2: Porosity Compression Comparison
        pressure_range = np.linspace(0, 1500, 50)
        
        for idx, (name, params) in enumerate(self.scenarios.items()):
            rock = ReservoirRock(**params)
            phi_range = [rock.porosity_compress(p) for p in pressure_range]
            
            color = self.colors[idx % len(self.colors)]
            self.ax2.plot(pressure_range, phi_range, color=color, linewidth=2.5, label=name)
        
        self.ax2.set_xlabel('Pressure Drop (psi)', fontsize=10, color=TEXT_FG)
        self.ax2.set_ylabel('Porosity (φ)', fontsize=10, color=TEXT_FG)
        self.ax2.set_title('Porosity Compression Comparison', fontsize=11, color=TEXT_FG, fontweight='bold')
        self.ax2.grid(True, alpha=0.3, color='gray')
        self.ax2.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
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
    
    # Tab 1: Rock Properties Calculator
    frame1 = ttk.Frame(notebook)
    notebook.add(frame1, text="Rock Properties")
    gui1 = RockPropertiesGUI(frame1)
    
    # Tab 2: Scenario Comparison
    frame2 = ttk.Frame(notebook)
    notebook.add(frame2, text="Scenario Comparison")
    gui2 = RockComparisonGUI(frame2)
    
    root.mainloop()


if __name__ == "__main__":
    main()
