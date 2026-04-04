from django.db import models
from django.contrib.auth.models import User


# ─────────────────────────────
# 1. ESPECIE
# ─────────────────────────────
class Especie(models.Model):
    nombre = models.CharField(
        max_length=60,
        unique=True,
        verbose_name='Especie'
    )

    class Meta:
        ordering = ('nombre',)
        verbose_name = 'Especie'
        verbose_name_plural = 'Especies'

    def __str__(self):
        return self.nombre


# ─────────────────────────────
# 2. RAZA
# ─────────────────────────────
class Raza(models.Model):
    especie = models.ForeignKey(
        Especie,
        on_delete=models.CASCADE,
        related_name='razas',
        verbose_name='Especie'
    )
    nombre = models.CharField(
        max_length=80,
        verbose_name='Raza'
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name='Descripción'
    )

    class Meta:
        ordering = ('especie', 'nombre')
        verbose_name = 'Raza'
        verbose_name_plural = 'Razas'
        unique_together = ('especie', 'nombre')

    def __str__(self):
        return f'{self.nombre} ({self.especie})'


# ─────────────────────────────
# 3. POTRERO
# ─────────────────────────────
class Potrero(models.Model):
    nombre = models.CharField(
        max_length=80,
        verbose_name='Potrero / Lote'
    )
    area_hectareas = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Área (ha)'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )

    class Meta:
        ordering = ('nombre',)
        verbose_name = 'Potrero'
        verbose_name_plural = 'Potreros'

    def __str__(self):
        return self.nombre