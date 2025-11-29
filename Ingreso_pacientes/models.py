from django.db import models
from django.db.models.signals import post_migrate
from django.dispatch import receiver

class paciente(models.Model):
    nom = models.CharField(max_length=50)
    rut = models.CharField(max_length=20)
    gen = models.CharField(max_length=50)
    eda = models.CharField(max_length=50)
    pre = models.CharField(max_length=50)
    mot = models.CharField(max_length=1000)
    fec = models.DateTimeField()
    acc = models.CharField(max_length=50)
    com = models.CharField(max_length=50)
    ant = models.CharField(max_length=50)
    ale = models.CharField(max_length=50)
    fun = models.CharField(max_length=50)
    prr = models.CharField(max_length=50)
    fr  = models.FloatField()
    pa  = models.FloatField()
    pam = models.FloatField()
    sat = models.FloatField()
    fio = models.FloatField()
    fc  = models.FloatField()
    tem = models.FloatField()
    hgt = models.FloatField()
    cmt = models.CharField(max_length=1000)
    
class usuario(models.Model):
    TIPO_CHOICES = [
        ('ambulancia', 'Ambulancia'),
        ('hospital', 'Hospital'),
        ('admin', 'Administrador'),
    ]

    nombre = models.CharField(max_length=100)
    rut = models.CharField(max_length=12, unique=True)
    correo = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)

    def __str__(self):
        return f"{self.nombre} ({self.tipo})"

@receiver(post_migrate)
def crear_usuarios_base(sender, **kwargs):
    from Ingreso_pacientes.models import usuario
    usuarios_base = [
        {
            "nombre": "Administrador General",
            "rut": "11.111.111-1",
            "correo": "admin@correo.com",
            "password": "pbkdf2_sha256$1000000$IphMBoPQdsakVYR4Phe4y6$D+bEgOOnyfw5GXQvGfkQElAe4j521kOn7rE6oN2YJLQ=",
            "tipo": "admin",
        },
        {
            "nombre": "Hospital Central",
            "rut": "22.222.222-2",
            "correo": "hospital@correo.com",
            "password": "pbkdf2_sha256$1000000$MBO0Rrlf1O0bJHWMw9HfGi$uDmjR0D5h7aAI8na4qPEuME0jSCFSquLUDClCbvcZHQ=",
            "tipo": "hospital",
        },
        {
            "nombre": "Ambulancia Norte",
            "rut": "33.333.333-3",
            "correo": "ambulancia@correo.com",
            "password": "pbkdf2_sha256$1000000$gRKqSzG8qTqO3HGmCwMhOt$0KiTzvZMCmOkH9DGdwA74eiQsW382LyPL4pr+BDAxVQ=",
            "tipo": "ambulancia",
        },
    ]
    for data in usuarios_base:
        if not usuario.objects.filter(rut=data["rut"]).exists():
            usuario.objects.create(**data)

class historial(models.Model):
    username = models.ForeignKey(usuario, on_delete=models.CASCADE)
    descripcion_historial = models.TextField(max_length=200)
    tabla_afectada_historial = models.TextField(max_length=100)
    fecha_hora_historial = models.DateTimeField()

    def __str__(self):
        return str(self.username) + " - " + str(self.descripcion_historial)  + " - " + str(self.tabla_afectada_historial)  + " - " + str(self.fecha_hora_historial)