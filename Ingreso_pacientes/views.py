from django.shortcuts import render, redirect
from Ingreso_pacientes.models import paciente, usuario, historial
from datetime import datetime

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from django.shortcuts import get_object_or_404
from django.conf import settings
import os
from django.contrib.auth.hashers import make_password, check_password

def inicio(request):
    if request.method == "POST":
        rut = request.POST.get("id_usuario")
        password = request.POST.get("password")

        try:
            user_obj = usuario.objects.get(rut=rut)

            # Validar contraseña cifrada
            if check_password(password, user_obj.password):

                request.session['usuario_tipo'] = user_obj.tipo
                request.session['usuario_nombre'] = user_obj.nombre
                request.session['usuario_id'] = user_obj.id

                if user_obj.tipo == 'ambulancia':
                    return redirect('menu_ambulancia')
                elif user_obj.tipo == 'hospital':
                    return redirect('menu_hospital')
                elif user_obj.tipo == 'admin':
                    return redirect('menu_admin')
            else:
                return render(request, 'inicio.html', {'r': 'RUT o contraseña incorrectos'})

        except usuario.DoesNotExist:
            return render(request, 'inicio.html', {'r': 'RUT o contraseña incorrectos'})

    return render(request, 'inicio.html')




#-------------------------------------------------------------------------------------------------
#--------------------------- MENU USUARIOS -------------------------------------------------------
#-------------------------------------------------------------------------------------------------




def menu_ambulancia(request):
    if request.session.get('usuario_tipo') not in ['ambulancia']:
        return redirect('/')
    return render(request, 'menuAmbulancia.html')

def menu_hospital(request):
    if request.session.get('usuario_tipo') not in ['hospital']:
        return redirect('/')
    return render(request, 'menuHospital.html')

def menu_admin(request):
    if request.session.get('usuario_tipo') not in ['admin']:
        return redirect('/')
    return render(request, 'menuAdmin.html')




#-------------------------------------------------------------------------------------------------
#--------------------------- FUNCIONES SOBRE PACIENTES -------------------------------------------
#-------------------------------------------------------------------------------------------------




def formulario(request):
    if request.session.get('usuario_tipo') not in ['admin', 'hospital', 'ambulancia']:
        return redirect('/')
    return render(request, 'formulario.html')

def insertar(request):
    if request.method == "POST" and request.session.get('usuario_tipo') in ['admin', 'hospital', 'ambulancia']:
        p = paciente(
            nom = request.POST.get('txtnom', '').strip() or 'Desconocido',
            rut = request.POST.get('txtrut', '').strip() or 'Desconocido',
            gen = request.POST.get('cbogen', '').strip() or 'Desconocido',
            eda = request.POST.get('cboeda', '').strip() or 'Desconocido',
            pre = request.POST.get('cbopre', '').strip() or 'Desconocido',
            mot = request.POST.get('txtmot', '').strip() or 'Desconocido',
            fec = datetime.now(),
            acc = request.POST.get('cboacc', '').strip() or 'Desconocido',
            com = request.POST.get('txtcom', '').strip() or 'Desconocido',
            ant = request.POST.get('txtant', '').strip() or 'Desconocido',
            ale = request.POST.get('txtale', '').strip() or 'Desconocido',
            fun = request.POST.get('txtfun', '').strip() or 'Desconocido',
            prr = request.POST.get('txtrpe', '').strip() or 'Desconocido',
            fr  = float(request.POST.get('txtfr')),
            pa  = float(request.POST.get('txtpa')),
            pam = float(request.POST.get('txtpam')),
            sat = float(request.POST.get('txtsat')),
            fio = float(request.POST.get('txtfio')),
            fc  = float(request.POST.get('txtfc')),
            tem = float(request.POST.get('txttem')),
            hgt = float(request.POST.get('txthgt')),
            cmt = request.POST.get('txtcmt', '').strip() or 'Sin Comentario'
        )
        p.save()

        #Se registra en la tabla historial.
        descripcion = "Insert realizado (Paciente ID: "+str(p.id)+")"
        tabla = "paciente"
        fechayhora = datetime.now()
        usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
        his = historial(
            descripcion_historial=descripcion,
            tabla_afectada_historial=tabla,
            fecha_hora_historial=fechayhora,
            username=usuario_obj
        )
        his.save()
        #Fin del registro

        return render(request, 'formulario.html', {'r':'Paciente registrado correctamente'})
    return redirect('/formulario/')

