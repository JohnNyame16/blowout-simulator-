# geometry.py
from dataclasses import dataclass
from typing import Optional
from math import pi

@dataclass
class Pipe:
id: float # inner diameter, ft or m
od: float # outer diameter, ft or m
length: float # ft or m
roughness: float = 0.001 # pipe roughness factor (e.g., for friction factor)
fluid_sg: float = 1.0 # specific gravity at surface
unit_system: str = "imperial" # "imperial" or "metric"

@property
def area_ft2(self) -> float:
r = self.id / 2.0
return pi * r * r

@property
def area_m2(self) -> float:
if self.unit_system == "imperial":
return (self.id / 12.0) ** 2 * pi / 4.0 # inches → meters
else:
return (self.id / 2.0) ** 2 * pi

@property
def volume_bbl(self) -> float:
if self.unit_system == "imperial":
area_ft2 = self.area_ft2
volume_ft3 = area_ft2 * self.length
return volume_ft3 / 5.61458 # ft³ → bbl
else:
area_m2 = self.area_m2
volume_m3 = area_m2 * self.length
return volume_m3 / 0.1589873 # m³ → bbl

@property
def volume_m3(self) -> float:
if self.unit_system == "imperial":
area_ft2 = self.area_ft2
volume_ft3 = area_ft2 * self.length
return volume_ft3 * 0.0283168 # ft³ → m³
else:
area_m2 = self.area_m2
return area_m2 * self.length


@dataclass
class Annulus:
id: float # casing inner diameter, ft or m
od: float # pipe/tubing outer diameter, ft or m
length: float # ft or m
unit_system: str = "imperial" # "imperial" or "metric"

@property
def annular_area_ft2(self) -> float:
ri = self.od / 2.0
ro = self.id / 2.0
return pi * (ro ** 2 - ri ** 2)

@property
def annular_area_m2(self) -> float:
if self.unit_system == "imperial":
ri = self.od / 2.0
ro = self.id / 2.0
area_ft2 = pi * (ro ** 2 - ri ** 2)
return area_ft2 * 0.092903 # ft² → m²
else:
ri = self.od / 2.0
ro = self.id / 2.0
return pi * (ro ** 2 - ri ** 2)

@property
def annular_volume_bbl(self) -> float:
if self.unit_system == "imperial":
area_ft2 = self.annular_area_ft2
volume_ft3 = area_ft2 * self.length
return volume_ft3 / 5.61458 # ft³ → bbl
else:
area_m2 = self.annular_area_m2
volume_m3 = area_m2 * self.length
return volume_m3 / 0.1589873 # m³ → bbl

@property
def annular_volume_m3(self) -> float:
if self.unit_system == "imperial":
area_ft2 = self.annular_area_ft2
volume_ft3 = area_ft2 * self.length
return volume_ft3 * 0.0283168 # ft³ → m³
else:
area_m2 = self.annular_area_m2
return area_m2 * self.length


@dataclass
class WellGeometry:
casing: Optional[Pipe] = None
tubing: Optional[Pipe] = None
drill_pipe: Optional[Pipe] = None
annulus: Optional[Annulus] = None
tvd: float = 0.0 # true vertical depth, ft or m
md: float = 0.0 # measured depth, ft or m
unit_system: str = "imperial" # "imperial" or "metric"

def weight_in_ppg(self) -> float:
"""Approximate mud weight needed for hydrostatic pressure (for casing/tubing)."""
if self.tvd == 0:
return 0.0
if self.unit_system == "imperial":
# psi = 0.052 * ppg * TVD
return (self.tvd * 0.433) / 0.052 # approx from SG gradient
else:
return (self.tvd * 9.81 * 1000) / (100000 * 0.052) # rough metric → ppg())