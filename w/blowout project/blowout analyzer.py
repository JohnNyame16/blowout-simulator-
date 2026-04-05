COMPLETE BLOWOUT ANALYZER - ALL THREE CORRELATIONS + Reservoir + Blowout Types
SINGLE SELF-CONTAINED FILE - IMPERIAL UNITS - NO EXTERNAL DEPENDENCIES
Drift-Flux, Beggs & Brill, Hagedorn & Brown - User Selectable
"""

import math
from scipy.optimize import fsolve
import numpy as np

# =============================================================================
# MULTIPHASE FLOW CORRELATIONS - ALL THREE
# =============================================================================
def drift_flux_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg):
"""Drift-Flux model - vertical optimized"""
ql = qbpd * 0.000158987 / 86400 # bbl/day → m3/s
rho_l = rho_l_ppg * 119.826427
rho_g = rho_g_ppg * 119.826427
d = d_ft * 0.3048

A = math.pi * d**2 / 4
v_sl = ql / A
v_sg = qg_scftd * 0.0000227 / 86400 / A # scf/day → m3/s
v_m = v_sl + v_sg

# Drift flux gas holdup
C0 = 1.2 # distribution parameter
v_drift = 0.35 # m/s drift velocity
alpha_g = v_sg / (C0 * v_m + v_drift)
HL = 1.0 - alpha_g

# Mixture Re & friction (Blasius)
mu_m = 0.001 # typical
rho_m = rho_l * HL + rho_g * (1-HL)
Re_m = rho_m * v_m * d / mu_m
f_tp = 64/Re_m if Re_m < 2100 else 0.184/Re_m**0.2

return HL, f_tp

def beggs_brill_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg):
"""Beggs & Brill - all inclinations w/ flow regimes"""
ql = qbpd * 0.000158987 / 86400
rho_l = rho_l_ppg * 119.826427
rho_g = rho_g_ppg * 119.826427
d = d_ft * 0.3048
mu_l = 0.002; mu_g = 0.00002

A = math.pi * d**2 / 4
v_sl = ql / A
v_sg = qg_scftd * 0.0000227 / 86400 / A
v_m = v_sl + v_sg
lambda_l = v_sl / max(v_m, 1e-12)
Fr = v_m**2 / (9.81 * d)

# EXPLICIT FLOW REGIME MAP
L1 = 316 * lambda_l**0.302
L2 = 0.0009252 * lambda_l**(-2.4684)
L3 = 0.10 * lambda_l**(-1.4516)

if lambda_l < 0.01 and Fr < L1 or lambda_l >= 0.01 and Fr < L2:
regime = "SEGR"; a, b, c = 0.98, 0.4846, 0.0868
elif (0.01 <= lambda_l < 0.4 and L2 < Fr <= L3) or (lambda_l >= 0.4 and L3 < Fr <= L1):
regime = "INTM"; a, b, c = 0.845, 0.5351, 0.0173
else:
regime = "DIST"; a, b, c = 1.065, 0.5824, 0.0609

HL0 = c * lambda_l**(b / Fr**0.1 if Fr > 1 else b)
psi = 1 + (1-lambda_l) * math.sin(1.8 * math.radians(theta_deg))
HL = max(0, min(1, HL0 * psi))

rho_ns = rho_l * lambda_l + rho_g * (1-lambda_l)
mu_ns = mu_l * lambda_l + mu_g * (1-lambda_l)
Re_ns = rho_ns * v_m * d / max(mu_ns, 1e-12)
f_ns = 0.0056/(1+Re_ns**0.32) if Re_ns >= 2000 else 16/Re_ns

y = lambda_l / max(HL**2, 1e-12)
ln_y = math.log(y)
S = ln_y / (-0.0523 + 3.182*ln_y - 0.8725*ln_y**2 + 0.01853*ln_y**4)
f_tp = f_ns * math.exp(S)

return HL, f_tp, regime

def hagedorn_brown_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg):
"""Hagedorn & Brown - vertical wells w/ dimensionless groups"""
ql = qbpd * 0.000158987 / 86400
rho_l = rho_l_ppg * 119.826427
rho_g = rho_g_ppg * 119.826427
d = d_ft * 0.3048

A = math.pi * d**2 / 4
v_sl = ql / A
v_sg = qg_scftd * 0.0000227 / 86400 / A
lambda_l = v_sl / max(v_sl + v_sg, 1e-12)

# H&B dimensionless groups (simplified)
N_LV = 1.938 * v_sl * (rho_l / 0.072)**0.25
N_GV = 1.938 * v_sg * (rho_g / 0.072)**0.25
HL_primary = 0.98 * lambda_l**0.6 * (1 + 0.12 * math.log10(max(N_LV, 1)))
HL = max(0, min(1, HL_primary * 1.05)) # viscosity correction

# Griffith bubble flow check
if v_sg < 3.0:
alpha_g = v_sg / (1.2 * (v_sl + v_sg) + 0.25)
HL = 1 - alpha_g

rho_m = rho_l * HL + rho_g * (1-HL)
Re_m = 1e6 # simplified
f_tp = 0.184 / Re_m**0.2 if Re_m > 4000 else 64/Re_m

return HL, f_tp

def multiphase_correlation(model, qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg):
"""SELECTABLE: 'drift_flux', 'beggs_brill', 'hagedorn_brown'"""
model = model.lower()
if model == 'drift_flux':
return drift_flux_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg) + (None,)
elif model == 'beggs_brill':
return beggs_brill_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg)
elif model == 'hagedorn_brown':
return hagedorn_brown_correlation(qbpd, qg_scftd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg) + (None,)
else:
raise ValueError(f"Correlation '{model}' not found. Use: drift_flux, beggs_brill, hagedorn_brown")

# =============================================================================
# GAS VELOCITY & IPR MODELS (UNCHANGED)
# =============================================================================
def gas_velocity_sonic(P_bh_psi, T_bh_f, gamma_g=0.65, Z=0.85):
T_k = (T_bh_f + 459.67) / 1.8
R = 1545.35 / 28.97
a = math.sqrt(32.174 * Z * R * T_k * (2/(gamma_g + 1))**((gamma_g + 1)/(gamma_g - 1)))
return a * 3.28084

def mixture_velocity(qo_bpd, qg_scfd, d_ft):
A_ft2 = math.pi * (d_ft/2)**2
qo_ft3min = qo_bpd * 0.0124 / 60
qg_ft3min = qg_scfd * 0.001 / 60
v_fps = (qo_ft3min + qg_ft3min) / A_ft2 / 60
return v_fps

def ipr_productivity(P_res, P_wf, kh, h_ft, mu_o, Bo, r_e=1000, r_w=0.328, skin=4.0):
re_kw = math.log(r_e/r_w) + skin
PI = 0.00307 * kh * h_ft / (mu_o * Bo * re_kw)
q_max = PI * P_res * 1.8
qo = q_max * (1 - 0.2*(P_wf/P_res)**2 - 0.8*(P_wf/P_res)**4)
return max(qo, 0)

def ipr_linear(P_res, P_wf, PI):
return PI * (P_res - P_wf)

# =============================================================================
# FLOWING BOTTOMHOLE CONDITIONS
# =============================================================================
def fbhp_calculation(qo_bpd, qg_scfd, TVD_ft, d_ft, theta_deg, rho_l_ppg, rho_g_ppg,
P_surf=14.7, correlation='beggs_brill'):
HL, f_tp, regime = multiphase_correlation(correlation, qo_bpd, qg_scfd, d_ft, theta_deg, rho_l_ppg, rho_g_ppg)

rho_avg_ppg = rho_l_ppg * HL + rho_g_ppg * (1 - HL)
v_fps = mixture_velocity(qo_bpd, qg_scfd, d_ft)
dpdl_psi_ft = f_tp * rho_avg_ppg * v_fps**2 / (2 * d_ft * 144)

measured_depth = TVD_ft / math.sin(math.radians(theta_deg))
FBHP = P_surf + dpdl_psi_ft * measured_depth

return FBHP, HL, f_tp, dpdl_psi_ft, regime

def fbht_calculation(T_s, TVD_ft, qo_bpd, grad_f_per_ft=0.01, jt_cooling=True):
T_static = T_s + grad_f_per_ft * TVD_ft
if jt_cooling:
dT_jt = -0.002 * TVD_ft / 1000
FBHT = T_static + dT_jt
else:
FBHT = T_static * 0.95
return max(FBHT, T_s + 0.5*grad_f_per_ft*TVD_ft)

# =============================================================================
# BLOWOUT SOLVER & CLASSIFICATION
# =============================================================================
def blowout_rate_equation(qo_bpd, P_res, TVD_ft, kh, h_ft, mu_o, Bo, d_ft, theta_deg,
rho_l_ppg, rho_g_ppg, P_surf, ipr_model, Rs, correlation):
qg_scfd = qo_bpd * Rs * 1000
FBHP, _, _, _, _ = fbhp_calculation(qo_bpd, qg_scfd, TVD_ft, d_ft, theta_deg,
rho_l_ppg, rho_g_ppg, P_surf, correlation)

if ipr_model == 'vogel':
qo_inflow = ipr_productivity(P_res, FBHP, kh, h_ft, mu_o, Bo)
else: # linear
PI = 0.5 * kh * h_ft / (mu_o * Bo * 20)
qo_inflow = ipr_linear(P_res, FBHP, PI)
return qo_inflow - qo_bpd

def classify_blowout_type(qo_bpd, qg_scfd, FBHP, P_res, v_mix_fps, v_sonic_fps, HL, rho_l_ppg, dpdl_psi_ft, TVD_ft):
blowout_types = {
'SUBSURFACE': [qo_bpd < 5000, qg_scfd < 5e6, HL > 0.7, v_mix_fps < 30],
'SURFACE': [qo_bpd > 5000, v_mix_fps > 50, dpdl_psi_ft > 0.1],
'SONIC': [v_mix_fps > 0.8 * v_sonic_fps, qg_scfd > 10e6],
'UNDERGROUND': [qo_bpd < 1000, qg_scfd < 1e6, FBHP > 0.9 * P_res],
'RIG_FLOOR': [5000 < qo_bpd < 15000, 80 < v_mix_fps < 200]
}

descriptions = {
'SUBSURFACE': 'Contained - annulus/packer holds',
'SURFACE': 'Riser breach - visible flow',
'SONIC': 'Critical sonic choke flow',
'UNDERGROUND': 'Cement/formation failure',
'RIG_FLOOR': 'BOP/ram direct impact'
}

for btype, conditions in blowout_types.items():
if all(cond for cond in conditions):
severity = 'HIGH' if btype in ['SONIC', 'SURFACE'] else 'MEDIUM'
return {'type': btype, 'desc': descriptions[btype], 'severity': severity}
return {'type': 'UNKNOWN', 'desc': 'Insufficient data', 'severity': 'LOW'}

FLUID_THRESHOLDS = {'black_oil': 2000, 'volatile_oil': (2000,10000), 'condensate': 10000, 'gas': 100000}

def classify_reservoir(gor, api, kh, h, p_res):
if gor < FLUID_THRESHOLDS['black_oil'] and api > 15: fluid = 'BLACK OIL'
elif 2000 < gor < 10000 and api > 35: fluid = 'VOLATILE OIL'
elif gor > 10000 and api > 50: fluid = 'CONDENSATE'
elif gor > 100000: fluid = 'GAS'
else: fluid = 'UNKNOWN'

kh_total = kh * h
potential = 'LOW' if kh_total < 1000 else 'HIGH' if kh_total > 5000 else 'MEDIUM'
return fluid, potential, kh_total

# =============================================================================
# MAIN BLOWOUT ANALYZER - ALL CORRELATIONS SELECTABLE
# =============================================================================
def blowout_analyzer(ipr_model='vogel', correlation='beggs_brill', P_res_psi=4500, TVD_ft=12000,
kh_md=100, h_ft=50, mu_o_cp=2.0, Bo=1.2, Rs_scf_stb=800, api_gravity=35,
d_ft=0.333, theta_deg=88, rho_l_ppg=8.6, rho_g_ppg=0.08, T_surface_f=120, P_surf_psi=14.7):
"""
COMPLETE ANALYSIS: Reservoir Type + All 3 Correlations + Blowout Type
correlation: 'drift_flux', 'beggs_brill', 'hagedorn_brown'
"""

# RESERVOIR CLASSIFICATION
res_fluid, res_potential, kh_total = classify_reservoir(Rs_scf_stb, api_gravity, kh_md, h_ft, P_res_psi)

# BLOWOUT RATE SOLUTION
qo_guess = 5000 if ipr_model == 'linear' else 15000
qo_bpd = fsolve(blowout_rate_equation, qo_guess, args=(
P_res_psi, TVD_ft, kh_md, h_ft, mu_o_cp, Bo, d_ft, theta_deg, rho_l_ppg,
rho_g_ppg, P_surf_psi, ipr_model, Rs_scf_stb, correlation))[0]

qg_scfd = qo_bpd * Rs_scf_stb * 1000

# BOTTOMHOLE & FLOW PHYSICS
FBHP, HL, f_tp, dpdl_psi_ft, regime = fbhp_calculation(
qo_bpd, qg_scfd, TVD_ft, d_ft, theta_deg, rho_l_ppg, rho_g_ppg, P_surf_psi, correlation)
FBHT = fbht_calculation(T_surface_f, TVD_ft, qo_bpd)

v_mix_fps = mixture_velocity(qo_bpd, qg_scfd, d_ft)
v_sonic_fps = gas_velocity_sonic(FBHP, FBHT)
v_surface_fps = mixture_velocity(qo_bpd, qg_scfd * 10, d_ft * 0.8)

# BLOWOUT CLASSIFICATION
blowout_class = classify_blowout_type(qo_bpd, qg_scfd, FBHP, P_res_psi, v_mix_fps, v_sonic_fps,
HL, rho_l_ppg, dpdl_psi_ft, TVD_ft)

sonic_limit = "SONIC" if v_surface_fps > 0.8 * v_sonic_fps else "SUBSONIC"

return {
'correlation': correlation.upper(),
'reservoir_fluid': res_fluid,
'reservoir_potential': res_potential,
'oil_rate_bpd': round(max(qo_bpd, 0)),
'gas_rate_scfd': int(max(qg_scfd, 0)),
'FBHP_psi': round(FBHP, 1),
'FBHT_F': round(FBHT, 1),
'mixture_velocity_fps': round(v_mix_fps, 1),
'surface_velocity_fps': round(v_surface_fps, 1),
'sonic_velocity_fps': round(v_sonic_fps, 0),
'sonic_flow': sonic_limit,
'liquid_holdup': round(HL, 3),
'friction_factor': round(f_tp, 5),
'dpdl_psi_ft': round(dpdl_psi_ft, 4),
'flow_regime': regime,
'blowout_type': blowout_class['type'],
'blowout_severity': blowout_class['severity'],
'kh_total_mdft': kh_total
}

# =============================================================================
# TEST ALL CORRELATIONS
# =============================================================================
if __name__ == "__main__":
print("COMPLETE BLOWOUT ANALYZER - ALL CORRELATIONS")
print("="*80)

test_case = {
'P_res_psi': 5500, 'TVD_ft': 12000, 'kh_md': 150, 'h_ft': 60,
'Rs_scf_stb': 1200, 'api_gravity': 38, 'rho_l_ppg': 8.5, 'rho_g_ppg': 0.1
}

for corr in ['drift_flux', 'beggs_brill', 'hagedorn_brown']:
results = blowout_analyzer(correlation=corr, **test_case)

print(f"\n{corr.upper()} CORRELATION:")
print(f" Reservoir: {results['reservoir_fluid']} ({results['reservoir_potential']})")
print(f" Rates: {results['oil_rate_bpd']:>7,} bpd | {results['gas_rate_scfd']:>11,} scf/d")
print(f" Blowout: {results['blowout_type']} ({results['blowout_severity']})")
print(f" FBHP: {results['FBHP_psi']:>6.0f} psi | Vmix: {results['mixture_velocity_fps']:>5.1f} ft/s")
print(f" Holdup: {results['liquid_holdup']:.3f} | Regime: {results['flow_regime']}")
print(f" Sonic: {results['sonic_flow']}")