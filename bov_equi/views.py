from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import (
    Animal,
    Especie,
    Raza,
    Potrero,
    RegistroPeso,
    AplicacionVacuna,
    HistoriaClinica,
    EventoReproductivo,
    RegistroLeche,
    MovimientoEconomico,
)


# ─────────────────────────────
# DASHBOARD
# ─────────────────────────────
@login_required
def dashboard(request):
    total_animales = Animal.objects.filter(estado='ACTIVO').count()
    total_bovinos  = Animal.objects.filter(
        especie__nombre__icontains='bovino',
        estado='ACTIVO'
    ).count()
    total_equinos  = Animal.objects.filter(
        especie__nombre__icontains='equino',
        estado='ACTIVO'
    ).count()

    context = {
        'total_animales': total_animales,
        'total_bovinos':  total_bovinos,
        'total_equinos':  total_equinos,
    }
    return render(request, 'bov_equi/dashboard.html', context)


# ─────────────────────────────
# LISTA DE ANIMALES
# ─────────────────────────────
@login_required
def lista_animales(request):
    animales = Animal.objects.select_related(
        'especie', 'raza', 'potrero_actual'
    ).all()

    # Búsqueda
    buscar = request.GET.get('buscar', '')
    if buscar:
        animales = animales.filter(
            Q(codigo__icontains=buscar) |
            Q(nombre__icontains=buscar)
        )

    # Filtro por especie
    especie_id = request.GET.get('especie', '')
    if especie_id:
        animales = animales.filter(especie__id=especie_id)

    # Filtro por estado
    estado = request.GET.get('estado', '')
    if estado:
        animales = animales.filter(estado=estado)

    context = {
        'animales':  animales,
        'especies':  Especie.objects.all(),
        'estados':   Animal.ESTADOS,
        'buscar':    buscar,
        'especie_id': especie_id,
        'estado':    estado,
    }
    return render(request, 'bov_equi/lista_animales.html', context)


# ─────────────────────────────
# DETALLE DEL ANIMAL
# ─────────────────────────────
@login_required
def detalle_animal(request, pk):
    animal = get_object_or_404(
        Animal.objects.select_related(
            'especie', 'raza', 'potrero_actual', 'madre', 'padre'
        ),
        pk=pk
    )
    context = {
        'animal':      animal,
        'pesos':       animal.pesos.all()[:10],
        'vacunas':     animal.vacunaciones.select_related('vacuna').all()[:10],
        'clinica':     animal.historia_clinica.all()[:5],
        'eventos':     animal.eventos_reproductivos.all()[:10],
        'leche':       animal.produccion_leche.all()[:10],
    }
    return render(request, 'bov_equi/detalle_animal.html', context)


# ─────────────────────────────
# CREAR ANIMAL
# ─────────────────────────────
@login_required
def crear_animal(request):
    from .forms import AnimalForm
    form = AnimalForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        animal = form.save(commit=False)
        animal.usuario_registro = request.user
        animal.save()
        messages.success(request, f'Animal {animal.codigo} registrado exitosamente.')
        return redirect('bov_equi:detalle_animal', pk=animal.pk)

    return render(request, 'bov_equi/animal_form.html', {
        'form':   form,
        'titulo': 'Nuevo Animal',
    })


# ─────────────────────────────
# EDITAR ANIMAL
# ─────────────────────────────
@login_required
def editar_animal(request, pk):
    from .forms import AnimalForm
    animal = get_object_or_404(Animal, pk=pk)
    form = AnimalForm(
        request.POST or None,
        request.FILES or None,
        instance=animal
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Animal {animal.codigo} actualizado correctamente.')
        return redirect('bov_equi:detalle_animal', pk=animal.pk)

    return render(request, 'bov_equi/animal_form.html', {
        'form':   form,
        'titulo': f'Editar — {animal.codigo}',
        'animal': animal,
    })