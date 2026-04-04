from django import forms
from .models import Animal, Raza


class AnimalForm(forms.ModelForm):

    class Meta:
        model = Animal
        exclude = ['fecha_registro', 'fecha_modificacion', 'usuario_registro']
        widgets = {
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: BOV-001',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del animal (opcional)',
            }),
            'especie': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_especie',
            }),
            'raza': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_raza',
            }),
            'sexo': forms.Select(attrs={
                'class': 'form-control',
            }),
            'fecha_nacimiento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'fecha_ingreso': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'potrero_actual': forms.Select(attrs={
                'class': 'form-control',
            }),
            'madre': forms.Select(attrs={
                'class': 'form-control',
            }),
            'padre': forms.Select(attrs={
                'class': 'form-control',
            }),
            'estado': forms.Select(attrs={
                'class': 'form-control',
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones generales...',
            }),
            'imagen': forms.FileInput(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Filtrar madre y padre
        self.fields['madre'].queryset = Animal.objects.filter(
            sexo='H', estado='ACTIVO'
        )
        self.fields['padre'].queryset = Animal.objects.filter(
            sexo='M', estado='ACTIVO'
        )

        # Hacer algunos campos opcionales
        self.fields['nombre'].required = False
        self.fields['potrero_actual'].required = False
        self.fields['madre'].required = False
        self.fields['padre'].required = False
        self.fields['observaciones'].required = False
        self.fields['imagen'].required = False