import os
import datetime
from datetime import date

from django.contrib.staticfiles import finders
from functools import lru_cache

from email.mime.image import MIMEImage
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

import mimetypes
from django.forms import BaseForm
from django.http import HttpResponse

from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.decorators import login_required, permission_required

from django.core.paginator import Paginator
from django.db.models import Q
from django.db import IntegrityError

from .models import *
from .forms import *

from general.models import Persona,Ciudad,Estado,FuncionarioCargo,Visitante,Cargo,Sede, Zona, Bloque, Espacio_fisico
from general.models import UnidadOrgnizacional,EstructuraOrganica,Cargo,TipoVinculacion,PersonaVinculacion
from general.forms import CustomPasswordChangeForm,PersonaForm,PersonaPerfilForm,NewUserForm, VisitanteForm, UserForm, UbicacionForm,EspacioFisicoForm,CargoForm,FuncionarioCargoForm
from general.forms import UnidadOrganizacionalForm,EstructuraOrganicaForm,SedeForm,ZonaForm,BloqueForm,TipoVinculacionForm,PersonaVinculacionForm

from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.conf import settings
from django.contrib import messages

from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.contrib.messages.views import SuccessMessageMixin
from general.emails import envia_correo

from django.http import JsonResponse

from .forms import UbicacionForm

def crear_espacio(request):
    form = UbicacionForm()
    return render(request, 'form_ubicacion.html', {'form': form})

def cargar_ciudades(request):
    estado_id = request.GET.get("estado_id")
    ciudades = Ciudad.objects.filter(estado_id=estado_id).order_by("ciudad")
    return JsonResponse(list(ciudades.values("id", "ciudad")), safe=False)

def cargar_sedes(request):
    ciudad_id = request.GET.get("ciudad_id")
    sedes = Sede.objects.filter(ciudad_id=ciudad_id).order_by("nombre_sede")
    return JsonResponse(list(sedes.values("id_sede", "nombre_sede")), safe=False)

def cargar_zonas(request):
    sede_id = request.GET.get("sede_id")
    zonas = Zona.objects.filter(sede_id=sede_id).order_by("nombre")
    return JsonResponse(list(zonas.values("zona_id", "nombre")), safe=False)

def cargar_bloques(request):
    zona_id = request.GET.get("zona_id")
    bloques = Bloque.objects.filter(zona_id=zona_id).order_by("nombre")
    return JsonResponse(list(bloques.values("bloque_id", "nombre")), safe=False)

def cargar_ubicaciones(request):
    bloque_id = request.GET.get("bloque_id")
    ubicaciones = Espacio_fisico.objects.filter(bloque_id=bloque_id).order_by("nombre")
    return JsonResponse(list(ubicaciones.values("espacio_id", "nombre")), safe=False)



#def listar(request, modelo):
#    Model, _ = MODELOS[modelo]
#    objetos = Model.objects.all()

#    return render(request, 'gestion/generic_list.html', {
#        'objetos': objetos,
#        'modelo': modelo,
#        'titulo': Model._meta.verbose_name_plural
#    })


def dashboard_ins(request):
    context = {
        'personas': Persona.objects.count(),
        'cargos': Cargo.objects.count(),
        'sedes': Sede.objects.count(),
        'espacios': Espacio_fisico.objects.count(),
        'zonas': Zona.objects.count(),
    }
    return render(request, 'dashboard_ins.html', context)

class PersonaUpdateView(SuccessMessageMixin,UpdateView):
    model=Persona
    template_name="personaedit.html"
    #context_object_name='obj'
    form_class=PersonaForm
    #success_url=reverse_lazy('index_menu')
    #success_message='Persona editada'
    #permission_required="general.change_persona"

    def form_valid(self, form): 
        form.instance.um = self.request.user.id
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        pk = self.kwargs.get('pk')

        context = super(PersonaUpdateView,self).get_context_data(**kwargs)
        context["departamentos"]=Estado.objects.all()
        context["ciudades"]=Ciudad.objects.all()
        context[object]=Persona.objects.filter(pk=pk).first
        return context


#para trabajar con documentos pdf
from reportlab.pdfgen import canvas

#para trabajar con documentos pdf a partir de una html
from django_xhtml2pdf.utils import pdf_decorator

#para subir archivos generales
# Imaginary function to handle an uploaded file.

from django.core.files.storage import FileSystemStorage
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import logging
logger = logging.getLogger(__name__)


