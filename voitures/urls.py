from django.urls import path
from . import views

urlpatterns = [
    # Pages principales
    path('', views.accueil, name='accueil'),
    path('voitures/', views.liste_voitures, name='liste_voitures'),
    path('voiture/<int:voiture_id>/', views.detail_voiture, name='detail_voiture'),
    path('voiture/ajouter/', views.ajouter_voiture, name='ajouter_voiture'),
    path('voiture/<int:voiture_id>/modifier/', views.modifier_voiture, name='modifier_voiture'),
    path('voiture/<int:voiture_id>/supprimer/', views.supprimer_voiture, name='supprimer_voiture'),
    path('voiture/<int:voiture_id>/favori/', views.toggle_favori, name='toggle_favori'),
    path('voiture/<int:voiture_id>/acheter/', views.acheter_voiture, name='acheter_voiture'),
    
    # Gestion utilisateur
    path('mes-voitures/', views.mes_voitures, name='mes_voitures'),
    path('mes-favoris/', views.mes_favoris, name='mes_favoris'),
    path('mes-achats/', views.mes_achats, name='mes_achats'),
    path('mes-ventes/', views.mes_ventes, name='mes_ventes'),
    path('transaction/<int:transaction_id>/confirmer/', views.confirmer_vente, name='confirmer_vente'),
    
    # Authentification
    path('inscription/', views.inscription, name='inscription'),
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    
    # URLs pour la messagerie
    path('conversations/', views.liste_conversations, name='liste_conversations'),
    path('conversation/<int:conversation_id>/', views.detail_conversation, name='detail_conversation'),
    path('conversation/nouvelle/', views.nouvelle_conversation, name='nouvelle_conversation'),
    path('conversation/voiture/<int:voiture_id>/', views.contacter_vendeur, name='contacter_vendeur'),
    
    # URLs pour les notifications
    path('notifications/', views.liste_notifications, name='liste_notifications'),
    path('notification/<int:notification_id>/lire/', views.marquer_notification_lue, name='marquer_notification_lue'),
    path('api/notifications/', views.get_notifications_non_lues, name='api_notifications'),
    
    # Administration
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Test
    path('test/', views.test, name='test'),
]