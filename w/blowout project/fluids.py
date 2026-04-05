# fluids.py
from dataclasses import dataclass
from typing import Optional, Literal
from enum import Enum

UnitSystem = Literal["imperial", "metric"]

class FluidType(str, Enum):
OIL = "oil"
GAS = "gas"
OIL_GAS = "oil_gas"
CONDENSATE = "condensate"

@dataclass
class OilPVT:
bubble_point: float # psia or bar
gas_oil_ratio: float # scf/bbl (or m³/m³)
oil_fvf: float # formation volume factor at bubble point (bbl/STB or m³/m³)
oil_viscosity_cp: float # cp (or mPa·s)
gas_specific_gravity: Optional[float] = None # 0.6–1.0
water_cut_percent: float = 0.0 # 0–100; 0 = no water
unit_system: UnitSystem = "imperial"


@dataclass
class GasPVT:
gas_specific_gravity: float # 0.6–1.0
z_factor: float = 1.0 # compressibility factor
temperature_f: Optional[float] = None # °F or °C
pressure_psia: Optional[float] = None # psia or bar
unit_system: UnitSystem = "imperial"


@dataclass
class ReservoirFluid:
fluid_type: FluidType
pvt: OilPVT
gas_pvt: Optional[GasPVT] = None
unit_system: UnitSystem = "imperial"

def oil_density_ppg(self) -> float:
"""Return oil density in ppg (or kg/m³ if metric)."""
wob = 141.5 / (141.5 + 131.5 / 0.85) # approx API → WOB lb/gal
if self.unit_system == "imperial":
return max(6.5, wob * self.pvt.oil_fvf) # min ~6.5 ppg
else:
return max(780, wob * 119.826 * self.pvt.oil_fvf) # kg/m³

def gas_density_ppg(self) -> float:
if self.gas_pvt is None:
return 0.0
sg = self.gas_pvt.gas_specific_gravity
if self.unit_system == "imperial":
return 0.0763 * sg # approx lb/ft³ → divide by ~7.48 → ppg
else:
return 1.29 * sg # kg/m³ air → gas

def mixture_gradient_psi_per_ft(self) -> float:
"""Approximate hydrostatic gradient for oil + gas mixture."""
if self.fluid_type not in (FluidType.OIL_GAS, FluidType.OIL):
return 0.1

glr = self.pvt.gas_oil_ratio
if self.unit_system == "imperial":
if self.fluid_type == FluidType.OIL_GAS:
if glr < 200:
return 0.35 # oil‑dominated
elif glr < 500:
return 0.25
else:
return 0.18 # gas‑dominated
else:
return 0.43 # pure oil gradient
else:
return self.mixture_gradient_psi_per_ft() * 0.0689476 * 3.28084 # to bar/m

def inferred_flow_regime(self) -> str:
"""Very simple flow regime estimator from GLR."""
glr = self.pvt.gas_oil_ratio
if self.unit_system == "metric":
# convert m³/m³ to equivalent scf/bbl
glr = glr * (35.3147 / 1.8405) # rough conversion

if glr < 200:
return "bubble"
elif 200 <= glr < 500:
return "slug"
elif 500 <= glr < 1000:
return "annular"
else:
return "mist"
