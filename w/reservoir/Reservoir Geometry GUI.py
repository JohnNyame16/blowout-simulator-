import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from reservoir geometry import ReservoirGeometry

class ReservoirGeometryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Reservoir Geometry & Blowout Simulator")
        self.root.geometry("1200x800")
        
        # Create main frame
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Input parameters
        left_frame = ttk.LabelFrame(main_frame, text="Reservoir Parameters", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        # Wellbore Radius
        ttk.Label(left_frame, text="Wellbore Radius (ft):").pack(anchor=tk.W)
        self.rw_var = tk.DoubleVar(value=0.25)
        ttk.Entry(left_frame, textvariable=self.rw_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Drainage Radius
        ttk.Label(left_frame, text="Drainage Radius (ft):").pack(anchor=tk.W)
        self.re_var = tk.DoubleVar(value=5000)
        ttk.Entry(left_frame, textvariable=self.re_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Net Pay
        ttk.Label(left_frame, text="Net Pay (ft):").pack(anchor=tk.W)
        self.h_var = tk.DoubleVar(value=100)
        ttk.Entry(left_frame, textvariable=self.h_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Drainage Area
        ttk.Label(left_frame, text="Drainage Area (acres):").pack(anchor=tk.W)
        self.area_var = tk.DoubleVar(value=160)
        ttk.Entry(left_frame, textvariable=self.area_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Deviation
        ttk.Label(left_frame, text="Deviation (degrees):").pack(anchor=tk.W)
        self.dev_var = tk.DoubleVar(value=0)
        ttk.Entry(left_frame, textvariable=self.dev_var, width=15).pack(anchor=tk.W, pady=(0, 20))
        
        # Rock & Fluid Properties
        ttk.Label(left_frame, text="\nRock & Fluid Properties:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        # Permeability
        ttk.Label(left_frame, text="Permeability (md):").pack(anchor=tk.W)
        self.k_var = tk.DoubleVar(value=100)
        ttk.Entry(left_frame, textvariable=self.k_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Porosity
        ttk.Label(left_frame, text="Porosity (fraction):").pack(anchor=tk.W)
        self.phi_var = tk.DoubleVar(value=0.2)
        ttk.Entry(left_frame, textvariable=self.phi_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Viscosity
        ttk.Label(left_frame, text="Viscosity (cp):").pack(anchor=tk.W)
        self.mu_var = tk.DoubleVar(value=1)
        ttk.Entry(left_frame, textvariable=self.mu_var, width=15).pack(anchor=tk.W, pady=(0, 20))
        
        # Pressure Conditions
        ttk.Label(left_frame, text="\nPressure Conditions:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        # Reservoir Pressure
        ttk.Label(left_frame, text="Reservoir Pressure (psi):").pack(anchor=tk.W)
        self.pr_var = tk.DoubleVar(value=4000)
        ttk.Entry(left_frame, textvariable=self.pr_var, width=15).pack(anchor=tk.W, pady=(0, 10))
        
        # Wellhead Flow Pressure
        ttk.Label(left_frame, text="Wellhead Flow Pressure (psi):").pack(anchor=tk.W)
        self.pwf_var = tk.DoubleVar(value=3000)
        ttk.Entry(left_frame, textvariable=self.pwf_var, width=15).pack(anchor=tk.W, pady=(0, 20))
        
        # Buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Calculate", command=self.calculate).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(button_frame, text="Plot Sensitivity", command=self.plot_sensitivity).pack(fill=tk.X)
        
        # Right panel - Results
        right_frame = ttk.LabelFrame(main_frame, text="Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Results text area
        self.result_text = tk.Text(right_frame, height=20, width=50, font=("Courier", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Initial calculation
        self.calculate()
    
    def calculate(self):
        try:
            # Create reservoir geometry object
            res = ReservoirGeometry(
                wellbore_radius_ft=self.rw_var.get(),
                drainage_radius_ft=self.re_var.get(),
                net_pay_ft=self.h_var.get(),
                drainage_area_acres=self.area_var.get(),
                deviation_deg=self.dev_var.get()
            )
            
            # Calculate results
            PI = res.peaceman_index(
                k_md=self.k_var.get(),
                phi=self.phi_var.get(),
                mu_cp=self.mu_var.get()
            )
            
            q_bopd = res.inflow_performance(
                Pr_psi=self.pr_var.get(),
                Pwf_psi=self.pwf_var.get(),
                k_md=self.k_var.get()
            )
            
            # Display results
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            
            results = f"""
{'='*45}
RESERVOIR GEOMETRY ANALYSIS
{'='*45}

RESERVOIR PARAMETERS:
  Wellbore Radius: {res.rw_ft:.3f} ft
  Drainage Radius: {res.re_ft:.0f} ft
  Drainage Area: {res.drainage_acres:.1f} acres
  Net Pay: {res.h_ft:.1f} ft
  Deviation: {np.degrees(res.deviation):.1f}°

ROCK & FLUID PROPERTIES:
  Permeability: {self.k_var.get():.1f} md
  Porosity: {self.phi_var.get():.3f} (fraction)
  Viscosity: {self.mu_var.get():.2f} cp

PRESSURE CONDITIONS:
  Reservoir Pressure: {self.pr_var.get():.0f} psi
  Wellhead Flow Pressure: {self.pwf_var.get():.0f} psi
  Pressure Difference: {self.pr_var.get() - self.pwf_var.get():.0f} psi

CALCULATED RESULTS:
  Productivity Index (PI): {PI:.2f} bbl/d/psi
  Blowout Rate: {q_bopd:.0f} bbl/d
  Blowout Rate: {q_bopd/42:.0f} bbl/d (corrected)

{'='*45}
            """
            
            self.result_text.insert(1.0, results)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Calculation error: {str(e)}")
    
    def plot_sensitivity(self):
        try:
            res = ReservoirGeometry(
                wellbore_radius_ft=self.rw_var.get(),
                drainage_radius_ft=self.re_var.get(),
                net_pay_ft=self.h_var.get(),
                drainage_area_acres=self.area_var.get(),
                deviation_deg=self.dev_var.get()
            )
            
            # Create figure with subplots
            fig = Figure(figsize=(12, 5), dpi=100)
            
            # Plot 1: PI vs Wellbore Radius
            ax1 = fig.add_subplot(121)
            rw_range = np.linspace(0.1, 0.5, 20)
            PI_range = []
            for rw in rw_range:
                res_temp = ReservoirGeometry(
                    wellbore_radius_ft=rw,
                    drainage_radius_ft=self.re_var.get(),
                    net_pay_ft=self.h_var.get(),
                    drainage_area_acres=self.area_var.get(),
                    deviation_deg=self.dev_var.get()
                )
                PI = res_temp.peaceman_index(k_md=self.k_var.get(), mu_cp=self.mu_var.get())
                PI_range.append(PI)
            
            ax1.plot(rw_range, PI_range, 'b-o', linewidth=2, markersize=4)
            ax1.set_xlabel('Wellbore Radius (ft)', fontsize=10)
            ax1.set_ylabel('PI (bbl/d/psi)', fontsize=10)
            ax1.set_title('PI vs Wellbore Radius', fontsize=12, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            
            # Plot 2: PI vs Drainage Radius
            ax2 = fig.add_subplot(122)
            re_range = np.linspace(500, 10000, 20)
            PI_re = []
            for re in re_range:
                res_temp = ReservoirGeometry(
                    wellbore_radius_ft=self.rw_var.get(),
                    drainage_radius_ft=re,
                    net_pay_ft=self.h_var.get(),
                    drainage_area_acres=self.area_var.get(),
                    deviation_deg=self.dev_var.get()
                )
                PI = res_temp.peaceman_index(k_md=self.k_var.get(), mu_cp=self.mu_var.get())
                PI_re.append(PI)
            
            ax2.plot(re_range, PI_re, 'r-o', linewidth=2, markersize=4)
            ax2.set_xlabel('Drainage Radius (ft)', fontsize=10)
            ax2.set_ylabel('PI (bbl/d/psi)', fontsize=10)
            ax2.set_title('PI vs Drainage Radius', fontsize=12, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            
            fig.tight_layout()
            
            # Display in new window
            plot_window = tk.Toplevel(self.root)
            plot_window.title("Sensitivity Analysis")
            plot_window.geometry("1000x500")
            
            canvas = FigureCanvasTkAgg(fig, master=plot_window)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except Exception as e:
            messagebox.showerror("Error", f"Plotting error: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ReservoirGeometryGUI(root)
    root.mainloop()
