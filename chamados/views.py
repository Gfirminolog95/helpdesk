from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.timezone import localtime
from .models import Chamado, Comentario
from .forms import ChamadoForm, ComentarioForm, CustomUserCreationForm

# Página inicial - exibe chamados do usuário logado
@login_required
def dashboard(request):
    chamados = Chamado.objects.filter(usuario=request.user).order_by('-criado_em')
    for chamado in chamados:
        chamado.criado_em = localtime(chamado.criado_em)
    return render(request, 'chamados/dashboard.html', {'chamados': chamados})

# Criação de novo chamado
@login_required
def criar_chamado(request):
    if request.method == 'POST':
        form = ChamadoForm(request.POST, request.FILES)
        if form.is_valid():
            chamado = form.save(commit=False)
            chamado.usuario = request.user
            chamado.save()
            return redirect('dashboard')
    else:
        form = ChamadoForm()
    return render(request, 'chamados/criar_chamado.html', {'form': form})

# Visualização detalhada de um chamado
@login_required
def detalhe_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, id=chamado_id)

    # Verifica se o usuário tem permissão
    if not request.user.is_superuser and chamado.usuario != request.user:
        return render(request, 'chamados/erro_permissao.html', status=403)

    chamado.criado_em = localtime(chamado.criado_em)
    if chamado.respondido_em:
        chamado.respondido_em = localtime(chamado.respondido_em)
    if chamado.encerrado_em:
        chamado.encerrado_em = localtime(chamado.encerrado_em)
    if chamado.pausado_em:
        chamado.pausado_em = localtime(chamado.pausado_em)

    comentarios = chamado.comentarios.all().order_by('criado_em')
    for comentario in comentarios:
        comentario.criado_em = localtime(comentario.criado_em)

    if request.method == 'POST':
        comentario_form = ComentarioForm(request.POST)
        if comentario_form.is_valid():
            comentario = comentario_form.save(commit=False)
            comentario.autor = request.user
            comentario.chamado = chamado
            comentario.save()

            if not chamado.respondido_em:
                chamado.respondido_em = timezone.now()
                chamado.save()

            return redirect('detalhe_chamado', chamado_id=chamado.id)
    else:
        comentario_form = ComentarioForm()

    return render(request, 'chamados/detalhe_chamado.html', {
        'chamado': chamado,
        'comentarios': comentarios,
        'comentario_form': comentario_form
    })
    

from django.core.paginator import Paginator

@user_passes_test(lambda u: u.is_superuser, login_url='/acesso-negado/')
def gerenciar_chamados(request):
    status = request.GET.get('status')
    chamados_list = Chamado.objects.all().order_by('-criado_em')
    
    if status:
        chamados_list = chamados_list.filter(status=status)

    paginator = Paginator(chamados_list, 8)  # 8 chamados por página
    page_number = request.GET.get('page')
    chamados = paginator.get_page(page_number)

    return render(request, 'chamados/gerenciar_chamados.html', {
        'chamados': chamados,
    })


# Ações administrativas
@staff_member_required
def iniciar_atendimento(request, chamado_id):
    chamado = get_object_or_404(Chamado, id=chamado_id)
    chamado.status = 'em_andamento'
    chamado.respondido_em = timezone.now()
    chamado.save()
    return redirect('gerenciar_chamados')

@staff_member_required
def finalizar_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, id=chamado_id)
    chamado.status = 'resolvido'
    chamado.encerrado_em = timezone.now()
    chamado.save()
    return redirect('gerenciar_chamados')

@staff_member_required
def pausar_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, id=chamado_id)
    chamado.status = 'pausado'
    chamado.pausado_em = timezone.now()
    chamado.save()
    return redirect('gerenciar_chamados')

# Tela de registro
def registrar(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/registrar.html', {'form': form})

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from .models import Chamado
from django.db.models.functions import TruncMonth
import json
import calendar
from datetime import timedelta

from django.contrib.auth.decorators import user_passes_test

@user_passes_test(lambda u: u.is_superuser, login_url='/acesso-negado/')
def dashboard_admin(request):
    # sua lógica
    total_chamados = Chamado.objects.count()
    total_resolvidos = Chamado.objects.filter(status="resolvido").count()
    total_pendentes = Chamado.objects.filter(status="aberto").count()
    total_em_andamento = Chamado.objects.filter(status="em_andamento").count()

    # SLA estourados
    chamados = Chamado.objects.all()
    sla_estourados = sum(1 for chamado in chamados if chamado.sla_estourado())

    # Tempo médio de resolução
    tempos = [c.tempo_total() for c in chamados if c.tempo_total()]
    tempo_medio = sum(tempos, timedelta()) / len(tempos) if tempos else None
    tempo_medio_horas = round(tempo_medio.total_seconds() / 3600, 2) if tempo_medio else 0

    # Gráfico de status (pizza)
    dados_status = [total_resolvidos, total_pendentes, total_em_andamento]

    # Gráfico por departamento (barra)
    chamados_por_departamento = Chamado.objects.values('setor').annotate(total=Count('id'))
    labels_departamentos = [item['setor'] for item in chamados_por_departamento]
    dados_departamentos = [item['total'] for item in chamados_por_departamento]

    # Gráfico de prioridade (pizza)
    prioridade_data = Chamado.objects.values('prioridade').annotate(total=Count('id'))
    labels_prioridade = [item['prioridade'].capitalize() for item in prioridade_data]
    dados_prioridade = [item['total'] for item in prioridade_data]

    # Gráfico de evolução mensal (linha)
    chamados_por_mes = (
        Chamado.objects
        .annotate(mes=TruncMonth('criado_em'))
        .values('mes')
        .annotate(total=Count('id'))
        .order_by('mes')
    )
    labels_meses = [calendar.month_name[item['mes'].month] for item in chamados_por_mes]
    dados_mensais = [item['total'] for item in chamados_por_mes]

    context = {
        'total_chamados': total_chamados,
        'resolvidos': total_resolvidos,
        'pendentes': total_pendentes,
        'em_andamento': total_em_andamento,
        'sla_estourados': sla_estourados,
        'tempo_medio_horas': tempo_medio_horas,

        'labels_departamentos': json.dumps(labels_departamentos),
        'dados_departamentos': json.dumps(dados_departamentos),

        'labels_meses': json.dumps(labels_meses),
        'dados_mensais': json.dumps(dados_mensais),

        'labels_prioridade': json.dumps(labels_prioridade),
        'dados_prioridade': json.dumps(dados_prioridade),
    }

    return render(request, 'chamados/dashboard_admin.html', context)

from django.shortcuts import render

def acesso_negado(request):
    return render(request, 'chamados/acesso_negado.html')
