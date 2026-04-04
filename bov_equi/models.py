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
    

    
    # ─────────────────────────────
# 4. ANIMAL
# ─────────────────────────────
class Animal(models.Model):

    SEXO = [
        ('M', 'Macho'),
        ('H', 'Hembra'),
    ]

    ESTADOS = [
        ('ACTIVO',   'Activo'),
        ('VENDIDO',  'Vendido'),
        ('MUERTO',   'Muerto'),
        ('DESCARTE', 'Descarte'),
    ]

    # Identificación
    codigo = models.CharField(
        max_length=30,
        unique=True,
        verbose_name='Código / Arete',
        help_text='Número único del animal (arete, chip, etc.)'
    )
    nombre = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        verbose_name='Nombre del animal'
    )
    especie = models.ForeignKey(
        Especie,
        on_delete=models.PROTECT,
        verbose_name='Especie'
    )
    raza = models.ForeignKey(
        Raza,
        on_delete=models.PROTECT,
        verbose_name='Raza'
    )
    sexo = models.CharField(
        max_length=1,
        choices=SEXO,
        verbose_name='Sexo'
    )
    fecha_nacimiento = models.DateField(
        verbose_name='Fecha de nacimiento'
    )
    fecha_ingreso = models.DateField(
        verbose_name='Fecha de ingreso'
    )

    # Ubicación
    potrero_actual = models.ForeignKey(
        Potrero,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Potrero actual'
    )

    # Filiación
    madre = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='crias_madre',
        verbose_name='Madre'
    )
    padre = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='crias_padre',
        verbose_name='Padre'
    )

    # Estado
    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default='ACTIVO',
        verbose_name='Estado'
    )

    # Imagen
    imagen = models.ImageField(
        upload_to='bov_equi/fotos/',
        blank=True,
        null=True,
        verbose_name='Foto del animal'
    )

    # Observaciones
    observaciones = models.TextField(
        blank=True,
        null=True,
        verbose_name='Observaciones'
    )

    # Auditoría
    fecha_registro = models.DateTimeField(
        auto_now_add=True
    )
    fecha_modificacion = models.DateTimeField(
        auto_now=True
    )
    usuario_registro = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Registrado por'
    )

    class Meta:
        ordering = ('especie', 'codigo')
        verbose_name = 'Animal'
        verbose_name_plural = 'Animales'

    def __str__(self):
        return f'{self.codigo} - {self.nombre or "Sin nombre"} ({self.especie})'

    @property
    def edad_meses(self):
        from datetime import date
        hoy = date.today()
        delta = hoy - self.fecha_nacimiento
        return int(delta.days / 30.44)

    @property
    def ultimo_peso(self):
        registro = self.pesos.order_by('-fecha').first()
        return registro.peso_kg if registro else None
    
    # ─────────────────────────────
