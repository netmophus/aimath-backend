#!/usr/bin/env python
"""
Client local de l'API « contenus pédagogiques » de FAHIMTA (production).

Les jetons ne sont JAMAIS dans le dépôt : ils vivent dans le dossier ~/.fahimta/ (ou $FAHIMTA_CONTENU_DIR), un fichier par niveau :
    contenu-lecture.env     contenu-ecriture.env
(l'API est jointe par le relais du site, le domaine de l'API étant verrouillé) chacun contenant deux lignes :  FAHIMTA_API=https://myfahimta.com   et   FAHIMTA_TOKEN=fct_...

Exemples :
    python fahimta_contenu.py moi
    python fahimta_contenu.py arbre --matiere Math --incomplets
    python fahimta_contenu.py lecon 42                       # état des 11 rubriques
    python fahimta_contenu.py exporter 42 --dossier export   # un fichier .md par rubrique + exercices.json
    python fahimta_contenu.py integrer 42 cours cours.md --motif "cours v2"   # écrit PUIS relit et vérifie
    python fahimta_contenu.py exercices 42 exercices.json
    python fahimta_contenu.py versions 42 ; python fahimta_contenu.py restaurer 42 7
Publication, droits Gratuit/Premium et suppression restent à l'administrateur : cette API ne les propose pas.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ALIAS = {  # nom court -> champ de la leçon
    "titre": "titre", "histoire": "histoire", "pourquoi": "histoire", "objectifs": "objectifs_pedagogiques",
    "prerequis": "prerequis_texte", "cours": "cours_redige", "demonstrations": "demonstrations", "retenir": "a_retenir",
    "a_retenir": "a_retenir", "sujet": "sujet_examen", "examen": "sujet_examen", "simuler": "simuler_pour_comprendre",
    "plus_loin": "pour_aller_plus_loin",
}


class ErreurApi(Exception):
    def __init__(self, statut: int, corps):
        super().__init__(f"HTTP {statut} : {corps}")
        self.statut, self.corps = statut, corps


def _dossier_config() -> Path:
    return Path(os.environ.get("FAHIMTA_CONTENU_DIR") or Path.home() / ".fahimta")


def _lire_env(chemin: Path) -> dict:
    cfg = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if "=" in ligne and not ligne.lstrip().startswith("#"):
            k, v = ligne.split("=", 1)
            cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


class Client:
    def __init__(self, ecriture: bool = False):
        d = _dossier_config()
        ordre = ["contenu-ecriture.env"] if ecriture else ["contenu-lecture.env", "contenu-ecriture.env"]
        for nom in ordre:
            if (d / nom).exists():
                cfg = _lire_env(d / nom)
                self.api, self.jeton = cfg["FAHIMTA_API"].rstrip("/"), cfg["FAHIMTA_TOKEN"]
                self.niveau = "ecriture" if "ecriture" in nom else "lecture"
                return
        raise SystemExit(f"Aucun jeton {'en écriture ' if ecriture else ''}dans {d} (fichiers {', '.join(ordre)}). "
                         f"Créez-le dans l'administration : Jetons contenu.")

    def appel(self, methode: str, chemin: str, corps=None):
        donnees = json.dumps(corps).encode("utf-8") if corps is not None else None
        req = urllib.request.Request(self.api + "/api/contenu/" + chemin.lstrip("/"), data=donnees, method=methode)
        req.add_header("X-Contenu-Token", self.jeton)
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "fahimta-contenu-client/1")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                corps_err = json.loads(e.read().decode("utf-8"))
            except Exception:
                corps_err = ""
            raise ErreurApi(e.code, corps_err) from None

    # --- lecture ---
    def moi(self):
        return self.appel("GET", "moi/")

    def arbre(self, **filtres):
        q = "&".join(f"{k}={v}" for k, v in filtres.items() if v)
        return self.appel("GET", "arbre/" + (f"?{q}" if q else ""))

    def lecon(self, lecon_id: int):
        return self.appel("GET", f"lecons/{lecon_id}/")

    # --- écriture (toujours avec l'empreinte lue juste avant : refus si quelqu'un a modifié entre-temps) ---
    def integrer(self, lecon_id: int, champ: str, texte: str, motif: str = ""):
        courant = self.lecon(lecon_id)
        r = self.appel("PATCH", f"lecons/{lecon_id}/", {"champs": {champ: texte}, "etag": courant["etag"], "motif": motif})
        relu = self.lecon(lecon_id)
        return r, relu["champs"][champ] == texte, relu

    def exercices(self, lecon_id: int, exercices: list, motif: str = ""):
        courant = self.lecon(lecon_id)
        return self.appel("PUT", f"lecons/{lecon_id}/exercices/", {"exercices": exercices, "etag": courant["etag"], "motif": motif})


def _resume(d: dict) -> str:
    e = d["etat"]
    lignes = [f"Leçon #{d['id']} [{d['statut']}]  {d['chemin']}", f"Notion #{d['notion']['id']} : {d['notion']['titre']}",
              f"Programme #{d['programme']['id']} : {d['programme']['libelle']} | thème #{d['theme']['id']} | chapitre #{d['chapitre']['id']}",
              f"etag {d['etag']}  | modifiée {d['modifie_le']}", "", "Droits d'accès : " + ", ".join(f"{k}={v}" for k, v in d["droits_acces"].items()), ""]
    for lib, a in e["rubriques"].items():
        lignes.append(f"- {lib} : {'VIDE' if a['vide'] else str(a['caracteres']) + ' car.'}"
                      + (f" | blocs {a['blocs']}" if a["blocs"] else "") + (f" | images {a['images']}" if a["images"] else "")
                      + (f" | formules {a['formules']}" if a["formules"] else ""))
        lignes += [f"      {t}" for t in a["titres"]]
    x = e["exercices"]
    lignes += [f"- 7. Exercices : {x['nombre']} (sans corrigé : {x['sans_corrige']}) {x['difficultes']}", f"- 8. Glossaire : {e['glossaire']['termes_lies']} terme(s) lié(s)"]
    lignes += ["", "Vides : " + (" ; ".join(e["vides"]) or "aucune"), "Alertes : " + (" ; ".join(e["alertes"]) or "aucune")]
    return "\n".join(lignes)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("moi")
    a = sp.add_parser("arbre"); a.add_argument("--programme"); a.add_argument("--matiere"); a.add_argument("--incomplets", action="store_true")
    a = sp.add_parser("lecon"); a.add_argument("id", type=int); a.add_argument("--json", action="store_true")
    a = sp.add_parser("exporter"); a.add_argument("id", type=int); a.add_argument("--dossier", default="export")
    a = sp.add_parser("integrer"); a.add_argument("id", type=int); a.add_argument("rubrique", choices=sorted(ALIAS)); a.add_argument("fichier"); a.add_argument("--motif", default="")
    a = sp.add_parser("exercices"); a.add_argument("id", type=int); a.add_argument("fichier"); a.add_argument("--motif", default="")
    a = sp.add_parser("glossaire"); a.add_argument("--q"); a.add_argument("--lecon")
    a = sp.add_parser("glossaire-ecrire"); a.add_argument("fichier")
    a = sp.add_parser("versions"); a.add_argument("id", type=int)
    a = sp.add_parser("restaurer"); a.add_argument("id", type=int); a.add_argument("version", type=int)
    sp.add_parser("journal")
    args = p.parse_args(argv)
    ecrit = args.cmd in ("integrer", "exercices", "glossaire-ecrire", "restaurer")
    c = Client(ecriture=ecrit)
    try:
        if args.cmd == "moi":
            print(json.dumps(c.moi(), ensure_ascii=False, indent=2))
        elif args.cmd == "arbre":
            for pr in c.arbre(programme=args.programme, matiere=args.matiere, incomplets="1" if args.incomplets else "")["programmes"]:
                print(f"\n# Programme #{pr['id']} {pr['libelle']}")
                for t in pr["themes"]:
                    print(f"  Thème #{t['id']} : {t['titre']}")
                    for ch in t["chapitres"]:
                        print(f"    Chapitre #{ch['id']} : {ch['titre']}")
                        for n in ch["notions"]:
                            l = n["lecon"]
                            etat = "pas de leçon" if not l else f"leçon #{l['id']} [{l['statut']}] {sum(l['tailles'].values())} car., {l['exercices']} exo, vides={len(l['vides'])}"
                            print(f"      Notion #{n['id']} : {n['titre']} → {etat}")
        elif args.cmd == "lecon":
            d = c.lecon(args.id)
            print(json.dumps(d, ensure_ascii=False, indent=2) if args.json else _resume(d))
        elif args.cmd == "exporter":
            d = c.lecon(args.id)
            dossier = Path(args.dossier) / f"lecon_{args.id}"
            dossier.mkdir(parents=True, exist_ok=True)
            for nom, champ in (("histoire", "histoire"), ("objectifs", "objectifs_pedagogiques"), ("prerequis", "prerequis_texte"), ("cours", "cours_redige"),
                               ("demonstrations", "demonstrations"), ("a_retenir", "a_retenir"), ("sujet", "sujet_examen"),
                               ("simuler", "simuler_pour_comprendre"), ("plus_loin", "pour_aller_plus_loin")):
                (dossier / f"{nom}.md").write_text(d["champs"][champ], encoding="utf-8", newline="\n")
            (dossier / "exercices.json").write_text(json.dumps(d["exercices"], ensure_ascii=False, indent=2), encoding="utf-8")
            (dossier / "meta.json").write_text(json.dumps({k: d[k] for k in ("id", "statut", "chemin", "notion", "chapitre", "theme", "programme", "etag", "droits_acces", "etat")}, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Exporté dans {dossier}")
        elif args.cmd == "integrer":
            texte = Path(args.fichier).read_text(encoding="utf-8").replace("\r\n", "\n")
            champ = ALIAS[args.rubrique]
            r, identique, relu = c.integrer(args.id, champ, texte, args.motif)
            print(f"{'OK' if identique else 'ÉCART'} : « {args.rubrique} » {len(texte)} car. envoyés, {len(relu['champs'][champ])} relus ; "
                  f"version précédente sauvegardée : #{r['version_sauvegardee']}")
            if not identique:
                sys.exit(2)
        elif args.cmd == "exercices":
            items = json.loads(Path(args.fichier).read_text(encoding="utf-8"))
            r = c.exercices(args.id, items, args.motif)
            print(f"OK : {r['etat']['exercices']['nombre']} exercice(s) dans la leçon ; sauvegarde #{r['version_sauvegardee']}")
        elif args.cmd == "glossaire":
            q = "&".join(f"{k}={v}" for k, v in (("q", args.q), ("lecon", args.lecon)) if v)
            for t in c.appel("GET", "glossaire/" + (f"?{q}" if q else ""))["termes"]:
                print(f"#{t['id']} {t['slug']} : {t['terme']} ({len(t['definition'])} car.)")
        elif args.cmd == "glossaire-ecrire":
            for t in json.loads(Path(args.fichier).read_text(encoding="utf-8")):
                r = c.appel("PATCH", f"glossaire/{t.pop('id')}/", t) if "id" in t else c.appel("POST", "glossaire/", t)
                print(f"OK #{r['id']} {r['slug']}")
        elif args.cmd == "versions":
            for v in c.appel("GET", f"lecons/{args.id}/versions/")["versions"]:
                print(f"#{v['id']} {v['cree_le']} {v['operation']} par {v['par']} — {v['motif']} ({v['taille']} car., {v['exercices']} exo)")
        elif args.cmd == "restaurer":
            d = c.lecon(args.id)
            r = c.appel("POST", f"lecons/{args.id}/restaurer/", {"version": args.version, "etag": d["etag"]})
            print(f"Version {args.version} restaurée ; l'état précédent est sauvegardé en #{r['version_sauvegardee']}")
        elif args.cmd == "journal":
            for j in c.appel("GET", "journal/")["journal"]:
                print(f"{j['date']} {j['jeton']:<12} {j['methode']:<6} {j['statut']} {j['action']}")
    except ErreurApi as e:
        print(f"ERREUR {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
