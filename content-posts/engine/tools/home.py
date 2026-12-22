import json, os, pathlib, sys

ENGINE = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path(os.environ.get("CONTENT_HOME") or pathlib.Path.cwd() / ".content").resolve()
if not (HOME / "config.json").exists():
    sys.exit(f"No encuentro {HOME}/config.json: corre la skill content-setup o define CONTENT_HOME")
CONFIG = json.loads((HOME / "config.json").read_text())
LANG = (CONFIG.get("language") or "es").lower()[:2]


def env(name=".env"):
    out = {}
    path = HOME / name
    if path.exists():
        for line in path.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out
