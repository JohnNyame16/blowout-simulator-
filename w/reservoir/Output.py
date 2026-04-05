import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import importlib.util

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

class ReservoirOutputTab:
    def __init__(self, reservoir_sim):
        """
        Output visualization dashboard for reservoir module.
        Integrates all your modules: geometry, rock, fluid, well, IPR, boundaries.
        """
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

        Pwf_blowout = 1500 # psi - blowout BHP
        Pwf_kill = 2500 # psi - kill phase target

        for t in self.time_days:
            # Blowout phase (first 30 days)
            if t < 30:
                Pwf = Pwf_blowout
            else:
                Pwf = Pwf_kill # Kill phase

            # IPR with boundary conditions
            boundary_ipr = BoundaryIPR(self.sim.ipr, self.sim.boundary)
            rate = boundary_ipr.transient_inflow(Pwf, t, self.sim.geometry.re_ft)
            self.rate_history.append(rate)

            # BHP tracking
            self.bhp_history.append(Pwf)

            # Pressure profile at radius points
            r_points = np.logspace(np.log10(0.33), np.log10(self.sim.geometry.re_ft), 10)
            profile = [self.sim.ipr.Pr - (self.sim.ipr.Pr - Pwf) * np.log(r/self.sim.geometry.rw)/np.log(self.sim.geometry.re_ft/self.sim.geometry.rw) for r in r_points]
            self.pressure_profiles.append(list(profile))

    def plot_output_tab(self):
        """Generate complete 2x2 dashboard"""
        fig = plt.figure(figsize=(15, 12))

        # 1. BHP vs Time
        ax1 = plt.subplot(2, 2, 1)
        ax1.plot(self.time_days, self.bhp_history, 'b-', linewidth=2, label='BHP')
        ax1.axvline(x=30, color='r', linestyle='--', alpha=0.7, label='Kill Start')
        ax1.set_xlabel('Time (days)')
        ax1.set_ylabel('BHP (psi)')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_title('Bottomhole Pressure vs Time')

        # 2. Flow Rate vs Time
        ax2 = plt.subplot(2, 2, 2)
        ax2.plot(self.time_days, self.rate_history, 'g-', linewidth=2)
        ax2.axvline(x=30, color='r', linestyle='--', alpha=0.7, label='Kill Phase')
        ax2.set_xlabel('Time (days)')
        ax2.set_ylabel('Oil Rate (bopd)')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.set_title('Flow Rate vs Time')

        # 3. IPR Curve (current state)
        ax3 = plt.subplot(2, 2, 3)
        boundary_ipr = BoundaryIPR(self.sim.ipr, self.sim.boundary)
        Pwf_range = np.linspace(0, self.sim.ipr.Pr, 100)
        q_range = [boundary_ipr.transient_inflow(pwf, self.time_days[-1], self.sim.geometry.re_ft) for pwf in Pwf_range]
        ax3.plot(q_range, Pwf_range, 'r-', linewidth=3, label=f'IPR t={self.time_days[-1]:.0f}d')
        ax3.plot(self.rate_history[-1], self.bhp_history[-1], 'ko', markersize=10, label='Operating Point')
        ax3.set_xlabel('Oil Rate (bopd)')
        ax3.set_ylabel('Pwf (psi)')
        ax3.grid(True, alpha=0.3)
        ax3.legend()
        ax3.set_title('IPR Curve')

        # 4. Pressure Profile (current time)
        ax4 = plt.subplot(2, 2, 4)
        r_points = np.logspace(np.log10(0.33), np.log10(self.sim.geometry.re_ft), 50)
        profile = [self.sim.ipr.Pr - (self.sim.ipr.Pr - self.bhp_history[-1]) * np.log(r/self.sim.geometry.rw)/np.log(self.sim.geometry.re_ft/self.sim.geometry.rw) for r in r_points]
        ax4.semilogx(r_points, profile, 'm-', linewidth=2, label=f't={self.time_days[-1]:.0f}d')
        ax4.axvline(x=self.sim.geometry.rw, color='k', linestyle='--', alpha=0.5, label='Wellbore')
        ax4.axvline(x=self.sim.geometry.re_ft, color='g', linestyle='--', alpha=0.5, label='Drainage Radius')
        ax4.set_xlabel('Radius (ft)')
        ax4.set_ylabel('Pressure (psi)')
        ax4.grid(True, alpha=0.3)
        ax4.legend()
        ax4.set_title('Radial Pressure Profile')

        plt.tight_layout()
        plt.suptitle('Reservoir Module Output Dashboard', fontsize=16, y=0.98)
        plt.show()

# FULL INTEGRATED SIMULATOR CLASS
class CompleteReservoirSimulator:
    def __init__(self):
        # Initialize all your modules
        self.geometry = ReservoirGeometry(wellbore_radius_ft=0.328, drainage_radius_ft=7500, net_pay_ft=150)
        self.rock = ReservoirRock(k_md=50, phi=0.18, Sw=0.25)
        self.fluid = ReservoirFluidDualUnit(api_gravity=28, gor_scfstb=800, p_res_psi=5500, t_res_f=185, units='imperial')
        self.well = WellParameters(skin_factor=3, perf_interval_ft=120, perf_density_spf=12, completion_type='perforated', units='imperial')
        self.ipr = IPRModelSelector(Pr_psi=5500, Pb_psi=3200, J_bopd_psi=0.8, units='imperial')
        self.ipr.set_model('composite')
        self.boundary = ReservoirBoundaryConditions(boundary_type='infinite_acting', p_res_psi=5500, units='imperial')

        # Link modules
        self.boundary_ipr = BoundaryIPR(self.ipr, self.boundary)

    def run_full_simulation(self):
        """Run complete simulation with output"""
        print("Running reservoir simulation...")
        self.output = ReservoirOutputTab(self)
        self.output.run_simulation(duration_days=90, dt_days=1)
        self.output.plot_output_tab()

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

# RUN IT ALL
if __name__ == "__main__":
    sim = CompleteReservoirSimulator()
    sim.run_full_simulation()