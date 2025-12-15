from django import forms
from .models import Chamado, Comentario

class ChamadoForm(forms.ModelForm):
    class Meta:
        model = Chamado
        fields = ['titulo', 'descricao', 'categoria', 'setor', 'anexo', 'prioridade']

class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['mensagem']
        
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='E-mail')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

