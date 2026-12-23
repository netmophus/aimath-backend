#!/usr/bin/env python
"""
Mutualisation d'une leçon « source » vers une ou plusieurs leçons « cibles » (ex. Terminale C -> Terminale D) par l'API
« contenus pédagogiques » : même mécanisme que pour la physique (Terminales C et D), où chaque classe garde sa leçon,
sa notion, ses droits d'accès et son statut de publication, et reçoit une copie fidèle des rubriques et des exercices.

    python mutualiser_lecon.py --source 15 --cibles 62            # simulation : ne modifie rien
    python mutualiser_lecon.py --source 15 --cibles 62 --appliquer --motif "Mutualisation C/D"

Une future correction se fait UNE fois dans la leçon source, puis la même commande la propage aux cibles.
- Copie : histoire, objectifs, prérequis, cours, démonstrations, à retenir, sujet d'examen, simuler, pour aller plus loin
  et les exercices (appariés par « ordre » : un exercice cible portant le même ordre est mis à jour, son id est conservé ;
  les autres sont créés ; rien n'est supprimé).
- Ne touche jamais : titre, statut de publication, droits d'accès, vidéos, ressources, prérequis déclarés, notion.
- Sauvegarde intégrale de chaque cible dans ~/.fahimta/sauvegardes/ avant écriture, puis relecture et contrôle.
Le glossaire est déjà commun : un terme est partagé par les leçons qui le citent avec [[slug]].
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fahimta_contenu as f  # noqa: E402

CHAMPS = ["histoire", "objectifs_pedagogiques", "prerequis_texte", "cours_redige", "demonstrations", "a_retenir",
          "sujet_examen", "simuler_pour_comprendre", "pour_aller_plus_loin"]
METADONNEES = ["statut", "droits_acces", "videos", "ressources", "prerequis_lecons", "notion", "chapitre", "theme", "programme"]


def norm(s):
    return (s or "").replace("\r\n", "\n").rstrip("\n")


def crlf(s):
    return norm(s).replace("\n", "\r\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", type=int, required=True)
    ap.add_argument("--cibles", required=True, help="identifiants de leçons séparés par des virgules")
    ap.add_argument("--appliquer", action="store_true")
    ap.add_argument("--motif", default="Mutualisation des contenus entre classes")
    a = ap.parse_args()
    c = f.Client(ecriture=a.appliquer)
    src = c.lecon(a.source)
    sauv = Path.home() / ".fahimta" / "sauvegardes"
    sauv.mkdir(parents=True, exist_ok=True)
    for cid in [int(x) for x in a.cibles.split(",")]:
        cib = c.lecon(cid)
        print(f"== {src['id']} ({src['programme']['libelle']}) -> {cid} ({cib['programme']['libelle']})")
        diff = [k for k in CHAMPS if norm(src["champs"].get(k)) != norm(cib["champs"].get(k))]
        print("rubriques à copier :", diff or "aucune")
        src_ex = sorted(src["exercices"], key=lambda e: e["ordre"])
        cib_ex = {e["ordre"]: e for e in cib["exercices"]}
        items, nb_maj, nb_new = [], 0, 0
        for e in src_ex:
            t = cib_ex.get(e["ordre"])
            it = {"enonce": crlf(e["enonce"]), "corrige": crlf(e["corrige"]), "difficulte": e["difficulte"], "ordre": e["ordre"]}
            if t:
                it["id"] = t["id"]
                if (norm(t["enonce"]), norm(t["corrige"]), t["difficulte"]) != (norm(e["enonce"]), norm(e["corrige"]), e["difficulte"]):
                    nb_maj += 1
                    items.append(it)
            else:
                nb_new += 1
                items.append(it)
        print(f"exercices : {len(src_ex)} source ; cible {len(cib['exercices'])} ; à mettre à jour {nb_maj}, à créer {nb_new}")
        if not a.appliquer:
            continue
        sauvegarde = sauv / f"lecon{cid}_avant_mutualisation_{date.today().isoformat()}.json"
        if not sauvegarde.exists():
            sauvegarde.write_text(json.dumps(cib, ensure_ascii=False, indent=1), encoding="utf-8")
        for k in diff:
            c.integrer(cid, k, crlf(src["champs"][k]), a.motif)
            print("  écrit", k)
        if items:
            c.exercices(cid, items, a.motif)
            print("  exercices écrits :", len(items))
        # relecture et contrôle
        apres = c.lecon(cid)
        ok_champs = all(norm(apres["champs"].get(k)) == norm(src["champs"].get(k)) for k in CHAMPS)
        ex_apres = {e["ordre"]: e for e in apres["exercices"]}
        ok_ex = all(o in ex_apres and norm(ex_apres[o]["enonce"]) == norm(e["enonce"]) and norm(ex_apres[o]["corrige"]) == norm(e["corrige"])
                    and ex_apres[o]["difficulte"] == e["difficulte"] for e in src_ex for o in [e["ordre"]])
        ok_meta = all(apres.get(k) == cib.get(k) for k in METADONNEES) and apres["champs"].get("titre") == cib["champs"].get("titre")
        ids_gardes = {e["id"] for e in cib["exercices"]} <= {e["id"] for e in apres["exercices"]}
        print(f"  relecture : rubriques identiques {ok_champs} ; exercices identiques {ok_ex} ; métadonnées inchangées {ok_meta} ; ids existants conservés {ids_gardes}")
        if not (ok_champs and ok_ex and ok_meta and ids_gardes):
            sys.exit(f"Contrôle en échec pour la leçon {cid}")


if __name__ == "__main__":
    main()
