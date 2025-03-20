from django.db import models
from django.contrib.auth.models import AbstractUser

class UserType(models.TextChoices):
    ADMIN = 'ADM','Admin'
    PROFESOR = 'PRF','Profesor'
    ALUMNO = 'ALU','Alumno'

class AppUser(AbstractUser):
    user_type = models.CharField(choices=UserType.choices,max_length=5)  
      
    def __str__(self):
        return self.username
    
    class Meta:
        permissions = (
            ('puede_administrar','Puede administrar la pagina'),
            ('puede_asignar_calificacion','Puede asignar calificacion a alumnos'),
            ('puede_ver_calificacion','Puede ver las calificaciones')
        )