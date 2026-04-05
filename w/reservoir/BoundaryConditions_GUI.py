import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import importlib.util

# Dynamic import of module with spaces in filename
spec = importlib.util.spec_from_file_location(
    "boundary_conditions",
    "Reservoir boundary conditions.py"
)
boundary_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boundary_module)

ReservoirBoundaryConditions = boundary_module.ReservoirBoundaryConditions
BoundaryIPR = boundary_module.BoundaryIPR
KillPhaseController = boundary_module.KillPhaseController

# Color Scheme
DARK_BG = "#1a1a2e"
PANEL_BG = "#16213e"
ACCENT = "#0f3460"
HIGHLIGHT = "#e94560"
TEXT_FG = "#e0e0e0"
ENTRY_BG = "#0d2137"
BUTTON_BG = "#0f3460"
PLOT_BG = "#0d1b2a"

class BoundaryConditionsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Reservoir Boundary Conditions Analyzer")
        self.root.geometry("1500x950")
        self.root.configure(bg=DARK_BG)
        
        # Main container
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Controls
        self.control_frame = ttk.LabelFrame(main_frame, text="Parameters", padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=350)
        
        # Right panel - Plotting
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Initialize controls
        self.setup_controls()
        
        # Initialize plot area
        self.setup_plot_area()
        
        # Create boundary condition
        self.boundary = ReservoirBoundaryConditions()
        
        # Draw initial plot
        self.update_plot()
    
    def setup_controls(self):
        """Setup control panel with input fields"""
        # Create scrollable frame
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
        
        # Boundary Type Selection
        tk.Label(scrollable_frame, text="Boundary Type:", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 5))
        
        self.boundary_var = tk.StringVar(value="infinite_acting")
        boundary_types = ["infinite_acting", "dirichlet_bhp", "constant_pressure", 
                         "strong_aquifer", "gas_cap"]
        
        for btype in boundary_types:
            ttk.Radiobutton(scrollable_frame, text=btype.replace('_', ' ').title(), 
                          variable=self.boundary_var, value=btype, 
                          command=self.on_boundary_change).pack(anchor=tk.W, padx=15, pady=2)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Reservoir Pressure
        self.make_labeled_entry(scrollable_frame, "Reservoir Pressure (psi):", 
                               "p_res_psi", 4000)
        
        # Aquifer Strength
        self.make_labeled_entry(scrollable_frame, "Aquifer Strength (0-1):", 
                               "aquifer_strength", 0.5)
        
        # Gas Cap Size
        self.make_labeled_entry(scrollable_frame, "Gas Cap Size (0-1):", 
                               "gas_cap_size", 0.3)
        
        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Time Range
        tk.Label(scrollable_frame, text="Time Range (days):", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(5, 2))
        
        time_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        time_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=5)
        
        tk.Label(time_frame, text="Start:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT)
        self.time_start_var = tk.DoubleVar(value=1)
        ttk.Entry(time_frame, textvariable=self.time_start_var, width=10).pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="End:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT, padx=(10, 0))
        self.time_end_var = tk.DoubleVar(value=365)
        ttk.Entry(time_frame, textvariable=self.time_end_var, width=10).pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="Points:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT, padx=(10, 0))
        self.time_points_var = tk.IntVar(value=50)
        ttk.Entry(time_frame, textvariable=self.time_points_var, width=10).pack(side=tk.LEFT, padx=5)
        
        # Drainage Radius
        self.make_labeled_entry(scrollable_frame, "Drainage Radius (ft):", 
                               "radius_ft", 5000)
        
        # Test Point
        tk.Label(scrollable_frame, text="Test Point (Time, days):", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        self.test_time_var = tk.DoubleVar(value=30)
        test_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        test_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=5)
        
        ttk.Entry(test_frame, textvariable=self.test_time_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(test_frame, text="Calculate", command=self.calculate_test_point).pack(side=tk.LEFT, padx=5)
        
        # Results Display
        tk.Label(scrollable_frame, text="Results:", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        self.result_text = tk.Text(scrollable_frame, height=10, width=35, 
                                   bg=ENTRY_BG, fg=HIGHLIGHT, font=("Courier", 8))
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        button_frame.pack(anchor=tk.W, fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Update Plot", command=self.update_plot).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Reset", command=self.reset_values).pack(side=tk.LEFT, padx=2)
        
        # Pack scrollable area
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def make_labeled_entry(self, parent, label, var_name, default):
        """Create labeled entry field"""
        label_widget = tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG)
        label_widget.pack(anchor=tk.W, padx=10, pady=(5, 2))
        
        var = tk.DoubleVar(value=default)
        entry = ttk.Entry(parent, textvariable=var, width=25)
        entry.pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 5))
        
        self.entries[var_name] = var
        return var
    
    def setup_plot_area(self):
        """Setup matplotlib plot area"""
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(10, 8), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def on_boundary_change(self):
        """Handle boundary type change"""
        self.update_plot()
    
    def update_plot(self):
        """Update boundary condition plots"""
        try:
            # Get parameters
            boundary_type = self.boundary_var.get()
            p_res = self.entries["p_res_psi"].get()
            aquifer_str = self.entries["aquifer_strength"].get()
            gas_cap = self.entries["gas_cap_size"].get()
            radius = self.entries["radius_ft"].get()
            
            # Create boundary condition
            self.boundary = ReservoirBoundaryConditions(
                boundary_type=boundary_type,
                p_res_psi=p_res,
                aquifer_strength=aquifer_str,
                gas_cap_size=gas_cap
            )
            
            # Time range
            time_start = self.time_start_var.get()
            time_end = self.time_end_var.get()
            time_points = self.time_points_var.get()
            
            times = np.linspace(time_start, time_end, time_points)
            
            # Calculate boundary pressure and skin
            pressures = [self.boundary.boundary_pressure(t, radius) for t in times]
            skins = [self.boundary.skin_boundary(t) for t in times]
            radius_factors = [self.boundary.effective_reduction_factor(t, radius) for t in times]
            
            # Plot 1: Boundary Pressure vs Time
            self.ax1.clear()
            self.ax1.plot(times, pressures, 'r-', linewidth=2.5, label='Boundary Pressure')
            self.ax1.axhline(y=p_res, color='b', linestyle='--', linewidth=1.5, label='Reservoir Pressure')
            self.ax1.fill_between(times, p_res, pressures, alpha=0.2, color='r')
            
            self.ax1.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
            self.ax1.set_ylabel('Pressure (psi)', fontsize=10, color=TEXT_FG)
            self.ax1.set_title(f'Boundary Pressure vs Time ({boundary_type.replace("_", " ").title()})', 
                             fontsize=11, color=TEXT_FG, fontweight='bold')
            self.ax1.grid(True, alpha=0.3, color='gray')
            self.ax1.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
            self.ax1.set_facecolor(PLOT_BG)
            
            # Plot 2: Skin and Radius Reduction
            ax2_twin = self.ax2.twinx()
            
            line1 = self.ax2.plot(times, skins, 'g-', linewidth=2.5, label='Boundary Skin')
            line2 = ax2_twin.plot(times, radius_factors, 'm--', linewidth=2.5, label='Radius Reduction')
            
            self.ax2.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
            self.ax2.set_ylabel('Skin Factor', fontsize=10, color='g')
            ax2_twin.set_ylabel('Radius Factor', fontsize=10, color='m')
            self.ax2.set_title('Boundary Effects vs Time', fontsize=11, color=TEXT_FG, fontweight='bold')
            self.ax2.grid(True, alpha=0.3, color='gray')
            self.ax2.set_facecolor(PLOT_BG)
            
            # Combine legends
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            self.ax2.legend(lines, labels, fontsize=9, loc='upper left', facecolor=PANEL_BG, 
                          edgecolor=TEXT_FG, labelcolor=TEXT_FG)
            
            # Set spine colors
            for ax in [self.ax1, self.ax2, ax2_twin]:
                ax.spines['bottom'].set_color(TEXT_FG)
                ax.spines['left'].set_color(TEXT_FG)
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False if ax != ax2_twin else True)
                ax.tick_params(colors=TEXT_FG)
            
            ax2_twin.spines['right'].set_color('m')
            ax2_twin.tick_params(axis='y', labelcolor='m')
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("Error", f"Plot update failed: {str(e)}")
    
    def calculate_test_point(self):
        """Calculate boundary effects at test time"""
        try:
            test_time = self.test_time_var.get()
            radius = self.entries["radius_ft"].get()
            p_res = self.entries["p_res_psi"].get()
            
            # Calculate at test point
            boundary_press = self.boundary.boundary_pressure(test_time, radius)
            skin = self.boundary.skin_boundary(test_time)
            radius_factor = self.boundary.effective_reduction_factor(test_time, radius)
            
            # Calculate pressure drop due to boundary
            pressure_drop = boundary_press - p_res if boundary_press > p_res else 0
            
            result = f"""
Boundary Analysis @ t={test_time:.1f} days
{'='*35}

Boundary Type: 
  {self.boundary_var.get().replace('_', ' ').title()}

Pressure Analysis:
  Reservoir Pr: {p_res:.2f} psi
  Boundary Pe: {boundary_press:.2f} psi
  Pressure Support: {pressure_drop:.2f} psi

Skin Effects:
  Boundary Skin: {skin:.3f}
  Exp(-2π*S/100): {np.exp(-2*np.pi*skin/100):.4f}

Radius Reduction:
  Re/(drainage): {radius_factor:.4f}
  Effective Re: {radius*radius_factor:.0f} ft

Parameters:
  Drainage Radius: {radius:.0f} ft
  Aquifer Strength: {self.entries['aquifer_strength'].get():.2f}
  Gas Cap Size: {self.entries['gas_cap_size'].get():.2f}
            """
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Calculation failed: {str(e)}")
    
    def reset_values(self):
        """Reset all values to defaults"""
        self.entries["p_res_psi"].set(4000)
        self.entries["aquifer_strength"].set(0.5)
        self.entries["gas_cap_size"].set(0.3)
        self.entries["radius_ft"].set(5000)
        self.time_start_var.set(1)
        self.time_end_var.set(365)
        self.time_points_var.set(50)
        self.test_time_var.set(30)
        self.boundary_var.set("infinite_acting")
        self.update_plot()
        messagebox.showinfo("Reset", "All values reset to defaults")


