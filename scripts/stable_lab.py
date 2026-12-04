"""Prepare an isolated stable Home Assistant laboratory."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

REPOSITORY = Path(__file__).resolve().parents[1]
HA_VERSION = "2026.12.0"
RESTART_EXIT_CODE = 100
CONFIGURATION = """homeassistant:
  name: Zentraly stable test

default_config:
"""


def environment(lab: Path) -> dict[str, str]:
    """Keep uv away from the shared Core environment."""
    result = dict(os.environ)
    result.pop("VIRTUAL_ENV", None)
    result.pop("PYTHONASYNCIODEBUG", None)
    result["SETUP_PORT"] = "8124"
    result["UV_PROJECT_ENVIRONMENT"] = str(lab / ".venv")
    return result


def prepare(lab: Path) -> None:
    """Install the published HA package without changing an existing instance."""
    lab.mkdir(parents=True, exist_ok=True)
    project = lab / "pyproject.toml"
    expected = f"""[project]
name = "zentraly-ha-stable-lab"
version = "0.0.0"
requires-python = ">=3.14.2"
dependencies = ["homeassistant=={HA_VERSION}"]

[tool.uv]
package = false
"""
    if project.exists() and project.read_text() != expected:
        raise RuntimeError(
            "The lab has a different project configuration; review it first"
        )
    project.write_text(expected)
    for mode in ("development", "marketplace"):
        config = lab / f"config-{mode}"
        config.mkdir(exist_ok=True)
        configuration = config / "configuration.yaml"
        if not configuration.exists():
            configuration.write_text(CONFIGURATION)
    target = lab / "config-development/custom_components/zentraly"
    source = REPOSITORY / "custom_components/zentraly"
    target.parent.mkdir(exist_ok=True)
    if target.is_symlink() and target.resolve() == source:
        pass
    elif target.exists() or target.is_symlink():
        raise RuntimeError(
            "Development component already exists at a different location"
        )
    else:
        target.symlink_to(source, target_is_directory=True)
    (lab / "README.md").write_text(
        "# HA estable para Zentraly\n\n"
        f"Paquete oficial de Home Assistant {HA_VERSION}, con .venv propia.\n\n"
        "- config-development: enlaza el componente del repositorio Marketplace.\n"
        "- config-marketplace: sin componente precargado; reservado para instalar desde Marketplace.\n"
        "- Ambas configuraciones usan el puerto 8124 y se ejecutan por separado.\n"
        "- Cada una tiene su propio onboarding, credenciales y dispositivos. No copiar .storage de Core.\n\n"
        "Usar las tareas VS Code «Zentraly: HA estable desarrollo» o «Zentraly: HA estable Marketplace».\n"
        "Detener la sesión con Ctrl+C. Antes de conectar dispositivos físicos, detener la instancia\n"
        "anterior que los controla para evitar conexiones simultáneas del laboratorio y Core.\n\n"
        "Este directorio contiene datos locales de HA y no pertenece a un repositorio Git.\n"
    )
    subprocess.run(
        ["uv", "sync", "--project", str(lab)],
        check=True,
        env=environment(lab),
    )


def verify(lab: Path, mode: str) -> None:
    """Prove that the runtime comes from the isolated published package."""
    probe = """import importlib.metadata, importlib.util, json, pathlib, homeassistant
print(json.dumps({"version": importlib.metadata.version("homeassistant"),
"module": str(pathlib.Path(homeassistant.__file__).resolve()),
"built_in_zentraly": importlib.util.find_spec("homeassistant.components.zentraly") is not None}))"""
    output = subprocess.check_output(
        [str(lab / ".venv/bin/python3"), "-c", probe],
        cwd=lab,
        text=True,
        env=environment(lab),
    )
    result = json.loads(output)
    if result["version"] != HA_VERSION:
        raise RuntimeError("The lab does not contain the selected stable HA version")
    if not Path(result["module"]).is_relative_to(lab / ".venv"):
        raise RuntimeError("HA was imported from outside the isolated environment")
    if result["built_in_zentraly"]:
        raise RuntimeError("This HA package already has a built-in Zentraly component")
    component = lab / f"config-{mode}/custom_components/zentraly"
    result["mode"] = mode
    result["custom_component"] = (
        str(component.resolve()) if component.exists() else None
    )
    print(json.dumps(result, indent=2))


def main() -> None:
    """Prepare, inspect or run one isolated configuration."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("setup", "verify", "check", "run"))
    parser.add_argument(
        "--lab", type=Path, default=REPOSITORY.parent / "zentraly-ha-stable"
    )
    parser.add_argument(
        "--mode", choices=("development", "marketplace"), default="development"
    )
    args = parser.parse_args()
    lab = args.lab.resolve()
    if args.action == "setup":
        prepare(lab)
        verify(lab, args.mode)
        return
    verify(lab, args.mode)
    if args.action in ("check", "run"):
        command = [str(lab / ".venv/bin/python3"), "-m", "homeassistant"]
        if args.action == "check":
            command.extend(("--script", "check_config"))
        command.extend(("--config", str(lab / f"config-{args.mode}")))
        while True:
            result = subprocess.run(command, check=False, cwd=lab, env=environment(lab))
            if args.action != "run" or result.returncode != RESTART_EXIT_CODE:
                result.check_returncode()
                break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (RuntimeError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
