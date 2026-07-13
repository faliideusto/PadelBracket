from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.iniciar_sesion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('crear-pareja/', views.crear_pareja, name='crear_pareja'),
    path('torneo/<int:torneo_id>/inscribirse/', views.inscribirse_torneo, name='inscribirse_torneo'),
    path('crear-torneo/', views.crear_torneo, name='crear_torneo'),
    path('mis-torneos/', views.mis_torneos, name='mis_torneos'),
    path('torneo/<int:torneo_id>/editar/', views.editar_torneo, name='editar_torneo'),
    path('torneo/<int:torneo_id>/eliminar/', views.eliminar_torneo, name='eliminar_torneo'),
    path('torneo/<int:torneo_id>/inscripciones/', views.gestionar_inscripciones, name='gestionar_inscripciones'),
    path('inscripcion/<int:inscripcion_id>/eliminar/', views.eliminar_inscripcion, name='eliminar_inscripcion'),
    path('torneo/<int:torneo_id>/generar-cuadro/', views.generar_cuadro, name='generar_cuadro'),
    path('partido/<int:partido_id>/editar/', views.editar_partido, name='editar_partido'),
]