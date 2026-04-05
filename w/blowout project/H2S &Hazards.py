"""
HAZARDS & GAS DISPERSION MODULE for Blowout Operations
H2S Hazards + Wind Direction + Evacuation Radius Calculator
IMPERIAL UNITS: scf/day, mph, ft
"""

import math

# H2S Thresholds (OSHA/NIOSH/Industry Standards)
H2S_THRESHOLDS = {
'immediate_danger': 100, # ppm - IDLH
'serious_hazard': 50, # ppm - 10min exposure
'danger_of_death': 20, # ppm - 20min
'prompt_evacuation': 10, # ppm - immediate evac
'permissible': 10, # ppm - 8hr TWA
'odor_threshold': 0.02 # ppm - rotten egg smell
}

# Stability Classes (Pasquill A-F, A=very unstable, F=stable)
STABILITY_SIGMA = {
'A': {'sigma_y': lambda x: 0.22*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.20*x},
'B': {'sigma_y': lambda x: 0.16*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.12*x},
'C': {'sigma_y': lambda x: 0.11*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.08*x*(1+0.0002*x)**0.5},
'D': {'sigma_y': lambda x: 0.08*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.06*x*(1+0.0015*x)**0.5},
'E': {'sigma_y': lambda x: 0.06*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.03*x*(1+0.0003*x)**1.5},
'F': {'sigma_y': lambda x: 0.04*x*(1+0.0001*x)**0.5, 'sigma_z': lambda x: 0.016*x*(1+0.0003*x)**1.5}
}

def gaussian_plume_conc(Q, u, H=10, x=100, y=0, z=2, stability='D'):
"""
Gaussian Plume Model - Ground level concentration
Q: scf/min H2S release rate
u: wind speed mph
H: release height ft
x,y,z: receptor coords ft
stability: A-F Pasquill class
Returns: ppm H2S
"""
u_fps = u * 1.467 # mph to ft/s
sigma_y = STABILITY_SIGMA[stability]['sigma_y'](x)
sigma_z = STABILITY_SIGMA[stability]['sigma_z'](x)

# Gaussian plume equation (ground reflection)
exp_y = math.exp(-(y**2)/(2*sigma_y**2))
exp_z1 = math.exp(-((z-H)**2)/(2*sigma_z**2))
exp_z2 = math.exp(-((z+H)**2)/(2*sigma_z**2))

C = (Q / (math.pi * u_fps * sigma_y * sigma_z)) * exp_y * (exp_z1 + exp_z2)

# Convert to ppm (H2S molar mass 34g/mol, air ~29g/mol, 1atm)
MW_ratio = 34/29
C_ppm = C * MW_ratio * 24.45 * 1000 / 1000 # scf to ppm correction
return C_ppm

def calculate_evac_radius(Q_h2s_scftd, wind_speed_mph, stability='D', max_conc=10):
"""
Calculate evacuation radius for given H2S rate and conditions
Q_h2s_scftd: total H2S scf/day
Returns: radius (ft) where conc <= max_conc ppm downwind
"""
Q_min = Q_h2s_scftd / 1440 # scf/min

# Binary search for radius
r_low, r_high = 50, 5000
for _ in range(50):
r_mid = (r_low + r_high) / 2
conc_downwind = gaussian_plume_conc(Q_min, wind_speed_mph, x=r_mid, stability=stability)
if conc_downwind > max_conc:
r_low = r_mid
else:
r_high = r_mid

return round(r_mid, 0)

def h2s_hazard_assessment(qg_scftd, h2s_molefrac, wind_speed_mph, wind_dir_deg, stability='D'):
"""
Complete H2S hazard assessment
qg_scftd: total gas scf/day
h2s_molefrac: H2S mole fraction (0-1)
wind_speed_mph, wind_dir_deg: met conditions
"""
Q_h2s_scftd = qg_scftd * h2s_molefrac # total H2S flow

# Evacuation distances for different thresholds
distances = {}
for threshold_name, ppm in H2S_THRESHOLDS.items():
distances[threshold_name] = calculate_evac_radius(Q_h2s_scftd, wind_speed_mph, stability, ppm)

# Wind direction impact zones
directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
wind_dir_idx = int((wind_dir_deg + 22.5) // 45) % 8
downwind_dir = directions[wind_dir_idx]
upwind_dir = directions[(wind_dir_idx + 4) % 8]

return {
'h2s_rate_scftd': Q_h2s_scftd,
'evac_radius_ft': distances,
'downwind_sector': downwind_dir,
'upwind_sector': upwind_dir,
'wind_speed_mph': wind_speed_mph,
'stability_class': stability,
'max_exposure_10min_ft': distances['serious_hazard']
}

def print_hazard_report(assessment):
"""Pretty print hazard assessment"""
print("\n" + "="*60)
print("H2S HAZARD ASSESSMENT REPORT")
print("="*60)
print(f"H2S Release Rate: {assessment['h2s_rate_scftd']:,.0f} scf/day")
print(f"Wind: {assessment['wind_speed_mph']:.1f} mph from {assessment['upwind_sector']} → {assessment['downwind_sector']}")
print(f"Atm Stability: {assessment['stability_class']}")

print("\nEVACUATION RADII (downwind centerline):")
print("-" * 40)
print(f" Odor Threshold: {assessment['evac_radius_ft']['odor_threshold']:>6,.0f} ft")
print(f" PEL (8hr): {assessment['evac_radius_ft']['permissible']:>6,.0f} ft")
print(f" IMMEDIATE EVAC: {assessment['evac_radius_ft']['prompt_evacuation']:>6,.0f} ft")
print(f" SERIOUS HAZARD: {assessment['evac_radius_ft']['serious_hazard']:>6,.0f} ft")
print(f" IDLH/DANGER: {assessment['evac_radius_ft']['immediate_danger']:>6,.0f} ft")
print(f"\nPRIMARY EVACUATION ZONE: {assessment['max_exposure_10min_ft']:,.0f} ft downwind")

# MAIN SELECTOR
def blowout_hazards(qg_scftd, h2s_frac, wind_speed_mph, wind_dir_deg=270, stability='D', hazard_type='h2s'):
"""
Unified hazards calculator

USAGE:
>>> report = blowout_hazards(1000000, 0.05, 10, 270) # 1MMscf/d, 5% H2S, 10mph W wind
>>> print_hazard_report(report)
"""
if hazard_type == 'h2s':
return h2s_hazard_assessment(qg_scftd, h2s_frac, wind_speed_mph, wind_dir_deg, stability)
else:
return {"error": "Only H2S hazards supported"}

# INTEGRATE WITH MULTIPHASE MODULE
def full_blowout_analysis(qbpd, qg_scftd, h2s_frac, d_ft, theta_deg, rho_l_ppg, wind_speed_mph, wind_dir_deg):
"""Combines multiphase flow + hazards"""
from multiphase_solutions import multiphase_solution # your previous file

# Flow analysis
HL, f_tp = multiphase_solution('beggs_brill',
qbpd=qbpd, qg_scftd=qg_scftd, d_ft=d_ft,
theta_deg=theta_deg, rho_l_ppg=rho_l_ppg, rho_g_ppg=0.08)

# Hazard analysis
hazard_report = blowout_hazards(qg_scftd, h2s_frac, wind_speed_mph, wind_dir_deg)

return {
'flow': {'HL': HL, 'f_tp': f_tp},
'hazards': hazard_report
}