class KillPhaseSimulatorGUI:
    """GUI for simulating kill phase operations"""
    def __init__(self, root):
        self.root = root
        self.root.title("Kill Phase Simulator")
        self.root.geometry("1400x900")
        self.root.configure(bg=DARK_BG)
        
        # Main container
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel
        self.control_frame = ttk.LabelFrame(main_frame, text="Kill Phase Parameters", padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=320)
        
        # Right panel
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.setup_controls()
        self.setup_plot_area()
        self.update_plot()
    
    def setup_controls(self):
        """Setup kill phase controls"""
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
        
        # Target BHP
        self.make_entry(scrollable_frame, "Target BHP (psi):", "target_bhp", 2000)
        
        # Max Rate
        self.make_entry(scrollable_frame, "Max Rate (bopd):", "max_rate", 5000)
        
        # Blowout Duration
        self.make_entry(scrollable_frame, "Blowout Duration (days):", "blowout_days", 30)
        
        # Test Point
        tk.Label(scrollable_frame, text="Analysis Time (days):", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        self.analysis_time_var = tk.DoubleVar(value=15)
        analysis_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        analysis_frame.pack(anchor=tk.W, fill=tk.X, padx=10, pady=5)
        
        ttk.Entry(analysis_frame, textvariable=self.analysis_time_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(analysis_frame, text="Analyze", command=self.analyze_kill_phase).pack(side=tk.LEFT, padx=5)
        
        # Results
        tk.Label(scrollable_frame, text="Kill Phase Results:", bg=PANEL_BG, 
                fg=HIGHLIGHT, font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        self.result_text = tk.Text(scrollable_frame, height=12, width=35, 
                                   bg=ENTRY_BG, fg=HIGHLIGHT, font=("Courier", 8))
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Button
        ttk.Button(scrollable_frame, text="Update Simulation", 
                  command=self.update_plot).pack(anchor=tk.W, padx=10, pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def make_entry(self, parent, label, var_name, default):
        """Create labeled entry"""
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG).pack(anchor=tk.W, padx=10, pady=(5, 2))
        var = tk.DoubleVar(value=default)
        ttk.Entry(parent, textvariable=var, width=25).pack(anchor=tk.W, fill=tk.X, padx=10, pady=(0, 5))
        self.entries[var_name] = var
        return var
    
    def setup_plot_area(self):
        """Setup plot area"""
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(10, 8), dpi=100)
        self.fig.patch.set_facecolor(PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_plot(self):
        """Update kill phase simulation"""
        try:
            target_bhp = self.entries["target_bhp"].get()
            max_rate = self.entries["max_rate"].get()
            blowout_days = self.entries["blowout_days"].get()
            
            # Time series
            times = np.linspace(0, 180, 100)
            
            # Blowout phase (exponential decay)
            initial_rate = max_rate * 1.2
            blowout_rates = initial_rate * np.exp(-times / (blowout_days / 2))
            
            # Kill control
            kill_ctrl = KillPhaseController(target_bhp, max_rate)
            controlled_rates = [kill_ctrl.control_rate(rate, t, None) for rate, t in zip(blowout_rates, times)]
            
            # Plot 1: Rate vs Time
            self.ax1.clear()
            self.ax1.plot(times, blowout_rates, 'r--', linewidth=2, label='Uncontrolled Blowout', alpha=0.7)
            self.ax1.plot(times, controlled_rates, 'b-', linewidth=2.5, label='Controlled Rate')
            self.ax1.axhline(y=max_rate, color='g', linestyle='--', linewidth=1.5, label='Max Rate Limit')
            self.ax1.axvline(x=blowout_days, color='orange', linestyle='--', linewidth=1.5, label='Kill Start')
            
            self.ax1.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
            self.ax1.set_ylabel('Oil Rate (bopd)', fontsize=10, color=TEXT_FG)
            self.ax1.set_title('Kill Phase Rate Control', fontsize=11, color=TEXT_FG, fontweight='bold')
            self.ax1.grid(True, alpha=0.3, color='gray')
            self.ax1.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
            self.ax1.set_facecolor(PLOT_BG)
            
            # Plot 2: BHP Evolution
            # Estimate BHP based on rate and target
            bhp_evolution = []
            for rate in controlled_rates:
                # BHP approaches target based on rate reduction
                reduction = (initial_rate - rate) / initial_rate
                bhp = target_bhp + (4000 - target_bhp) * (1 - reduction)
                bhp_evolution.append(bhp)
            
            self.ax2.clear()
            self.ax2.plot(times, bhp_evolution, 'g-', linewidth=2.5, label='Bottomhole Pressure')
            self.ax2.axhline(y=target_bhp, color='r', linestyle='--', linewidth=1.5, label='Target BHP')
            
            self.ax2.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
            self.ax2.set_ylabel('BHP (psi)', fontsize=10, color=TEXT_FG)
            self.ax2.set_title('Pressure Build-up During Kill Phase', fontsize=11, color=TEXT_FG, fontweight='bold')
            self.ax2.grid(True, alpha=0.3, color='gray')
            self.ax2.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
            self.ax2.set_facecolor(PLOT_BG)
            
            # Set spine colors
            for ax in [self.ax1, self.ax2]:
                ax.spines['bottom'].set_color(TEXT_FG)
                ax.spines['left'].set_color(TEXT_FG)
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.tick_params(colors=TEXT_FG)
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("Error", f"Plot update failed: {str(e)}")
    
    def analyze_kill_phase(self):
        """Analyze kill phase at specific time"""
        try:
            analysis_time = self.analysis_time_var.get()
            target_bhp = self.entries["target_bhp"].get()
            max_rate = self.entries["max_rate"].get()
            blowout_days = self.entries["blowout_days"].get()
            
            # Calculate conditions
            initial_rate = max_rate * 1.2
            uncontrolled_rate = initial_rate * np.exp(-analysis_time / (blowout_days / 2))
            kill_ctrl = KillPhaseController(target_bhp, max_rate)
            controlled_rate = kill_ctrl.control_rate(uncontrolled_rate, analysis_time, None)
            
            reduction_pct = (uncontrolled_rate - controlled_rate) / uncontrolled_rate * 100
            
            result = f"""
Kill Phase Analysis @ t={analysis_time:.1f} days
{'='*35}

Uncontrolled Conditions:
  Rate: {uncontrolled_rate:.0f} bopd
  Trend: Exponential decay

Control Action:
  Target BHP: {target_bhp:.0f} psi
  Max Rate Limit: {max_rate:.0f} bopd
  Rate Reduction: {reduction_pct:.1f}%

Controlled Conditions:
  Choked Rate: {controlled_rate:.0f} bopd
  Status: Stable

Blowout Phase:
  Duration: {blowout_days:.0f} days
  Initial Peak: {initial_rate:.0f} bopd
  Current Rate: {uncontrolled_rate:.0f} bopd

Safety Margins:
  BHP Buffer: {4000-target_bhp:.0f} psi above target
  Rate Buffer: {max_rate-controlled_rate:.0f} bopd
            """
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Analysis failed: {str(e)}")


# Main Application
def main():
    root = tk.Tk()
    
    # Create notebook for tabs
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    # Tab 1: Boundary Conditions
    frame1 = ttk.Frame(notebook)
    notebook.add(frame1, text="Boundary Conditions")
    gui1 = BoundaryConditionsGUI(frame1)
    
    # Tab 2: Kill Phase Simulator
    frame2 = ttk.Frame(notebook)
    notebook.add(frame2, text="Kill Phase Simulator")
    gui2 = KillPhaseSimulatorGUI(frame2)
    
    root.mainloop()


if __name__ == "__main__":
    main()
