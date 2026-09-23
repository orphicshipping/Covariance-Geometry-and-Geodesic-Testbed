"""Build a wheel and exercise it outside this repository and source path."""
from pathlib import Path
import os
import shutil
import site
import subprocess
import sys
import tempfile


def main():
    root = Path(__file__).resolve().parents[1]
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment.pop("PYTHONHOME", None)
    with tempfile.TemporaryDirectory(prefix="cggt-wheel-") as temporary:
        target = Path(temporary)
        staged = target / "source"
        shutil.copytree(root, staged, ignore=shutil.ignore_patterns(".git", "__pycache__", "build", "dist", "*.egg-info", ".venv"))
        subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-cache-dir", "--no-build-isolation", "--no-deps", "--no-index",
                        "--wheel-dir", str(target / "wheels"), str(staged)], env=environment, check=True)
        wheels = list((target / "wheels").glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError("Expected exactly one provider wheel")
        subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(target / "venv")], check=True)
        python = target / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        # Reuse only the invoking interpreter's already provisioned dependencies;
        # no network or source-path import is needed, including nested venv use.
        purelib = Path(subprocess.check_output([str(python), "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"], text=True).strip())
        (purelib / "provider-test-dependencies.pth").write_text("\n".join(site.getsitepackages()) + "\n", encoding="utf-8")
        subprocess.run([str(python), "-m", "pip", "install", "--no-deps", "--no-index", str(wheels[0])], env=environment, check=True)
        for directory in ("tests", "examples"):
            shutil.copytree(root / directory, target / directory, ignore=shutil.ignore_patterns("__pycache__"))
        for filename in ("README.md", "portfolio-project.json"):
            shutil.copy2(root / filename, target / filename)
        subprocess.run([str(python), "-I", "-c", "import covariance_geometry,pathlib; assert pathlib.Path(covariance_geometry.__file__).resolve().is_relative_to(pathlib.Path(__import__('sys').prefix).resolve())"], cwd=target, env=environment, check=True)
        subprocess.run([str(python), "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=target, env=environment, check=True)
    print("PASS: installed wheel numerical, boundary and JSON CLI checks")


if __name__ == "__main__":
    main()
