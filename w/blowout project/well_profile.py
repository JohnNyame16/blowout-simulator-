# well_profile.py
from typing import List
import numpy as np

class WellProfile:
def __init__(self, md: List[float], tvt: List[float], unit_system="imperial"):
"""
md: measured depth array (ft or m)
tvd: true vertical depth array (ft or m)
unit_system: "imperial" or "metric"
"""
self.md = np.array(md)
self.tvd = np.array(tvd)
self.unit_system = unit_system

def as_metric(self):
if self.unit_system == "imperial":
return WellProfile(
md=self.md * FT_TO_M,
tvd=self.tvd * FT_TO_M,
unit_system="metric"
)
return self # already metric