# 5. REGISTRO DE PESO
# ─────────────────────────────
class RegistroPeso(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='pesos',
        verbose_name='Animal'
    )
    fecha = models.DateField(
        verbose_name='Fecha de pesaje'
    )
    peso_kg = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Peso (kg)'
    )
    condicion_corporal = models.IntegerField(
        blank=True,
        null=True,
        verbose_name='Condición corporal (1-5)',
        help_text='1 = muy flaco, 5 = muy gordo'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha',)
        verbose_name = 'Registro de peso'
        verbose_name_plural = 'Registros de peso'

    def __str__(self):
        return f'{self.animal.codigo} | {self.peso_kg} kg | {self.fecha}'

    @property
    def ganancia_desde_anterior(self):
        anterior = RegistroPeso.objects.filter(
            animal=self.animal,
            fecha__lt=self.fecha
        ).order_by('-fecha').first()
        if anterior:
            return round(float(self.peso_kg) - float(anterior.peso_kg), 2)
        return None


# ─────────────────────────────
# 6. REGISTRO DE ALIMENTACIÓN
# ─────────────────────────────
class RegistroAlimentacion(models.Model):

    FRECUENCIAS = [
        ('1', 'Una vez al día'),
        ('2', 'Dos veces al día'),
        ('3', 'Tres veces al día'),
        ('L', 'Libre acceso'),
    ]

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='alimentaciones',
        verbose_name='Animal'
    )
    fecha = models.DateField(
        verbose_name='Fecha'
    )
    alimento = models.CharField(
        max_length=120,
        verbose_name='Alimento suministrado'
    )
    cantidad_kg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name='Cantidad (kg)'
    )
    frecuencia = models.CharField(
        max_length=2,
        choices=FRECUENCIAS,
        default='2',
        verbose_name='Frecuencia'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha',)
        verbose_name = 'Registro de alimentación'
        verbose_name_plural = 'Registros de alimentación'

    def __str__(self):
        return f'{self.animal.codigo} | {self.alimento} | {self.fecha}'
    

    # ─────────────────────────────
# 7. VACUNA (catálogo)
# ─────────────────────────────
class Vacuna(models.Model):
    nombre = models.CharField(
        max_length=120,
        verbose_name='Vacuna'
    )
    enfermedad_previene = models.CharField(
        max_length=120,
        blank=True,
        null=True,
        verbose_name='Enfermedad que previene'
    )
    dosis_ml = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Dosis recomendada (ml)'
    )
    intervalo_dias = models.IntegerField(
        blank=True,
        null=True,
        verbose_name='Días entre dosis'
    )
    laboratorio = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        verbose_name='Laboratorio'
    )

    class Meta:
        ordering = ('nombre',)
        verbose_name = 'Vacuna'
        verbose_name_plural = 'Vacunas'

    def __str__(self):
        return self.nombre


