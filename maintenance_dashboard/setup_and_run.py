from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REQUIRED_PACKAGES = {
    "streamlit": "streamlit",
    "pandas": "pandas",
    "openpyxl": "openpyxl",
    "plotly": "plotly",
    "numpy": "numpy",
    "scipy": "scipy",
    "sklearn": "scikit-learn",
    "xlsxwriter": "xlsxwriter",
    "reportlab": "reportlab",
}


def install_missing_packages() -> None:
    missing = [package for module, package in REQUIRED_PACKAGES.items() if importlib.util.find_spec(module) is None]
    if not missing:
        print("All dashboard dependencies are already installed.")
        return
    print(f"Installing missing dashboard dependencies: {', '.join(missing)}")
    subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])


def launch_streamlit() -> None:
    app_path = Path(__file__).resolve().parent / "app.py"
    subprocess.check_call(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.port",
            "8501",
            "--server.headless",
            "false",
        ]
    )


if __name__ == "__main__":
    install_missing_packages()
    launch_streamlit()
