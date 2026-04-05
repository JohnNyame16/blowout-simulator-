import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from fluid_properties import ReservoirFluidDualUnit

class FluidPropertiesGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Reservoir Fluid Properties Calculator")
        self.root.geometry("1300x900")
        
        # Create main frame
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Input parameters
        left_frame = ttk.LabelFrame(main_frame, text="Fluid Properties Input", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=350)
        
        # Unit Selection
        ttk.Label(left_frame, text="Unit System:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.unit_var = tk.StringVar(value='imperial')
        unit_frame = ttk.Frame(left_frame)
        unit_frame.pack(anchor=tk.W, pady=(0, 15))
        ttk.Radiobutton(unit_frame, text="Imperial", variable=self.unit_var, 
                       value='imperial', command=self.update_units).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(unit_frame, text="Metric", variable=self.unit_var, 
                       value='metric', command=self.update_units).pack(side=tk.LEFT, padx=5)
        
        # Basic Properties
        ttk.Label(left_frame, text="Basic Properties:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        # API Gravity
        ttk.Label(left_frame, text="API Gravity:").pack(anchor=tk.W)
        self.api_var = tk.DoubleVar(value=35)
        ttk.Entry(left_frame, textvariable=self.api_var, width=20).pack(anchor=tk.W, pady=(0, 10))
        
        # Gas-Oil Ratio
        ttk.Label(left_frame, text="GOR (scf/stb):").pack(anchor=tk.W)
        self.gor_var = tk.DoubleVar(value=500)
        ttk.Entry(left_frame, textvariable=self.gor_var, width=20).pack(anchor=tk.W, pady=(0, 10))
        
        # Gas Specific Gravity
        ttk.Label(left_frame, text="Gas SG (dimensionless):").pack(anchor=tk.W)
        self.gas_sg_var = tk.DoubleVar(value=0.65)
        ttk.Entry(left_frame, textvariable=self.gas_sg_var, width=20).pack(anchor=tk.W, pady=(0, 15))
        
        # Pressure & Temperature
        ttk.Label(left_frame, text="Pressure & Temperature:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        self.p_label = ttk.Label(left_frame, text="Pressure (psi):")
        self.p_label.pack(anchor=tk.W)
        self.p_var = tk.DoubleVar(value=4000)
        ttk.Entry(left_frame, textvariable=self.p_var, width=20).pack(anchor=tk.W, pady=(0, 10))
        
        self.t_label = ttk.Label(left_frame, text="Temperature (°F):")
        self.t_label.pack(anchor=tk.W)
        self.t_var = tk.DoubleVar(value=200)
        ttk.Entry(left_frame, textvariable=self.t_var, width=20).pack(anchor=tk.W, pady=(0, 15))
        
        # Water Properties
        ttk.Label(left_frame, text="Water Properties:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        ttk.Label(left_frame, text="Water Viscosity (cp):").pack(anchor=tk.W)
        self.mu_w_var = tk.DoubleVar(value=0.5)
        ttk.Entry(left_frame, textvariable=self.mu_w_var, width=20).pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_frame, text="Water FVF (bbl/stb):").pack(anchor=tk.W)
        self.bw_var = tk.DoubleVar(value=1.02)
        ttk.Entry(left_frame, textvariable=self.bw_var, width=20).pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_frame, text="Water Compressibility (1/psi):").pack(anchor=tk.W)
        self.cw_var = tk.DoubleVar(value=3e-6)
        ttk.Entry(left_frame, textvariable=self.cw_var, width=20).pack(anchor=tk.W, pady=(0, 15))
        
        # Correlation Methods
        ttk.Label(left_frame, text="Correlation Methods:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        ttk.Label(left_frame, text="Bubble Point (Pb):").pack(anchor=tk.W)
        self.pb_method_var = tk.StringVar(value='Standing')
        pb_combo = ttk.Combobox(left_frame, textvariable=self.pb_method_var, 
                               values=['Standing', 'Vazquez-Beggs'], state='readonly', width=17)
        pb_combo.pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_frame, text="Oil FVF (Bo):").pack(anchor=tk.W)
        self.bo_method_var = tk.StringVar(value='Standing')
        bo_combo = ttk.Combobox(left_frame, textvariable=self.bo_method_var, 
                               values=['Standing', 'Vazquez-Beggs'], state='readonly', width=17)
        bo_combo.pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_frame, text="Oil Viscosity (μ):").pack(anchor=tk.W)
        self.mu_method_var = tk.StringVar(value='Beggs-Robinson')
        mu_combo = ttk.Combobox(left_frame, textvariable=self.mu_method_var, 
                               values=['Beal', 'Beggs-Robinson'], state='readonly', width=17)
        mu_combo.pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left_frame, text="Z-Factor (Z):").pack(anchor=tk.W)
        self.z_method_var = tk.StringVar(value='Hall-Yarborough')
        z_combo = ttk.Combobox(left_frame, textvariable=self.z_method_var, 
                              values=['Hall-Yarborough', 'Beggs-Brill'], state='readonly', width=17)
        z_combo.pack(anchor=tk.W, pady=(0, 20))
        
        # Buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Calculate", command=self.calculate).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(button_frame, text="Clear", command=self.clear_inputs).pack(fill=tk.X)
        
        # Right panel - Results
        right_frame = ttk.LabelFrame(main_frame, text="Calculated Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Results text area
        self.result_text = tk.Text(right_frame, height=40, width=65, font=("Courier", 9), wrap=tk.WORD)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.result_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        # Initial calculation
        self.calculate()
    
    def update_units(self):
        """Update labels based on selected unit system"""
        if self.unit_var.get() == 'imperial':
            self.p_label.config(text="Pressure (psi):")
            self.t_label.config(text="Temperature (°F):")
        else:
            self.p_label.config(text="Pressure (bar):")
            self.t_label.config(text="Temperature (°C):")
    
    def calculate(self):
        try:
            # Create fluid object
            fluid = ReservoirFluidDualUnit(
                api_gravity=self.api_var.get(),
                gor_scfstb=self.gor_var.get(),
                gas_sg=self.gas_sg_var.get(),
                p_res_psi=self.p_var.get(),
                t_res_f=self.t_var.get(),
                mu_w_cp=self.mu_w_var.get(),
                bw=self.bw_var.get(),
                cw_1psi=self.cw_var.get(),
                units=self.unit_var.get()
            )
            
            # Set selected correlations
            fluid.set_correlation(
                pb=self.pb_method_var.get(),
                bo=self.bo_method_var.get(),
                mu=self.mu_method_var.get(),
                z=self.z_method_var.get()
            )
            
            # Calculate properties
            bubble_point = fluid.bubble_point()
            bo = fluid.oil_fvf_bo()
            mu_o = fluid.oil_viscosity_cp()
            z = fluid.z_factor()
            bg = fluid.gas_fvf_bg()
            rho, rho_unit = fluid.oil_density()
            
            # Get unit labels
            p_unit = "bar" if fluid.units == 'metric' else "psi"
            t_unit = "°C" if fluid.units == 'metric' else "°F"
            
            # Display results
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            
            results = f"""
{'='*60}
FLUID PROPERTIES ANALYSIS
{'='*60}

INPUT PARAMETERS:
  Unit System: {fluid.units.upper()}
  API Gravity: {fluid.api:.2f} °API
  Gas-Oil Ratio: {fluid.gor:.0f} scf/stb
  Gas Specific Gravity: {fluid.gas_sg:.3f}
  Pressure: {self.p_var.get():.1f} {p_unit}
  Temperature: {self.t_var.get():.1f} {t_unit}

WATER PROPERTIES:
  Water Viscosity: {self.mu_w_var.get():.2f} cp
  Water FVF (Bw): {self.bw_var.get():.4f}
  Water Compressibility: {self.cw_var.get():.2e} 1/{p_unit}

SELECTED CORRELATIONS:
  Bubble Point (Pb): {fluid.pb_method}
  Oil FVF (Bo): {fluid.bo_method}
  Oil Viscosity (μ): {fluid.mu_method}
  Z-Factor: {fluid.z_method}

{'='*60}
CALCULATED RESULTS:
{'='*60}

OIL PROPERTIES:
  Bubble Point Pressure: {bubble_point:.2f} {p_unit}
  Oil Formation Volume Factor (Bo): {bo:.6f} rb/stb
  Oil Viscosity (μo): {mu_o:.4f} cp
  Oil Density: {rho:.2f} {rho_unit}

GAS PROPERTIES:
  Z-Factor: {z:.4f}
  Gas Formation Volume Factor (Bg): {bg:.6f} rb/scf

{'='*60}

Notes:
  • All calculations performed in Imperial units internally
  • Results converted to selected unit system for display
  • Verify correlation selection for your fluid type
  • Bo is typically 1.0-2.0 for undersaturated oil
  • μo values depend on API gravity and temperature
  
{'='*60}
            """
            
            self.result_text.insert(1.0, results)
            self.result_text.config(state=tk.DISABLED)
            
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input values:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Calculation Error", f"Error during calculation:\n{str(e)}")
    
    def clear_inputs(self):
        """Reset all inputs to default values"""
        self.api_var.set(35)
        self.gor_var.set(500)
        self.gas_sg_var.set(0.65)
        self.p_var.set(4000)
        self.t_var.set(200)
        self.mu_w_var.set(0.5)
        self.bw_var.set(1.02)
        self.cw_var.set(3e-6)
        self.unit_var.set('imperial')
        self.pb_method_var.set('Standing')
        self.bo_method_var.set('Standing')
        self.mu_method_var.set('Beggs-Robinson')
        self.z_method_var.set('Hall-Yarborough')
        self.calculate()

if __name__ == "__main__":
    root = tk.Tk()
    app = FluidPropertiesGUI(root)
    root.mainloop()
