import json
import os
from copy import deepcopy

class ScenarioManager:
    def __init__(self, simulator):
        """
        Scenario manager for saving/loading reservoir simulation cases.
        """
        self.simulator = simulator
        self.scenarios = {
            # DEFAULT SCENARIOS
            'deepwater_blowout': {
                'geometry': {'rw_ft': 0.328, 're_ft': 7500, 'h_ft': 150, 'area_acres': 300},
                'rock': {'k_md': 50, 'phi': 0.18, 'Sw': 0.25, 'Swc': 0.2, 'Sor': 0.3, 'n_o': 3.0, 'n_w': 2.5},
                'fluid': {'api_gravity': 28, 'gor_scfstb': 800, 'gas_sg': 0.72, 'p_res_psi': 5500, 't_res_f': 185},
                'well': {'skin_factor': 3, 'perf_interval_ft': 120, 'perf_density_spf': 12, 'completion_type': 'perforated'},
                'ipr': {'model': 'composite', 'Pr_psi': 5500, 'Pb_psi': 3200, 'J_bopd_psi': 0.8},
                'boundary': {'type': 'infinite_acting', 'p_res_psi': 5500, 'aquifer_strength': 0.0},
                'units': 'imperial'
            },
            'tight_gas': {
                'geometry': {'rw_ft': 0.25, 're_ft': 3000, 'h_ft': 80, 'area_acres': 100},
                'rock': {'k_md': 0.5, 'phi': 0.08, 'Sw': 0.4, 'Swc': 0.3, 'Sor': 0.2},
                'fluid': {'api_gravity': 45, 'gor_scfstb': 1200, 'gas_sg': 0.68, 'p_res_psi': 3500, 't_res_f': 160},
                'well': {'skin_factor': 8, 'perf_interval_ft': 60, 'perf_density_spf': 24, 'completion_type': 'frac'},
                'ipr': {'model': 'linear', 'Pr_psi': 3500, 'Pb_psi': 2000, 'J_bopd_psi': 0.3},
                'boundary': {'type': 'strong_aquifer', 'p_res_psi': 3500, 'aquifer_strength': 0.8},
                'units': 'imperial'
            },
            'heavy_oil': {
                'geometry': {'rw_ft': 0.4, 're_ft': 2000, 'h_ft': 200, 'area_acres': 50},
                'rock': {'k_md': 200, 'phi': 0.32, 'Sw': 0.35, 'Swc': 0.25, 'Sor': 0.35},
                'fluid': {'api_gravity': 18, 'gor_scfstb': 50, 'gas_sg': 0.78, 'p_res_psi': 1800, 't_res_f': 120},
                'well': {'skin_factor': 12, 'perf_interval_ft': 180, 'perf_density_spf': 8, 'completion_type': 'openhole'},
                'ipr': {'model': 'vogel', 'Pr_psi': 1800, 'Pb_psi': 1200, 'J_bopd_psi': 1.2},
                'boundary': {'type': 'gas_cap', 'p_res_psi': 1800, 'gas_cap_size': 0.3},
                'units': 'imperial'
            }
        }
        self.current_scenario_name = None

    def load_scenario(self, name):
        """Load predefined or saved scenario"""
        if name in self.scenarios:
            scenario = self.scenarios[name]
            self._apply_scenario(scenario)
            self.current_scenario_name = name
            print(f"✅ Loaded scenario: {name}")
            return True
        else:
            print(f"❌ Scenario '{name}' not found. Available: {list(self.scenarios.keys())}")
            return False

    def save_scenario(self, name):
        """Save current simulator state as new scenario"""
        scenario_data = self._extract_scenario()
        self.scenarios[name] = scenario_data
        self.current_scenario_name = name
        print(f"💾 Saved scenario: {name}")

    def list_scenarios(self):
        """List all available scenarios"""
        print("\n📋 Available Scenarios:")
        print("-" * 40)
        for name in self.scenarios:
            print(f"• {name}")
        print()

    def _apply_scenario(self, scenario):
        """Apply scenario parameters to simulator"""
        # GEOMETRY
        self.simulator.geometry.rw_ft = scenario['geometry']['rw_ft']
        self.simulator.geometry.re_ft = scenario['geometry']['re_ft']
        self.simulator.geometry.h_ft = scenario['geometry']['h_ft']
        self.simulator.geometry.area_acres = scenario['geometry']['area_acres']

        # ROCK
        self.simulator.rock.k_md = scenario['rock']['k_md']
        self.simulator.rock.phi = scenario['rock']['phi']
        self.simulator.rock.Sw = scenario['rock']['Sw']

        # FLUID
        self.simulator.fluid.api_gravity = scenario['fluid']['api_gravity']
        self.simulator.fluid.gor_scfstb = scenario['fluid']['gor_scfstb']
        self.simulator.fluid.p_psi = scenario['fluid']['p_res_psi']
        self.simulator.fluid.t_f = scenario['fluid']['t_res_f']

        # WELL
        self.simulator.well.skin_factor = scenario['well']['skin_factor']
        self.simulator.well.perf_interval_ft = scenario['well']['perf_interval_ft']
        self.simulator.well.completion_type = scenario['well']['completion_type']

        # IPR
        self.simulator.ipr.set_model(scenario['ipr']['model'])
        self.simulator.ipr.Pr = scenario['ipr']['Pr_psi']
        self.simulator.ipr.Pb = scenario['ipr']['Pb_psi']
        self.simulator.ipr.J = scenario['ipr']['J_bopd_psi']

        # BOUNDARY
        self.simulator.boundary.boundary_type = scenario['boundary']['type']
        self.simulator.boundary.p_res_psi = scenario['boundary']['p_res_psi']

        # Units
        self.simulator.fluid.units = scenario['units']

    def _extract_scenario(self):
        """Extract current simulator state"""
        return {
            'geometry': {
                'rw_ft': self.simulator.geometry.rw_ft,
                're_ft': self.simulator.geometry.re_ft,
                'h_ft': self.simulator.geometry.h_ft,
                'area_acres': getattr(self.simulator.geometry, 'area_acres', 300)
            },
            'rock': {
                'k_md': self.simulator.rock.k_md,
                'phi': self.simulator.rock.phi,
                'Sw': self.simulator.rock.Sw,
                'Swc': getattr(self.simulator.rock, 'Swc', 0.2),
                'Sor': getattr(self.simulator.rock, 'Sor', 0.3)
            },
            'fluid': {
                'api_gravity': self.simulator.fluid.api,
                'gor_scfstb': self.simulator.fluid.gor,
                'p_res_psi': self.simulator.fluid.p_psi,
                't_res_f': self.simulator.fluid.t_f
            },
            'well': {
                'skin_factor': self.simulator.well.skin,
                'perf_interval_ft': self.simulator.well.perf_interval,
                'perf_density_spf': getattr(self.simulator.well, 'perf_density', 12),
                'completion_type': self.simulator.well.comp_type
            },
            'ipr': {
                'model': self.simulator.ipr.ipr_model,
                'Pr_psi': self.simulator.ipr.Pr,
                'Pb_psi': self.simulator.ipr.Pb,
                'J_bopd_psi': self.simulator.ipr.J
            },
            'boundary': {
                'type': self.simulator.boundary.boundary_type,
                'p_res_psi': self.simulator.boundary.p_res_psi
            },
            'units': getattr(self.simulator.fluid, 'units', 'imperial')
        }

    def save_to_file(self, filename='reservoir_scenarios.json'):
        """Save all scenarios to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.scenarios, f, indent=2)
        print(f"📄 Scenarios saved to {filename}")

    def load_from_file(self, filename='reservoir_scenarios.json'):
        """Load scenarios from JSON file"""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                self.scenarios.update(json.load(f))
            print(f"📁 Loaded scenarios from {filename}")
        else:
            print(f"❌ File {filename} not found")

# ENHANCED SIMULATOR WITH SCENARIO MANAGER
class CompleteReservoirSimulatorWithScenarios(CompleteReservoirSimulator):
    def __init__(self):
        super().__init__()
        self.scenario_mgr = ScenarioManager(self)

    def load(self, scenario_name):
        """Quick load scenario"""
        return self.scenario_mgr.load_scenario(scenario_name)

    def save(self, scenario_name):
        """Quick save current state"""
        self.scenario_mgr.save_scenario(scenario_name)

    def list_scenarios(self):
        """List available scenarios"""
        self.scenario_mgr.list_scenarios()

# USAGE EXAMPLE
if __name__ == "__main__":
    # Create simulator
    sim = CompleteReservoirSimulatorWithScenarios()

    # Show available scenarios
    sim.list_scenarios()

    # Load deepwater blowout scenario
    sim.load('deepwater_blowout')

    # Run simulation
    print("\nRunning Deepwater Blowout scenario...")
    sim.run_full_simulation()

# Save custom scenario
sim.geometry.rw_ft = 0.4 # Modify
sim.save('my_custom_blowout')

# Test another scenario
sim.load('tight_gas')
print("\nNow running Tight Gas scenario...")
sim.run_full_simulation()

# Save all to file
sim.scenario_mgr.save_to_file()
