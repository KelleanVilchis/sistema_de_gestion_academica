from django.urls import path, include

from . import views

app_name='escuela'

urlpatterns = [
    path('',views.Inicio.as_view(),name="home"),
    
    #GRUPOS
    path('ver-grupos/',views.VerGrupos.as_view(),name="ver_grupos"),
    path('crear-grupo/',views.CrearGrupo.as_view(),name="crear_grupo"),
    path('editar-grupo/<int:id_grupo>',views.EditarGrupo.as_view(),name="editar_grupo"),
    path('eliminar-grupo/<int:id_grupo>',views.EliminarGrupo,name="eliminar_grupo"),

    path('agregar-materia-grupo/<int:id_grupo>',views.AgregarMateriaGrupo.as_view(),name="agregar_materia_grupo"),
    path('ver-materia-grupo/<int:id_materia>/<int:id_grupo>',views.VerMateriaGrupo.as_view(),name="ver_materia_grupo"),
    path('eliminar-materia-grupo/<int:id_materia>/<int:id_grupo>/', views.EliminarMateriaGrupo, name='eliminar_materia_grupo'),

    path('agregar-alumno-materia-grupo/<int:id_materia>/<int:id_grupo>',views.AgregarAlumnoMateriaGrupo.as_view(),name="agregar_alumno_materia_grupo"),
    path('eliminar-alumno-materia-grupo/<int:id_materia>/<int:id_grupo>/<int:id_alumno>',views.EliminarAlumnoMateriaGrupo.as_view(),name="eliminar_alumno_materia_grupo"),

    path('asignar-profesor-materia-grupo/<int:id_materia>/<int:id_grupo>/', views.AsignarProfesorMateriaGrupo.as_view(), name='asignar_profesor_materia_grupo'),
    path('eliminar-profesor-materia-grupo/<int:id_materia>/<int:id_grupo>/<int:id_profesor>/',views.EliminarProfesorMateriaGrupo.as_view(),name='eliminar_profesor_materia_grupo',),
    
    path('asignar-representante/<int:id_alumno>/<int:id_grupo>/<int:id_materia>',views.asignar_representante,name="asignar_representante"),
    path('quitar_representante/<int:id_alumno>/<int:id_grupo>/<int:id_materia>/', views.quitar_representante, name='quitar_representante'),

    #MATERIAS
    path('inicio-materias/',views.InicioMaterias.as_view(),name="inicio_materias"),
    path('ver-materia/<int:id_materia>',views.VerMateria.as_view(),name="ver_materia"),
    path('crear-materia/',views.CrearMateria.as_view(),name="crear_materia"),
    path('eliminar-materia/<int:id_materia>',views.EliminarMateria,name="eliminar_materia"),
    path('editar-materia/<int:id_materia>',views.EditarMateria.as_view(),name="editar_materia"),

    path('inicio-profesor/',views.InicioProfesor.as_view(),name="inicio_profesor"),
    path('ver-materia-profe/<int:id_materia>/<int:id_grupo>',views.VerMateriaProfe.as_view(),name="ver_materia_profe"),

    path('ver-materias-alumno/',views.VerMateriasAlumno.as_view(),name="ver_materias_alumno"),
]
