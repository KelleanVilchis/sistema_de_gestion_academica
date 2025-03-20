from django.contrib import admin
from .models import Materia,AlumnoMateria,Grupo, ProfesorMateriaGrupo, PermisoMateria
# Register your models here.

admin.site.register(Materia)
admin.site.register(Grupo)
admin.site.register(AlumnoMateria)
admin.site.register(ProfesorMateriaGrupo)
admin.site.register(PermisoMateria)