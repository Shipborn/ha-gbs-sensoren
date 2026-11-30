"""Controleert de kaarten in een gegenereerd dashboard op de eisen uit de HA-frontend (setConfig).

De config check van HA kijkt niet naar dashboardkaarten; een fout daarin zie je pas als
"Configuration error" in de browser. Gebruik: controleer_dashboard.py <dashboard.yaml>
"""
import sys

import yaml

VERPLICHT = {  # kaarttype -> per groep minstens één veld gevuld
    "picture": [("image", "image_entity")],
    "markdown": [("content",)],
    "tile": [("entity",)],
    "history-graph": [("entities",)],
    "entities": [("entities",)],
    "conditional": [("conditions",), ("card",)],
    "picture-entity": [("entity",)],
}
fouten, aantal = [], 0


def loop(x, pad):
    global aantal
    if isinstance(x, list):
        for n, y in enumerate(x):
            loop(y, f"{pad}[{n}]")
    elif isinstance(x, dict):
        soort = x.get("type")
        if isinstance(soort, str) and soort in VERPLICHT:
            aantal += 1
            groepen = list(VERPLICHT[soort])
            if soort == "picture-entity" and str(x.get("entity")).split(".")[0] not in ("camera", "image", "person"):
                groepen.append(("image", "state_image", "camera_image"))
            for groep in groepen:
                if not any(x.get(veld) for veld in groep):
                    fouten.append(f"{pad} ({soort}): {' of '.join(groep)} ontbreekt")
        for k, y in x.items():
            loop(y, f"{pad}.{k}")


with open(sys.argv[1], encoding="utf-8") as f:
    loop(yaml.safe_load(f), "dashboard")
if not aantal:
    fouten.append("geen kaarten gevonden")
print("\n".join(fouten) or f"{aantal} kaarten in orde")
sys.exit(bool(fouten))
