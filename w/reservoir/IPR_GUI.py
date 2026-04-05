import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from IPR import IPRModelSelector, FullReservoirIPR

# Color Scheme
DARK_BG = "#1a1a2e"
PANEL_BG = "#16213e"
ACCENT = "#0f3460"
HIGHLIGHT = "#e94560"
TEXT_FG = "#e0e0e0"
ENTRY_BG = "#0d2137"
BUTTON_BG = "#0f3460"
PLOT_BG = "#0d1b2a"

class IPRGui:
    def __init__(self, root):
        self.root = root
        self.root.title("IPR Model Calculator")
        self.root.geometry("1400x900")
        self.root.configure(bg=DARK_BG)
        
        # Main container
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Controls
        self.control_frame = ttk.Frame(main_frame)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10), width=350)
        
        # Right panel - Plotting
        self.plot_frame = ttk.Frame(main_frame)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Initialize controls
        self.setup_controls()
        
        # Initialize plot area
        self.setup_plot_area()
        
        # Create IPR model
        self.ipr = IPRModelSelector()
        
        # Draw initial plot
        self.update_plot()
    
    def setup_controls(self):
        """Setup control panel with input fields"""
        # Title
        title_lbl = tk.Label(self.control_frame, text="IPR Model Parameters", 
                            bg=PANEL_BG, fg=HIGHLIGHT, font=("Arial", 12, "bold"),
                            pady=10)
        title_lbl.pack(fill=tk.X)
        
        # Create scrollable frame
        canvas = tk.Canvas(self.control_frame, bg=PANEL_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.control_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, width=330)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Reservoir Pressure
        self.make_labeled_entry(scrollable_frame, "Reservoir Pressure (psi):", 
                               "Pr_psi", 4000, 0)
        
        # Bubble Point Pressure
        self.make_labeled_entry(scrollable_frame, "Bubble Point Pressure (psi):", 
                               "Pb_psi", 2500, 1)
        
        # Productivity Index
        self.make_labeled_entry(scrollable_frame, "Productivity Index (bopd/psi):", 
                               "J_bopd_psi", 0.5, 2)
        
        # Model Selection
        tk.Label(scrollable_frame, text="IPR Model Type:", bg=PANEL_BG, 
                fg=TEXT_FG, font=("Arial", 10, "bold")).grid(row=3, column=0, sticky="w", pady=(15, 5))
        
        self.model_var = tk.StringVar(value="composite")
        model_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        model_frame.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 15))
        
        for model in ["linear", "vogel", "composite"]:
            ttk.Radiobutton(model_frame, text=model.capitalize(), variable=self.model_var, 
                          value=model, command=self.on_model_change).pack(anchor=tk.W, padx=5)
        
        # Pwf Range for Calculation
        tk.Label(scrollable_frame, text="Pwf Range (psi):", bg=PANEL_BG, 
                fg=TEXT_FG, font=("Arial", 10, "bold")).grid(row=5, column=0, sticky="w", pady=(10, 5))
        
        frame_pwf = tk.Frame(scrollable_frame, bg=PANEL_BG)
        frame_pwf.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        
        tk.Label(frame_pwf, text="Min:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT, padx=(0, 5))
        self.pwf_min_var = tk.DoubleVar(value=0)
        ttk.Entry(frame_pwf, textvariable=self.pwf_min_var, width=10).pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_pwf, text="Max:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT, padx=(10, 5))
        self.pwf_max_var = tk.DoubleVar(value=4000)
        ttk.Entry(frame_pwf, textvariable=self.pwf_max_var, width=10).pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_pwf, text="Points:", bg=PANEL_BG, fg=TEXT_FG).pack(side=tk.LEFT, padx=(10, 5))
        self.pwf_points_var = tk.IntVar(value=100)
        ttk.Entry(frame_pwf, textvariable=self.pwf_points_var, width=10).pack(side=tk.LEFT, padx=5)
        
        # Test Point Calculation
        tk.Label(scrollable_frame, text="Test Point (Pwf):", bg=PANEL_BG, 
                fg=TEXT_FG, font=("Arial", 10, "bold")).grid(row=7, column=0, sticky="w", pady=(10, 5))
        
        self.test_pwf_var = tk.DoubleVar(value=2000)
        test_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        test_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        
        ttk.Entry(test_frame, textvariable=self.test_pwf_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(test_frame, text="Calculate Rate", command=self.calculate_test_point).pack(side=tk.LEFT, padx=5)
        
        # Results Display
        tk.Label(scrollable_frame, text="Test Point Result:", bg=PANEL_BG, 
                fg=TEXT_FG, font=("Arial", 10, "bold")).grid(row=9, column=0, sticky="w", pady=(10, 5))
        
        self.result_text = tk.Text(scrollable_frame, height=6, width=30, 
                                   bg=ENTRY_BG, fg=HIGHLIGHT, font=("Courier", 9))
        self.result_text.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=PANEL_BG)
        button_frame.grid(row=11, column=0, columnspan=2, sticky="ew", pady=10)
        
        ttk.Button(button_frame, text="Update Plot", command=self.update_plot).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Export Data", command=self.export_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Reset", command=self.reset_values).pack(side=tk.LEFT, padx=5)
        
        # Pack scrollable area
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Store entry variables for easy access
        self.entries = {}
    
    def make_labeled_entry(self, parent, label, var_name, default, row):
        """Create labeled entry field"""
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_FG).grid(
            row=row, column=0, sticky="w", pady=5)
        
        var = tk.DoubleVar(value=default)
        entry = ttk.Entry(parent, textvariable=var, width=20)
        entry.grid(row=row, column=1, sticky="ew", padx=(5, 0), pady=5)
        
        self.entries[var_name] = var
        return var, entry
    
    def setup_plot_area(self):
        """Setup matplotlib plot area"""
        self.fig = Figure(figsize=(10, 8), dpi=100, facecolor=PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def on_model_change(self):
        """Handle model selection change"""
        self.ipr.set_model(self.model_var.get())
        self.update_plot()
    
    def update_plot(self):
        """Update IPR curve plot"""
        try:
            # Get parameters
            Pr = self.entries["Pr_psi"].get()
            Pb = self.entries["Pb_psi"].get()
            J = self.entries["J_bopd_psi"].get()
            
            # Update IPR model
            self.ipr = IPRModelSelector(Pr_psi=Pr, Pb_psi=Pb, J_bopd_psi=J)
            self.ipr.set_model(self.model_var.get())
            
            # Generate Pwf range
            pwf_min = self.pwf_min_var.get()
            pwf_max = self.pwf_max_var.get()
            pwf_points = self.pwf_points_var.get()
            
            Pwf_range = np.linspace(pwf_min, pwf_max, pwf_points)
            
            # Calculate rates for all models
            rates_linear = [IPRModelSelector(Pr, Pb, J).ipr_linear(pwf) for pwf in Pwf_range]
            rates_vogel = [IPRModelSelector(Pr, Pb, J).ipr_vogel(pwf) for pwf in Pwf_range]
            rates_composite = [self.ipr.inflow_rate(pwf) for pwf in Pwf_range]
            
            # Plot
            self.fig.clear()
            ax = self.fig.add_subplot(111, facecolor=PLOT_BG)
            
            ax.plot(rates_linear, Pwf_range, 'b--', linewidth=2, label='Linear', alpha=0.7)
            ax.plot(rates_vogel, Pwf_range, 'g--', linewidth=2, label='Vogel', alpha=0.7)
            ax.plot(rates_composite, Pwf_range, 'r-', linewidth=3, 
                   label=f'{self.model_var.get().upper()} (Active)')
            
            # Test point
            test_pwf = self.test_pwf_var.get()
            test_rate = self.ipr.inflow_rate(test_pwf)
            ax.plot(test_rate, test_pwf, 'o', markersize=12, color=HIGHLIGHT, 
                   label=f'Test Point (Pwf={test_pwf})')
            
            ax.set_xlabel('Oil Rate (bopd)', fontsize=11, color=TEXT_FG)
            ax.set_ylabel('Pwf (psi)', fontsize=11, color=TEXT_FG)
            ax.set_title('IPR Curves - All Models', fontsize=13, color=TEXT_FG, 
                        fontweight='bold')
            ax.grid(True, alpha=0.3, color='gray')
            ax.legend(fontsize=9, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG,
                     labelcolor=TEXT_FG)
            
            # Set colors
            ax.spines['bottom'].set_color(TEXT_FG)
            ax.spines['left'].set_color(TEXT_FG)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.tick_params(colors=TEXT_FG)
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("Error", f"Plot update failed: {str(e)}")
    
    def calculate_test_point(self):
        """Calculate rate at test point"""
        try:
            test_pwf = self.test_pwf_var.get()
            test_rate = self.ipr.inflow_rate(test_pwf)
            
            # Calculate additional properties
            qmax = self.ipr.calculate_qmax()
            
            result = f"""
Test Point Results
{'='*30}
Pwf: {test_pwf:.2f} psi
Rate: {test_rate:.2f} bopd

Model: {self.ipr.ipr_model.upper()}
Pr: {self.ipr.Pr:.2f} psi
Pb: {self.ipr.Pb:.2f} psi
J: {self.ipr.J:.4f} bopd/psi

Theoretical Qmax: {qmax:.2f} bopd
Rate/Qmax: {test_rate/qmax*100:.1f}%
            """
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, result)
            self.result_text.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Calculation failed: {str(e)}")
    
    def export_data(self):
        """Export IPR data to CSV"""
        try:
            pwf_min = self.pwf_min_var.get()
            pwf_max = self.pwf_max_var.get()
            pwf_points = self.pwf_points_var.get()
            
            Pwf_range = np.linspace(pwf_min, pwf_max, pwf_points)
            
            # Prepare data
            data = []
            data.append("Pwf (psi),Linear Rate (bopd),Vogel Rate (bopd),Composite Rate (bopd)")
            
            for pwf in Pwf_range:
                q_linear = self.ipr.ipr_linear(pwf)
                q_vogel = self.ipr.ipr_vogel(pwf)
                q_composite = self.ipr.inflow_rate(pwf)
                data.append(f"{pwf:.2f},{q_linear:.2f},{q_vogel:.2f},{q_composite:.2f}")
            
            # Save to file
            filename = "ipr_data.csv"
            with open(filename, 'w') as f:
                f.write('\n'.join(data))
            
            messagebox.showinfo("Success", f"Data exported to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def reset_values(self):
        """Reset all values to defaults"""
        self.entries["Pr_psi"].set(4000)
        self.entries["Pb_psi"].set(2500)
        self.entries["J_bopd_psi"].set(0.5)
        self.model_var.set("composite")
        self.pwf_min_var.set(0)
        self.pwf_max_var.set(4000)
        self.pwf_points_var.set(100)
        self.test_pwf_var.set(2000)
        self.update_plot()
        messagebox.showinfo("Reset", "All values reset to defaults")


class IPRComparisonGui:
    """Advanced GUI for comparing multiple IPR scenarios"""
    def __init__(self, root):
        self.root = root
        self.root.title("IPR Scenario Comparison")
        self.root.geometry("1600x1000")
        self.root.configure(bg=DARK_BG)
        
        self.scenarios = {}
        self.colors = ['#e94560', '#00d4ff', '#00ff88', '#ffaa00', '#ff00ff']
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup comparison UI"""
        # Control panel
        control_frame = ttk.LabelFrame(self.root, text="Scenario Manager", padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(control_frame, text="Add Scenario", command=self.add_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Remove Scenario", command=self.remove_scenario).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Compare All", command=self.compare_scenarios).pack(side=tk.LEFT, padx=5)
        
        # Scenario listbox
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="Scenarios:").pack(anchor=tk.W)
        self.scenario_list = tk.Listbox(frame, height=8, bg=ENTRY_BG, fg=TEXT_FG)
        self.scenario_list.pack(fill=tk.BOTH, expand=True)
        
        # Plot area
        self.fig = Figure(figsize=(12, 8), dpi=100, facecolor=PLOT_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def add_scenario(self):
        """Add new scenario"""
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Add IPR Scenario")
        dialog.geometry("300x250")
        dialog.configure(bg=PANEL_BG)
        
        ttk.Label(dialog, text="Scenario Name:").pack(pady=5)
        name_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=name_var, width=30).pack(pady=5)
        
        ttk.Label(dialog, text="Reservoir Pressure (psi):").pack(pady=5)
        pr_var = tk.DoubleVar(value=4000)
        ttk.Entry(dialog, textvariable=pr_var).pack(pady=5)
        
        ttk.Label(dialog, text="Bubble Point (psi):").pack(pady=5)
        pb_var = tk.DoubleVar(value=2500)
        ttk.Entry(dialog, textvariable=pb_var).pack(pady=5)
        
        ttk.Label(dialog, text="Productivity Index (bopd/psi):").pack(pady=5)
        j_var = tk.DoubleVar(value=0.5)
        ttk.Entry(dialog, textvariable=j_var).pack(pady=5)
        
        def save_scenario():
            name = name_var.get()
            if name:
                self.scenarios[name] = {
                    'Pr': pr_var.get(),
                    'Pb': pb_var.get(),
                    'J': j_var.get()
                }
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
        """Plot all scenarios on one chart"""
        if not self.scenarios:
            messagebox.showwarning("Warning", "No scenarios to compare")
            return
        
        self.fig.clear()
        ax = self.fig.add_subplot(111, facecolor=PLOT_BG)
        
        Pwf = np.linspace(0, 6000, 100)
        
        for idx, (name, params) in enumerate(self.scenarios.items()):
            ipr = IPRModelSelector(params['Pr'], params['Pb'], params['J'])
            ipr.set_model('composite')
            rates = [ipr.inflow_rate(pwf) for pwf in Pwf]
            
            color = self.colors[idx % len(self.colors)]
            ax.plot(rates, Pwf, linewidth=2.5, label=name, color=color)
        
        ax.set_xlabel('Oil Rate (bopd)', fontsize=11, color=TEXT_FG)
        ax.set_ylabel('Pwf (psi)', fontsize=11, color=TEXT_FG)
        ax.set_title('IPR Scenario Comparison', fontsize=13, color=TEXT_FG, fontweight='bold')
        ax.grid(True, alpha=0.3, color='gray')
        ax.legend(fontsize=10, loc='best', facecolor=PANEL_BG, edgecolor=TEXT_FG, labelcolor=TEXT_FG)
        
        ax.spines['bottom'].set_color(TEXT_FG)
        ax.spines['left'].set_color(TEXT_FG)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(colors=TEXT_FG)
        
        self.fig.tight_layout()
        self.canvas.draw()


# Main Application
def main():
    root = tk.Tk()
    
    # Create notebook for tabs
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    # Tab 1: IPR Calculator
    frame1 = ttk.Frame(notebook)
    notebook.add(frame1, text="IPR Calculator")
    gui1 = IPRGui(frame1)
    
    # Tab 2: Scenario Comparison
    frame2 = ttk.Frame(notebook)
    notebook.add(frame2, text="Scenario Comparison")
    gui2 = IPRComparisonGui(frame2)
    
    root.mainloop()


if __name__ == "__main__":
    main()
