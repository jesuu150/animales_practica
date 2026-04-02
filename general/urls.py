from general import views
from . import views
from general.views import PersonaUpdateView
from django.urls import path
from django.contrib.auth import views as auth_views
from .views import UserListView, UserUpdateView
from .views import *

urlpatterns=[
    path('',views.inicio,name='index'),
    path('menu/',views.inicio_menu,name='index_menu'),
    path('login/', views.signin,name='login'),
    path('register/', views.registro,name='register'),
    path('logout/', views.signout,name='logout'),
    path('contrasenas/', views.cambiar_contrasena, name='cambiar_contrasena'),
    path('exporta_excel/', views.get_archivo,name='exporta_excel'),
    path('personas/', views.lista_personas, name='lista_personas'),
    path('personas/nueva/', views.crear_persona, name='crear_persona'),
    path('personas/editar/<str:pk>', views.editar_persona, name='editar_persona'),

    path('unidades_organizacionales/',views.lista_unidades_organizacionales,name='lista_unidades_organizacionales'),
    path('unidades_organizacionales/nueva/', views.crear_unidades_organizacionales, name='crear_unidades_organizacionales'),
    path('unidades_organizacionales/editar/<int:pk>', views.editar_unidades_organizacionales, name='editar_unidades_organizacionales'),

    path('estructura/',views.lista_estructuras,name='lista_estructuras'),
    path('estructura/nueva/', views.crear_estructura, name='crear_estructura'),
    path('estructura/editar/<int:pk>', views.editar_estructura, name='editar_estructura'),

    path('cargos/',views.lista_cargos,name='lista_cargos'),
    path('cargos/nueva/', views.crear_cargo, name='crear_cargo'),
    path('cargos/editar/<int:pk>', views.editar_cargo, name='editar_cargo'),

    path('asignaciones/',views.lista_asignaciones,name='lista_asignaciones'),
    path('asignaciones/nueva/', views.crear_asignacion, name='crear_asignacion'),
    path('asignaciones/editar/<int:pk>', views.editar_asignacion, name='editar_asignacion'),
    path('asignaciones/activar/<int:pk>', views.activar_asignacion, name='activar_asignacion'),
    path('asignaciones/inactivar/<int:pk>', views.inactivar_asignacion, name='inactivar_asignacion'),

    path('vinculaciones/',views.lista_vinculaciones,name='lista_vinculaciones'),
    path('vinculaciones/nueva/', views.crear_vinculacion, name='crear_vinculacion'),
    path('vinculaciones/editar/<int:pk>', views.editar_vinculacion, name='editar_vinculacion'),
    path('roles_personas/',views.lista_roles_personas,name='lista_roles_personas'),
    path('roles_personas/nueva/', views.crear_rol_persona, name='crear_rol_persona'),
    path('roles_personas/editar/<int:pk>', views.editar_rol_persona, name='editar_rol_persona'),
   

    path('editapersona/<str:pk>',views.edita_persona_perfil,name='editar_persona_perfil'),
    path('sedes/',views.lista_sedes,name='lista_sedes'),
    path('sedes/nueva/', views.crear_sede, name='crear_sede'),
    path('sedes/editar/<int:pk>', views.editar_sede, name='editar_sede'),
    path('zonas/',views.lista_zonas,name='lista_zonas'),
    path('zonas/nueva/', views.crear_zona, name='crear_zona'),
    path('zonas/editar/<int:pk>', views.editar_zona, name='editar_zona'),

    path('bloques/',views.lista_bloques,name='lista_bloques'),
    path('bloques/nueva/', views.crear_bloque, name='crear_bloque'),
    path('bloques/editar/<int:pk>', views.editar_bloque, name='editar_bloque'),

    path('espacios/',views.lista_espacios,name='lista_espacios'),
    path('espacios/nueva/', views.crear_espacios, name='crear_espacios'),
    path('espacios/editar/<int:pk>', views.editar_espacio, name='editar_espacio'),


    path('pdf/', views.pdfPersonas, name="pdfPersonas"),
    path('descargar/<path:archivo_id>', views.descargar_archivo, name = 'descargar'), 
    path('registrar_visita/', views.registrar_visita, name = 'registrar_visita'), 
    path('lista_visitantes/', views.lista_visitantes, name = 'lista_visitantes'),


    #path("crear-espacio/", views.crear_espacio, name="crear_espacio"),
    path("ajax/cargar-ciudades/", views.cargar_ciudades, name="cargar_ciudades"),
    path("ajax/cargar-sedes/", views.cargar_sedes, name="cargar_sedes"),
    path("ajax/cargar-zonas/", views.cargar_zonas, name="cargar_zonas"),
    path("ajax/cargar-bloques/", views.cargar_bloques, name="cargar_bloques"),
    path("ajax/cargar-ubicaciones/", views.cargar_ubicaciones, name="cargar_ubicaciones"),

    

    path('reset_password_g/', auth_views.PasswordResetView.as_view(template_name = "reset_password_g.html"), name ='reset_password_g'),
    path('reset_password_sent/', auth_views.PasswordResetDoneView.as_view(template_name = "password_reset_sent_g.html"), name ='password_reset_done'), 
    path('reset/<uidb64>/<token>', auth_views.PasswordResetConfirmView.as_view(template_name = "password_reset_form.html"), name ='password_reset_confirm'),
    path('reset_password_complete/', auth_views.PasswordResetCompleteView.as_view(template_name = "password_reset_done.html"), name ='password_reset_complete'),
    path('cambio_password_g/', views.cambio_password, name='cambio_password_g'),

    path('usuarios/', UserListView.as_view(), name='user_list'),
    path('usuarios/editar/<int:pk>', views.editar_usuario, name='editar_usuario'),  # URL para editar usuario
    path('usuarios/cambiar-estado/<int:pk>', views.cambiar_estado_usuario, name='cambiar_estado_usuario'),  # URL para activar/desactivar

    path('institucion/dashboard', dashboard_ins, name='dashboard_ins'),




]