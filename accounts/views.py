from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import View
from accounts.forms import CustomUserCreationForm, CustomUserChangeForm, EditarGrupoForm, GuardarEditarGrupoForm, AgregarPermisoUsuarioForm, GuardarPermisoUsuarioForm
from django.contrib.auth.forms import AuthenticationForm
from django.db import IntegrityError
from .models import AppUser
from django.contrib.auth.models import Group, Permission
from django.contrib.auth import login, logout,authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from escuela.views import AdminRequiredMixin

class Index(AdminRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        usuarios = AppUser.objects.all()
        context = {
            'usuarios': usuarios
        }
        return render(request,'accounts/index.html',context)

class VerUsuario(LoginRequiredMixin,View):
    def get(self,request,id_usuario,*args, **kwargs):
        usuario = AppUser.objects.get(id=id_usuario)
        grupos = usuario.groups.all()
        permisos = Permission.objects.filter(id__in=usuario.user_permissions.values_list('id', flat=True))
        context = {
            'usuario':usuario,
            'grupos':grupos,
            'permisos':permisos
        }
        return render(request,'accounts/usuarios/ver-usuario.html',context)

class CrearUsuario(AdminRequiredMixin,View):
    def get(self,request, *args, **kwargs):        
        context = {
            'form': CustomUserCreationForm
        }
        return render(request,'accounts/usuarios/crear-usuario.html',context)
    def post(self, request, *args, **kwargs):
        if request.POST['password1'] == request.POST['password2']:
            try:
                user = AppUser.objects.create_user(username=request.POST['username'],password=request.POST['password1'],email=request.POST['email'],user_type=request.POST['user_type'])
                if user.user_type == 'ADM':
                    grupo = Group.objects.get(name='Administradores')
                    permiso = Permission.objects.get(codename='puede_administrar')
                    user.user_permissions.add(permiso)
                    user.groups.add(grupo)
                elif user.user_type == 'PRF':
                    grupo = Group.objects.get(name='Profesores')
                    permiso = Permission.objects.get(codename='puede_asignar_calificacion')
                    user.user_permissions.add(permiso)
                    user.groups.add(grupo)
                elif user.user_type == 'ALU':
                    grupo = Group.objects.get(name='Alumnos')
                    permiso = Permission.objects.get(codename='puede_ver_calificacion')
                    user.user_permissions.add(permiso)
                    user.groups.add(grupo)
                return redirect(reverse('accounts:home'))
            except IntegrityError:
                context = {
                    'form': CustomUserCreationForm,
                    'error': 'Error al crear el usuario'
                }
                return render(request, 'accounts/usuarios/crear-usuario.html',context)
        context = {
            'form': CustomUserCreationForm,
            'error': 'Contraseñas diferentes'
        }
        return render(request, 'accounts/usuarios/crear-usuario.html',context)

class EditarUsuario(AdminRequiredMixin,View):
    def get(self, request, id_usuario, *args, **kwargs):
        usuario = get_object_or_404(AppUser, id=id_usuario)
        form = CustomUserChangeForm(instance=usuario)
        context = {
            'usuario': usuario,
            'form': form
        }
        return render(request, 'accounts/usuarios/editar-usuario.html', context)
    def post(self,request,id_usuario,*args, **kwargs):
        usuario = AppUser.objects.get(id=id_usuario)
        nombre = request.POST['username']
        email = request.POST['email']
        usuario.username = nombre
        usuario.email = email
        usuario.save()
        return redirect('accounts:home')

@login_required(login_url='/accounts/login/')
def EliminarUsuario(request,id_usuario):
    usuario = AppUser.objects.get(id=id_usuario)
    usuario.delete()
    return redirect('accounts:home')

class IniciarSesion(View):
    def get(self, request, *args, **kwargs):
        context ={
            'form': AuthenticationForm,
        }
        return render(request, 'accounts/login.html',context)
    def post(self, request, *args, **kwargs):
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user is None:
            context = {
                'form': AuthenticationForm,
                'error': "Usuario o contraseña incorrectos"
            }
            return render(request,'accounts/login.html', context)
        else:
            login(request,user)
            return redirect(reverse("escuela:home"))
        
@login_required(login_url='/accounts/login/')
def CerrarSesion(request,):
    logout(request)
    return redirect('accounts:home')

class EliminarGrupoUsuario(AdminRequiredMixin, View):
    def get(self, request, id_usuario, *args, **kwargs):
        usuario = get_object_or_404(AppUser, id=id_usuario)
        grupos = usuario.groups.all()
        return render(request, 'accounts/usuarios/eliminar-grupo-usuario.html', {'usuario': usuario, 'grupos': grupos})
    def post(self, request, id_usuario, *args, **kwargs):
        usuario = get_object_or_404(AppUser, id=id_usuario)
        grupos_a_eliminar = request.POST.getlist('grupos')
        if grupos_a_eliminar:
            for grupo_id in grupos_a_eliminar:
                grupo = get_object_or_404(Group, id=grupo_id)
            
                permisos_del_grupo = grupo.permissions.all()
                usuario.user_permissions.remove(*permisos_del_grupo)
            
                usuario.groups.remove(grupo)
            return redirect(reverse('accounts:editar_usuario', args=[id_usuario]))
        grupos = usuario.groups.all()
        return render(request, 'accounts/usuarios/eliminar-grupo-usuario.html', {
            'usuario': usuario,
            'grupos': grupos,
            'error': 'Selecciona al menos un grupo para eliminar.',
        })

class AgregarGruposUsuario(AdminRequiredMixin, View):
    def get(self, request, id_usuario, *args, **kwargs):
        usuario = get_object_or_404(AppUser, id=id_usuario)
        grupos_disponibles = Group.objects.exclude(id__in=usuario.groups.values_list('id', flat=True))
        context = {
            'usuario': usuario,
            'grupos': grupos_disponibles,
        }
        return render(request, 'accounts/usuarios/agregar-grupo-usuario.html', context)

    def post(self, request, id_usuario, *args, **kwargs):
        usuario = get_object_or_404(AppUser, id=id_usuario)
        grupos_a_agregar = request.POST.getlist('grupos')
        if grupos_a_agregar:
            for grupo_id in grupos_a_agregar:
                grupo = get_object_or_404(Group, id=grupo_id)
                usuario.groups.add(grupo)
                permisos_del_grupo = grupo.permissions.all()
                usuario.user_permissions.add(*permisos_del_grupo)
            return redirect(reverse('accounts:editar_usuario', args=[id_usuario]))
        grupos_disponibles = Group.objects.exclude(id__in=usuario.groups.values_list('id', flat=True))
        context = {
            'usuario': usuario,
            'grupos': grupos_disponibles,
            'error': 'Debes seleccionar al menos un grupo.',
        }
        return render(request, 'accounts/usuarios/agregar-grupo-usuario.html', context)

class AgregarPermisoUsuario(AdminRequiredMixin,View):
    def get(self, request,id_usuario, *args, **kwargs):
        form = AgregarPermisoUsuarioForm()
        user = AppUser.objects.get(id=id_usuario)
        permisos_usuario = Permission.objects.filter(user=user)
        context = {
            'form': form,
            'permisos_usuario': permisos_usuario,
            'usuario': user
        }
        return render(request,'accounts/usuarios/agregar-permiso-usuario.html',context)
    def post(self, request, id_usuario, *args, **kwargs):
        user = get_object_or_404(AppUser, id=id_usuario)
        form = AgregarPermisoUsuarioForm(request.POST)
        if form.is_valid():
            permisos = Permission.objects.filter(content_type=form.cleaned_data.get('contents'))
            form_guardar = GuardarPermisoUsuarioForm(permisos_queryset=permisos, initial={
                'contents': form.cleaned_data.get('contents'),
                'permisos': user.user_permissions.values_list('id', flat=True)
            })
            context = {
                'form_guardar': form_guardar,
                'form': form,
                'permisos_usuario': user.user_permissions.all(),
                'usuario': user
            }
            return render(request, 'accounts/usuarios/agregar-permiso-usuario.html', context)

class GuardarPermisoUsuario(AdminRequiredMixin, View):
    def post(self, request, id_usuario, *args, **kwargs):
        user = AppUser.objects.get(id=id_usuario)
        permisos_queryset = Permission.objects.filter(id__in=request.POST.getlist('permisos'))
        form_guardar = GuardarPermisoUsuarioForm(request.POST, permisos_queryset=permisos_queryset)
        if form_guardar.is_valid():
            try:
                with transaction.atomic():
                    content_type = form_guardar.cleaned_data.get('contents')
                    permisos_seleccionados_ids = set(perms.id for perms in form_guardar.cleaned_data['permisos'])
                    permisos_actuales = user.user_permissions.filter(content_type=content_type)
                    permisos_actuales_ids = set(perms.id for perms in permisos_actuales)

                    permisos_a_eliminar = permisos_actuales_ids - permisos_seleccionados_ids
                    permisos_a_agregar = permisos_seleccionados_ids - permisos_actuales_ids

                    user.user_permissions.remove(*permisos_a_eliminar)
                    user.user_permissions.add(*permisos_a_agregar)

                    form_guardar = GuardarPermisoUsuarioForm(permisos_queryset=Permission.objects.filter(content_type=content_type), initial={
                        'contents': content_type,
                        'permisos': user.user_permissions.values_list('id', flat=True)
                    })
                    form = AgregarPermisoUsuarioForm(initial={'contents': content_type})
                    context = {
                        'usuario': user,
                        'form_guardar': form_guardar,
                        'form': form,
                        'permisos_usuario': user.user_permissions.all(),
                    }
                    return render(request, 'accounts/usuarios/agregar-permiso-usuario.html', context)
            except Exception as e:
                print(f"Error: {e}")

        form = AgregarPermisoUsuarioForm(initial={'contents': request.POST.get('contents')})
        context = {
            'form_guardar': form_guardar,
            'form': form,
            'permisos_usuario': user.user_permissions.all(),
            'usuario': user
        }
        return render(request, 'accounts/usuarios/agregar-permiso-usuario.html', context)

class CrearGrupo(AdminRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        return render(request,'accounts/grupos/crear-grupo.html')
    def post(self, request, *args, **kwargs):
        grupo,created = Group.objects.get_or_create(name=request.POST.get('group_name'))
        if created is False:
            return render(request,'accounts/grupos/crear-grupo.html',{
                'error': 'El grupo ya existe'
            })
        else:
            return redirect('accounts:ver_grupos')
        
class VerGrupos(AdminRequiredMixin,View):
    def get(self, request, *args, **kwargs):
        grupos = Group.objects.all()
        context = {
            'grupos':grupos
        }
        return render(request,'accounts/grupos/ver-grupos.html',context)

@login_required(login_url='/accounts/login/')
def EliminarGrupo(request,id_grupo):
    grupo = Group.objects.get(id=id_grupo)
    grupo.delete()
    return redirect(reverse('accounts:ver_grupos'))

class EditarGrupo(AdminRequiredMixin,View):
    def get(self, request,id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Group,id=id_grupo)
        permisos = Permission.objects.filter(group=grupo)
        formulario = EditarGrupoForm(initial={
            'id_grupo':id_grupo,
            'nombre': grupo.name
        })
        context = {
            'grupo': grupo,
            'form':formulario,
            'permisos': permisos
        }
        return render(request, 'accounts/grupos/editar-grupo.html',context)
    def post(self, request, id_grupo, *args, **kwargs):
        grupo = get_object_or_404(Group, id=id_grupo)
        form = EditarGrupoForm(request.POST)
        permisos = Permission.objects.filter(group=grupo)
        if form.is_valid():
            permisos = Permission.objects.filter(content_type=form.cleaned_data.get('contents'))
            form_guardar = GuardarEditarGrupoForm(permisos_queryset=permisos, initial={
                'nombre': form.cleaned_data.get('nombre'),
                'contents': form.cleaned_data.get('contents'),
                'permisos': grupo.permissions.values_list('id', flat=True)
            })
            print(form.cleaned_data.get('nombre'))
            context = {
                'grupo': grupo,
                'permisos': permisos,
                'form_guardar': form_guardar,
                'form': form,
            }
            return render(request, 'accounts/grupos/editar-grupo.html', context)
        
class GuardarEditarGrupo(AdminRequiredMixin, View):
    def post(self, request, id_grupo, *args, **kwargs):
        grupo = Group.objects.get(id=id_grupo)
        permisos_queryset = Permission.objects.filter(id__in=request.POST.getlist('permisos'))
        form_guardar = GuardarEditarGrupoForm(request.POST, permisos_queryset=permisos_queryset)
        if form_guardar.is_valid():
            try:
                with transaction.atomic():
                    grupo.name = form_guardar.cleaned_data.get('nombre')
                    grupo.save()
                    usuario = AppUser.objects.get(id=request.user.id)

                    content_type = form_guardar.cleaned_data.get('contents')
                    permisos_seleccionados = set(perms.id for perms in form_guardar.cleaned_data['permisos'])
                    permisos_existentes = set(grupo.permissions.filter(content_type=content_type).values_list('id', flat=True))

                    grupo.permissions.remove(*permisos_existentes - permisos_seleccionados)
                    usuario.user_permissions.remove(*permisos_existentes - permisos_seleccionados)

                    permisos_a_agregar = Permission.objects.filter(id__in=permisos_seleccionados - permisos_existentes)
                    grupo.permissions.add(*permisos_a_agregar)
                    usuario.user_permissions.add(*permisos_a_agregar)

                    form_guardar = GuardarEditarGrupoForm(permisos_queryset=Permission.objects.filter(content_type=content_type), initial={
                        'nombre': grupo.name,
                        'contents': content_type,
                        'permisos': grupo.permissions.values_list('id', flat=True)
                    })
                    form = EditarGrupoForm(initial={
                        'id_grupo': id_grupo,
                        'nombre': grupo.name,
                        'contents': content_type
                    })
                    context = {
                        'grupo': grupo,
                        'form': form,
                        'form_guardar': form_guardar,
                    }
                    return render(request, 'accounts/grupos/editar-grupo.html', context)
            except Exception as e:
                print(f"Error: {e}")
        form = EditarGrupoForm(initial={
            'id_grupo': id_grupo,
            'nombre': grupo.name,
            'contents': request.POST.get('contents')
        })
        context = {
            'grupo': grupo,
            'form_guardar': form_guardar,
            'form': form,
            'permisos': Permission.objects.filter(group=grupo),
        }
        return render(request, 'accounts/grupos/editar-grupo.html', context)
    

