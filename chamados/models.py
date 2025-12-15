from django.db import models
from django.contrib.auth.models import User


# Create your models here.


from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Chamado(models.Model):
    STATUS_CHOICES = [
        ('aberto', 'Aberto'),
        ('em_andamento', 'Em andamento'),
        ('resolvido', 'Resolvido'),
        ('fechado', 'Fechado'),
    ]

    PRIORIDADE_CHOICES = [
        ('baixa', 'Baixa'),
        ('media', 'Média'),
        ('alta', 'Alta'),
    ]

    SETOR_CHOICES = [
        ('MONITORAMENTO', 'MONITORAMENTO'),
        ('FINANCEIRO', 'FINANCEIRO'),
        ('PROSPECÇÃO', 'PROSPECÇÃO'),
        ('PRESTAÇÃO DE CONTAS', 'PRESTAÇÃO DE CONTAS'),
        ('MARKETING', 'MARKETING'),
        ('RH', 'RH'),
    ]

    titulo = models.CharField(max_length=200)
    descricao = models.TextField()
    categoria = models.CharField(max_length=150, blank=True, null=True)
    setor = models.CharField(max_length=50, blank=True, null=True, choices=SETOR_CHOICES)
    anexo = models.FileField(upload_to='anexos/', blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='aberto')
    prioridade = models.CharField(max_length=10, choices=PRIORIDADE_CHOICES, default='media')

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    respondido_em = models.DateTimeField(null=True, blank=True)
    encerrado_em = models.DateTimeField(null=True, blank=True)

    usuario = models.ForeignKey(User, blank=True, null=True, on_delete=models.CASCADE)
    
    # Adicione no modelo Chamado:
    pausado_em = models.DateTimeField(null=True, blank=True)
    
    def tempo_para_responder(self):
        if self.respondido_em:
            return self.respondido_em - self.criado_em
        return None

    def tempo_total(self):
        if self.encerrado_em:
            return self.encerrado_em - self.criado_em
        return None

    def sla_estourado(self, limite_horas=4):
        if self.encerrado_em:
            return (self.encerrado_em - self.criado_em).total_seconds() > limite_horas * 3600
        return False

    def __str__(self):
        return f"{self.titulo} ({self.status})"



class Comentario(models.Model):
    chamado = models.ForeignKey(Chamado, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    mensagem = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comentário de {self.autor.username}"
    
    