#Exportar a Excel
#instalar pip install openpyxl
# agregar from openpyxl import Workbook
# agregar  from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


def get_archivo(request, *args, **kwargs):
    #personas = Persona.objects.filter(user=request.user)
    personas = Persona.objects.all()
    wb = Workbook()
    ws = wb.active
    ws['A' + '1'] = 'Identificación'
    ws['B'+ '1'] = 'Nombre'
    ws['C'+ '1'] = 'Apellidos'
    contador=2

    for q in personas:
        column = str(contador) 
        ws['A' + column] = q.identificacion
        ws['B'+ column] = q.nombre
        ws['C'+ column] = q.apellidos
        contador += 1


    nombre_archivo = "ListadoPersonas.xlsx"
    response = HttpResponse(content_type="application/ms-excel")
    contenido = "attachment; filename = {0}".format(nombre_archivo)
    response["Content-Disposition"] = contenido
    wb.save(response)
    return response


#Para generar documentos pdf instalar:  pip install reportlab

def pdfPersonas(request):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="personas.pdf"'
    p = canvas.Canvas(response)
    p.setFont("Courier", 28)
    p.setFillColorRGB(0.14, 0.59, 0.74)
    p.drawString(60, 750, "Listado de Personas")

    p.setFont("Helvetica", 12)
    p.setFillColorRGB(0, 0, 0)

    # Usamos el ORM de Django para consultar la base de datos
    personas = Persona.objects.all()

    positionY = 700
    for persona in personas:
        # Accedemos al nombre individual de cada objeto
        p.drawString(60, positionY, persona.identificacion)
        p.drawString(160, positionY, persona.nombre+' '+persona.apellidos)
        p.drawString(350, positionY, persona.celular)
        positionY -= 25
    p.showPage()
    p.save()
    return response

#pdf a partir de html pip install django-xhtml2pdf

from django_xhtml2pdf.utils import pdf_decorator
#Revisar
#@pdf_decorator(pdfname='new_filename.pdf')
#def myviewPersonas(request):
#    return render(request, 'edita_persona.html')


def inicio(request):
    return render(request,'index.html')

def inicio_menu(request):
    return render(request,'index_menu.html')

def signin(request):
    if request.user.is_authenticated:
        logout(request)
    if request.method=='GET':

        return render(request,'signin.html',{
        'form': AuthenticationForm
        })
    else:

        user=authenticate(request, username=request.POST['username'],password=request.POST['password'])
        if user is None:

            return render(request,'signin.html',{

            'form': AuthenticationForm,
            'error': 'Username o password están incorrectos, o esta inactivo'
            })
        else:

            login(request,user)

            persona=Persona.objects.filter(user=request.user)
            cargos=[]
            if persona:
                persona=Persona.objects.get(user=request.user.username)
                if persona:
                    roles=FuncionarioCargo.objects.filter(funcionario=persona.identificacion)
                    if roles.count() > 1:
                        messages.warning(request,"Esta asignado a multiplez cargos, gestionar con el administrador")
                    else:              
                        cargos=FuncionarioCargo.objects.filter(funcionario_id=persona.identificacion).first()
                        if cargos:
                            cargo=FuncionarioCargo.objects.get(funcionario_id=persona.identificacion)
                            request.session['cargo']=cargo.cargo_id

            else:
                persona=[]
            return render(request,'index_menu.html',{'persona':persona,'cargos':cargos})
        
