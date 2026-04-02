from django.contrib import admin
from django.contrib.auth.models import Permission
from general.models import Sede,Zona,Bloque,Espacio_fisico, Facultad,Programa,Ciudad, Estado, Tipodoc, Persona, EstadoProceso,UnidadOrgnizacional, EstructuraOrganica,Cargo,FuncionarioCargo,TipoVinculacion,PersonaVinculacion,Visitante,TipoVisita

# Register your models here.

admin.site.register(Permission)
admin.site.register(Estado)
admin.site.register(Ciudad)
admin.site.register(Sede)
admin.site.register(Facultad)
admin.site.register(Programa)
admin.site.register(Tipodoc)
admin.site.register(Persona)
admin.site.register(TipoVinculacion)
admin.site.register(PersonaVinculacion)
admin.site.register(EstadoProceso)
admin.site.register(UnidadOrgnizacional)
admin.site.register(EstructuraOrganica)
admin.site.register(Cargo)
admin.site.register(FuncionarioCargo)
admin.site.register(Zona)
admin.site.register(Bloque)
admin.site.register(Espacio_fisico)
admin.site.register(Visitante)
admin.site.register(TipoVisita)