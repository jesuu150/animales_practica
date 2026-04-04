from django.contrib import admin
from .models import (
    Especie,
    Raza,
    Potrero,
    Animal,
    RegistroPeso,
    RegistroAlimentacion,
    Vacuna,
    AplicacionVacuna,
    HistoriaClinica,
    EventoReproductivo,
    RegistroLeche,
    MovimientoEconomico,
)


@admin.register(Especie)
class EspecieAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Raza)
class RazaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'especie')
    list_filter = ('especie',)
    search_fields = ('nombre',)


@admin.register(Potrero)
class PotreroAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'area_hectareas', 'activo')
    list_filter = ('activo',)
    search_fields = ('nombre',)


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'especie', 'raza',
                    'sexo', 'estado', 'potrero_actual')
    list_filter = ('especie', 'sexo', 'estado')
    search_fields = ('codigo', 'nombre')


@admin.register(RegistroPeso)
class RegistroPesoAdmin(admin.ModelAdmin):
    list_display = ('animal', 'fecha', 'peso_kg', 'condicion_corporal')
    list_filter = ('fecha',)
    search_fields = ('animal__codigo',)


@admin.register(RegistroAlimentacion)
class RegistroAlimentacionAdmin(admin.ModelAdmin):
    list_display = ('animal', 'fecha', 'alimento', 'cantidad_kg')
    search_fields = ('animal__codigo', 'alimento')


@admin.register(Vacuna)
class VacunaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'enfermedad_previene', 'laboratorio')
    search_fields = ('nombre',)


@admin.register(AplicacionVacuna)
class AplicacionVacunaAdmin(admin.ModelAdmin):
    list_display = ('animal', 'vacuna', 'fecha_aplicacion', 'fecha_proxima')
    list_filter = ('vacuna',)
    search_fields = ('animal__codigo',)


@admin.register(HistoriaClinica)
class HistoriaClinicaAdmin(admin.ModelAdmin):
    list_display = ('animal', 'diagnostico', 'fecha_inicio', 'estado_clinico')
    list_filter = ('estado_clinico',)
    search_fields = ('animal__codigo', 'diagnostico')


@admin.register(EventoReproductivo)
class EventoReproductivoAdmin(admin.ModelAdmin):
    list_display = ('animal', 'tipo_evento', 'fecha', 'resultado')
    list_filter = ('tipo_evento', 'resultado')
    search_fields = ('animal__codigo',)


@admin.register(RegistroLeche)
class RegistroLecheAdmin(admin.ModelAdmin):
    list_display = ('animal', 'fecha', 'turno', 'litros')
    list_filter = ('turno',)
    search_fields = ('animal__codigo',)


@admin.register(MovimientoEconomico)
class MovimientoEconomicoAdmin(admin.ModelAdmin):
    list_display = ('tipo', 'concepto', 'fecha', 'valor', 'animal')
    list_filter = ('tipo',)
    search_fields = ('concepto',)