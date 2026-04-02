from django.shortcuts import HttpResponse, render,redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from xhtml2pdf import pisa

# Create your views here.

@login_required
def salida_pdf(request,template_path,context):
    # Create a Django response object, and specify content_type as pdf
    response = HttpResponse(content_type='application/pdf')
    #la siguiente linea genera de manera automática la descarga en pdf
    #response['Content-Disposition'] = 'attachment; filename="report.pdf"'
    # find the template and render it.
    print ('template ',template_path)
    print ('context ',context)
    template = get_template(template_path)
    html = template.render(context)
    # create a pdf
    pisa_status = pisa.CreatePDF(html, dest=response)
    # if error then show some funny view
    if pisa_status.err:
        return HttpResponse('Hemos encontrado algunos errores <pre>' + html + '</pre>')
    return response

