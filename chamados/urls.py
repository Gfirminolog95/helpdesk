from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('criar/', views.criar_chamado, name='criar_chamado'),
    path('<int:chamado_id>/', views.detalhe_chamado, name='detalhe_chamado'),
    
    path('gerenciar/', views.gerenciar_chamados, name='gerenciar_chamados'),
    path('chamado/<int:chamado_id>/iniciar/', views.iniciar_atendimento, name='iniciar_atendimento'),
    path('chamado/<int:chamado_id>/finalizar/', views.finalizar_chamado, name='finalizar_chamado'),
    path('chamado/<int:chamado_id>/pausar/', views.pausar_chamado, name='pausar_chamado'),
    
    path('registrar/', views.registrar, name='registrar'),
    
    #path('senha-reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('senha-reset-enviado/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('redefinir/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('senha-reset-completo/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

     # Fluxo completo de redefinição de senha com templates customizados
    path('senha-reset/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset_form.html'
    ), name='password_reset'),

    path('senha-reset-enviado/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ), name='password_reset_done'),

    path('redefinir/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('senha-reset-completo/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ), name='password_reset_complete'),
    
    path('dashboard-admin/', views.dashboard_admin, name='dashboard_admin'),
    
    path('acesso-negado/', views.acesso_negado, name='acesso_negado'),
    
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),


]



from django.conf import settings
from django.conf.urls.static import static
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
