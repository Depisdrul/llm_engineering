#!/usr/bin/env python3
"""Environment health check for LLM Engineering repo."""

import shutil
import subprocess
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    import os
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    else:
        # Fallback for older Python versions
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())


def check(condition: bool, message: str, warning: bool = False) -> bool:
    """Print check result with emoji."""
    if condition:
        print(f"✅ {message}")
        return True
    else:
        icon = "⚠️" if warning else "❌"
        print(f"{icon} {message}")
        return not warning


def main():
    """Run all health checks."""
    print("\n🔍 Environment Health Check\n")

    all_good = True
    repo_root = Path(__file__).parent.parent

    # 1. Check UV installation
    uv_path = shutil.which("uv")
    all_good &= check(uv_path is not None, "UV is installed")

    if uv_path:
        try:
            result = subprocess.run(["uv", "--version"], capture_output=True, text=True, check=False)
            version = result.stdout.strip()
            print(f"   Version: {version}")
        except Exception:
            pass

    # 2. Check virtual environment
    venv_path = repo_root / ".venv"
    all_good &= check(venv_path.exists(), "Virtual environment exists (.venv)")

    # 3. Check Python version
    try:
        version_info = sys.version_info
        is_311_plus = version_info >= (3, 11)
        all_good &= check(is_311_plus, f"Python version: {version_info.major}.{version_info.minor}.{version_info.micro}")
        if not is_311_plus:
            print("   ⚠️  Python 3.11+ recommended")
    except Exception:
        all_good &= check(False, "Could not detect Python version")

    # 4. Check dependency sync
    if uv_path:
        try:
            result = subprocess.run(
                ["uv", "pip", "check"],
                cwd=repo_root,
                capture_output=True,
                text=True,
                check=False,
            )
            deps_ok = result.returncode == 0
            # This is a warning, not a hard failure
            check(deps_ok, "Dependencies are in sync", warning=True)
            if not deps_ok:
                print("   💡 Run: uv sync")
        except Exception:
            print("⚠️  Could not check dependency sync")

    # 5. Quick linting check (informational only)
    ruff_available = shutil.which("ruff")
    if ruff_available or uv_path:
        try:
            cmd = ["ruff", "check", "--quiet", "."] if ruff_available else ["uv", "run", "ruff", "check", "--quiet", "."]
            result = subprocess.run(
                cmd,
                cwd=repo_root,
                capture_output=True,
                check=False,
            )
            lint_clean = result.returncode == 0
            # This is informational, not a failure
            check(lint_clean, "Linting check", warning=True)
            if not lint_clean:
                print("   💡 Run: uv run ruff check --fix .")
        except Exception:
            print("⚠️  Could not run linting check")

    # Summary
    print()
    if all_good:
        print("🎉 All checks passed!")
    else:
        print("⚠️  Some issues detected - see above")

    print()


if __name__ == "__main__":
    main()
