from django.db import models
from accounts.models import AppUser

class Grupo(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre


class Materia(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    grupos = models.ManyToManyField(Grupo, related_name="materias", blank=True)  # Cambiado a ManyToManyField
    profesores = models.ManyToManyField(
        AppUser,
        limit_choices_to={'user_type': 'PRF'},  # Solo permite profesores
        related_name="materias_impartidas",
        blank=True
    )

    def __str__(self):
        return self.nombre



class AlumnoMateria(models.Model):
    alumno = models.ForeignKey(
        AppUser,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'ALU'},  # Solo permite alumnos
        related_name="materias_inscritas"
    )
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name="alumnos")
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE, related_name="alumnos", null=True, blank=True)
    calificacion = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ('alumno', 'materia', 'grupo')

    def __str__(self):
        return f"{self.alumno.username} - {self.materia.nombre} - {self.grupo}"


class ProfesorMateriaGrupo(models.Model):
    profesor = models.ForeignKey(
        AppUser,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'PRF'},
        related_name="asignaciones"
    )
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name="asignaciones")
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE, related_name="asignaciones")

    class Meta:
        unique_together = ('profesor', 'materia', 'grupo')

    def __str__(self):
        return f"{self.profesor.username} - {self.materia.nombre} - {self.grupo.nombre}"


class PermisoMateria(models.Model):
    profesor = models.ForeignKey(
        AppUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'user_type': 'PRF'}, 
        related_name='permisos_otorgados'
    )
    alumno = models.ForeignKey(
        AppUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'user_type': 'ALU'}, 
        related_name='permisos_recibidos'
    )
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('profesor', 'alumno', 'materia')

    def __str__(self):
        return f"{self.profesor} otorgó permiso a {self.alumno} para {self.materia}"
