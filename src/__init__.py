"""CareFlow - Clinical Pathway Process Mining.
Member 4: Dashboard UI and Integration.
"""

import sys
from pathlib import Path

# Automatically ensure local venv packages are accessible (addresses Windows MAX_PATH limit)
_venv_site = Path(__file__).resolve().parent.parent / ".venv" / "Lib" / "site-packages"
if _venv_site.exists() and str(_venv_site) not in sys.path:
    sys.path.insert(0, str(_venv_site))
