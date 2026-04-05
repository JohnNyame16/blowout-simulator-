import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import importlib.util
from datetime import datetime

# Dynamic imports for modules with spaces in names
spec_rock = importlib.util.spec_from_file_location("rock_props", "rock properties.py")
rock_module = importlib.util.module_from_spec(spec_rock)
spec_rock.loader.exec_module(rock_module)
ReservoirRock = rock_module.ReservoirRock

spec_fluid = importlib.util.spec_from_file_location("fluid_props", "fluid properties.py")
fluid_module = importlib.util.module_from_spec(spec_fluid)
spec_fluid.loader.exec_module(fluid_module)
ReservoirFluidDualUnit = fluid_module.ReservoirFluidDualUnit

spec_well = importlib.util.spec_from_file_location("well_params", "well parameter.py")
well_module = importlib.util.module_from_spec(spec_well)
spec_well.loader.exec_module(well_module)
WellParameters = well_module.WellParameters

spec_boundary = importlib.util.spec_from_file_location("boundary", "Reservoir boundary conditions.py")
boundary_module = importlib.util.module_from_spec(spec_boundary)
spec_boundary.loader.exec_module(boundary_module)
ReservoirBoundaryConditions = boundary_module.ReservoirBoundaryConditions
BoundaryIPR = boundary_module.BoundaryIPR

from IPR import IPRModelSelector

spec_geom = importlib.util.spec_from_file_location("geom", "reservoir geometry.py")
geom_module = importlib.util.module_from_spec(spec_geom)
spec_geom.loader.exec_module(geom_module)
ReservoirGeometry = geom_module.ReservoirGeometry

# Color Scheme
DARK_BG = "#1a1a2e"
PANEL_BG = "#16213e"
ACCENT = "#0f3460"
HIGHLIGHT = "#e94560"
TEXT_FG = "#e0e0e0"
ENTRY_BG = "#0d2137"
PLOT_BG = "#0d1b2a"

