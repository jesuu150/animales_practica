"""
URL configuration for saiunisarc project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django import views
from django.contrib import admin
from django.urls import path,include
from general import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
#    path(r'^static/(?P<path>.*)$', 'django.views.static.serve', {
#        'document_root': settings.STATIC_ROOT
#    }),
#    path(r'^media/(?P<path>.*)$', 'django.views.static.serve', {
#        'document_root': settings.MEDIA_ROOT
#    }), 
    #...el resto de urls que ya teníamos...
  
    path('admin/', admin.site.urls),
    path("select2/", include("django_select2.urls")),
    #path('accounts/', include('django.contrib.auth.urls')),
    #urls de general
#    path('albums/', include('albums.urls')),

#    path('pdf_html/', views.myviewPersonas, name="pdfviewPersonas"),
    path('',include('general.urls')),
    path('ganaderia/', include('bov_equi.urls')),
    
    #path('',include('td_dt.urls')),
    #path('',include('gestion_documental.urls')),
    #path('',include('bienestar.urls')),
    #path('',include('inventarios.urls')),
    #path('',include('investigaciones.urls')),
    #path('',include('proy_social.urls')),


    #urls td_dt
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

