
from django import forms
from django.forms import ModelForm
from django.contrib.auth.models import User

from django.contrib.auth.forms import UserCreationForm

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm

class CustomPasswordChangeForm(PasswordChangeForm):
    class Meta:
        model = User
        fields = ['old_password', 'new_password1', 'new_password2']
      

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        if len(password) < 12:
            raise forms.ValidationError("La contraseña debe tener al menos 12 caracteres.")
        if not any(char.isdigit() for char in password):
            raise forms.ValidationError("La contraseña debe contener al menos un número.")
        if not any(char.isupper() for char in password):
            raise forms.ValidationError("La contraseña debe contener al menos una mayúscula.")
        if not any(char.islower() for char in password):
            raise forms.ValidationError("La contraseña debe contener al menos una minúscula.")
        if not any(char in "!@#$%^&*()-_=+[]{}|;:'\",.<>?/" for char in password):
            raise forms.ValidationError("La contraseña debe contener al menos un carácter especial.")
        return password



#para subir archivos generales



from general.models import (
    UnidadOrgnizacional,
    EstructuraOrganica,
    Sede,
    Zona,
    Bloque,
    Espacio_fisico,
    Cargo,
    Persona,
    FuncionarioCargo,
    TipoVinculacion,
    PersonaVinculacion,
	Visitante, 
	Estado, Ciudad, 

)


class UbicacionForm(forms.ModelForm):
    class Meta:
        model = Espacio_fisico
        fields = ['nombre', 'bloque']

    estado = forms.ModelChoiceField(queryset=Estado.objects.all(), required=True)
    ciudad = forms.ModelChoiceField(queryset=Ciudad.objects.none(), required=True)
    sede = forms.ModelChoiceField(queryset=Sede.objects.none(), required=True)
    zona = forms.ModelChoiceField(queryset=Zona.objects.none(), required=True)
    bloque = forms.ModelChoiceField(queryset=Bloque.objects.none(), required=True)


class PersonaForm(ModelForm):
	class Meta:
		model=Persona

		exclude = ['fecha', 'user']

		widgets = {
			'identificacion': forms.TextInput(attrs={ 'size':15,'class': 'form-control'}),
            'tipodoc': forms.Select(attrs={'class': 'form-control'}), 
            'nombre': forms.TextInput(attrs={'size':25,'class': 'form-control'}),
            'apellidos': forms.TextInput(attrs={'size':25,'class': 'form-control'}),
            'sexo': forms.Select(attrs={'class': 'form-control'}), 
            'nivelformacion': forms.Select(attrs={'class': 'form-control'}), 
            'direccion': forms.TextInput(attrs={'size':50,'class': 'form-control'}),
            'barrio': forms.TextInput(attrs={'size':30,'class': 'form-control'}),
            'ciudad': forms.Select(attrs={'class': 'form-control'}),   
            "fecha_nacimiento": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date",'class': 'form-control'}),   
			'correo_personal':forms.EmailInput(attrs={"type": "email",'size': 40,'class': 'form-control'}),
			'correo_institucional':forms.EmailInput(attrs={"type": "email",'size': 40,'class': 'form-control'}),
            'telefono_fijo': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'celular': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'celular_contacto': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'nombre_contacto': forms.TextInput(attrs={'size':20,'class': 'form-control'}),

        }		



class PersonaPerfilForm(ModelForm):
	class Meta:
		model=Persona

		exclude = ['fecha', 'user','activo']
		
		widgets = {
			'identificacion': forms.TextInput(attrs={'readonly':True, 'size':15,'class': 'form-control'}),
            'tipodoc': forms.Select(attrs={'readonly':True,'class': 'form-control'}), 
            'nombre': forms.TextInput(attrs={'readonly':True,'size':25,'class': 'form-control'}),
            'apellidos': forms.TextInput(attrs={'readonly':True,'size':25,'class': 'form-control'}),
            'sexo': forms.Select(attrs={'readonly':True,'class': 'form-control'}), 
            'nivelformacion': forms.Select(attrs={'readonly':True,'class': 'form-control'}), 
            'direccion': forms.TextInput(attrs={'size':50,'class': 'form-control'}),
            'barrio': forms.TextInput(attrs={'size':30,'class': 'form-control'}), 
            "fecha_nacimiento": forms.DateInput(format="%Y-%m-%d", attrs={'readonly':True,"type": "date",'class': 'form-control'}),   
            'ciudad': forms.Select(attrs={'class': 'form-control'}),  
			'correo_personal':forms.EmailInput(attrs={"type": "email",'size': 40,'class': 'form-control'}),
			'correo_institucional':forms.EmailInput(attrs={'readonly':True,"type": "email",'size': 40,'class': 'form-control'}),
            'telefono_fijo': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'celular': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'celular_contacto': forms.TextInput(attrs={'size':20,'class': 'form-control'}),
            'nombre_contacto': forms.TextInput(attrs={'size':20,'class': 'form-control'}),

        }


