from datetime import datetime 
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect, reverse
from django.views.generic import View
from accounts.models import AppUser
from .models import Grupo, Materia, AlumnoMateria, ProfesorMateriaGrupo, PermisoMateria
from .forms import CrearGrupoForm, CrearMateriaForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Permission
# MIXINS DE GRUPOS 
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name="Administradores").exists()

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied("No tienes permiso para acceder a esta página.")
        return super().handle_no_permission()
    
class ProfesorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name="Profesores").exists()

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied("No tienes permiso para acceder a esta página.")
        return super().handle_no_permission()
    
class AlumnoRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name="Alumnos").exists()

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied("No tienes permiso para acceder a esta página.")
        return super().handle_no_permission()

class PermissionMateriaRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        materia = self.get_materia()
        if user.user_type == 'PRF' and user.groups.filter(name="Profesores").exists():
            return True 
         
        if user.user_type == 'ALU':
            if user.has_perm('accounts.puede_asignar_calificacion'):        
                permisos = PermisoMateria.objects.filter(alumno=user, materia=materia)
                if permisos.exists():
                    return True  
        return False
    def handle_no_permission(self):
        return HttpResponseForbidden("No tienes permiso para acceder a esta materia.")
    def get_materia(self):
        materia_id = self.kwargs.get('id_materia')
        return get_object_or_404(Materia, id=materia_id)



