"""Gestion des jetons de service par l'administrateur (création affichée UNE fois, révocation immédiate)."""
from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from comptes.permissions import IsAdminRole

from .models_contenu import JetonContenu, JournalContenu


def _ligne(j: JetonContenu) -> dict:
    return {
        "id": j.id, "nom": j.nom, "niveau": j.niveau, "prefixe": j.prefixe, "cree_le": j.cree_le, "dernier_usage": j.dernier_usage,
        "expire_le": j.expire_le, "revoque_le": j.revoque_le, "actif": j.actif,
        "nb_operations": JournalContenu.objects.filter(jeton=j).count(),
    }


class CreationSerializer(serializers.Serializer):
    nom = serializers.CharField(max_length=80)
    niveau = serializers.ChoiceField(choices=JetonContenu.Niveau.values)
    duree_jours = serializers.IntegerField(required=False, min_value=1, max_value=365)


class AdminJetonsContenuView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response({"jetons": [_ligne(j) for j in JetonContenu.objects.all()]})

    def post(self, request):
        s = CreationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        expire = timezone.now() + timedelta(days=d["duree_jours"]) if d.get("duree_jours") else None
        jeton, clair = JetonContenu.generer(d["nom"], d["niveau"], cree_par=request.user, expire_le=expire)
        # Le jeton en clair n'est renvoyé QU'ICI, une seule fois : il n'est stocké nulle part.
        return Response({**_ligne(jeton), "jeton": clair}, status=201)


class AdminJetonContenuRevoquerView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        try:
            j = JetonContenu.objects.get(pk=pk)
        except JetonContenu.DoesNotExist:
            return Response({"detail": "Jeton introuvable."}, status=404)
        if j.revoque_le is None:
            j.revoque_le = timezone.now()
            j.save(update_fields=["revoque_le"])
        return Response(_ligne(j))


class AdminJournalContenuView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        n = min(int(request.query_params.get("limite", 100) or 100), 500)
        return Response({"journal": [
            {"id": j.id, "date": j.cree_le, "jeton": j.jeton_nom, "methode": j.methode, "chemin": j.chemin, "action": j.action,
             "statut": j.statut_http, "ip": j.ip} for j in JournalContenu.objects.all()[:n]]})
