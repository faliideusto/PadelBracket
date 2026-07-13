from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.db import models
from tournaments.models import Pareja,Partido
from clubs.models import Club

class RegistroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=100,
        required=True,
        label="Nombre"
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label="Apellidos"
    )
    email = forms.EmailField(
        required=True,
        label="Correo electrónico"
    )
    rol = forms.ChoiceField(
        choices=[
            ('organizador', 'Organizador'),
            ('jugador', 'Jugador'),
        ],
        label="Rol"
    )

    username = forms.CharField(label="Nombre de usuario")
    password1 = forms.CharField(label="Contraseña", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Repetir contraseña", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'rol', 'password1', 'password2']

class CrearParejaForm(forms.Form):
    nombre_pareja = forms.CharField(
        max_length=100,
        label="Nombre de la pareja"
    )
    username_companero = forms.CharField(
        max_length=150,
        label="Nombre de usuario del compañero"
    )

from tournaments.models import Pareja

class InscripcionTorneoForm(forms.Form):
    pareja = forms.ModelChoiceField(
        queryset=Pareja.objects.none(),
        label="Selecciona una pareja"
    )

    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario', None)
        super().__init__(*args, **kwargs)

        if usuario:
            self.fields['pareja'].queryset = Pareja.objects.filter(
                models.Q(jugador_1=usuario) | models.Q(jugador_2=usuario)
            )

class CrearTorneoForm(forms.Form):
    nombre = forms.CharField(
        max_length=100,
        label="Nombre del torneo"
    )
    club = forms.ModelChoiceField(
        queryset=Club.objects.all(),
        label="Club"
    )
    fecha_inicio = forms.DateField(
        label="Fecha de inicio",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    fecha_fin = forms.DateField(
        label="Fecha de fin",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    estado = forms.ChoiceField(
        choices=[
            ('abierto', 'Abierto'),
            ('cerrado', 'Cerrado'),
            ('finalizado', 'Finalizado'),
        ],
        label="Estado"
    )
    max_parejas = forms.IntegerField(
        label="Máximo de parejas",
        min_value=2
    )

class EditarPartidoForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = ['pista', 'fecha_partido', 'hora_partido', 'resultado', 'ganador']
        labels = {
            'pista': 'Pista',
            'fecha_partido': 'Fecha del partido',
            'hora_partido': 'Hora del partido',
            'resultado': 'Resultado',
            'ganador': 'Ganador',
        }
        widgets = {
            'fecha_partido': forms.DateInput(attrs={'type': 'date'}),
            'hora_partido': forms.TimeInput(attrs={'type': 'time'}),
        }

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