class Inicio(LoginRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        context = {
            'year': datetime.now().year
        }
        return render(request, 'escuela/index.html',context)
    

#GRUPOS ADMINISTRADOR

class VerGrupos(AdminRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        grupos = Grupo.objects.all()
        materias = None
        grupo_seleccionado = request.GET.get('grupo')
        if grupo_seleccionado:
            materias = Materia.objects.filter(grupos__id=grupo_seleccionado)
            grupo = Grupo.objects.get(id=grupo_seleccionado)
            context = {
                'grupos': grupos,
                'grupo': grupo,
                'materias': materias,
                'grupo_seleccionado': grupo_seleccionado
            }
            return render(request, 'escuela/administrador/grupos/ver-grupos.html', context)
        context = {
            'grupos': grupos,
            'materias': materias,
            'grupo_seleccionado': grupo_seleccionado
        }
        return render(request, 'escuela/administrador/grupos/ver-grupos.html', context)
        
class CrearGrupo(AdminRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        form = CrearGrupoForm()
        context = {
            'form': form
        }
        return render(request, 'escuela/administrador/grupos/crear-grupo.html', context)
    def post(self, request, *args, **kwargs):
        form = CrearGrupoForm(request.POST)
        if form.is_valid():
            grupo = Grupo.objects.create(nombre=request.POST['nombre'],descripcion=request.POST['descripcion'])
            return redirect(reverse('escuela:ver_grupos'))  
        context = {
            'form': form
        }
        return render(request, 'escuela/administrador/grupos/crear-grupo.html', context)
    
class EditarGrupo(AdminRequiredMixin, View):
    def get(self, request, id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Grupo, id=id_grupo)
        context = {"grupo": grupo}
        return render(request, "escuela/administrador/grupos/editar-grupo.html", context)
    def post(self, request, id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Grupo, id=id_grupo)
        nombre = request.POST.get("nombre")
        if nombre:
            grupo.nombre = nombre
            grupo.save()
            return redirect(reverse("escuela:ver_grupos"))
        context = {
            "grupo": grupo,
            "error": "El nombre del grupo no puede estar vacío."
        }
        return render(request, "escuela/administrador/grupos/editar-grupo.html", context)
    
def EliminarGrupo(request,id_grupo):
    grupo = Grupo.objects.get(id=id_grupo)
    grupo.delete()
    return redirect(reverse('escuela:ver_grupos'))



def EliminarMateriaGrupo(request, id_materia, id_grupo):
    grupo = get_object_or_404(Grupo, id=id_grupo)
    materia = get_object_or_404(Materia, grupos=grupo, id=id_materia)
    materia.grupos.remove(grupo)
    materia.save()
    return redirect(reverse('escuela:ver_grupos'))

class AgregarMateriaGrupo(AdminRequiredMixin, View):
    def get(self, request, id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Grupo, id=id_grupo)
        materias_disponibles = Materia.objects.exclude(grupos=grupo)
        
        context = {
            "grupo": grupo,
            "materias_disponibles": materias_disponibles,
        }
        return render(request, "escuela/administrador/grupos/agregar-materia-grupo.html", context)

    def post(self, request, id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Grupo, id=id_grupo)
        materias_ids = request.POST.getlist("materias")
        materias_seleccionadas = Materia.objects.filter(id__in=materias_ids)
        
        grupo.materias.add(*materias_seleccionadas)
        
        return redirect(reverse("escuela:ver_grupos"))
    
class VerMateriaGrupo(AdminRequiredMixin, View):
    def get(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)

        alumnos = AlumnoMateria.objects.filter(materia=materia, grupo=grupo)

        profesores_asignados = ProfesorMateriaGrupo.objects.filter(materia=materia, grupo=grupo).values_list('profesor', flat=True)
        profesores = AppUser.objects.filter(id__in=profesores_asignados)

        # Obtener el primer profesor (si hay más de uno)
        profesor = profesores.first() if profesores.exists() else None
        context = {
            "materia": materia,
            "alumnos": alumnos,
            "grupo": grupo,
            "profesor": profesor,
            "profesores_asignados": profesores
        }

        return render(request, 'escuela/administrador/grupos/ver-materia-grupo.html', context)



class AgregarAlumnoMateriaGrupo(AdminRequiredMixin,View):
    def get(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)

        alumnos_inscritos = AlumnoMateria.objects.filter(materia=materia, grupo=grupo).values_list('alumno_id', flat=True)
        alumnos_disponibles = AppUser.objects.filter(user_type='ALU').exclude(id__in=alumnos_inscritos)

        context = {
            'materia': materia,
            'grupo': grupo,
            'alumnos_disponibles': alumnos_disponibles,
        }
        return render(request, 'escuela/administrador/grupos/agregar-alumno-materia-grupo.html', context)

    def post(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)

        alumno_id = request.POST.get('alumno')

        if alumno_id:
            alumno = get_object_or_404(AppUser, id=alumno_id, user_type='ALU')
            if not AlumnoMateria.objects.filter(alumno=alumno, materia=materia, grupo=grupo).exists():
                AlumnoMateria.objects.create(alumno=alumno, materia=materia, grupo=grupo)
        return redirect('escuela:ver_materia_grupo', id_materia=materia.id, id_grupo=grupo.id)
   
class EliminarAlumnoMateriaGrupo(AdminRequiredMixin, View):
    def post(self, request, id_materia, id_grupo, id_alumno, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)
        alumno = get_object_or_404(AppUser, id=id_alumno, user_type='ALU')

        AlumnoMateria.objects.filter(materia=materia, grupo=grupo, alumno=alumno).delete()

        return redirect('escuela:ver_materia_grupo', id_materia=id_materia, id_grupo=id_grupo)


class AsignarProfesorMateriaGrupo(AdminRequiredMixin, View):
    def get(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)

        profesores_asignados = ProfesorMateriaGrupo.objects.filter(materia=materia, grupo=grupo).values_list('profesor', flat=True)
        profesores_disponibles = AppUser.objects.filter(user_type='PRF').exclude(id__in=profesores_asignados)

        context = {
            'materia': materia,
            'grupo': grupo,
            'profesores_disponibles': profesores_disponibles,
            'profesores_asignados': AppUser.objects.filter(id__in=profesores_asignados)
        }
        return render(request, 'escuela/administrador/grupos/asignar-profesor-materia-grupo.html', context)

    def post(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)
        profesor_id = request.POST.get('profesor')
        if profesor_id:
            profesor = get_object_or_404(AppUser, id=profesor_id, user_type='PRF')
            ProfesorMateriaGrupo.objects.get_or_create(profesor=profesor, materia=materia, grupo=grupo)
        return redirect('escuela:ver_materia_grupo', id_materia=materia.id, id_grupo=grupo.id)
    
class EliminarProfesorMateriaGrupo(AdminRequiredMixin, View):
    def post(self, request, id_materia, id_grupo, id_profesor, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)
        profesor = get_object_or_404(AppUser, id=id_profesor, user_type='PRF')

        asignacion = ProfesorMateriaGrupo.objects.filter(materia=materia, grupo=grupo, profesor=profesor).first()
        if asignacion:
            asignacion.delete() 
        return redirect('escuela:ver_materia_grupo', id_materia=materia.id, id_grupo=grupo.id)


# MATERIAS ADMINISTRADOR

class InicioMaterias(AdminRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        materias = Materia.objects.all()
        context = {
            'materias': materias
        }
        return render(request, 'escuela/administrador/materias/inicio-materias.html', context)
    
class VerMateria(AdminRequiredMixin,View):
    def get(self, request, id_materia, *args, **kwargs):
        materia = Materia.objects.get(id=id_materia)
        context = {
            'materia': materia
        }
        return render(request, 'escuela/administrador/materias/ver-materia.html', context)

class CrearMateria(AdminRequiredMixin,View):
    def get(self,request,*args, **kwargs):
        formulario = CrearMateriaForm()
        context = {
            'formulario': formulario
        }
        return render(request, 'escuela/administrador/materias/crear-materia.html',context)
    def post(self,request, *args, **kwargs):
        formulario = CrearMateriaForm(request.POST)
        if formulario.is_valid():
            materia = Materia.objects.create(nombre=formulario.cleaned_data.get('nombre'),descripcion=formulario.cleaned_data.get('descripcion'))
            return redirect(reverse('escuela:inicio_materias'))
        
class EditarMateria(AdminRequiredMixin,View):
    def get(self, request, id_materia,*args, **kwargs):
        materia = Materia.objects.get(id=id_materia)
        context = {
            'materia': materia
        }
        return render(request, 'escuela/administrador/materias/editar-materia.html', context)
    def post(self, request, id_materia, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        materia.nombre = request.POST.get('nombre')
        materia.descripcion = request.POST.get('descripcion')
        grupo_ids = request.POST.getlist('grupos')
        materia.grupos.set(Grupo.objects.filter(id__in=grupo_ids))
        materia.save()
        return redirect(reverse('escuela:inicio_materias'))
        
def EliminarMateria(request,id_materia):
    materia = Materia.objects.get(id=id_materia)
    materia.delete()
    return redirect(reverse('escuela:inicio_materias'))



# PROFESOR
class InicioProfesor(ProfesorRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        profesor = AppUser.objects.get(id=request.user.id)
        grupos = Grupo.objects.filter(asignaciones__profesor=profesor).distinct()

        grupo_seleccionado = request.GET.get('grupo')
        grupo_obj = None
        materias = []

        if grupo_seleccionado:
            try:
                grupo_obj = Grupo.objects.get(id=int(grupo_seleccionado)) 
                materias = ProfesorMateriaGrupo.objects.filter(profesor=profesor, grupo=grupo_obj)
            except Grupo.DoesNotExist:
                grupo_obj = None

        context = {
            "grupos": grupos, 
            "grupo_seleccionado": grupo_obj,  
            "materias": materias
        }
        return render(request, 'escuela/profesor/inicio-profesor.html', context)

class VerMateriaProfe(PermissionMateriaRequiredMixin, View):
    def get(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)
        alumnos = AlumnoMateria.objects.filter(materia=materia, grupo=grupo)

        profesores_asignados = ProfesorMateriaGrupo.objects.filter(
            materia=materia, grupo=grupo
        ).values_list('profesor', flat=True)
        profesores = AppUser.objects.filter(id__in=profesores_asignados)

        profesor = profesores.first() if profesores.exists() else None
        permiso_alumno = PermisoMateria.objects.filter(profesor=profesor, materia=materia).values_list('alumno', flat=True)
        alumno_asignado = AppUser.objects.filter(id__in=permiso_alumno)

        # Aquí generamos una lista de alumnos asignados
        alumnos_con_representante = [alumno for alumno in alumnos if alumno.alumno in alumno_asignado]
        context = {
            "materia": materia,
            "alumnos": alumnos,
            "grupo": grupo,
            "profesor": profesor,
            "profesores_asignados": profesores,
            "alumnos_con_representante": alumnos_con_representante
        }
        return render(request, "escuela/profesor/ver-materia-profe.html", context)
    def post(self, request, id_materia, id_grupo, *args, **kwargs):
        materia = get_object_or_404(Materia, id=id_materia)
        grupo = get_object_or_404(Grupo, id=id_grupo)

        profesor_asignado = ProfesorMateriaGrupo.objects.filter(materia=materia, grupo=grupo,profesor=request.user).exists()

        if not profesor_asignado:
            return redirect("escuela:inicio_profesor")

        alumnos = AlumnoMateria.objects.filter(materia=materia, grupo=grupo)
        for alumno in alumnos:
            calificacion_key = f"calificacion_{alumno.alumno.id}"
            if calificacion_key in request.POST:
                nueva_calificacion = request.POST[calificacion_key]
                if nueva_calificacion.strip():
                    alumno.calificacion = float(nueva_calificacion)
                    alumno.save()
        return redirect("escuela:ver_materia_profe", id_materia=id_materia, id_grupo=id_grupo)


def asignar_representante(request, id_alumno, id_grupo, id_materia):
    alumno = get_object_or_404(AppUser, id=id_alumno, user_type='ALU')
    grupo = get_object_or_404(Grupo, id=id_grupo)
    materia = get_object_or_404(Materia, id=id_materia)
    profesor = AppUser.objects.get(id=request.user.id)

    if not ProfesorMateriaGrupo.objects.filter(profesor=profesor, grupo=grupo, materia=materia).exists():
        raise PermissionDenied

    if not AlumnoMateria.objects.filter(alumno=alumno, grupo=grupo, materia=materia).exists():
        return redirect('escuela:ver_materia_profe', id_materia=id_materia, id_grupo=id_grupo)
    
    permiso = Permission.objects.get(codename="puede_asignar_calificacion")
    alumno.user_permissions.add(permiso)
    permiso_alumno = PermisoMateria.objects.create(profesor=profesor,alumno=alumno,materia=materia)
    return redirect('escuela:ver_materia_profe', id_materia=id_materia, id_grupo=id_grupo)
    
def quitar_representante(request, id_alumno, id_grupo, id_materia):
    alumno = get_object_or_404(AppUser, id=id_alumno)
    print("ola")
    materia = get_object_or_404(Materia, id=id_materia)
    if alumno.has_perm('accounts.puede_asignar_calificacion'):
        print("ola")
        permiso = PermisoMateria.objects.filter(alumno=alumno, materia=materia)
        if permiso.exists():
            permiso.delete() 
            alumno.user_permissions.remove(*permiso)
    return redirect('escuela:ver_materia_profe', id_materia=id_materia, id_grupo=id_grupo)

# ALUMNO
class VerMateriasAlumno(AlumnoRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        materias = AlumnoMateria.objects.filter(alumno=request.user)
        
        for materia in materias:
            profesores = ProfesorMateriaGrupo.objects.filter(materia=materia.materia, grupo=materia.grupo)
            materia.profesores = profesores
        context = {
            "materias": materias
        }
        return render(request, "escuela/alumnos/ver-materias-alumno.html", context)