def listado(request):
    if request.session.get('usuario_tipo') not in ['admin', 'hospital', 'ambulancia']:
        return redirect('/')
    pacientes = paciente.objects.order_by('-id')
    return render(request, 'listado.html', {'pacientes': pacientes})

def listado_reciente(request):
    if request.session.get('usuario_tipo') not in ['admin', 'hospital', 'ambulancia']:
        return redirect('/')
    paciente_nuevo = paciente.objects.order_by('-id').first()
    return render(request, 'listado_reciente.html', {'pacientes': paciente_nuevo})

def buscar_pacientes(request):
    query = request.GET.get("buscar", "").strip()
    desconocidos = request.GET.get("desconocidos", "").strip()

    if desconocidos == "1":
        pacientes = paciente.objects.filter(rut="Desconocido").order_by('-id')

    elif query:
        pacientes = paciente.objects.filter(rut__icontains=query).order_by('-id')

    else:
        pacientes = paciente.objects.all().order_by('-id')

    return render(request, "listado.html", {
        "pacientes": pacientes,
    })

def exportarPaciente(request, id):
    paciente_obj = get_object_or_404(paciente, id=id)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="Paciente_{paciente_obj.rut}.pdf"' 

    p = canvas.Canvas(response, pagesize=letter)
    ancho, alto = letter

    x_margin = 40
    y = alto - 80

    # =============================
    #       TÍTULO PRINCIPAL
    # =============================
    p.setFont("Helvetica-Bold", 22)
    p.setFillColor(colors.HexColor("#2a9d8f"))
    p.drawString(x_margin, y, "Reporte del Paciente")
    y -= 35

    p.setStrokeColor(colors.HexColor("#198754"))
    p.setLineWidth(2)
    p.line(x_margin, y, ancho - x_margin, y)
    y -= 30

    # =============================
    #     INFORMACIÓN PERSONAL
    # =============================
    p.setFont("Helvetica-Bold", 16)
    p.setFillColor(colors.HexColor("#198754"))
    p.drawString(x_margin, y, "Información Personal")
    y -= 25

    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)

    datos = [
        ("Nombre", paciente_obj.nom),
        ("RUT", paciente_obj.rut),
        ("Género", paciente_obj.gen),
        ("Edad", paciente_obj.eda),
        ("Previsión", paciente_obj.pre),
    ]

    for titulo, valor in datos:
        p.drawString(x_margin, y, f"{titulo}:")
        p.drawString(x_margin + 150, y, str(valor))
        y -= 18

    y -= 10
    p.setStrokeColor(colors.grey)
    p.line(x_margin, y, ancho - x_margin, y)
    y -= 25

    # =============================
    #     MOTIVO Y ATENCIÓN
    # =============================
    p.setFont("Helvetica-Bold", 16)
    p.setFillColor(colors.HexColor("#198754"))
    p.drawString(x_margin, y, "Motivo y Atención")
    y -= 25

    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)

    fecha_formateada = paciente_obj.fec.strftime("%d-%m-%Y %H:%M")

    datos2 = [
        ("Motivo de consulta", paciente_obj.mot),
        ("Fecha y hora", fecha_formateada),
        ("Tipo de accidente", paciente_obj.acc),
    ]

    for titulo, valor in datos2:
        p.drawString(x_margin, y, f"{titulo}:")
        p.drawString(x_margin + 150, y, str(valor))
        y -= 18

    y -= 10
    p.line(x_margin, y, ancho - x_margin, y)
    y -= 25

    # =============================
    #     ESTADO DE SALUD
    # =============================
    p.setFont("Helvetica-Bold", 16)
    p.setFillColor(colors.HexColor("#198754"))
    p.drawString(x_margin, y, "Estado de Salud")
    y -= 25

    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)

    datos3 = [
        ("Comorbilidades", paciente_obj.com),
        ("Antecedentes", paciente_obj.ant),
        ("Alergias", paciente_obj.ale),
        ("Funcionalidad", paciente_obj.fun),
        ("Prestación requerida", paciente_obj.prr),
    ]

    for titulo, valor in datos3:
        p.drawString(x_margin, y, f"{titulo}:")
        p.drawString(x_margin + 180, y, str(valor))
        y -= 18

    y -= 10
    p.line(x_margin, y, ancho - x_margin, y)
    y -= 25

    # =============================
    #     SIGNOS VITALES
    # =============================
    p.setFont("Helvetica-Bold", 16)
    p.setFillColor(colors.HexColor("#198754"))
    p.drawString(x_margin, y, "Signos Vitales")
    y -= 25

    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)

    datos4 = [
        ("FR", paciente_obj.fr),
        ("PA", paciente_obj.pa),
        ("PAM", paciente_obj.pam),
        ("SatO₂", paciente_obj.sat),
        ("FioO₂", paciente_obj.fio),
        ("FC", paciente_obj.fc),
        ("Temperatura", paciente_obj.tem),
        ("HGT", paciente_obj.hgt),
    ]

    for titulo, valor in datos4:
        p.drawString(x_margin, y, f"{titulo}:")
        p.drawString(x_margin + 150, y, str(valor))
        y -= 18

        if y < 80:
            p.showPage()
            y = alto - 50
            p.setFont("Helvetica", 12)

    # =============================
    #        COMENTARIOS
    # =============================
    y -= 20
    p.setFont("Helvetica-Bold", 16)
    p.setFillColor(colors.HexColor("#198754"))
    p.drawString(x_margin, y, "Comentario")
    y -= 25

    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)

    comentario = paciente_obj.cmt if paciente_obj.cmt else "—"

    for linea in comentario.split("\n"):
        p.drawString(x_margin, y, linea)
        y -= 15

        if y < 50:
            p.showPage()
            y = alto - 50
            p.setFont("Helvetica", 12)

    p.showPage()
    p.save()
    return response

