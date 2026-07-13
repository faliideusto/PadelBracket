from django.shortcuts import render, get_object_or_404
from collections import OrderedDict
from .models import Torneo, Inscripcion, Partido


def lista_torneos(request):
    torneos = Torneo.objects.all()
    return render(request, 'tournaments/lista_torneos.html', {'torneos': torneos})


def detalle_torneo(request, torneo_id):
    torneo = get_object_or_404(Torneo, id=torneo_id)
    inscripciones = Inscripcion.objects.filter(torneo=torneo)

    partidos = Partido.objects.filter(torneo=torneo).order_by('id')

    partidos_por_ronda = OrderedDict()
    for partido in partidos:
        if partido.ronda not in partidos_por_ronda:
            partidos_por_ronda[partido.ronda] = []
        partidos_por_ronda[partido.ronda].append(partido)

    return render(request, 'tournaments/detalle_torneo.html', {
        'torneo': torneo,
        'inscripciones': inscripciones,
        'partidos_por_ronda': partidos_por_ronda,
    })