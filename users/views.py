from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from .forms import RegistroUsuarioForm
from .models import Perfil
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import CrearParejaForm, InscripcionTorneoForm, CrearTorneoForm
from tournaments.models import Pareja, Inscripcion, Torneo, Partido
import math
from django.db import transaction
from .forms import CrearParejaForm, InscripcionTorneoForm, CrearTorneoForm, EditarPartidoForm

def registro(request):
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            usuario = form.save()

            perfil, created = Perfil.objects.get_or_create(user=usuario)
            perfil.rol = form.cleaned_data['rol']
            perfil.save()

            return redirect('login')
    else:
        form = RegistroUsuarioForm()

    return render(request, 'users/registro.html', {'form': form})


def iniciar_sesion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            return redirect('lista_torneos')
    else:
        form = AuthenticationForm()

    return render(request, 'users/login.html', {'form': form})

def cerrar_sesion(request):
    logout(request)
    return redirect('lista_torneos')

@login_required
def crear_pareja(request):
    if request.method == 'POST':
        form = CrearParejaForm(request.POST)
        if form.is_valid():
            nombre_pareja = form.cleaned_data['nombre_pareja']
            username_companero = form.cleaned_data['username_companero']

            try:
                companero = User.objects.get(username=username_companero)
            except User.DoesNotExist:
                messages.error(request, "El usuario indicado no existe.")
                return render(request, 'users/crear_pareja.html', {'form': form})

            if companero == request.user:
                messages.error(request, "No puedes crear una pareja contigo mismo.")
                return render(request, 'users/crear_pareja.html', {'form': form})

            Pareja.objects.create(
                jugador_1=request.user,
                jugador_2=companero,
                nombre_pareja=nombre_pareja
            )

            messages.success(request, "Pareja creada correctamente.")
            return redirect('lista_torneos')
    else:
        form = CrearParejaForm()

    return render(request, 'users/crear_pareja.html', {'form': form})

@login_required
def inscribirse_torneo(request, torneo_id):
    torneo = get_object_or_404(Torneo, id=torneo_id)
    if torneo.estado != 'abierto':
        messages.error(request, "Las inscripciones para este torneo están cerradas.")
        return redirect('detalle_torneo', torneo_id=torneo.id)
    if request.method == 'POST':
        form = InscripcionTorneoForm(request.POST, usuario=request.user)
        if form.is_valid():
            pareja = form.cleaned_data['pareja']

            if Inscripcion.objects.filter(torneo=torneo, pareja=pareja).exists():
                messages.error(request, "Esa pareja ya está inscrita en este torneo.")
                return render(request, 'users/inscribirse_torneo.html', {
                    'form': form,
                    'torneo': torneo
                })

            Inscripcion.objects.create(
                torneo=torneo,
                pareja=pareja,
                estado='confirmada'
            )

            messages.success(request, "Inscripción realizada correctamente.")
            return redirect('detalle_torneo', torneo_id=torneo.id)
    else:
        form = InscripcionTorneoForm(usuario=request.user)

    return render(request, 'users/inscribirse_torneo.html', {
        'form': form,
        'torneo': torneo
    })

@login_required
def crear_torneo(request):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden crear torneos.")
        return redirect('lista_torneos')

    if request.method == 'POST':
        form = CrearTorneoForm(request.POST)
        if form.is_valid():
            Torneo.objects.create(
                nombre=form.cleaned_data['nombre'],
                club=form.cleaned_data['club'],
                organizador=request.user,
                fecha_inicio=form.cleaned_data['fecha_inicio'],
                fecha_fin=form.cleaned_data['fecha_fin'],
                estado=form.cleaned_data['estado'],
                max_parejas=form.cleaned_data['max_parejas']
            )

            messages.success(request, "Torneo creado correctamente.")
            return redirect('lista_torneos')
    else:
        form = CrearTorneoForm()

    return render(request, 'users/crear_torneo.html', {'form': form})

@login_required
def mis_torneos(request):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    torneos = Torneo.objects.filter(organizador=request.user)

    return render(request, 'users/mis_torneos.html', {
        'torneos': torneos
    })