def verModificar_paciente(request, id):
    if request.session.get('usuario_tipo') not in ['admin', 'hospital', 'ambulancia']:
        return redirect('/')
    encontrado = paciente.objects.get(id=id)
    return render(request, 'form_mod.html', {'encontrado': encontrado})

def modificar_paciente(request, id):
    try:
        if request.method == "POST" and request.session.get('usuario_tipo') in ['admin', 'hospital', 'ambulancia']:
            nom = request.POST["txtnom"] or 'Desconocido'
            rut = request.POST["txtrut"] or 'Desconocido'
            gen = request.POST["cbogen"] or 'Desconocido'
            eda = request.POST["cboeda"] or 'Desconocido'
            pre = request.POST["cbopre"] or 'Desconocido'
            mot = request.POST["txtmot"] or 'Desconocido'
            acc = request.POST["cboacc"] or 'Desconocido'
            com = request.POST["txtcom"] or 'Desconocido'
            ant = request.POST["txtant"] or 'Desconocido'
            ale = request.POST["txtale"] or 'Desconocido'
            fun = request.POST["txtfun"] or 'Desconocido'
            prr = request.POST["txtrpe"] or 'Desconocido'
            fr  = float(request.POST["txtfr"])
            pa  = float(request.POST["txtpa"])
            pam = float(request.POST["txtpam"])
            sat = float(request.POST["txtsat"])
            fio = float(request.POST["txtfio"])
            fc  = float(request.POST["txtfc"])
            tem = float(request.POST["txttem"])
            hgt = float(request.POST["txthgt"])
            cmt = request.POST["txtcmt"] or 'Sin Comentario'

            pac = paciente.objects.get(id = id)
            pac.nom = nom
            pac.rut = rut
            pac.gen = gen
            pac.eda = eda
            pac.pre = pre
            pac.mot = mot
            pac.acc = acc
            pac.com = com
            pac.ant = ant
            pac.ale = ale
            pac.fun = fun
            pac.prr = prr
            pac.fr = fr
            pac.pa = pa
            pac.pam = pam
            pac.sat = sat
            pac.fio = fio
            pac.fc = fc
            pac.tem = tem
            pac.hgt = hgt
            pac.cmt = cmt

            pac.save()

            #Se registra en la tabla historial.
            descripcion = "Actualización realizada (Paciente ID: "+str(pac.id)+")"
            tabla = "paciente"
            fechayhora = datetime.now()
            usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
            his = historial(
                descripcion_historial=descripcion,
                tabla_afectada_historial=tabla,
                fecha_hora_historial=fechayhora,
                username=usuario_obj
            )
            his.save()
            #Fin del registro


            if request.session.get('usuario_tipo') == 'ambulancia':
                paciente_nuevo = paciente.objects.order_by('-id').first()
                return render(request, 'listado_reciente.html', {'pacientes': [paciente_nuevo]})
            else:
                pac = paciente.objects.order_by('-id')
                return render(request, 'listado.html', {'pacientes': pac})
            
                
        else:
            if request.session.get('usuario_tipo') == 'ambulancia':
                paciente_nuevo = paciente.objects.order_by('-id').first()
                return render(request, 'listado_reciente.html', {'pacientes': [paciente_nuevo]})
            else:
                pac = paciente.objects.order_by('-id')
                return render(request, 'listado.html', {'pacientes': pac})
    except:
        if request.session.get('usuario_tipo') == 'ambulancia':
            paciente_nuevo = paciente.objects.order_by('-id').first()
            return render(request, 'listado_reciente.html', {'pacientes': [paciente_nuevo]})
        else:
            pac = paciente.objects.order_by('-id')
            return render(request, 'listado.html', {'pacientes': pac})

