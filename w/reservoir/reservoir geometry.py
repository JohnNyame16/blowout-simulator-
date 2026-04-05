import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve

# Reservoir geometry module for blowout simulator
class ReservoirGeometry:
    def __init__(self, wellbore_radius_ft=0.25, drainage_radius_ft=5000,
                 net_pay_ft=100, drainage_area_acres=160, deviation_deg=0):
        """
        Initialize reservoir parameters with typical blowout simulator ranges.

        Parameters:
        - wellbore_radius_ft: 0.1 to 0.5 ft
        - drainage_radius_ft: 500 to 10000 ft
        - net_pay_ft: Net pay thickness (ft)
        - drainage_area_acres: Drainage area (acres)
        - deviation_deg: Wellbore deviation (degrees)
        """
        self.rw_ft = np.clip(wellbore_radius_ft, 0.1, 0.5) # ft
        self.re_ft = np.clip(drainage_radius_ft, 500, 10000) # ft
        self.h_ft = net_pay_ft # ft
        self.drainage_acres = drainage_area_acres
        self.deviation = np.radians(np.clip(deviation_deg, 0, 90)) # radians

        # Conversions
        self.acre_to_ft2 = 43560
        self.ft3_to_bbl = 1/5.6146

    def peaceman_index(self, k_md=100, phi=0.2, mu_cp=1, ct_1psi=0.0001):
        """Peaceman productivity index (bbl/d/psi) for pseudo-steady state"""
        k = k_md / 101325.027 * 1e15 # md to m²
        rw = self.rw_ft * 0.3048 # ft to m
        re = self.re_ft * 0.3048 # ft to m
        h = self.h_ft * 0.3048 # ft to m
        dev_factor = np.cos(self.deviation)

        # Peaceman well index (m³/s/Pa)
        WI = 0.001127 * k * h * dev_factor / (mu_cp * np.log(re/rw + 0.75))
        # Convert to bbl/d/psi
        PI = WI * 86400 * 6895 * self.ft3_to_bbl * 1000 # rough units conversion
        return PI

    def inflow_performance(self, Pr_psi=4000, Pwf_psi=3000, k_md=100):
        """IPR curve: q = PI * (Pr - Pwf)"""
        PI = self.peaceman_index(k_md=k_md)
        deltaP = Pr_psi - Pwf_psi
        q_bopd = PI * deltaP
        return q_bopd

    def drainage_radius_from_area(self):
        """Compute re from drainage area"""
        area_ft2 = self.drainage_acres * self.acre_to_ft2
        self.re_ft = np.sqrt(area_ft2 / np.pi)
        return self.re_ft

# Example usage in blowout scenario
def blowout_simulation():
    # Typical deepwater blowout reservoir
    res = ReservoirGeometry(
        wellbore_radius_ft=0.328, # 10" casing ~0.33 ft radius
        drainage_radius_ft=7500,
        net_pay_ft=150,
        drainage_area_acres=300,
        deviation_deg=25
    )

    print(f"Wellbore radius: {res.rw_ft:.2f} ft")
    print(f"Drainage radius: {res.re_ft:.0f} ft")
    print(f"Drainage area: {res.drainage_acres} acres")
    print(f"Net pay: {res.h_ft} ft")
    print(f"Deviation: {np.degrees(res.deviation):.1f}°")

    # Compute PI and blowout rate
    PI = res.peaceman_index(k_md=50)
    q_bopd = res.inflow_performance(Pr_psi=5500, Pwf_psi=2500, k_md=50)

    print(f"\nProductivity Index: {PI:.1f} bbl/d/psi")
    print(f"Blowout rate: {q_bopd:.0f} bbl/d")


# Run simulation
if __name__ == "__main__":
    blowout_simulation()

    # Sensitivity plot
    res = ReservoirGeometry()
    rw_range = np.linspace(0.1, 0.5, 10)
    PI_range = [res.peaceman_index(k_md=100) for rw in rw_range] # inch to ft

    plt.figure(figsize=(10, 6))
    plt.subplot(121)
    plt.plot(rw_range, PI_range)
    plt.xlabel('Wellbore Radius (ft)')
    plt.ylabel('PI (bbl/d/psi)')
    plt.title('PI vs Wellbore Radius')
    plt.grid(True)

    plt.subplot(122)
    re_range = np.linspace(500, 10000, 10)
    PI_re = [res.peaceman_index(k_md=100) for re in re_range]
    plt.plot(re_range, PI_re)
    plt.xlabel('Drainage Radius (ft)')
    plt.ylabel('PI (bbl/d/psi)')
    plt.title('PI vs Drainage Radius')
    plt.grid(True)
    plt.tight_layout()
    plt.show()
plt.xlabel('Drainage Radius (ft)')
plt.ylabel('PI (bbl/d/psi)')
plt.title('PI vs Drainage Radius')
plt.grid(True)
plt.tight_layout()
plt.show()

