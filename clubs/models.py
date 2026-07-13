from django.db import models


class Club(models.Model):
    nombre = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=100)
    direccion = models.CharField(max_length=200)

    class Meta:
        verbose_name = "Club"
        verbose_name_plural = "Clubes"

    def __str__(self):
        return self.nombre