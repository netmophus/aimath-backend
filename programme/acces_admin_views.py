"""
Administration des droits d'accès (Gratuit / Premium) — réservée au rôle admin.

GET  /api/admin/acces/rubriques/   clés, libellés, politique par défaut (code + base)
PUT  /api/admin/acces/politique/   modifie la politique par défaut (sans redéploiement)
POST /api/admin/acces/appliquer/   applique des droits à des leçons : portée « tout », « matiere »,
                                   « classe » (niveau[, série]), « programme » ou « lecon » (ids)
"""

from django.db import transaction
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from comptes.permissions import IsAdminRole

from .acces import (
    CLES_ACCES, GRATUIT, PREMIUM, POLITIQUE_DEFAUT, RUBRIQUES_ACCES, est_tout_gratuit, normaliser_droits, politique_globale,
)
from .models import Exercice, Lecon, PolitiqueAcces


class AdminAccesRubriquesView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response({
            "rubriques": [{"cle": k, "libelle": l} for k, l in RUBRIQUES_ACCES],
            "politique_code": POLITIQUE_DEFAUT,
            "politique": politique_globale(),
        })


class PolitiqueSerializer(serializers.Serializer):
    rubriques = serializers.DictField(child=serializers.ChoiceField(choices=[GRATUIT, PREMIUM]))

    def validate_rubriques(self, v):
        inconnues = set(v) - set(CLES_ACCES)
        if inconnues:
            raise serializers.ValidationError(f"Rubriques inconnues : {', '.join(sorted(inconnues))}.")
        return v


class AdminAccesPolitiqueView(APIView):
    permission_classes = [IsAdminRole]

    def put(self, request):
        s = PolitiqueSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        ligne = PolitiqueAcces.objects.first() or PolitiqueAcces()
        ligne.rubriques = normaliser_droits(s.validated_data["rubriques"])
        ligne.save()
        return Response({"politique": politique_globale()})


class AppliquerSerializer(serializers.Serializer):
    portee = serializers.ChoiceField(choices=["tout", "matiere", "classe", "programme", "lecon"])
    ids = serializers.ListField(child=serializers.IntegerField(), required=False)
    niveau = serializers.IntegerField(required=False)
    serie = serializers.IntegerField(required=False, allow_null=True)
    # « defaut » (politique par défaut), « tout_gratuit », « tout_premium » ou « personnalise » (droits fournis).
    politique = serializers.ChoiceField(choices=["defaut", "tout_gratuit", "tout_premium", "personnalise"])
    droits = serializers.DictField(child=serializers.ChoiceField(choices=[GRATUIT, PREMIUM]), required=False)
    reinitialiser_exercices = serializers.BooleanField(default=False)
    seulement_publiees = serializers.BooleanField(default=False)

    def validate(self, d):
        if d["portee"] in ("matiere", "programme", "lecon") and not d.get("ids"):
            raise serializers.ValidationError("Les identifiants (ids) sont requis pour cette portée.")
        if d["portee"] == "classe" and "niveau" not in d:
            raise serializers.ValidationError("Le niveau est requis pour la portée « classe ».")
        if d["politique"] == "personnalise" and not d.get("droits"):
            raise serializers.ValidationError("Les droits sont requis pour une politique personnalisée.")
        return d


class AdminAccesAppliquerView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request):
        s = AppliquerSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        qs = Lecon.objects.all()
        prog = "notion__chapitre__theme__programme"
        if d["portee"] == "matiere":
            qs = qs.filter(**{f"{prog}__matiere_id__in": d["ids"]})
        elif d["portee"] == "classe":
            qs = qs.filter(**{f"{prog}__niveau_id": d["niveau"]})
            if "serie" in d:
                qs = qs.filter(**{f"{prog}__serie_id": d["serie"]})
        elif d["portee"] == "programme":
            qs = qs.filter(**{f"{prog}__id__in": d["ids"]})
        elif d["portee"] == "lecon":
            qs = qs.filter(id__in=d["ids"])
        if d["seulement_publiees"]:
            qs = qs.filter(statut=Lecon.Statut.PUBLIE)

        if d["politique"] == "tout_gratuit":
            droits = {k: GRATUIT for k in CLES_ACCES}
        elif d["politique"] == "tout_premium":
            droits = {k: PREMIUM for k in CLES_ACCES}
        elif d["politique"] == "personnalise":
            inconnues = set(d["droits"]) - set(CLES_ACCES)
            if inconnues:
                return Response({"droits": f"Rubriques inconnues : {', '.join(sorted(inconnues))}."}, status=status.HTTP_400_BAD_REQUEST)
            droits = politique_globale() | d["droits"]
        else:
            droits = politique_globale()

        with transaction.atomic():
            ids = list(qs.values_list("pk", flat=True))
            Lecon.objects.filter(pk__in=ids).update(acces_rubriques=droits, est_gratuit=est_tout_gratuit(droits))
            if d["reinitialiser_exercices"]:
                Exercice.objects.filter(lecon_id__in=ids).update(acces_enonce="herite", acces_corrige="herite")
        return Response({"lecons_modifiees": len(ids), "droits": droits})
