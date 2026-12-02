#!/usr/bin/env python3
"""Contrôle d'intégrité référentielle d'un portefeuille d'applications.

linkml-validate vérifie les types, les énumérations et les champs obligatoires,
mais PAS que `depends_on` désigne une application qui existe. Ce script comble
ce manque.

Usage (dans le conteneur `outils`) :
    python scripts/check_refs.py exercises/01-linkml/data/portfolio-ko.yaml

Code de sortie : 0 si aucun problème, 1 sinon.
"""
import sys

import yaml


def main(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    apps = data.get("applications") or []
    problems = []

    names = []
    for i, app in enumerate(apps):
        name = (app or {}).get("name")
        if not name:
            problems.append(f"applications[{i}] : nom manquant")
        else:
            names.append(name)

    seen = set()
    for name in names:
        if name in seen:
            problems.append(f"{name} : application en double")
        seen.add(name)

    known = set(names)
    for app in apps:
        for dep in (app or {}).get("dependencies") or []:
            target = (dep or {}).get("depends_on")
            if target and target not in known:
                problems.append(
                    f"{app.get('name', '?')} -> {target} : application cible inconnue"
                )

    print(f"{len(known)} application(s) lue(s) dans {path}")
    for p in problems:
        print("  PROBLEME :", p)
    if not problems:
        print("  Aucun problème de référence.")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
