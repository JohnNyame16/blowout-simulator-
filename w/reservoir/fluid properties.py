import numpy as np

class ReservoirFluidDualUnit:
    def __init__(self, api_gravity=35, gor_scfstb=500, gas_sg=0.65,
                 p_res_psi=4000, t_res_f=200, mu_w_cp=0.5, bw=1.02, cw_1psi=3e-6,
                 units='imperial'):
        """
        Dual-unit fluid properties (Imperial: psi, ppg, ft | Metric: bar, l, SG)
        """
        self.api = np.clip(api_gravity, 15, 70)
        self.gor = np.clip(gor_scfstb, 50, 2000) # scf/stb (imperial only)
        self.gas_sg = np.clip(gas_sg, 0.55, 0.9) # specific gravity (unitless)
        self.units = units # 'imperial' or 'metric'

        # Set pressure/temperature in requested units
        if units == 'imperial':
            self.p_psi = p_res_psi
            self.t_f = t_res_f
            self.mu_w_cp = np.clip(mu_w_cp, 0.3, 1.0)
            self.bw_rb_stb = np.clip(bw, 1.0, 1.05)
            self.cw_1psi = np.clip(cw_1psi, 2e-6, 5e-6)
        else: # metric
            self.p_bar = p_res_psi # input as bar
            self.t_c = t_res_f # input as °C
            self.mu_w_cp = np.clip(mu_w_cp, 0.3, 1.0)
            self.bw_l_m3 = np.clip(bw, 1.0, 1.05) # dimensionless
            self.cw_1bar = np.clip(cw_1psi, 2e-6, 5e-6) / 14.5 # convert /psi to /bar

        # Correlation selectors (original defaults)
        self.pb_method = 'Standing'
        self.bo_method = 'Standing'
        self.mu_method = 'Beggs-Robinson'
        self.z_method = 'Hall-Yarborough'

    def _to_imperial(self):
        """Convert all to imperial for calculations"""
        if self.units == 'imperial':
            return self
        else:
            self.p_psi = self.p_bar * 14.5038
            self.t_f = self.t_c * 9/5 + 32
            self.cw_1psi = self.cw_1bar * 14.5038
            self.units = 'imperial'
            return self

    def _to_metric(self):
        """Convert all to metric for output"""
        if self.units == 'metric':
            return self
        else:
            self.p_bar = self.p_psi / 14.5038
            self.t_c = (self.t_f - 32) * 5/9
            self.cw_1bar = self.cw_1psi / 14.5038
            self.units = 'metric'
            return self

    # === ALL CORRELATIONS (IMPERIAL INTERNAL) ===
    def bubble_point(self):
        self._to_imperial()
        if self.pb_method == 'Standing':
            Rsb = self.gor
            T = self.t_f + 459.67
            Pb = (18.2 + 25*self.gas_sg - 0.115*self.api) * Rsb**0.83 * 10**(8.62e-5*T)
        else: # Vazquez-Beggs
            Rsb = self.gor
            api_r = self.api * 0.4343
            T_r = self.t_f + 459.67
            A = 5.94853 + 2.6635*np.log10(Rsb) - 0.186942*np.log10(api_r)
            B = 0.75809 + 0.07185*np.log10(Rsb) - 0.013579*np.log10(api_r)
            C = 0.425781 + 0.18104*np.log10(Rsb) + 0.038312*np.log10(api_r)
            Pb = 10**(A + B*np.log10(T_r) + C*(np.log10(T_r))**2)
        return Pb

    def oil_fvf_bo(self):
        self._to_imperial()
        if self.bo_method == 'Standing':
            Rsb = self.gor; T = (self.t_f + 459.67)/100; api_r = self.api/131.5 + 0.00001
            Bo = 0.972 + 0.000147*Rsb**1.175 * api_r**0.5265 * T**0.9739
        else: # Vazquez-Beggs
            Rsb = self.gor; T = self.t_f + 459.67
            C1 = -0.0196276 + 0.0663783*np.log10(self.api) + 2.265e-5*T
            C2 = 43.949 + 0.005494*(self.api-30)*T + 0.02496*T
            C3 = 0.073112 + 0.0026254*np.log10(self.api) + 1.901e-5*T
            Bo = 1 + C1*(Rsb**C2) * (10**(C3*self.api))
        return Bo

    def oil_viscosity_cp(self):
        self._to_imperial()
        if self.mu_method == 'Beal':
            T = self.t_f + 460
            mu_o = 0.592 * (10**(5.541*(self.api/100)**-0.8594)) * T**-1.1415
        else: # Beggs-Robinson
            T = self.t_f + 459.67
            mu_od = 109.4 * (self.api**-1.1516) * T**-0.9976
            mu_o = 8.62e-5 * (180*mu_od)**0.9544
        return mu_o

    def z_factor(self):
        self._to_imperial()
        T_r = (self.t_f + 459.67) / 94.4
        p_r = self.p_psi * self.gas_sg / (209.4 * 0.012)
        if self.z_method == 'Hall-Yarborough':
            alpha = 0.06125 * p_r * T_r**-3.562
            z = 0.92 # simplified
        else: # Beggs-Brill
            z = 0.99 + 0.27*p_r**1.1 * T_r**-0.45 if p_r < 2 else 0.92
        return z

    def gas_fvf_bg(self):
        self._to_imperial()
        z = self.z_factor()
        T = self.t_f + 459.67
        Bg = 0.005615 * (z * T) / self.p_psi * 5.615 # rb/scf
        return Bg

    def oil_density(self):
        self._to_imperial()
        if self.units == 'imperial':
            return 141.5 / (self.api - 131.5), 'lb/ft³' # ppg = lb/gal = lb/ft³ / 7.48
        else:
            rho_kgm3 = 141.5 / (self.api - 131.5) * 16.0185
            return rho_kgm3, 'SG' # relative to water

    def set_correlation(self, pb=None, bo=None, mu=None, z=None):
        if pb in ['Standing', 'Vazquez-Beggs']: self.pb_method = pb
        if bo in ['Standing', 'Vazquez-Beggs']: self.bo_method = bo
        if mu in ['Beal', 'Beggs-Robinson']: self.mu_method = mu
        if z in ['Hall-Yarborough', 'Beggs-Brill']: self.z_method = z

    def fluid_props_dict(self):
        self._to_metric() if self.units == 'metric' else None
        rho, rho_unit = self.oil_density()

        return {
            'API': self.api,
            f'P_{"bar" if self.units=="metric" else "psi"}': getattr(self, f'p_{"bar" if self.units=="metric" else "psi"}'),
            f'T_{"°C" if self.units=="metric" else "°F"}': getattr(self, f't_{"c" if self.units=="metric" else "f"}'),
            'GOR': self.gor,
            f'ρ_oil': f"{rho:.2f} {rho_unit}",
            'Bo': self.oil_fvf_bo(),
            f'μ_o': f"{self.oil_viscosity_cp():.3f} cp",
            f'μ_w': f"{self.mu_w_cp:.2f} cp",
            'Z': self.z_factor(),
            f'Bw': getattr(self, f'bw_{"l_m3" if self.units=="metric" else "rb_stb"}'),
            **{f'{k}_method': v for k, v in [
                ('Pb', self.pb_method), ('Bo', self.bo_method),
                ('Mu', self.mu_method), ('Z', self.z_method)]}
        }


# Examples
print("=== IMPERIAL ===")
fluid_imp = ReservoirFluidDualUnit(api_gravity=28, p_res_psi=5200, t_res_f=185, units='imperial')
print(fluid_imp.fluid_props_dict())

print("\n=== METRIC ===")
fluid_met = ReservoirFluidDualUnit(api_gravity=28, p_res_psi=358, t_res_f=85, units='metric')
print(fluid_met.fluid_props_dict())
