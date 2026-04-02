from django.conf import settings
from email.mime.image import MIMEImage
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.staticfiles import finders
from functools import lru_cache

@lru_cache()
def logo_data():
    with open('static/images/logo_unisarc.png',mode='rb') as f:
        logo_data = f.read()
    logo = MIMEImage(logo_data)
    logo.add_header('Content-ID', '<logo>')
    return logo

def envia_correo(request,informacion,archivos):
    
    context = {'informacion': informacion,'archivos':archivos}
    html_file=informacion['html_file']
    subject =  informacion['subject']
    recipients =informacion['correo']
    reply_to = []

   
    html_content = render_to_string(html_file, context=context).strip()

    msg = EmailMultiAlternatives(
                                    subject, #Titulo
                                    html_content,
                                    settings.EMAIL_HOST_USER, #Remitente
                                    [recipients]) #Destinatario

    msg.content_subtype = 'html'  # Main content is text/html
    msg.mixed_subtype = 'related'  # This is critical, otherwise images will be displayed as attachments!
    msg.attach(logo_data())
    if archivos:
            msg.attach_file(archivos)
    msg.attach_alternative(html_content, "text/html")


    msg.fail_silently=False

    try:
        msg.send()
        messages.success(request,"Se ha enviado el correo de notifición")
    except:
        messages.success(request,"No se ha enviado el correo de notificación, verifique conexion a internet")

    return redirect ('index_menu')