def registro(request):
    titulo_ppal="Registro de usuarios en la intranet institucional de UNISARC"
    if request.user.is_authenticated:
        logout(request)
    if request.method=='GET':
        return render(request, 'register.html',{
            'titulo_ppal': titulo_ppal
        })
    else:

        if request.POST['docum']:
            quien=Persona.objects.filter(identificacion=request.POST['docum'])

            if quien:
                persona=Persona.objects.get(identificacion=request.POST['docum'])
                if persona.user:
                    messages.warning(request,"Ya esta registrado, este proceso no se puede repetir")
                    return redirect('register')
                else:
                    
                    if request.POST['username']:

                        user_existe=user.objects.filter(username=request.POST['username'])
                        if user_existe:
                            messages.warning(request,"Ya existe un usuario con el username digitado")    
                            return render(request, 'register.html',{
                                    #'form': NewUserForm,
                                    'titulo_ppal': titulo_ppal,
                                    })
                        else:
                            # Initialize variables
                            strength = 0
                            password=request.POST['password1']
                            # Check password length
                            if len(password) < 12:
                                strength = 0
                            else:
                                strength += 1

                                # Check for mixed case
                                if any(char.islower() for char in password) and any(char.isupper() for char in password):
                                    strength += 1

                                # Check for numbers
                                if any(char.isdigit() for char in password):
                                    strength += 1

                                # Check for special characters
                                if any(not char.isalnum() for char in password):
                                    strength += 1

                            if strength<4:
                                messages.warning(request,"El password digitado no cumple las condiciones de Contraseña Segura")
                                return redirect('register')
                            else:
                                if (request.POST['password1'] == request.POST['password2']):

                                    try:

                                        user = User.objects.create_user(username=request.POST['username'],
                                                                        email=persona.correo_institucional,
                                                                        password=request.POST['password1'],
                                                                        first_name=persona.nombre,
                                                                        last_name=persona.apellidos,
                                                                        is_active=False,

                                                                        )

                                        user.save()
                                        persona.user=request.POST['username']
                                        persona.save()
                                        archivos=[]
                                        datos={
                                            'subject':'Nuevo usuario pendiente de activación: ' + str(request.POST['username']),
                                            'html_file':'correo_nuevo_usuario.html',
                                            'username':request.POST['username'],
                                            'first_name':persona.nombre,
                                            'last_name':persona.apellidos,
                                            'correo':'administracion_ti@unisarc.edu.co',
                                            }
                                        envia_correo(request,datos,archivos)
                                        datos2={
                                            'subject':'Su registro se realizo exitosamente y se encuentra pendiente de activación: ' + str(request.POST['username']),
                                            'html_file':'correo_nuevo_usuario_para_usuario.html',
                                            'username':request.POST['username'],
                                            'first_name':persona.nombre,
                                            'last_name':persona.apellidos,
                                            'correo': persona.correo_institucional,
                                            }
                                        envia_correo(request,datos2,archivos)
                                        datos3={
                                            'subject':'Su registro se realizo exitosamente y se encuentra pendiente de activación: ' + str(request.POST['username']),
                                            'html_file':'correo_nuevo_usuario_para_usuario.html',
                                            'username':request.POST['username'],
                                            'first_name':persona.nombre,
                                            'last_name':persona.apellidos,
                                            'correo': persona.correo_personal,
                                            }
                                        envia_correo(request,datos3,archivos)
                                        messages.success(request,"Usuario registrado con éxito")
                                        login(request,user)
                                        return redirect('register')
                                    except IntegrityError:  

                                        messages.warning(request,"No se ha podido registrar con éxito")      
                                        return render(request, 'register.html',{
                                        'titulo_ppal': titulo_ppal                               
                                        })
                                        
                                else:
                                    messages.warning(request,"Password no confirmado")    
                                    return render(request, 'register.html',{
                                    #'form': NewUserForm,
                                    'titulo_ppal': titulo_ppal,
                                    })
                    else:
                        messages.info(request,"No se puede procesar sin definir nombre de Usuario")
                        return redirect('register')

            else:
                messages.info(request,"No se puede registrar si no es funcionario de UNISARC")
                return redirect('register')                        
        else:
            messages.error(request,"debe ingresar su numero de documento de identidad sin puntos ni comas")
            return redirect('register')       

# CERRAR SESION

@login_required
def signout(request):
    logout(request)
    return redirect('index')

#CAMBIAR CONTRASEÑA

