import numpy as np

class ReservoirBoundaryConditions:
    def __init__(self, boundary_type='infinite_acting', p_res_psi=4000,
                 aquifer_strength=0, gas_cap_size=0, units='imperial'):
        """
        Boundary conditions for reservoir module.
        - boundary_type: 'dirichlet_bhp', 'infinite_acting', 'constant_pressure', 'strong_aquifer', 'gas_cap'
        - p_res_psi: Reservoir pressure at outer boundary
        - aquifer_strength: 0-1 (0=no aquifer, 1=strong)
        - gas_cap_size: 0-1 fraction of total reservoir volume
        """
        self.boundary_type = boundary_type
        self.p_res_psi = p_res_psi
        self.aquifer_strength = np.clip(aquifer_strength, 0, 1)
        self.gas_cap_size = np.clip(gas_cap_size, 0, 1)
        self.units = units

    def boundary_pressure(self, time_days, radius_ft):
        """Calculate Pe at radius,time based on boundary condition"""
        if self.boundary_type == 'dirichlet_bhp':
            return self.p_res_psi # Constant BHP at outer boundary

        elif self.boundary_type == 'infinite_acting':
            # Large reservoir - no boundary effect (early time)
            if time_days < 365: # 1 year infinite acting
                return self.p_res_psi
            else:
                # Pseudo-steady state approaching
                return self.p_res_psi * 0.99

        elif self.boundary_type == 'constant_pressure':
            return self.p_res_psi # Aquifer support

        elif self.boundary_type == 'strong_aquifer':
            # Aquifer pressure support ramps up
            aquifer_effect = self.aquifer_strength * (1 - np.exp(-time_days/30))
            return self.p_res_psi + aquifer_effect * 500 # psi support

        elif self.boundary_type == 'gas_cap':
            # Gas cap expansion pressure support
            gc_effect = self.gas_cap_size * (1 - np.exp(-time_days/90))
            return self.p_res_psi + gc_effect * 800

    def skin_boundary(self, time_days):
        """Additional skin from boundary effects"""
        if self.boundary_type == 'infinite_acting':
            return 0
        else:
            # Boundary convergence skin
            return 2 + 3 * (1 - np.exp(-time_days/180))

    def effective_reduction_factor(self, time_days, re_ft):
        """Boundary impact on drainage radius"""
        if self.boundary_type == 'infinite_acting':
            return 1.0 # No limit
        else:
            # Boundary approaching
            boundary_time = 0.00036 * (re_ft/1000)**2 # days to boundary
            return np.exp(-time_days / boundary_time)

# INTEGRATION with IPR module
class BoundaryIPR:
    def __init__(self, ipr_model, boundary_cond):
        self.ipr = ipr_model
        self.boundary = boundary_cond

    def transient_inflow(self, Pwf_psi, time_days=1, re_ft=5000):
        """IPR adjusted for boundary conditions"""
        # Base IPR rate
        q_base = self.ipr.inflow_rate(Pwf_psi)

        # Boundary pressure adjustment
        Pe = self.boundary.boundary_pressure(time_days, re_ft)
        Pe_effect = (self.ipr.Pr - Pwf_psi) / (Pe - Pwf_psi) if Pe != Pwf_psi else 1

        # Boundary skin
        skin_b = self.boundary.skin_boundary(time_days)
        skin_effect = np.exp(-2*np.pi*skin_b/100)

        # Radius reduction
        re_factor = self.boundary.effective_reduction_factor(time_days, re_ft)

        q_boundary = q_base * Pe_effect * skin_effect * re_factor
        return max(q_boundary, 0)

    def kill_phase_rate(self, Pwf_kill_psi, time_days):
        """Kill phase - constant BHP control"""
        if self.boundary.boundary_type == 'dirichlet_bhp':
            return self.ipr.ipr_composite(Pwf_kill_psi) * 0.1 # Kill rate constrained
        else:
            return self.transient_inflow(Pwf_kill_psi, time_days)

# KILL PHASE CONTROLLER
class KillPhaseController:
    def __init__(self, target_bhp_psi=2000, max_rate_bopd=5000):
        self.target_bhp = target_bhp_psi
        self.max_rate = max_rate_bopd

    def control_rate(self, current_rate_bopd, time_days, boundary_ipr):
        """Pressure controller for kill operations"""
        if current_rate_bopd > self.max_rate:
            # Choke back to target BHP
            controlled_rate = self.max_rate * 0.8
        else:
            controlled_rate = current_rate_bopd

        return min(controlled_rate, self.max_rate)

# FULL EXAMPLE
def blowout_simulation_with_boundaries():
    # IPR setup
    ipr = IPRModelSelector(Pr_psi=5500, Pb_psi=3200, J_bopd_psi=0.8)
    ipr.set_model('composite')

    # Test different boundaries
    boundaries = {
        'Infinite Acting': ReservoirBoundaryConditions('infinite_acting'),
        'Dirichlet BHP': ReservoirBoundaryConditions('dirichlet_bhp', 4500),
        'Strong Aquifer': ReservoirBoundaryConditions('strong_aquifer', aquifer_strength=0.9),
        'Gas Cap': ReservoirBoundaryConditions('gas_cap', gas_cap_size=0.3)
    }

    Pwf = 1500 # Blowout bottomhole pressure
    times = [1, 30, 365] # days

    print("Boundary Condition Impact:")
    print("-" * 60)
    for name, bnd in boundaries.items():
        b_ipr = BoundaryIPR(ipr, bnd)
        rates = [b_ipr.transient_inflow(Pwf, t, 7500) for t in times]
        print(f"{name:15}: {rates[0]:6.0f} | {rates[1]:6.0f} | {rates[2]:6.0f} bopd")

    # Kill phase demo
    print("\nKill Phase (target BHP=2000 psi):")
    kill_ctrl = KillPhaseController(2000, 3000)
    for t in times:
        rate = boundaries['Infinite Acting'].transient_inflow(2000, t, 7500)
        controlled = kill_ctrl.control_rate(rate, t, None)
        print(f"Day {t}: {rate:6.0f} → {controlled:6.0f} bopd")

# Run simulation
blowout_simulation_with_boundaries()
