from django.urls import path

from . import contenu_views as v

urlpatterns = [
    path("moi/", v.MoiView.as_view()),
    path("arbre/", v.ArbreView.as_view()),
    path("lecons/<int:pk>/", v.LeconView.as_view()),
    path("lecons/<int:pk>/exercices/", v.ExercicesView.as_view()),
    path("lecons/<int:pk>/versions/", v.VersionsView.as_view()),
    path("lecons/<int:pk>/versions/<int:vid>/", v.VersionDetailView.as_view()),
    path("lecons/<int:pk>/restaurer/", v.RestaurerView.as_view()),
    path("notions/<int:pk>/lecon/", v.CreerLeconView.as_view()),
    path("glossaire/", v.GlossaireView.as_view()),
    path("glossaire/<int:pk>/", v.GlossaireDetailView.as_view()),
    path("journal/", v.JournalView.as_view()),
]