@login_required
def cambiar_contrasena(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tu contraseña ha sido cambiada exitosamente.')
            return redirect('index_menu')
    else:
        form = CustomPasswordChangeForm(user=request.user)
    return render(request, 'cambiar_contrasena.html', {'form': form})

# PERSONAS

@login_required
def lista_personas(request):
    personas=Persona.objects.all()
    return render(request,'lista_personas.html',{'personas':personas})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_persona(request):
    form = PersonaForm( request.POST,request.FILES or None)
    if form.is_valid():
        persona_existe=Persona.objects.filter(identificacion=request.POST['identificacion'])
        if persona_existe:
            messages.warning(request,"Persona ya existe, no se puede registrar de nuevo")       
        else:
            registro=form.save()
            personareg=Persona.objects.get(identificacion=registro.identificacion)
            personareg.fecha=date.today().isoformat()
            personareg.save()
            messages.success(request,"Persona registrado con éxito") 
        return redirect('lista_personas')
    return render(request, 'persona_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_persona(request, pk):
    persona = get_object_or_404(Persona, pk=pk)
    estado_act=persona.activo
    usuario=persona.user
    if request.method=="POST":
        form = PersonaForm(request.POST,request.FILES or None, instance=persona)

        if form.is_valid():
            registro=form.save()
            personareg=Persona.objects.get(identificacion=registro.identificacion)
            personareg.fecha=date.today().isoformat()
            personareg.save()
            if estado_act and request.POST['activo']==False:
                funcargo=FuncionarioCargo.objects.filter(funcionario_id=request.POST['activo'])
                if funcargo:
                    for empcar in funcargo:
                        emplecargo=FuncionarioCargo.objects.get(id_func_cargo=empcar.id_func_cargo)
                        emplecargo.estado=False
                        emplecargo.save()
                
                func_user=User.objects.get(username=usuario)
                if func_user:
                    func_user.is_active=False
                    func_user.is_staff=False
                    func_user.is_superuser=False
                    func_user.save()
                messages.success(request,"Persona registrado con éxito, con ajustes a cargos y usuario en la plataforma")
            else:
                messages.success(request,"Persona registrado con éxito") 
                
            return redirect('lista_personas')
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")  
            #print('el nombre es ',form.cleaned_data['identificacion'])
            return render(request, 'errores.html', {'form': form})  
            #return redirect('lista_personas')
    else:
        form = PersonaForm(instance=persona)
    return render(request, 'persona_form.html', {'form': form})


@login_required
def edita_persona_perfil(request,pk):

    persona = Persona.objects.get(user=pk)
    if request.method=="POST":
        form = PersonaPerfilForm(request.POST,request.FILES or None, instance=persona)
        if form.is_valid():
            registro=form.save()
            personareg=Persona.objects.get(identificacion=registro.identificacion)
            personareg.fecha=date.today().isoformat()
            personareg.save()
            messages.success(request,"Perfil registrado con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
            print('El usuario es ',pk)
        return redirect('index_menu')
    else:
        form = PersonaPerfilForm(instance=persona)
    return render(request, 'personaedit.html', {'form': form})


# ESPACIOS FISICOS

@login_required
def lista_espacios(request):
    espacios=Espacio_fisico.objects.all()
    return render(request,'lista_espacios.html',{'espacios':espacios})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_espacios(request):
    form = EspacioFisicoForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        espacioreg=Espacio_fisico.objects.get(espacio_id=registro.espacio_id)
        espacioreg.fecha=date.today().isoformat()
        espacioreg.user=request.user.username
        espacioreg.save()
        return redirect('lista_espacios')
    return render(request, 'espacio_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_espacio(request, pk):
    espacio = get_object_or_404(Espacio_fisico, pk=pk)
    if request.method=="POST":
        form = EspacioFisicoForm(request.POST or None, instance=espacio)
        if form.is_valid():
            registro=form.save()
            espacioreg=Espacio_fisico.objects.get(espacio_id=registro.espacio_id)
            espacioreg.fecha=date.today().isoformat()
            espacioreg.user=request.user.username
            espacioreg.save()
            messages.success(request,"Espacio registrado con éxito") 
            return redirect('lista_espacios')
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
            return redirect('lista_espacios')
    else:
        form = EspacioFisicoForm(instance=espacio)
    return render(request, 'espacio_form.html', {'form': form})


# BLOQUES

@login_required
def lista_bloques(request):
    bloques=Bloque.objects.all()
    return render(request,'lista_bloques.html',{'bloques':bloques})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_bloque(request):
    form = BloqueForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        bloquereg=Bloque.objects.get(bloque_id=registro.bloque_id)
        bloquereg.fecha=date.today().isoformat()
        bloquereg.user=request.user.username
        bloquereg.save()
        return redirect('lista_bloques')
    return render(request, 'bloque_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_bloque(request, pk):
    bloque = get_object_or_404(Bloque, pk=pk)
    if request.method=="POST":
        form = BloqueForm(request.POST or None, instance=bloque)
        if form.is_valid():
            registro=form.save()
            bloquereg=Bloque.objects.get(bloque_id=registro.bloque_id)
            bloquereg.fecha=date.today().isoformat()
            bloquereg.user=request.user.username
            bloquereg.save()
            messages.success(request,"Bloque registrado con éxito") 
            return redirect('lista_bloques')
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
            return redirect('lista_bloques')
    else:
        form = BloqueForm(instance=bloque)
    return render(request, 'bloque_form.html', {'form': form})

# ZONAS

@login_required
def lista_zonas(request):
    zonas=Zona.objects.all()
    return render(request,'lista_zonas.html',{'zonas':zonas})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_zona(request):
    form = ZonaForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        zonareg=Zona.objects.get(zona_id=registro.zona_id)
        zonareg.fecha=date.today().isoformat()
        zonareg.user=request.user.username
        zonareg.save()
        return redirect('lista_zonas')
    return render(request, 'zona_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_zona(request, pk):
    zona = get_object_or_404(Zona, pk=pk)
    if request.method=="POST":
        form = ZonaForm(request.POST or None, instance=zona)
        if form.is_valid():
            registro=form.save()
            zonareg=Zona.objects.get(zona_id=registro.zona_id)
            zonareg.fecha=date.today().isoformat()
            zonareg.user=request.user.username
            zonareg.save()
            messages.success(request,"zona registrada con éxito") 
            return redirect('lista_zonas')
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
            return redirect('lista_zonas')
    else:
        form = ZonaForm(instance=zona)
    return render(request, 'zona_form.html', {'form': form})


#  ASIGNACIONES

@login_required
def lista_asignaciones(request):
    asignaciones=FuncionarioCargo.objects.all()
    return render(request,'lista_asignaciones.html',{'asignaciones':asignaciones})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_asignacion(request):
    form = FuncionarioCargoForm(request.POST or None)
    if form.is_valid():
        funcionario=form.cleaned_data['funcionario']
        cargo=form.cleaned_data['cargo']
        asignacion=FuncionarioCargo.objects.filter(funcionario_id=funcionario,cargo=cargo,estado=True)
        if asignacion:
            messages.warning(request,"El empleado tiene una asignación vigente para este cargo, no se puede registrar de nuevo")
        else:
            registro=form.save()
            asignacionreg=FuncionarioCargo.objects.get(id_func_cargo=registro.id_func_cargo)
            asignacionreg.fecha=date.today().isoformat()
            asignacionreg.user=request.user.username
            asignacionreg.save()
            messages.success(request,"Asignación registrada con éxito")
        return redirect('lista_asignaciones')
    return render(request, 'asignacion_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_asignacion(request, pk):
    asignacion = get_object_or_404(FuncionarioCargo, pk=pk)
    if request.method=="POST":
        form = FuncionarioCargoForm(request.POST or None, instance=asignacion)
        if form.is_valid():
            registro=form.save()
            asignacionreg=FuncionarioCargo.objects.get(id_func_cargo=registro.id_func_cargo)
            asignacionreg.fecha=date.today().isoformat()
            asignacionreg.user=request.user.username
            asignacionreg.save()
            messages.success(request,"Asignación registrada con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")
            return render(request, 'errores.html', {'form': form})
                
        return redirect('lista_asignaciones')
    else:
        form = FuncionarioCargoForm(instance=asignacion)
    return render(request, 'asignacion_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def activar_asignacion(request, pk):
    asignacion = get_object_or_404(FuncionarioCargo, pk=pk)
    if asignacion:
        asignacion.estado=True
        asignacion.fecha=date.today().isoformat()
        asignacion.user=request.user.username
        asignacion.save()
        messages.success(request,"Asignación activada con éxito") 
    else:
        messages.warning(request,"La asignación no se pudo activar")
    return redirect('lista_asignaciones')

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def inactivar_asignacion(request, pk):
    asignacion = get_object_or_404(FuncionarioCargo, pk=pk)
    if asignacion:
        asignacion.estado=False
        asignacion.fecha_retiro=date.today()
        asignacion.fecha=date.today()
        asignacion.user=request.user.username
        asignacion.save()

        print('la feha es ',date.today().isoformat())
        messages.success(request,"Asignación inactivada con éxito") 
    else:
        messages.warning(request,"La asignación no se pudo inactivar")
    return redirect('lista_asignaciones')

#  CARGOS

@login_required
def lista_cargos(request):
    cargos=Cargo.objects.all()
    return render(request,'lista_cargos.html',{'cargos':cargos})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_cargo(request):
    form = CargoForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        cargoreg=Cargo.objects.get(id_cargo=registro.id_cargo)
        cargoreg.fecha=date.today().isoformat()
        cargoreg.user=request.user.username
        cargoreg.save()
        messages.success(request,"Cargo registrado con éxito")
        return redirect('lista_cargos')
    return render(request, 'cargo_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_cargo(request, pk):
    cargo = get_object_or_404(Cargo, pk=pk)
    if request.method=="POST":
        form = CargoForm(request.POST or None, instance=cargo)
        if form.is_valid():
            registro=form.save()
            cargoreg=Cargo.objects.get(id_cargo=registro.id_cargo)
            cargoreg.fecha=date.today().isoformat()
            cargoreg.user=request.user.username
            cargoreg.save()
            messages.success(request,"Cargo registrado con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
        return redirect('lista_cargos')
    else:
        form = CargoForm(instance=cargo)
    return render(request, 'cargo_form.html', {'form': form})

#  ESTRUTURA ORGÀNICA 

@login_required
def lista_estructuras(request):
    estructuras=EstructuraOrganica.objects.all()
    return render(request,'lista_estructuras.html',{'estructuras':estructuras})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_estructura(request):
    form = EstructuraOrganicaForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        estructurareg=EstructuraOrganica.objects.get(codigo_unidad=registro.codigo_unidad)
        estructurareg.fecha=date.today().isoformat()
        estructurareg.user=request.user.username
        estructurareg.save()
        messages.success(request,"Estructura registrada con éxito")
        return redirect('lista_estructuras')
    return render(request, 'estructura_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_estructura(request, pk):
    estructura = get_object_or_404(EstructuraOrganica, pk=pk)
    if request.method=="POST":
        form = EstructuraOrganicaForm(request.POST or None, instance=estructura)
        if form.is_valid():
            registro=form.save()
            estructurareg=EstructuraOrganica.objects.get(codigo_unidad=registro.codigo_unidad)
            estructurareg.fecha=date.today().isoformat()
            estructurareg.user=request.user.username
            estructurareg.save()
            messages.success(request,"Estructura registrada con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
        return redirect('lista_estructuras')
    else:
        form = EstructuraOrganicaForm(instance=estructura)
    return render(request, 'estructura_form.html', {'form': form})

#  UNIDADES ORGANIZACIONALES

@login_required
def lista_unidades_organizacionales(request):
    unidades=UnidadOrgnizacional.objects.all()
    return render(request,'lista_unidades_organizacionales.html',{'unidades':unidades})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_unidades_organizacionales(request):
    form = UnidadOrganizacionalForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        unidadreg=UnidadOrgnizacional.objects.get(id_unidad=registro.id_unidad)
        unidadreg.fecha=date.today().isoformat()
        unidadreg.user=request.user.username
        unidadreg.save()
        messages.success(request,"Unidad Organizacional registrada con éxito")
        return redirect('lista_unidades_organizacionales')
    return render(request, 'unidades_organizacionales_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_unidades_organizacionales(request, pk):
    unidad = get_object_or_404(UnidadOrgnizacional, pk=pk)
    if request.method=="POST":
        form = UnidadOrganizacionalForm(request.POST or None, instance=unidad)
        if form.is_valid():
            registro=form.save()
            unidadreg=UnidadOrgnizacional.objects.get(id_unidad=registro.id_unidad)
            unidadreg.fecha=date.today().isoformat()
            unidadreg.user=request.user.username
            unidadreg.save()
            messages.success(request,"Unidad Organizacional registrada con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
        return redirect('lista_unidades_organizacionales')
    else:
        form = UnidadOrganizacionalForm(instance=unidad)
    return render(request, 'unidades_organizacionales_form.html', {'form': form})


#ROLES/VINCULACIONES DE PERSONAS

@login_required
def lista_roles_personas(request):
    vinculaciones=PersonaVinculacion.objects.all()
    return render(request,'lista_roles_personas.html',{'vinculaciones':vinculaciones})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_rol_persona(request):
    form = PersonaVinculacionForm(request.POST or None)
    if form.is_valid():
        pna=request.POST['persona']
        vincu=request.POST['vinculacion']
        pna_vincu=PersonaVinculacion.objects.get(persona_id=pna,vinculacion=vincu)
        if pna_vincu:
            messages.warning(request,"La persona ya tiene asignado este rol como vinculación, no se puede registrar de nuevo")
        else: 
            registro=form.save()
            vinculacionreg=PersonaVinculacion.objects.get(vincupersona_id=registro.vincupersona_id)
            vinculacionreg.fecha=date.today().isoformat()
            vinculacionreg.user=request.user.username
            vinculacionreg.save()
            messages.success(request,"Rol de vinculacion registrado con éxito")
        return redirect('lista_roles_personas')
    return render(request, 'rol_persona_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_rol_persona(request, pk):
    vinculacion = get_object_or_404(PersonaVinculacion, pk=pk)
    if vinculacion.activo:
        vinculacion.activo=False
    else:
        vinculacion.activo=True
    vinculacion.fecha=date.today().isoformat()
    vinculacion.user=request.user.username
    vinculacion.save()
    messages.success(request,"Vinculacion de persona modificada con éxito") 
    return redirect('lista_roles_personas')

#  VINCULACIONES

@login_required
def lista_vinculaciones(request):
    vinculaciones=TipoVinculacion.objects.all()
    return render(request,'lista_vinculaciones.html',{'vinculaciones':vinculaciones})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_vinculacion(request):
    form = TipoVinculacionForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        vinculacionreg=TipoVinculacion.objects.get(tipo_vincu_id=registro.tipo_vincu_id)
        vinculacionreg.fecha=date.today().isoformat()
        vinculacionreg.user=request.user.username
        vinculacionreg.save()
        messages.success(request,"Tipo de vinculacion registrado con éxito")
        return redirect('lista_vinculaciones')
    return render(request, 'vinculacion_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_vinculacion(request, pk):
    vinculacion = get_object_or_404(TipoVinculacion, pk=pk)
    if request.method=="POST":
        form = TipoVinculacionForm(request.POST or None, instance=vinculacion)
        if form.is_valid():
            registro=form.save()
            vinculacionreg=TipoVinculacion.objects.get(tipo_vincu_id=registro.tipo_vincu_id)
            vinculacionreg.fecha=date.today().isoformat()
            vinculacionreg.user=request.user.username
            vinculacionreg.save()
            messages.success(request,"Tipo de vinculacion registrado con éxito") 
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
        return redirect('lista_vinculaciones')
    else:
        form = TipoVinculacionForm(instance=vinculacion)
    return render(request, 'vinculacion_form.html', {'form': form})


#  SEDES

@login_required
def lista_sedes(request):
    sedes=Sede.objects.all()
    return render(request,'lista_sedes.html',{'sedes':sedes})

@login_required
#@permission_required('inventarios.add_articulo', raise_exception=True)
def crear_sede(request):
    form = SedeForm(request.POST or None)
    if form.is_valid():
        registro=form.save()
        sedereg=Sede.objects.get(id_sede=registro.id_sede)
        sedereg.fecha=date.today().isoformat()
        sedereg.user=request.user.username
        sedereg.save()
        messages.success(request,"Sede registrada con éxito")
        return redirect('lista_sedes')
    return render(request, 'sede_form.html', {'form': form})

@login_required
#@permission_required('inventarios.change_articulo', raise_exception=True)
def editar_sede(request, pk):
    sede = get_object_or_404(Sede, pk=pk)
    if request.method=="POST":
        form = SedeForm(request.POST or None, instance=sede)
        if form.is_valid():
            registro=form.save()
            sedereg=Sede.objects.get(id_sede=registro.id_sede)
            sedereg.fecha=date.today().isoformat()
            sedereg.user=request.user.username
            sedereg.save()
            messages.success(request,"Sede registrada con éxito") 
            return redirect('lista_sedes')
        else:
            messages.warning(request,"No se ha podido registrar, favor revisar la información diligenciada")    
            return redirect('lista_sedes')
    else:
        form = SedeForm(instance=sede)
    return render(request, 'sede_form.html', {'form': form})


def descargar_archivo(request,archivo_id): 
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))    

    ruta_archivo=os.path.split(archivo_id)
    ruta=ruta_archivo[0]

    filename = ruta_archivo[1]
    if ruta:
        filepath = BASE_DIR+'/media/'+ ruta + '/' + filename
    else:
        filepath = BASE_DIR+'/media/'+ filename
    path = (filepath, 'rb')
    mime_type = mimetypes.guess_type(filepath)
    response = HttpResponse(path, content_type = mime_type)
    response['Content-Disposition'] = 'attachment; filename= "{}"'.format(filename)
    return response

# Registro de Visitantes
@login_required
def registrar_visita(request):
    titulo_ppal='Registrar Visita'
    titulo='Registrar Visita'

    if request.method=='POST': 
        form=VisitanteForm(request.POST)
        if form.is_valid():  
            registro=form.save()
            visitante=Visitante.objects.get(id_visitante=registro.id_visitante)
            visitante.user=request.user.username
            visitante.save()        
            messages.success(request,"Visitante registrado con éxito")
        return redirect('registrar_visita')
    else:
        form=VisitanteForm()
    return render(request,'registrar_visita.html',{'form':form, 'titulo':titulo,'titulo_ppal':titulo_ppal})

@login_required
def lista_visitantes(request):
    titulo_ppal='Visitantes'
    titulo='Listado de Visitantes'
    if request.method=='POST':
        if (request.POST['fecha_ini'] or request.POST['fecha_fin']):
            if request.POST['fecha_ini'] and request.POST['fecha_fin']:
                if request.POST['fecha_ini']>request.POST['fecha_fin']:
                    messages.error(request,"Error en las fecha, la fecha inicial no puede ser mayor a la fecha final")
                    return redirect('lista_visitantes')
                else:
                    visitantes=Visitante.objects.filter(fecha_hora__range=[request.POST['fecha_ini'],request.POST['fecha_fin']])        
            else:
                if request.POST['fecha_ini']:
                    hoy=datetime.date.today()
                    manana=hoy + datetime.timedelta(days=1)
                    visitantes=Visitante.objects.filter(fecha_hora__range=[request.POST['fecha_ini'],manana])        
                else:
                    visitantes=Visitante.objects.filter(fecha_hora__range=['1983-09-27 00:00',request.POST['fecha_fin']])    
        else:
            messages.warning(request,"No se puede realizar la busqueda sin definir por lo menos una fecha")
            return redirect('lista_visitantes')
    else:
        visitantes=Visitante.objects.all()
    return render (request,'lista_visitantes.html',{'visitantes':visitantes,'titulo_ppal':titulo_ppal,'titulo':titulo})
    
@login_required    
def cambio_password(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            form = PasswordChangeForm(request.user, data=request.POST)
            if form.is_valid():
                # Initialize variables
                strength = 0
                password=request.POST['new_password1']
                    # Check password length
                if len(password) < 12:
                    strength = 0
                else:
                    strength += 1
                    # Check for mixed case
                    if any(char.islower() for char in password) and any(char.isupper() for char in password):
                        strength += 1
                    # Check for numbers
                    if any(char.isdigit() for char in password):
                        strength += 1
                    # Check for special characters
                    if any(not char.isalnum() for char in password):
                        strength += 1
                if strength<4:
                    messages.warning(request,"La nueva contraseña no cumple las condiciones de Contraseña Segura")
                else:
                    form.save()
                    messages.success(request, "Contraseña modificada correctamente")
                    logout(request)
                    return redirect('login')
                    #return render(request,'signin.html',{'form': AuthenticationForm})
            else:
                messages.warning(request,"La contraseña antigua no es correcta o Las contraseñas nuevas no son iguales")
        else:
            form = PasswordChangeForm(request.user)
        data = {'form': form}
        return render(request,'cambio_password_g.html',data)
    
def olvido_password(request):
    if request.method == 'GET':
        return render(request,'password_reset_sent.html')

from django.contrib.auth.models import User
from django.views.generic import ListView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse

class UserListView(PermissionRequiredMixin, ListView):
    model = User
    template_name = 'user_list.html'
    context_object_name = 'users'
    permission_required = 'auth.view_user'

class UserUpdateView(PermissionRequiredMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = 'user_form.html'
    success_url = reverse_lazy('user_list')
    permission_required = 'auth.change_user'

def editar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('user_list')  # Redirigir a la lista de usuarios tras guardar
    else:
        form = UserForm(instance=user)
    return render(request, 'editar_usuario.html', {'form': form})

def cambiar_estado_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = not user.is_active  # Cambia el estado activo/inactivo
    user.save()
    archivos=[]
    datos={
        'subject':'Modificacion de estado de su Usuario: ' + str(user.username),
        'html_file':'correo_estado_usuario.html',
        'username':user.username,
        'estado':user.is_active,
        'correo':user.email,
        }
    envia_correo(request,datos,archivos)
    return HttpResponseRedirect(reverse('user_list'))


