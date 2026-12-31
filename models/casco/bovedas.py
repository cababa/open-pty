"""Six scenes around Plaza de Francia that share one plan. See bovedas.md.

.venv-blender/bin/python -B models/casco/bovedas.py
"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
from types import SimpleNamespace
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE/"bovedas.plan.json").read_text(encoding="utf-8"))
SCENES = {
    "bovedas": dict(title="Baluarte de Chiriquí", at=(6, 14), modules=("arcade", "stair"), limits=(2200, 15000, 84000)),
    "murallafrancia": dict(title="Muralla y rocas de Plaza de Francia", at=(0, 20), modules=("walls",), limits=(1300, 9000, 70000)),
    "bovedasfrente": dict(title="Las Bóvedas", at=(18, 34), modules=("vaults",), limits=(900, 7000, 80000)),
    "paseohuertas": dict(title="Paseo Esteban Huertas", at=(42, 118), modules=("pergola",), limits=(1900, 14000, 84000)),
    "jardinfrancia": dict(title="Plaza de Francia · Plaza y jardín", at=(-9, 46), modules=("plaza",), limits=(1700, 14000, 80000)),
    "arbolesfrancia": dict(title="Plaza de Francia · Árboles y faroles", at=(-12, 50), modules=("trees",), limits=(2200, 10500, 84000)),
}
ALL = tuple(m for s in SCENES.values() for m in s["modules"])
COLLECTIONS = ("Masonry", "Openings and trim", "Steps and paving", "Sea walls and rock", "Planting", "Furniture", "Lamps")
CREDIT = "Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in {}.sources.json."


def load(stem):
    spec = importlib.util.spec_from_file_location(stem, HERE/(stem+".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[stem] = module
    spec.loader.exec_module(module)
    return module


kit = load("bovedas_kit")


def environment():
    # A few lines leave the map. They sit apart in the plan, next to the reason.
    built = {k: {**PLAN["map"][k], **v} for k, v in PLAN["built"].items() if k in PLAN["map"]}
    return SimpleNamespace(plan=PLAN, map={**PLAN["map"], **built}, level=SimpleNamespace(**PLAN["levels"]), kit=kit)


def begin(name="bovedas"):
    s = SCENES[name]
    at = kit.place(PLAN, s["at"])
    return kit.start(s["title"], at["lat"], at["lon"], name, CREDIT.format(name),
                     "City grid. Outlines from the map. Heights, openings and planting are estimates.", COLLECTIONS)


def build(modules=ALL):
    e = environment()
    for name in modules:
        load("bovedas_"+name).build(e)


def generate(name):
    s = SCENES[name]
    begin(name)
    build(s["modules"])
    kit.finish(s["limits"], s["at"])


if __name__ == "__main__":
    generate("bovedas")