class ReservoirOutputTab:
    def __init__(self, reservoir_sim):
        """Output visualization dashboard for reservoir module."""
        self.sim = reservoir_sim
        self.time_days = []
        self.bhp_history = []
        self.rate_history = []
        self.pressure_profiles = []

    def run_simulation(self, duration_days=365, dt_days=1):
        """Run full simulation and capture data for plotting"""
        self.time_days = np.arange(0, duration_days, dt_days)
        self.bhp_history = []
        self.rate_history = []
        self.pressure_profiles = []

        Pwf_blowout = 1500  # psi - blowout BHP
        Pwf_kill = 2500     # psi - kill phase target

        for t in self.time_days:
            # Blowout phase (first 30 days)
            if t < 30:
                Pwf = Pwf_blowout
            else:
                Pwf = Pwf_kill  # Kill phase

            # IPR with boundary conditions
            boundary_ipr = BoundaryIPR(self.sim.ipr, self.sim.boundary)
            rate = boundary_ipr.transient_inflow(Pwf, t, self.sim.geometry.re_ft)
            self.rate_history.append(rate)

            # BHP tracking
            self.bhp_history.append(Pwf)

            # Pressure profile at radius points
            r_points = np.logspace(np.log10(0.33), np.log10(self.sim.geometry.re_ft), 10)
            profile = [self.sim.ipr.Pr - (self.sim.ipr.Pr - Pwf) * 
                      np.log(r/self.sim.geometry.rw)/np.log(self.sim.geometry.re_ft/self.sim.geometry.rw) 
                      for r in r_points]
            self.pressure_profiles.append(list(profile))

    def plot_output_tab(self, fig=None, axes=None):
        """Generate complete 2x2 dashboard on provided figure"""
        if fig is None or axes is None:
            fig = plt.figure(figsize=(15, 12))
            fig.patch.set_facecolor(PLOT_BG)
            axes = []
            for i in range(1, 5):
                axes.append(fig.add_subplot(2, 2, i))
        
        ax1, ax2, ax3, ax4 = axes

        # Clear previous plots
        for ax in axes:
            ax.clear()

        # 1. BHP vs Time
        ax1.plot(self.time_days, self.bhp_history, 'b-', linewidth=2.5, label='BHP')
        ax1.axvline(x=30, color='r', linestyle='--', alpha=0.7, linewidth=2, label='Kill Start')
        ax1.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
        ax1.set_ylabel('BHP (psi)', fontsize=10, color=TEXT_FG)
        ax1.grid(True, alpha=0.3, color='gray')
        ax1.legend(fontsize=9, facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        ax1.set_title('Bottomhole Pressure vs Time', fontsize=11, color=TEXT_FG, fontweight='bold')
        ax1.set_facecolor(PLOT_BG)
        self._style_axes(ax1)

        # 2. Flow Rate vs Time
        ax2.plot(self.time_days, self.rate_history, 'g-', linewidth=2.5)
        ax2.axvline(x=30, color='r', linestyle='--', alpha=0.7, linewidth=2, label='Kill Phase')
        ax2.fill_between(self.time_days, 0, self.rate_history, alpha=0.2, color='green')
        ax2.set_xlabel('Time (days)', fontsize=10, color=TEXT_FG)
        ax2.set_ylabel('Oil Rate (bopd)', fontsize=10, color=TEXT_FG)
        ax2.grid(True, alpha=0.3, color='gray')
        ax2.legend(fontsize=9, facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        ax2.set_title('Flow Rate vs Time', fontsize=11, color=TEXT_FG, fontweight='bold')
        ax2.set_facecolor(PLOT_BG)
        self._style_axes(ax2)

        # 3. IPR Curve (current state)
        ax3.set_xlabel('Oil Rate (bopd)', fontsize=10, color=TEXT_FG)
        ax3.set_ylabel('Pwf (psi)', fontsize=10, color=TEXT_FG)
        ax3.set_title('IPR Curve', fontsize=11, color=TEXT_FG, fontweight='bold')
        
        if len(self.time_days) > 0:
            boundary_ipr = BoundaryIPR(self.sim.ipr, self.sim.boundary)
            Pwf_range = np.linspace(0, self.sim.ipr.Pr, 100)
            q_range = [boundary_ipr.transient_inflow(pwf, self.time_days[-1], self.sim.geometry.re_ft) 
                      for pwf in Pwf_range]
            ax3.plot(q_range, Pwf_range, 'r-', linewidth=2.5, label=f'IPR t={self.time_days[-1]:.0f}d')
            ax3.plot(self.rate_history[-1], self.bhp_history[-1], 'ko', markersize=10, label='Operating Point')
            ax3.legend(fontsize=9, facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        
        ax3.grid(True, alpha=0.3, color='gray')
        ax3.set_facecolor(PLOT_BG)
        self._style_axes(ax3)

        # 4. Pressure Profile (current time)
        ax4.set_xlabel('Radius (ft)', fontsize=10, color=TEXT_FG)
        ax4.set_ylabel('Pressure (psi)', fontsize=10, color=TEXT_FG)
        ax4.set_title('Radial Pressure Profile', fontsize=11, color=TEXT_FG, fontweight='bold')
        
        if len(self.time_days) > 0:
            r_points = np.logspace(np.log10(0.33), np.log10(self.sim.geometry.re_ft), 50)
            profile = [self.sim.ipr.Pr - (self.sim.ipr.Pr - self.bhp_history[-1]) * 
                      np.log(r/self.sim.geometry.rw)/np.log(self.sim.geometry.re_ft/self.sim.geometry.rw) 
                      for r in r_points]
            ax4.semilogx(r_points, profile, 'm-', linewidth=2.5, label=f't={self.time_days[-1]:.0f}d')
            ax4.axvline(x=self.sim.geometry.rw, color='k', linestyle='--', alpha=0.5, label='Wellbore')
            ax4.axvline(x=self.sim.geometry.re_ft, color='g', linestyle='--', alpha=0.5, label='Drainage Radius')
            ax4.legend(fontsize=9, facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        
        ax4.grid(True, alpha=0.3, color='gray')
        ax4.set_facecolor(PLOT_BG)
        self._style_axes(ax4)

        return fig, axes

    def _style_axes(self, ax):
        """Apply styling to axes"""
        ax.spines['bottom'].set_color(TEXT_FG)
        ax.spines['left'].set_color(TEXT_FG)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors=TEXT_FG)


class CompleteReservoirSimulator:
    def __init__(self):
        # Initialize all modules
        self.geometry = ReservoirGeometry(wellbore_radius_ft=0.328, drainage_radius_ft=7500, net_pay_ft=150)
        self.rock = ReservoirRock(k_md=50, phi=0.18, Sw=0.25)
        self.fluid = ReservoirFluidDualUnit(api_gravity=28, gor_scfstb=800, p_res_psi=5500, 
                                           t_res_f=185, units='imperial')
        self.well = WellParameters(skin_factor=3, perf_interval_ft=120, perf_density_spf=12, 
                                  completion_type='perforated', units='imperial')
        self.ipr = IPRModelSelector(Pr_psi=5500, Pb_psi=3200, J_bopd_psi=0.8, units='imperial')
        self.ipr.set_model('composite')
        self.boundary = ReservoirBoundaryConditions(boundary_type='infinite_acting', 
                                                   p_res_psi=5500, units='imperial')

    def run_full_simulation(self):
        """Run complete simulation with output"""
        self.output = ReservoirOutputTab(self)
        self.output.run_simulation(duration_days=90, dt_days=1)

        # Print summary table
        print("\n" + "="*60)
        print("SIMULATION SUMMARY")
        print("="*60)
        print(f"Peak Blowout Rate: {max(self.output.rate_history):>8.0f} bopd")
        print(f"Stabilized Kill Rate: {self.output.rate_history[-1]:>8.0f} bopd")
        print(f"Duration: {self.output.time_days[-1]:>8.0f} days")
        print(f"IPR Model: {self.ipr.ipr_model}")
        print(f"Boundary: {self.boundary.boundary_type}")
        print(f"Skin: {self.well.skin:>8.1f}")
        print(f"Perf Efficiency: {self.well.perf_efficiency():>8.3f}")
        print("="*60)


class OutputGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Reservoir Simulation Output Dashboard")
        self.root.geometry("1600x1000")
        self.root.configure(bg=DARK_BG)
        
        self.sim = None
        self.output = None
        self.fig = None
        self.axes = None
        self.canvas = None
        
        # Main frame
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="Simulation Controls", padding=10)
        control_frame.pack(fill=tk.X, padx=0, pady=(0, 10))
        
        # Parameters
        ttk.Label(control_frame, text="Duration (days):").pack(side=tk.LEFT, padx=5)
        self.duration_var = tk.IntVar(value=90)
        ttk.Spinbox(control_frame, from_=1, to=365, textvariable=self.duration_var, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(control_frame, text="Time Step (days):").pack(side=tk.LEFT, padx=5)
        self.dt_var = tk.IntVar(value=1)
        ttk.Spinbox(control_frame, from_=1, to=10, textvariable=self.dt_var, width=10).pack(side=tk.LEFT, padx=5)
        
        # Buttons
        ttk.Button(control_frame, text="Run Simulation", command=self.run_simulation).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Reset", command=self.reset_simulation).pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(control_frame, textvariable=self.status_var, foreground="green").pack(side=tk.LEFT, padx=20)
        
        # Plot frame
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results frame
        results_frame = ttk.LabelFrame(main_frame, text="Summary", padding=5)
        results_frame.pack(fill=tk.X, padx=0, pady=(10, 0))
        
        self.results_text = tk.Text(results_frame, height=6, bg=ENTRY_BG, fg=HIGHLIGHT, 
                                   font=("Courier", 9))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        self.results_text.config(state=tk.DISABLED)
        
        # Initialize simulator
        self.init_simulator()
    
    def init_simulator(self):
        """Initialize simulator with default parameters"""
        self.sim = CompleteReservoirSimulator()
        self.status_var.set("Simulator initialized")
    
    def run_simulation(self):
        """Run the simulation"""
        try:
            self.status_var.set("Running simulation...")
            self.root.update()
            
            duration = self.duration_var.get()
            dt = self.dt_var.get()
            
            # Run simulation
            self.output = ReservoirOutputTab(self.sim)
            self.output.run_simulation(duration_days=duration, dt_days=dt)
            
            # Setup plots
            if self.canvas:
                self.canvas.get_tk_widget().destroy()
            
            self.fig = plt.figure(figsize=(14, 8), dpi=100)
            self.fig.patch.set_facecolor(PLOT_BG)
            
            self.axes = [
                self.fig.add_subplot(2, 2, 1),
                self.fig.add_subplot(2, 2, 2),
                self.fig.add_subplot(2, 2, 3),
                self.fig.add_subplot(2, 2, 4)
            ]
            
            # Plot results
            self.output.plot_output_tab(self.fig, self.axes)
            self.fig.tight_layout()
            
            self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            self.canvas.draw()
            
            # Display summary
            self.display_summary()
            
            self.status_var.set("Simulation complete")
            messagebox.showinfo("Success", f"Simulation completed for {duration} days")
            
        except Exception as e:
            self.status_var.set("Error during simulation")
            messagebox.showerror("Error", f"Simulation failed: {str(e)}")
    
    def display_summary(self):
        """Display simulation summary"""
        try:
            summary = f"""
SIMULATION SUMMARY
{'='*50}
Peak Blowout Rate:      {max(self.output.rate_history):>10.0f} bopd
Stabilized Kill Rate:   {self.output.rate_history[-1]:>10.0f} bopd
Average Rate (kill):    {np.mean(self.output.rate_history[30:]):>10.0f} bopd
Duration:               {self.output.time_days[-1]:>10.0f} days

IPR Model:              {self.sim.ipr.ipr_model}
Boundary Type:          {self.sim.boundary.boundary_type}
Skin Factor:            {self.sim.well.skin:>10.1f}
Perf Efficiency:        {self.sim.well.perf_efficiency():>10.3f}

Reservoir Pressure:     {self.sim.ipr.Pr:>10.0f} psi
Bubble Point:           {self.sim.ipr.Pb:>10.0f} psi
Productive Index:       {self.sim.ipr.J:>10.2f} bopd/psi
            """
            
            self.results_text.config(state=tk.NORMAL)
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, summary)
            self.results_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to display summary: {str(e)}")
    
    def reset_simulation(self):
        """Reset simulation"""
        self.init_simulator()
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        
        self.status_var.set("Simulator reset")


def main():
    root = tk.Tk()
    gui = OutputGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
