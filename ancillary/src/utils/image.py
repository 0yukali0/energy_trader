from pathlib import Path

import flyte

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"

image = flyte.Image.from_debian_base(python_version=(3, 13)).with_uv_project(
    pyproject_file=PROJECT_ROOT / "pyproject.toml"
)
