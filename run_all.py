"""Reproduce every result: python run_all.py  (about 10 minutes on a laptop)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for script in ["scripts/study1.py", "scripts/study2.py", "scripts/build_manuscript.py", "scripts/verify_manuscript.py",
               "scripts/powerbi_data.py", "scripts/powerbi_project.py", "scripts/powerbi_validate.py"]:
    print(f"== {script}")
    subprocess.run([sys.executable, str(ROOT / script)], check=True)
