import numpy as np

class IPRModelSelector:
    def __init__(self, Pr_psi=4000, Pb_psi=2500, J_bopd_psi=0.5, units='imperial'):
        """
        IPR model selector: Linear, Vogel, or Composite (Linear+Vogel).
        - Pr_psi: Reservoir pressure
        - Pb_psi: Bubble point pressure
        - J_bopd_psi: Productivity index ABOVE bubble point (linear portion)
        - units: 'imperial' or 'metric'
        """
        self.Pr = Pr_psi
        self.Pb = Pb_psi
        self.J = J_bopd_psi # PI for Pwf > Pb
        self.units = units
        self.ipr_model = 'composite' # 'linear', 'vogel', 'composite'

    def set_model(self, model_type):
        """Select IPR model: 'linear', 'vogel', 'composite'"""
        valid = ['linear', 'vogel', 'composite']
        if model_type.lower() in valid:
            self.ipr_model = model_type.lower()

    def calculate_qmax(self):
        """Calculate theoretical max rate for Vogel/Composite (at Pwf=0)"""
        # From linear PI at bubble point: J = q_b / (Pr - Pb)
        q_b = self.J * (self.Pr - self.Pb)
        # Vogel qmax from boundary condition q_b = 0.8 * qmax at Pwf=Pb
        qmax = q_b / 0.8
        return qmax

    def ipr_linear(self, Pwf):
        """Linear IPR: q = J * (Pr - Pwf) - single phase only"""
        return self.J * (self.Pr - Pwf)

    def ipr_vogel(self, Pwf):
        """Vogel IPR: q = qmax * [1 - 0.2*(Pwf/Pr)^2 - 0.8*(Pwf/Pr)^2]"""
        qmax = self.calculate_qmax()
        Pwf_norm = Pwf / self.Pr
        return qmax * (1 - 0.2 * Pwf_norm**2 - 0.8 * Pwf_norm**2)

    def ipr_composite(self, Pwf):
        """Composite IPR: Linear above Pb, Vogel below Pb"""
        if Pwf >= self.Pb:
            return self.ipr_linear(Pwf) # Single phase
        else:
            return self.ipr_vogel(Pwf) # Two phase

    def inflow_rate(self, Pwf):
        """Main IPR calculation - selects model automatically"""
        if self.ipr_model == 'linear':
            return self.ipr_linear(Pwf)
        elif self.ipr_model == 'vogel':
            return self.ipr_vogel(Pwf)
        else: # composite
            return self.ipr_composite(Pwf)

    def ipr_curve(self, Pwf_range=None):
        """Generate full IPR curve"""
        if Pwf_range is None:
            Pwf_range = np.linspace(0, self.Pr, 50)
        rates = np.array([self.inflow_rate(pwf) for pwf in Pwf_range])
        return Pwf_range, rates

# INTEGRATION with your reservoir modules
class FullReservoirIPR:
    def __init__(self):
        self.geometry = None
        self.rock = None
        self.fluid = None
        self.well = None
        self.ipr = None

    def calculate_base_PI(self):
        """Link to Darcy physics for J calculation"""
        # Simplified from your geometry/rock: J = 0.0035 * kh / (mu * ln(re/rw))
        kh = self.rock.k_md * self.geometry.h if self.rock and self.geometry else 5000
        mu = self.fluid.mu_o if self.fluid else 1.5
        ln_term = np.log(self.geometry.re / self.geometry.rw) if self.geometry else 7
        J = 0.0035 * kh * self.well.perf_efficiency() / (mu * ln_term)
        return J

    def setup_ipr(self, model='composite'):
        """Full physics → IPR setup"""
        self.ipr = IPRModelSelector(
            Pr_psi=self.fluid.p_psi,
            Pb_psi=self.fluid.bubble_point(),
            J_bopd_psi=self.calculate_base_PI()
        )
        self.ipr.set_model(model)

# Example usage + plots
import matplotlib.pyplot as plt

# Typical blowout well
ipr = IPRModelSelector(Pr_psi=5500, Pb_psi=3200, J_bopd_psi=0.8)

# Test all models
Pwf_test = [4000, 2500, 1000] # above, near, below Pb
models = ['linear', 'vogel', 'composite']

print("IPR Comparison at Pwf:")
print("-" * 50)
for pwf in Pwf_test:
    print(f"Pwf={pwf} psi: ", end="")
    for model in models:
        ipr.set_model(model)
        q = ipr.inflow_rate(pwf)
        print(f"{model}: {q:6.0f} bopd", end=" | ")
    print()

# Full IPR curves
fig, ax = plt.subplots(figsize=(10, 6))
Pwf_range = np.linspace(0, 5500, 100)

for model in models:
    ipr.set_model(model)
    Pwf, q = ipr.ipr_curve(Pwf_range)
    label = f'{model.upper()} IPR'
    ax.plot(q, Pwf, 'o-', label=label, linewidth=2, markersize=3)

ax.set_xlabel('Oil Rate (STB/d)'); ax.set_ylabel('Pwf (psi)')
ax.grid(True, alpha=0.3); ax.legend(); ax.set_title('IPR Model Comparison')
plt.tight_layout(); plt.show()

# INTEGRATED EXAMPLE
print("\n=== FULL MODULE INTEGRATION ===")
sim = FullReservoirIPR()
# ... set geometry/rock/fluid/well from previous modules ...
# sim.setup_ipr('composite')
# rate = sim.ipr.inflow_rate(Pwf=2000)

