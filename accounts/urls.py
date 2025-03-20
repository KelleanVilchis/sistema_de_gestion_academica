from django.urls import path, include

from . import views

app_name='accounts'

urlpatterns = [
    path('',views.Index.as_view(),name="home"),
    path('crear-usuario/',views.CrearUsuario.as_view(),name="crear_usuario"),
    path('ver-usuario/<int:id_usuario>',views.VerUsuario.as_view(),name="ver_usuario"),
    path('editar-usuario/<int:id_usuario>',views.EditarUsuario.as_view(),name="editar_usuario"),
    path('eliminar-usuario/<int:id_usuario>',views.EliminarUsuario,name="eliminar_usuario"),
    path('agregar-grupo-usuario/<int:id_usuario>',views.AgregarGruposUsuario.as_view(),name="agregar_grupo_usuario"),
    path('eliminar-grupo-usuario/<int:id_usuario>',views.EliminarGrupoUsuario.as_view(),name="eliminar_grupo_usuario"),
    path('agregar-permiso-usuario/<int:id_usuario>',views.AgregarPermisoUsuario.as_view(),name="agregar_permiso_usuario"),
    path('guardar-permiso-usuario/<int:id_usuario>',views.GuardarPermisoUsuario.as_view(),name="guardar_permiso_usuario"),

    path('login/',views.IniciarSesion.as_view(),name="iniciar_sesion"),
    path('logout/',views.CerrarSesion,name='cerrar_sesion'),

    path('crear-grupo/',views.CrearGrupo.as_view(),name='crear_grupo'),
    path('ver-grupos/',views.VerGrupos.as_view(),name='ver_grupos'),
    path('eliminar-grupo/<int:id_grupo>',views.EliminarGrupo,name='eliminar_grupo'),
    path('editar-grupo/<int:id_grupo>',views.EditarGrupo.as_view(),name="editar_grupo"),
    path('guardar-editar-grupo/<int:id_grupo>',views.GuardarEditarGrupo.as_view(),name="guardar_editar_grupo"),
]
