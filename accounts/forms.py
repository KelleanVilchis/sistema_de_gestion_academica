from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import Group, Permission
from accounts.models import AppUser, UserType

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = AppUser 
        fields = ['username', 'email'] 

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(max_length=255, required=True)
    user_type = forms.ChoiceField(
        choices=UserType.choices,  
        widget=forms.Select(attrs={
            'class': 'form-select',  
        }),
        label="Tipo de Usuario"
    )
    class Meta:
        model = User
        fields = ('username','email','password1','password2','user_type')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
    
class AgregarPermisoUsuarioForm(forms.ModelForm):
    contents = forms.ModelChoiceField(
        queryset=ContentType.objects.all(), 
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select mt-1 mb-3 form-control',
        })
    )
    permisos = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.none(),  
        required=False,
        widget=forms.HiddenInput()
    )

    class Meta:
        model = AppUser
        fields = []

    def __init__(self, *args, **kwargs):
        initial_permisos = kwargs.pop('initial_permisos', None)
        super().__init__(*args, **kwargs)
        if initial_permisos is not None:
            self.fields['permisos'].initial = initial_permisos

class GuardarPermisoUsuarioForm(forms.ModelForm):
    contents = forms.ModelChoiceField(
        queryset=ContentType.objects.all(),
        required=False,
        widget=forms.HiddenInput()  
    )
    permisos = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.none(),  
        widget=forms.CheckboxSelectMultiple(
            attrs={
                'class': 'mt-1',  
            }
        ),
        required=False
    )
    class Meta:
        model = AppUser
        fields = []
    def __init__(self, *args, **kwargs):
        permisos_queryset = kwargs.pop('permisos_queryset', Permission.objects.none())
        super().__init__(*args, **kwargs)
        self.fields['permisos'].queryset = permisos_queryset


class EditarGrupoForm(forms.ModelForm):
    id_grupo = forms.CharField(
        required=True,
        label='',
        widget=forms.HiddenInput()
    )
    nombre = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el nombre del grupo'
        })
    )
    contents = forms.ModelChoiceField(
        queryset=ContentType.objects.all(),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select form-control',
        })
    )
    permisos = forms.ModelMultipleChoiceField(
        required=False,
        queryset=Permission.objects.none(),
        widget=forms.HiddenInput()
    )

    class Meta:
        model = Group
        fields = []

    def __init__(self, *args, **kwargs):
        initial_permisos = kwargs.pop('initial_permisos', None)
        super().__init__(*args, **kwargs)
        if initial_permisos is not None:
            self.fields['permisos'].initial = initial_permisos

class GuardarEditarGrupoForm(forms.ModelForm):
    nombre = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.HiddenInput
    )
    contents = forms.ModelChoiceField(
        queryset=ContentType.objects.all(),
        required=False,
        widget=forms.HiddenInput
    )
    permisos = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.none(),
        widget=forms.CheckboxSelectMultiple(
            attrs={
                'class': 'mt-1'  
            }
        ),
        required=False,
        label=""
    )

    class Meta:
        model = Group
        fields = []

    def __init__(self, *args, **kwargs):
        permisos_queryset = kwargs.pop('permisos_queryset', Permission.objects.none())
        super().__init__(*args, **kwargs)
        self.fields['permisos'].queryset = permisos_queryset.order_by('name')
