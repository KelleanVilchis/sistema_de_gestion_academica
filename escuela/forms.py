from django import forms
from .models import Grupo, Materia, AlumnoMateria
from accounts.models import AppUser

class CrearGrupoForm(forms.ModelForm):
    nombre = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={
            'placeholder': 'Nombre de la materia',
            'class': 'form-control',  # Clase de estilo Bootstrap
        })
        )
    descripcion = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Descripción de la materia',
            'class': 'form-control mb-3',  # Clase de estilo Bootstrap
            'rows': 4,  # Ajusta la altura del textarea
        }))

    class Meta:
        model = Grupo
        fields = ['nombre','descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class CrearMateriaForm(forms.ModelForm):
    nombre = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Nombre de la materia',
            'class': 'form-control',  # Clase de estilo Bootstrap
        })
    )
    descripcion = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Descripción de la materia',
            'class': 'form-control',  # Clase de estilo Bootstrap
            'rows': 4,  # Ajusta la altura del textarea
        })
    )

    class Meta:
        model = Materia
        fields = ['nombre', 'descripcion']
