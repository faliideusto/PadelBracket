from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from clubs.models import Club


class Torneo(models.Model):
    ESTADOS = [
        ('abierto', 'Abierto'),
        ('cerrado', 'Cerrado'),
        ('finalizado', 'Finalizado'),
    ]

    club = models.ForeignKey(Club, on_delete=models.CASCADE)
    organizador = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    estado = models.CharField(max_length=30, choices=ESTADOS)
    max_parejas = models.IntegerField()

    class Meta:
        verbose_name = "Torneo"
        verbose_name_plural = "Torneos"

    def clean(self):
        if self.fecha_fin < self.fecha_inicio:
            raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio.")

    def __str__(self):
        return self.nombre


class Pareja(models.Model):
    jugador_1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='parejas_jugador_1')
    jugador_2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='parejas_jugador_2')
    nombre_pareja = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Pareja"
        verbose_name_plural = "Parejas"

    def clean(self):
        if self.jugador_1 == self.jugador_2:
            raise ValidationError("Una pareja no puede estar formada por el mismo jugador dos veces.")

    def __str__(self):
        return self.nombre_pareja


class Inscripcion(models.Model):
    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE)
    pareja = models.ForeignKey(Pareja, on_delete=models.CASCADE)
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=30)

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        unique_together = ('torneo', 'pareja')

    def __str__(self):
        return f"{self.pareja} - {self.torneo}"


class Partido(models.Model):
    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE)
    pareja_a = models.ForeignKey(
        Pareja,
        on_delete=models.CASCADE,
        related_name='partidos_como_a',
        null=True,
        blank=True
    )
    pareja_b = models.ForeignKey(
        Pareja,
        on_delete=models.CASCADE,
        related_name='partidos_como_b',
        null=True,
        blank=True
    )
    ganador = models.ForeignKey(
        Pareja,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partidos_ganados'
    )
    ronda = models.CharField(max_length=50)
    orden_ronda = models.IntegerField(default=1)
    siguiente_partido = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partidos_previos'
    )
    posicion_siguiente = models.CharField(
        max_length=1,
        choices=[('A', 'A'), ('B', 'B')],
        null=True,
        blank=True
    )
    pista = models.CharField(max_length=50, blank=True, null=True)
    fecha_partido = models.DateField(null=True, blank=True)
    hora_partido = models.TimeField(null=True, blank=True)
    resultado = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        verbose_name = "Partido"
        verbose_name_plural = "Partidos"

    def __str__(self):
        pareja_a = self.pareja_a.nombre_pareja if self.pareja_a else "Pendiente"
        pareja_b = self.pareja_b.nombre_pareja if self.pareja_b else "Pendiente"
        return f"{pareja_a} vs {pareja_b}"
    
    def clean(self):
        if self.pareja_a and self.pareja_b and self.pareja_a == self.pareja_b:
            raise ValidationError("Un partido no puede enfrentar a la misma pareja.")

        if self.ganador and self.ganador not in [self.pareja_a, self.pareja_b]:
            raise ValidationError("La pareja ganadora debe ser una de las participantes del partido.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

        if self.ganador and self.siguiente_partido:
            siguiente = self.siguiente_partido

            if self.posicion_siguiente == 'A':
                siguiente.pareja_a = self.ganador
            elif self.posicion_siguiente == 'B':
                siguiente.pareja_b = self.ganador

            super(Partido, siguiente).save(update_fields=['pareja_a', 'pareja_b'])