import numpy as np

class WellParameters:
    def __init__(self, skin_factor=0, perf_interval_ft=100, perf_density_spf=12,
                 completion_type='perforated', units='imperial'):
        """
        Well parameters for reservoir module.
        - skin_factor: -5 to +40 (stimulation to damage)
        - perf_interval_ft: perforated length 1-1000 ft/m
        - perf_density_spf: 4-30 shots/ft or /m
        - completion_type: 'openhole', 'perforated', 'frac'
        - units: 'imperial' (ft,spf) or 'metric' (m,shots/m)
        """
        self.units = units
        self.skin = np.clip(skin_factor, -5, 40)

        if units == 'imperial':
            self.perf_interval = np.clip(perf_interval_ft, 1, 1000) # ft
            self.perf_density = np.clip(perf_density_spf, 4, 30) # shots/ft
        else: # metric
            self.perf_interval = np.clip(perf_interval_ft, 0.3, 300) # m
            self.perf_density = np.clip(perf_density_spf, 12, 100) # shots/m

        self.comp_type = completion_type.lower()
        valid_types = ['openhole', 'perforated', 'frac']
        if self.comp_type not in valid_types:
            self.comp_type = 'perforated'

    def skin_effect(self):
        """Skin factor impact on inflow"""
        return 1 / (np.exp(2 * np.pi * self.skin / 100)) # simplified multiplier

    def perf_efficiency(self):
        """Perforation efficiency factor"""
        if self.comp_type == 'openhole':
            return 1.0
        elif self.comp_type == 'perforated':
            density_factor = min(self.perf_density / 12, 2.5) # normalize to 12 spf
            interval_factor = min(self.perf_interval / 100, 1.5)
            return 0.85 * density_factor * interval_factor
        else: # frac
            return 1.8 # stimulated bonus

    def effective_kh(self, rock_kh):
        """Effective kh accounting for skin and completion"""
        skin_mult = self.skin_effect()
        perf_mult = self.perf_efficiency()
        return rock_kh * skin_mult * perf_mult

    def well_dict(self):
        """Summary dictionary"""
        return {
            'Skin': self.skin,
            'Perf_length': f"{self.perf_interval:.1f} {'ft' if self.units=='imperial' else 'm'}",
            'Perf_density': f"{self.perf_density:.1f} {'spf' if self.units=='imperial' else 'spm'}",
            'Completion': self.comp_type.title(),
            'Perf_efficiency': f"{self.perf_efficiency():.3f}",
            'Skin_multiplier': f"{self.skin_effect():.3f}"
        }

# Example integration with previous modules
class IntegratedReservoirModule:
    def __init__(self):
        self.geometry = None
        self.rock = None
        self.fluid = None
        self.well = None

    def set_geometry(self, rw_ft=0.25, re_ft=5000, h_ft=100, **kwargs):
        class BlowoutReservoir:
            def __init__(self, rw_ft, re_ft, h_ft):
                self.rw, self.re, self.h = rw_ft, re_ft, h_ft
                self.kh = h_ft * 50 # default k=50 md

            def darcy_inflow(self, k_eff=50, **kwargs):
                return 0.0035 * k_eff * 1000 / (1 * np.log(self.re/self.rw))

        self.geometry = BlowoutReservoir(rw_ft, re_ft, h_ft)

    def set_rock(self, k_md=50, **kwargs):
        class RockStub:
            def __init__(self, k_md):
                self.k_md = k_md

            def kh(self, h_ft):
                return self.k_md * h_ft

        self.rock = RockStub(k_md)

    def run_blowout(self):
        k_eff = self.well.effective_kh(self.rock.kh(self.geometry.h))
        rate = self.geometry.darcy_inflow(k_eff=k_eff)
        return rate

# Demo
print("=== WELL PARAMETERS ===")
well = WellParameters(skin_factor=5, perf_interval_ft=75, perf_density_spf=16,
                      completion_type='frac', units='imperial')
print(well.well_dict())

print("\n=== INTEGRATED EXAMPLE ===")
sim = IntegratedReservoirModule()
sim.set_geometry(0.328, 7500, 150)
sim.set_rock(50)
sim.well = WellParameters(skin_factor=3, perf_interval_ft=120, completion_type='perforated')
rate = sim.run_blowout()
print(f"Base rate: 25000 bbl/d → Effective rate: {rate:.0f} bbl/d")
print(f"Improvement factor: {sim.well.perf_efficiency()*sim.well.skin_effect():.2f}x")
