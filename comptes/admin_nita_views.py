"""
Administration financière NITA (LECTURE SEULE) — réservée au rôle admin.

GET /api/admin/nita/resume/        totaux calculés dans NOTRE base
GET /api/admin/nita/solde/         solde RÉEL fourni par NITA (appel lecture seule)
GET /api/admin/nita/transactions/  historique paginé (?statut=&q=&page=)
GET /api/admin/nita/export/        export CSV compatible Excel

Aucune action financière ici : ni transfert, ni retrait, ni modification.
Le solde NITA (compte « de stock » selon le SDK officiel) n'est PAS présenté
comme le total de nos encaissements : les deux chiffres sont distincts.
"""

import csv
import re

from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import PaiementNita
from .nita import NitaError, nita_solde
from .permissions import IsAdminRole


def _tel_masque(tel: str) -> str:
    t = re.sub(r"\D", "", tel or "")
    return f"+{t[:3]}****{t[-2:]}" if len(t) >= 8 else "****"


def _ligne(p: PaiementNita) -> dict:
    u = p.user
    return {
        "id": p.pk,
        "date": p.date_creation.isoformat(),
        "date_confirmation": p.date_confirmation.isoformat() if p.date_confirmation else None,
        "eleve": f"{u.prenom} {u.nom}".strip(),
        "telephone": _tel_masque(p.telephone),
        "montant": p.montant,
        "duree_jours": p.duree_jours,
        "statut": p.statut,
        "statut_label": p.get_statut_display(),
        "reference": p.reference_nita or "",
        "request_id": p.request_id,
        "payeur": p.payeur_masque,
        "beneficiaire": p.beneficiaire,
    }


def _filtrer(request):
    qs = PaiementNita.objects.select_related("user").order_by("-date_creation")
    statut = request.query_params.get("statut", "")
    if statut in PaiementNita.Statut.values:
        qs = qs.filter(statut=statut)
    q = (request.query_params.get("q") or "").strip()
    if q:
        qs = qs.filter(
            Q(reference_nita__icontains=q) | Q(request_id__icontains=q)
            | Q(user__nom__icontains=q) | Q(user__prenom__icontains=q)
        )
    return qs


class AdminNitaResumeView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        S = PaiementNita.Statut
        conf = PaiementNita.objects.filter(statut=S.CONFIRME)
        maintenant = timezone.localtime()
        debut_jour = maintenant.replace(hour=0, minute=0, second=0, microsecond=0)
        debut_mois = debut_jour.replace(day=1)
        debut_annee = debut_mois.replace(month=1)
        dernier = PaiementNita.objects.exclude(beneficiaire="").order_by("-date_creation").first()

        def total(qs):
            return qs.aggregate(t=Sum("montant"))["t"] or 0

        par_statut = {
            s: {"nombre": 0, "montant": 0} for s in PaiementNita.Statut.values
        }
        for ligne in PaiementNita.objects.values("statut").annotate(n=Count("id"), m=Sum("montant")):
            par_statut[ligne["statut"]] = {"nombre": ligne["n"], "montant": ligne["m"] or 0}
        return Response({
            "source": "base FAHIMTA (calculé, distinct du solde NITA)",
            "total_confirme": total(conf),
            "nombre_confirme": conf.count(),
            "aujourdhui": total(conf.filter(date_confirmation__gte=debut_jour)),
            "ce_mois": total(conf.filter(date_confirmation__gte=debut_mois)),
            "cette_annee": total(conf.filter(date_confirmation__gte=debut_annee)),
            "beneficiaire": dernier.beneficiaire if dernier else "",
            "beneficiaire_note": (
                "Compte partenaire renvoyé par NITA à la création de la dernière référence."
                if dernier else "Pas encore connu : il est lu dans la réponse NITA dès la prochaine référence générée."
            ),
            "par_statut": par_statut,
            "commissions": None,
            "commissions_note": "Commission non fournie par l'API NITA utilisée : aucune valeur n'est estimée.",
        })


class AdminNitaSoldeView(APIView):
    """Solde réel NITA, lecture seule, actualisé à chaque appel."""

    permission_classes = [IsAdminRole]

    def get(self, request):
        try:
            r = nita_solde()
        except NitaError as exc:
            return Response({"disponible": False, "detail": str(exc)[:300]}, status=502)
        return Response({
            "disponible": r["solde"] is not None,
            "solde": r["solde"],
            "devise": "FCFA",
            "releve_le": timezone.now().isoformat(),
            "source": "NITA — GET account/balance (compte de stock du marchand)",
            "brut": r["brut"],
        })


class AdminNitaTransactionsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        qs = _filtrer(request)
        try:
            page = max(1, int(request.query_params.get("page", 1)))
        except ValueError:
            page = 1
        taille = 25
        total = qs.count()
        lignes = [_ligne(p) for p in qs[(page - 1) * taille: page * taille]]
        return Response({"total": total, "page": page, "taille": taille, "resultats": lignes})


def _cellule(valeur) -> str:
    """Neutralise l'injection de formule dans Excel (=, +, -, @)."""
    s = "" if valeur is None else str(valeur)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


class AdminNitaExportView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        reponse = HttpResponse(content_type="text/csv; charset=utf-8")
        reponse["Content-Disposition"] = 'attachment; filename="paiements_nita.csv"'
        reponse.write("﻿")  # BOM : Excel lit correctement les accents
        w = csv.writer(reponse, delimiter=";")
        w.writerow(["Date", "Confirmé le", "Élève", "Téléphone", "Montant FCFA", "Durée (j)",
                    "Statut", "Référence NITA", "Request ID", "Payeur", "Commission"])
        for p in _filtrer(request).iterator():
            l = _ligne(p)
            w.writerow([_cellule(x) for x in (
                l["date"], l["date_confirmation"] or "", l["eleve"], l["telephone"], l["montant"],
                l["duree_jours"], l["statut_label"], l["reference"], l["request_id"], l["payeur"], "non disponible")])
        return reponse
