from django import forms
from django.contrib import admin
from .models import Torneo, Pareja, Inscripcion, Partido


@admin.register(Torneo)
class TorneoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'club', 'organizador', 'fecha_inicio', 'fecha_fin', 'estado', 'max_parejas')
    list_filter = ('estado', 'club')
    search_fields = ('nombre',)


@admin.register(Pareja)
class ParejaAdmin(admin.ModelAdmin):
    list_display = ('nombre_pareja', 'jugador_1', 'jugador_2')
    search_fields = ('nombre_pareja', 'jugador_1__username', 'jugador_2__username')


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ('torneo', 'pareja', 'fecha_inscripcion', 'estado')
    list_filter = ('estado', 'torneo')


class PartidoAdminForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['ganador'].queryset = Pareja.objects.none()

        if self.instance and self.instance.pk:
            parejas_validas = []

            if self.instance.pareja_a:
                parejas_validas.append(self.instance.pareja_a.pk)

            if self.instance.pareja_b:
                parejas_validas.append(self.instance.pareja_b.pk)

            self.fields['ganador'].queryset = Pareja.objects.filter(pk__in=parejas_validas)


@admin.register(Partido)
class PartidoAdmin(admin.ModelAdmin):
    form = PartidoAdminForm
    list_display = ('torneo', 'pareja_a', 'pareja_b', 'ganador', 'ronda', 'fecha_partido', 'hora_partido')
    list_filter = ('torneo', 'ronda')