import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

# Base de pruebas aparte: nunca tocar la de desarrollo.
_tmp = Path(tempfile.gettempdir()) / "bitacora_test.db"
if _tmp.exists():
    _tmp.unlink()
os.environ["BITACORA_DATABASE_URL"] = f"sqlite:///{_tmp.as_posix()}"