def eliminar_paciente(request, id):
    try:
        pac = paciente.objects.get(id=id)
        #Se registra en la tabla historial.
        descripcion = "Eliminación realizada (Paciente ID: "+str(pac.id)+")"
        tabla = "paciente"
        fechayhora = datetime.now()
        usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
        his = historial(
            descripcion_historial=descripcion,
            tabla_afectada_historial=tabla,
            fecha_hora_historial=fechayhora,
            username=usuario_obj
        )
        his.save()
        #Fin del registro

        
        pac.delete()

        

        pac = paciente.objects.order_by('-id')
        return render(request, 'listado.html', {'pacientes': pac})

    except:
        pac = paciente.objects.order_by('-id')
        return render(request, 'listado.html', {'pacientes': pac})


#-------------------------------------------------------------------------------------------------
#--------------------------- ACCIONES SOBRE USUARIOS ---------------------------------------------
#-------------------------------------------------------------------------------------------------




def buscar_usuarios(request):
    buscar = request.GET.get("buscar", "").strip()

    if buscar:
        usuarios = usuario.objects.filter(rut__icontains=buscar).order_by('-id_usuario')

    else:
        usuarios = usuario.objects.all().order_by('-id_usuario')

    return render(request, "listadoUsuario.html", {"usuarios": usuarios})

def cerrar_sesion(request):
    request.session.flush()
    return redirect('/')

def listadoUsuario(request):
    if request.session.get('usuario_tipo') != 'admin':
        return redirect('/')
    usuarios = usuario.objects.all().order_by('tipo', 'nombre')
    return render(request, 'listadoUsuario.html', {'usuarios': usuarios})

def crearUsuario(request):
    if request.session.get('usuario_tipo') != 'admin':
        return redirect('/')
    return render(request, 'crearUsuario.html')