@login_required
def editar_torneo(request, torneo_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    torneo = get_object_or_404(Torneo, id=torneo_id, organizador=request.user)

    if request.method == 'POST':
        form = CrearTorneoForm(request.POST)
        if form.is_valid():
            torneo.nombre = form.cleaned_data['nombre']
            torneo.club = form.cleaned_data['club']
            torneo.fecha_inicio = form.cleaned_data['fecha_inicio']
            torneo.fecha_fin = form.cleaned_data['fecha_fin']
            torneo.estado = form.cleaned_data['estado']
            torneo.max_parejas = form.cleaned_data['max_parejas']
            torneo.save()

            messages.success(request, "Torneo actualizado correctamente.")
            return redirect('mis_torneos')
    else:
        form = CrearTorneoForm(initial={
            'nombre': torneo.nombre,
            'club': torneo.club,
            'fecha_inicio': torneo.fecha_inicio,
            'fecha_fin': torneo.fecha_fin,
            'estado': torneo.estado,
            'max_parejas': torneo.max_parejas,
        })

    return render(request, 'users/editar_torneo.html', {
        'form': form,
        'torneo': torneo
    })

@login_required
def eliminar_torneo(request, torneo_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    torneo = get_object_or_404(Torneo, id=torneo_id, organizador=request.user)

    if request.method == 'POST':
        torneo.delete()
        messages.success(request, "Torneo eliminado correctamente.")
        return redirect('mis_torneos')

    return render(request, 'users/eliminar_torneo.html', {
        'torneo': torneo
    })
    
@login_required
def gestionar_inscripciones(request, torneo_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    torneo = get_object_or_404(Torneo, id=torneo_id, organizador=request.user)
    inscripciones = Inscripcion.objects.filter(torneo=torneo)

    return render(request, 'users/gestionar_inscripciones.html', {
        'torneo': torneo,
        'inscripciones': inscripciones
    })

@login_required
def eliminar_inscripcion(request, inscripcion_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    inscripcion = get_object_or_404(Inscripcion, id=inscripcion_id)
    torneo = inscripcion.torneo

    if torneo.organizador != request.user:
        messages.error(request, "No tienes permiso para modificar este torneo.")
        return redirect('lista_torneos')

    if request.method == 'POST':
        inscripcion.delete()
        messages.success(request, "Inscripción eliminada correctamente.")
        return redirect('gestionar_inscripciones', torneo_id=torneo.id)

    return render(request, 'users/eliminar_inscripcion.html', {
        'inscripcion': inscripcion,
        'torneo': torneo
    })

@login_required
def generar_cuadro(request, torneo_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    torneo = get_object_or_404(Torneo, id=torneo_id, organizador=request.user)

    inscripciones = list(Inscripcion.objects.filter(torneo=torneo).select_related('pareja'))

    if len(inscripciones) < 2:
        messages.error(request, "Debe haber al menos 2 parejas inscritas para generar el cuadro.")
        return redirect('gestionar_inscripciones', torneo_id=torneo.id)

    if Partido.objects.filter(torneo=torneo).exists():
        messages.error(request, "Este torneo ya tiene partidos generados.")
        return redirect('gestionar_inscripciones', torneo_id=torneo.id)

    parejas = [inscripcion.pareja for inscripcion in inscripciones]

    # Calcular siguiente potencia de 2
    total_parejas = len(parejas)
    tamano_cuadro = 2 ** math.ceil(math.log2(total_parejas))

    # Añadir BYEs si hacen falta
    byes_necesarios = tamano_cuadro - total_parejas
    for i in range(byes_necesarios):
        pareja_bye = Pareja.objects.create(
            jugador_1=request.user,
            jugador_2=request.user,
            nombre_pareja=f"BYE {i+1}"
        )
        parejas.append(pareja_bye)

    # Crear todas las rondas
    rondas = []
    partidos_en_ronda = tamano_cuadro // 2

    while partidos_en_ronda >= 1:
        rondas.append(partidos_en_ronda)
        partidos_en_ronda //= 2

    nombres_ronda = []
    for partidos in rondas:
        if partidos == 1:
            nombres_ronda.append("Final")
        elif partidos == 2:
            nombres_ronda.append("Semifinal")
        elif partidos == 4:
            nombres_ronda.append("Cuartos")
        elif partidos == 8:
            nombres_ronda.append("Octavos")
        else:
            nombres_ronda.append(f"Ronda de {partidos * 2}")

    partidos_creados = {}

    with transaction.atomic():
        # Crear todos los partidos vacíos
        for idx_ronda, cantidad_partidos in enumerate(rondas):
            nombre_ronda = nombres_ronda[idx_ronda]
            partidos_creados[nombre_ronda] = []

            for orden in range(1, cantidad_partidos + 1):
                partido = Partido.objects.create(
                    torneo=torneo,
                    ronda=nombre_ronda,
                    orden_ronda=orden
                )
                partidos_creados[nombre_ronda].append(partido)

        # Enlazar partidos con su siguiente partido
        for i in range(len(nombres_ronda) - 1):
            ronda_actual = nombres_ronda[i]
            ronda_siguiente = nombres_ronda[i + 1]

            partidos_actuales = partidos_creados[ronda_actual]
            partidos_siguientes = partidos_creados[ronda_siguiente]

            for idx, partido in enumerate(partidos_actuales):
                siguiente = partidos_siguientes[idx // 2]
                partido.siguiente_partido = siguiente
                partido.posicion_siguiente = 'A' if idx % 2 == 0 else 'B'
                partido.save()

        # Asignar parejas a la primera ronda evitando BYE vs BYE
        primera_ronda = partidos_creados[nombres_ronda[0]]

        parejas_reales = [p for p in parejas if not p.nombre_pareja.startswith("BYE")]
        parejas_bye = [p for p in parejas if p.nombre_pareja.startswith("BYE")]

        emparejamientos = []

        # Repartir los BYE entre el máximo número posible de parejas reales
        while parejas_bye and parejas_reales:
            pareja_real = parejas_reales.pop(0)
            bye = parejas_bye.pop(0)
            emparejamientos.append((pareja_real, bye))

        # Las parejas reales que sobren juegan entre sí
        while len(parejas_reales) >= 2:
            pareja_1 = parejas_reales.pop(0)
            pareja_2 = parejas_reales.pop(0)
            emparejamientos.append((pareja_1, pareja_2))

        # Asignar emparejamientos a los partidos de la primera ronda
        for i, partido in enumerate(primera_ronda):
            if i < len(emparejamientos):
                partido.pareja_a = emparejamientos[i][0]
                partido.pareja_b = emparejamientos[i][1]
                partido.save()

        # Resolver automáticamente los BYEs
        for partido in primera_ronda:
            pareja_a_es_bye = partido.pareja_a and partido.pareja_a.nombre_pareja.startswith("BYE")
            pareja_b_es_bye = partido.pareja_b and partido.pareja_b.nombre_pareja.startswith("BYE")

            if pareja_a_es_bye and not pareja_b_es_bye:
                partido.ganador = partido.pareja_b
            elif pareja_b_es_bye and not pareja_a_es_bye:
                partido.ganador = partido.pareja_a
            else:
                continue

            partido.resultado = "Victoria por BYE"
            partido.save()

            if partido.siguiente_partido:
                if partido.posicion_siguiente == 'A':
                    partido.siguiente_partido.pareja_a = partido.ganador
                elif partido.posicion_siguiente == 'B':
                    partido.siguiente_partido.pareja_b = partido.ganador
                partido.siguiente_partido.save()
    
    torneo.estado = 'cerrado'
    torneo.save()
    messages.success(request, "Cuadro generado correctamente.")

    return redirect('detalle_torneo', torneo_id=torneo.id)

@login_required
def editar_partido(request, partido_id):
    perfil = Perfil.objects.get(user=request.user)

    if perfil.rol != 'organizador':
        messages.error(request, "Solo los organizadores pueden acceder a esta sección.")
        return redirect('lista_torneos')

    partido = get_object_or_404(Partido, id=partido_id)
    torneo = partido.torneo

    if torneo.organizador != request.user:
        messages.error(request, "No tienes permiso para modificar este torneo.")
        return redirect('lista_torneos')

    if request.method == 'POST':
        form = EditarPartidoForm(request.POST, instance=partido)
        if form.is_valid():
            form.save()
            messages.success(request, "Partido actualizado correctamente.")
            return redirect('detalle_torneo', torneo_id=torneo.id)
    else:
        form = EditarPartidoForm(instance=partido)

    return render(request, 'users/editar_partido.html', {
        'form': form,
        'partido': partido,
        'torneo': torneo
    })