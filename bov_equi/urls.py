from django.urls import path
from . import views

app_name = 'bov_equi'

urlpatterns = [

    # ── Dashboard ──────────────────────
    path(
        '',
        views.dashboard,
        name='dashboard'
    ),

    # ── Animales ───────────────────────
    path(
        'animales/',
        views.lista_animales,
        name='lista_animales'
    ),
    path(
        'animales/nuevo/',
        views.crear_animal,
        name='crear_animal'
    ),
    path(
        'animales/<int:pk>/',
        views.detalle_animal,
        name='detalle_animal'
    ),
    path(
        'animales/<int:pk>/editar/',
        views.editar_animal,
        name='editar_animal'
    ),

]