# ─────────────────────────────
# 8. APLICACIÓN DE VACUNA
# ─────────────────────────────
class AplicacionVacuna(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='vacunaciones',
        verbose_name='Animal'
    )
    vacuna = models.ForeignKey(
        Vacuna,
        on_delete=models.PROTECT,
        verbose_name='Vacuna aplicada'
    )
    fecha_aplicacion = models.DateField(
        verbose_name='Fecha de aplicación'
    )
    fecha_proxima = models.DateField(
        blank=True,
        null=True,
        verbose_name='Próxima aplicación'
    )
    dosis_ml = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Dosis aplicada (ml)'
    )
    veterinario = models.CharField(
        max_length=120,
        blank=True,
        null=True,
        verbose_name='Veterinario / Aplicador'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha_aplicacion',)
        verbose_name = 'Aplicación de vacuna'
        verbose_name_plural = 'Aplicaciones de vacuna'

    def __str__(self):
        return f'{self.animal.codigo} | {self.vacuna} | {self.fecha_aplicacion}'


# ─────────────────────────────
# 9. HISTORIA CLÍNICA
# ─────────────────────────────
class HistoriaClinica(models.Model):

    ESTADOS = [
        ('ACTIVO',   'En tratamiento'),
        ('RESUELTO', 'Resuelto'),
        ('CRONICO',  'Crónico'),
    ]

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='historia_clinica',
        verbose_name='Animal'
    )
    diagnostico = models.CharField(
        max_length=200,
        verbose_name='Diagnóstico / Enfermedad'
    )
    fecha_inicio = models.DateField(
        verbose_name='Fecha de inicio'
    )
    fecha_fin = models.DateField(
        blank=True,
        null=True,
        verbose_name='Fecha de resolución'
    )
    estado_clinico = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default='ACTIVO',
        verbose_name='Estado'
    )
    tratamiento = models.TextField(
        blank=True,
        null=True,
        verbose_name='Tratamiento aplicado'
    )
    medicamento = models.CharField(
        max_length=120,
        blank=True,
        null=True,
        verbose_name='Medicamento'
    )
    costo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Costo ($)'
    )
    veterinario = models.CharField(
        max_length=120,
        blank=True,
        null=True,
        verbose_name='Veterinario'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha_inicio',)
        verbose_name = 'Historia clínica'
        verbose_name_plural = 'Historia clínica'

    def __str__(self):
        return f'{self.animal.codigo} | {self.diagnostico} | {self.fecha_inicio}'



# ─────────────────────────────
# 10. EVENTO REPRODUCTIVO
# ─────────────────────────────
class EventoReproductivo(models.Model):

    TIPOS = [
        ('CELO',  'Detección de celo'),
        ('MN',    'Monta natural'),
        ('IA',    'Inseminación artificial'),
        ('TE',    'Transferencia embrionaria'),
        ('DIAG',  'Diagnóstico de gestación'),
        ('PARTO', 'Parto'),
        ('OTRO',  'Otro'),
    ]

    RESULTADOS = [
        ('POSITIVO',  'Positivo'),
        ('NEGATIVO',  'Negativo'),
        ('PENDIENTE', 'Pendiente'),
    ]

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='eventos_reproductivos',
        verbose_name='Animal'
    )
    tipo_evento = models.CharField(
        max_length=10,
        choices=TIPOS,
        verbose_name='Tipo de evento'
    )
    fecha = models.DateField(
        verbose_name='Fecha'
    )
    resultado = models.CharField(
        max_length=10,
        choices=RESULTADOS,
        default='PENDIENTE',
        verbose_name='Resultado'
    )
    toro = models.ForeignKey(
        Animal,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='eventos_como_padre',
        verbose_name='Toro / Donante'
    )
    tecnico = models.CharField(
        max_length=120,
        blank=True,
        null=True,
        verbose_name='Técnico responsable'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha',)
        verbose_name = 'Evento reproductivo'
        verbose_name_plural = 'Eventos reproductivos'

    def __str__(self):
        return f'{self.animal.codigo} | {self.get_tipo_evento_display()} | {self.fecha}'


# ─────────────────────────────
# 11. REGISTRO DE LECHE
# ─────────────────────────────
class RegistroLeche(models.Model):

    TURNOS = [
        ('M', 'Mañana'),
        ('T', 'Tarde'),
        ('U', 'Único (total del día)'),
    ]

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='produccion_leche',
        verbose_name='Animal'
    )
    fecha = models.DateField(
        verbose_name='Fecha'
    )
    turno = models.CharField(
        max_length=1,
        choices=TURNOS,
        default='U',
        verbose_name='Turno'
    )
    litros = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Litros producidos'
    )
    observaciones = models.TextField(
        blank=True,
        null=True
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha', 'turno')
        verbose_name = 'Registro de leche'
        verbose_name_plural = 'Registros de leche'

    def __str__(self):
        return f'{self.animal.codigo} | {self.litros} L | {self.fecha}'


# ─────────────────────────────
# 12. MOVIMIENTO ECONÓMICO
# ─────────────────────────────
class MovimientoEconomico(models.Model):

    TIPOS = [
        ('INGRESO', 'Ingreso'),
        ('EGRESO',  'Egreso'),
    ]

    tipo = models.CharField(
        max_length=10,
        choices=TIPOS,
        verbose_name='Tipo'
    )
    concepto = models.CharField(
        max_length=120,
        verbose_name='Concepto'
    )
    animal = models.ForeignKey(
        Animal,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='movimientos',
        verbose_name='Animal (opcional)'
    )
    fecha = models.DateField(
        verbose_name='Fecha'
    )
    valor = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name='Valor ($)'
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name='Descripción'
    )
    comprobante = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        verbose_name='N° comprobante'
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ('-fecha',)
        verbose_name = 'Movimiento económico'
        verbose_name_plural = 'Movimientos económicos'

    def __str__(self):
        return f'{self.tipo} | {self.concepto} | ${self.valor} | {self.fecha}'