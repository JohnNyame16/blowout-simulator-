operations.py
from enum import Enum

class OperationType(str, Enum):
DRILLING = "drilling"
SWABBING = "swabbing" # swabbing implies rapid pipe removal, possible underbalance
WORKOVER = "workover"

class WellConfiguration(str, Enum):
ON_BOTTON = "on_bottom"
OFF_BOTTOM = "off_bottom"
OPENHOLE = "openhole"

@dataclass
class WellOperation:
operation: OperationType
configuration: WellConfiguration
pump_rate_scfm: float # surface pump rate (e.g., bbl/min or l/min)
pump_head_required_psi: float # minimum pump head (or convert to bar)