class PersonaAlumnoForm(ModelForm):
	class Meta:
		model=Persona		
		fields=('tipodoc','identificacion','nombre','apellidos','fecha_nacimiento','sexo','nivelformacion',
	  			'ciudad','direccion','barrio','correo_personal',
				'correo_institucional','telefono_fijo','celular',
				'nombre_contacto','celular_contacto')
		
		widgets = {
            "fecha_nacimiento": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
			'correo_personal':forms.EmailInput(attrs={"type": "email",'size': 40}),
			'correo_institucional':forms.EmailInput(attrs={"type": "email",'size': 40,})
		}
    

class NewUserForm(UserCreationForm):
	email = forms.EmailField(required=True)

	class Meta:
		model = User
		fields = ('first_name', 'last_name','username', 'email', 'password1', 'password2','is_active')

	def save(self, commit=True):
		user = super(NewUserForm, self).save(commit=False)
		user.email = self.cleaned_data['email']
		if commit:
			user.save()
		return user

class UserProfileForm(forms.ModelForm):
	class Meta:
		model=User
		fields = ('first_name', 'last_name', 'email',)
		widgets={
			'first_name': forms.TextInput(attrs={'class':'form-control', 'placeholder': 'Escriba su nombre'}),
			'last_name': forms.TextInput(attrs={'class':'form-control', 'placeholder': 'Escriba sus apellidos'}),
            'email': forms.EmailInput(attrs={'class':'form-control','placeholder': 'Escriba su correo'}),

        }

class VisitanteForm(ModelForm):
	class Meta:
		model=Visitante
		fields = ('tipodoc', 'identificacion', 'nombre', 'apellidos', 'email', 'telefono', 'entidad_origen', 'dependencia_destino', 'tipo_visita', 'observaciones',)
		widgets = {
            'tipodoc': forms.Select(attrs={'class': 'form-control'}),
            'identificacion': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'size': 40}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'entidad_origen': forms.TextInput(attrs={'class': 'form-control'}),
            'dependencia_destino': forms.Select(attrs={'class': 'form-control'}),
            'tipo_visita': forms.Select(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'cols': 40, 'rows': 3}),
        }



from django.contrib.auth.models import User, Group, Permission

class UserForm(forms.ModelForm):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'groups']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class BaseForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(field.widget, (
                forms.TextInput,
                forms.EmailInput,
                forms.NumberInput,
                forms.DateInput,
                forms.Select,
                forms.Textarea,
                forms.FileInput
            )):
                field.widget.attrs.update({'class': 'form-control'})

            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})

class UnidadOrganizacionalForm(BaseForm):
    class Meta:
        model = UnidadOrgnizacional
        fields = ['nombre_unidad']

class EstructuraOrganicaForm(BaseForm):
    class Meta:
        model = EstructuraOrganica
        exclude = ['codigo_unidad', 'fecha', 'user']
        widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date'}),
        }
        
class SedeForm(BaseForm):
    class Meta:
        model = Sede
        exclude = ['id_sede', 'fecha', 'user']
        
class ZonaForm(BaseForm):
    class Meta:
        model = Zona
        exclude = ['zona_id', 'fecha', 'user']
        widgets = {
            'descripcion': forms.Textarea(attrs={'class': 'form-control',  'rows': 3}),
        }
        
class BloqueForm(BaseForm):
    class Meta:
        model = Bloque
        exclude = ['bloque_id', 'fecha', 'user']
        
class EspacioFisicoForm(BaseForm):
    class Meta:
        model = Espacio_fisico
        exclude = ['espacio_id', 'fecha', 'user']
        widgets = {
            'descripcion': forms.Textarea(attrs={'class': 'form-control',  'rows': 4}),
        }
        
        
class CargoForm(BaseForm):
    class Meta:
        model = Cargo
        exclude = ['id_cargo', 'fecha', 'user']
        
class FuncionarioCargoForm(BaseForm):
    class Meta:
        model = FuncionarioCargo
        exclude = ['id_func_cargo','estado','fecha','user']
        widgets = {
            'fecha_cont': forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            'fecha_retiro': forms.DateInput(format="%Y-%m-%d", attrs={'readonly':True,  "type": "date"}),
        }
        
class TipoVinculacionForm(BaseForm):
    class Meta:
        model = TipoVinculacion
        exclude = ['tipo_vincu_id']
        
class PersonaVinculacionForm(BaseForm):
    class Meta:
        model = PersonaVinculacion
        exclude = ['vincupersona_id']
        
