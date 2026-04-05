# units.py
from scipy.constants import atm, bar, inch, foot, gallon, pound

# === Basic unit conversion factors ===
PSI_TO_BAR = 0.0689476 # 1 psi ≈ 0.0689476 bar
PPG_TO_KGPM3 = 119.826427 # 1 ppg ≈ 119.826 kg/m³
FT_TO_M = 0.3048 # 1 ft = 0.3048 m
BBLS_TO_L = 158.9873 # 1 bbl ≈ 158.987 L
GAL_US_TO_L = 3.78541 # 1 US gallon ≈ 3.78541 L
INCH_TO_M = 0.0254 # 1 inch = 0.0254 m

# === PPG → SG (oilfield specific gravity) ===
PPG_TO_SG = 1 / 8.33 # SG = ppg / 8.33 (water ≈ 8.33 ppg)
SG_TO_PPG = 8.33 # ppg = SG × 8.33

# === Pressure gradients (oilfield) ===
PPG_TO_PSI_PER_FT = 0.052 # 1 ppg ≈ 0.052 lb/ft³ → 0.052 psi/ft
SG_TO_PSI_PER_FT = 0.433 # 1 SG ≈ 0.433 psi/ft (water)

# === Temperature ===
F_TO_C = lambda f: (f - 32.0) * 5.0 / 9.0
C_TO_F = lambda c: (c * 9.0 / 5.0) + 32.0

# === Surface area and volume (for tanks, etc.) ===
ACRE_TO_M2 = 4046.86 # 1 acre ≈ 4046.86 m²
GAL_US_TO_BBL = 1.0 / 42.0 # 42 US gal = 1 bbl

# === Pipe sizes (common casing/tubing approximations) ===
# If you need IDs/ODs in meters, convert via INCH_TO_M
N80_4_1_2_INNER_DIA_FT = 3.958 / 12.0 # 3.958 in → ft
N80_7_INNER_DIA_FT = 6.276 / 12.0 # 6.276 in → ft


# === Conversion functions ===

def convert_psi_to_bar(psi: float) -> float:
return psi * PSI_TO_BAR

def convert_ppg_to_kgpm3(ppg: float) -> float:
return ppg * PPG_TO_KGPM3

def convert_ppg_to_sg(ppg: float) -> float:
return ppg * PPG_TO_SG

def convert_sg_to_ppg(sg: float) -> float:
return sg * SG_TO_PPG

def convert_ft_to_m(ft: float) -> float:
return ft * FT_TO_M

def convert_barrels_to_l(barrels: float) -> float:
return barrels * BBLS_TO_L

def convert_gal_us_to_l(gal_us: float) -> float:
return gal_us * GAL_US_TO_L

def convert_gal_us_to_bbl(gal_us: float) -> float:
return gal_us * GAL_US_TO_BBL

def convert_ft3_to_m3(ft3: float) -> float:
return ft3 * (FT_TO_M ** 3)

def convert_bbl_per_day_to_m3_per_day(bpd: float) -> float:
return bpd * BBLS_TO_L / 1000 # to m³/d

def convert_flow_rate_bpm_to_lpm(bpm: float) -> float:
return bpm * BBLS_TO_L # bbl/min → L/min

# Example oilfield gradients (can be reused in other modules)
def ppg_to_psi_per_ft(ppg: float) -> float:
return ppg * PPG_TO_PSI_PER_FT

def sg_to_psi_per_ft(sg: float) -> float:
return sg * SG_TO_PSI_PER_FT

def celsius_to_fahrenheit(c: float) -> float:
return C_TO_F(c)

def fahrenheit_to_celsius(f: float) -> float:
return F_TO_C(f)