def insertarUsuario(request):
    try:
        if request.method == "POST" and request.session.get('usuario_tipo') == 'admin':
            nombre = request.POST["nombre"]
            rut_ = request.POST["rut"]
            correo_ = request.POST["correo"]
            password = make_password(request.POST.get('password'))
            tipo = request.POST["tipo"]
            
            if not usuario.objects.filter(rut = rut_).exists() and not usuario.objects.filter(correo = correo_).exists():
                usu = usuario(
                    nombre = nombre,
                    rut = rut_,
                    correo = correo_,
                    password = password,
                    tipo = tipo
                )
                usu.save()

                #Se registra en la tabla historial.
                descripcion = "Insert realizado (Usuario ID: "+str(usu.id)+")"
                tabla = "usuario"
                fechayhora = datetime.now()
                usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
                his = historial(
                    descripcion_historial=descripcion,
                    tabla_afectada_historial=tabla,
                    fecha_hora_historial=fechayhora,
                    username=usuario_obj
                )
                his.save()
                #Fin del registro

                return redirect('/listadoUsuario/')
            else:
                datos = {
                    'r': 'El RUT o el Correo ya existe. Imposible crear usuario.'
                }
                return render(request, 'crearUsuario.html', datos)
    except:
        return redirect('/crearUsuario/')
        
def verModificar_usuario(request, id):
    if request.session.get('usuario_tipo') not in ['admin']:
        return redirect('/')
    encontrado = usuario.objects.get(id=id)
    return render(request, 'modUsuario.html', {'encontrado': encontrado})

def modificar_usuario(request, id):
    try:
        if request.method == "POST" and request.session.get('usuario_tipo') in ['admin']:
            nombre = request.POST["nombre"]
            rut = request.POST["rut"]
            correo = request.POST["correo"]
            password = make_password(request.POST.get('password'))
            tipo = request.POST["tipo"]

            usu = usuario.objects.get(id=id)
            usu.nombre = nombre
            usu.rut = rut
            usu.correo = correo
            usu.password = password
            usu.tipo = tipo

            usu.save()

            #Se registra en la tabla historial.
            descripcion = "Actualización realizada (Usuario ID: "+str(usu.id)+")"
            tabla = "usuario"
            fechayhora = datetime.now()
            usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
            his = historial(
                descripcion_historial=descripcion,
                tabla_afectada_historial=tabla,
                fecha_hora_historial=fechayhora,
                username=usuario_obj
            )
            his.save()
            #Fin del registro

            if request.session.get('usuario_tipo') != 'admin':
                return redirect('/')
            else:
                usu = usuario.objects.all().order_by('tipo', 'nombre')
                return render(request, 'listadoUsuario.html', {'usuarios': usu})
    except:
        if request.session.get('usuario_tipo') != 'admin':
            return redirect('/')
        else:
            usu = usuario.objects.all().order_by('tipo', 'nombre')
            return render(request, 'listadoUsuario.html', {'usuarios': usu})
        
def listado_historial(request):
    if request.session.get('usuario_tipo') not in ['admin']:
        return redirect('/')
    his = historial.objects.all().order_by('-fecha_hora_historial')
    nomUsuario = request.session.get('usuario_nombre', 'Administrador')
    
    return render(request, 'listado_historial.html', {'his': his, 'nomUsuario': nomUsuario})

def eliminar_usuario(request, id):
    try:
        usu = usuario.objects.get(id=id)
        #Se registra en la tabla historial.
        descripcion = "Eliminación realizada (Usuario ID: "+str(usu.id)+")"
        tabla = "usuario"
        fechayhora = datetime.now()
        usuario_obj = usuario.objects.get(id=request.session["usuario_id"])
        his = historial(
            descripcion_historial=descripcion,
            tabla_afectada_historial=tabla,
            fecha_hora_historial=fechayhora,
            username=usuario_obj
        )
        his.save()
        #Fin del registro

        
        usu.delete()

        

        if request.session.get('usuario_tipo') != 'admin':
            return redirect('/')
        usuarios = usuario.objects.all().order_by('tipo', 'nombre')
        return render(request, 'listadoUsuario.html', {'usuarios': usuarios})

    except:
        if request.session.get('usuario_tipo') != 'admin':
            return redirect('/')
        usuarios = usuario.objects.all().order_by('tipo', 'nombre')
        return render(request, 'listadoUsuario.html', {'usuarios': usuarios})