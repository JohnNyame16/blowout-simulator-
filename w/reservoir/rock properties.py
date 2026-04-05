import numpy as np

class ReservoirRock:
    def __init__(self, k_md=100, phi=0.2, Sw=0.3, Swc=0.25, Sor=0.25,
                 n_o=2.5, n_w=2.0, cf_1psi=3e-6):
        """
        Reservoir rock properties with specified ranges.
        - k_md: permeability 0.01-5000 md
        - phi: porosity fraction 0.05-0.4
        - Sw: current water saturation 0.15-0.6
        - Swc: connate water 0.1-0.35
        - Sor: residual oil 0.1-0.35
        - n_o: Corey oil exponent 1-5
        - n_w: Corey water exponent 1-5
        - cf_1psi: formation compressibility 1e-6 to 1e-5 /psi
        """
        self.k_md = np.clip(k_md, 0.01, 5000)
        self.phi = np.clip(phi, 0.05, 0.4)
        self.Sw = np.clip(Sw, 0.15, 0.6)
        self.Swc = np.clip(Swc, 0.1, 0.35)
        self.Sor = np.clip(Sor, 0.1, 0.35)
        self.n_o = max(1.0, n_o) # Typical 1-5 [web:21]
        self.n_w = max(1.0, n_w)
        self.cf = np.clip(cf_1psi, 1e-6, 1e-5)

    def krw_corey(self):
        """Water rel perm: Corey model"""
        Snw = (self.Sw - self.Swc) / (1 - self.Swc - self.Sor)
        return Snw ** self.n_w

    def kro_corey(self):
        """Oil rel perm: Corey model"""
        Sno = (1 - self.Sw - self.Sor) / (1 - self.Swc - self.Sor)
        return Sno ** self.n_o

    def porosity_compress(self, deltaP_psi):
        """Porosity update from compressibility"""
        return self.phi * (1 + self.cf * deltaP_psi)

    def rel_perm_dict(self):
        return {
            'krw': self.krw_corey(),
            'kro': self.kro_corey(),
            'Sw': self.Sw,
            'phi': self.phi,
            'k': self.k_md
        }