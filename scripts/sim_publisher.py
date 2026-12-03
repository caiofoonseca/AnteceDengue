"""Atalho de compatibilidade: o publicador da estação simulada agora está em embedded/sim_publisher.py."""
import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parent.parent / "embedded" / "sim_publisher.py"), run_name="__main__")
