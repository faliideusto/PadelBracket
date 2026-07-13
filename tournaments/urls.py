from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_torneos, name='lista_torneos'),
    path('torneo/<int:torneo_id>/', views.detalle_torneo, name='detalle_torneo'),
]