#!/usr/bin/env python3
"""Traçabilité d'une sortie OntoGPT : vérifier les spans (leçon n°5).

Pour chaque entité de `named_entities`, relit dans le texte source les passages
désignés par `original_spans`, puis liste les applications de
`extracted_object` qui n'ont AUCUN span : ce sont des candidates à l'entité
fantôme (un nom qui n'apparaît nulle part dans le texte).

Convention d'OntoGPT (code de ontogpt.utils.parse_utils.get_span_values) :
"début:fin" avec indices à partir de 0 et FIN INCLUSE. "10:22" désigne donc
13 caractères. Les retours à la ligne comptent pour un caractère.

Usage :
    python scripts/check_spans.py work/output/ea_extracted_luna.yaml \
        exercises/01-linkml/vertalis_audit.txt

ATTENTION : écrit d'après la structure documentée d'OntoGPT 1.2.0
(named_entities, original_spans, extracted_object.applications). À confirmer
sur une vraie sortie avant de le distribuer.
"""
import sys

import yaml


def local_name(value: str) -> str:
    return str(value).split(":", 1)[-1].strip()


def main(out_path: str, text_path: str) -> int:
    with open(out_path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    with open(text_path, encoding="utf-8") as f:
        text = f.read().replace("\n", " ")

    entities = data.get("named_entities") or []
    with_spans = {}  # étiquette en minuscules -> liste des passages relus
    print("== Passages relus dans le texte source")
    for ent in entities:
        label = ent.get("label") or local_name(ent.get("id", ""))
        for span in ent.get("original_spans") or []:
            try:
                start, end = (int(x) for x in str(span).split(":"))
            except ValueError:
                print(f"  span illisible pour {label} : {span!r}")
                continue
            passage = text[start : end + 1]  # fin incluse
            with_spans.setdefault(label.lower(), []).append(passage)
            verdict = "OK " if passage.lower() == label.lower() else "ECART"
            print(f"  {verdict} {label:<24} {span:>10} -> {passage!r}")

    print("\n== Applications extraites sans aucun span")
    extracted = (data.get("extracted_object") or {}).get("applications") or []
    ghosts = []
    for app in extracted:
        name = app.get("name") if isinstance(app, dict) else str(app)
        if not name:
            ghosts.append("(nom vide)")
        elif name.lower() not in with_spans:
            ghosts.append(name)
    for g in ghosts:
        print("  SANS SPAN :", g)
    if not ghosts:
        print("  Aucune.")
    print(f"\n{len(extracted)} application(s) extraite(s), {len(ghosts)} sans span.")
    return 1 if ghosts else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
