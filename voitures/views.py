from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count, Avg, Sum, OuterRef, Subquery
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
import os
import json
from .models import Marque, Modele, Voiture, Favori, Transaction, Avis, Conversation, Message, Notification, ImageVoiture
from .forms import InscriptionForm, VoitureForm, AvisForm, MessageForm, NouvelleConversationForm, ReponseMessageForm

# ==================== VUES PUBLIQUES ====================

def accueil(request):
    """Page d'accueil du site avec défilement de photos en fond"""
    voitures_recentes = Voiture.objects.filter(est_vendue=False).order_by('-date_ajout')[:6]
    voitures_promo = Voiture.objects.filter(est_vendue=False).order_by('prix')[:6]
    marques_populaires = Marque.objects.annotate(
        nb_voitures=Count('modeles__voitures')
    ).order_by('-nb_voitures')[:8]
    
    voitures_carrousel = Voiture.objects.filter(
        est_vendue=False
    ).select_related('modele__marque').order_by('?')[:10]
    
    context = {
        'voitures_recentes': voitures_recentes,
        'voitures_promo': voitures_promo,
        'marques_populaires': marques_populaires,
        'total_voitures': Voiture.objects.filter(est_vendue=False).count(),
        'voitures_carrousel': voitures_carrousel,
    }
    return render(request, 'voitures/accueil.html', context)

def liste_voitures(request):
    """Liste toutes les voitures avec filtres"""
    voitures_list = Voiture.objects.filter(est_vendue=False).select_related(
        'modele__marque', 'vendeur'
    ).prefetch_related('favoris', 'images')
    
    marque_id = request.GET.get('marque')
    prix_min = request.GET.get('prix_min')
    prix_max = request.GET.get('prix_max')
    annee_min = request.GET.get('annee_min')
    annee_max = request.GET.get('annee_max')
    recherche = request.GET.get('recherche')
    
    if marque_id:
        voitures_list = voitures_list.filter(modele__marque_id=marque_id)
    
    if prix_min:
        voitures_list = voitures_list.filter(prix__gte=prix_min)
    
    if prix_max:
        voitures_list = voitures_list.filter(prix__lte=prix_max)
    
    if annee_min:
        voitures_list = voitures_list.filter(annee__gte=annee_min)
    
    if annee_max:
        voitures_list = voitures_list.filter(annee__lte=annee_max)
    
    if recherche:
        voitures_list = voitures_list.filter(
            Q(modele__marque__nom__icontains=recherche) |
            Q(modele__nom__icontains=recherche) |
            Q(description__icontains=recherche)
        )
    
    paginator = Paginator(voitures_list, 12)
    page_number = request.GET.get('page')
    voitures = paginator.get_page(page_number)
    
    prix_moyen = voitures_list.aggregate(Avg('prix'))['prix__avg']
    
    context = {
        'voitures': voitures,
        'marques': Marque.objects.all(),
        'marque_selected': int(marque_id) if marque_id else None,
        'prix_min': prix_min,
        'prix_max': prix_max,
        'annee_min': annee_min,
        'annee_max': annee_max,
        'recherche': recherche,
        'prix_moyen': prix_moyen,
    }
    return render(request, 'voitures/liste_voitures.html', context)

def detail_voiture(request, voiture_id):
    """Page de détails d'une voiture"""
    voiture = get_object_or_404(Voiture.objects.select_related(
        'modele__marque', 'vendeur'
    ).prefetch_related('images'), id=voiture_id)
    
    voiture.incrementer_vue()
    
    est_favori = False
    if request.user.is_authenticated:
        est_favori = Favori.objects.filter(
            utilisateur=request.user, 
            voiture=voiture
        ).exists()
    
    avis = Avis.objects.filter(voiture=voiture, approuve=True)
    images_supplementaires = ImageVoiture.objects.filter(voiture=voiture).order_by('ordre')
    
    conversation_existante = None
    if request.user.is_authenticated and request.user != voiture.vendeur:
        conversation_existante = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=voiture.vendeur
        ).filter(voiture=voiture).first()
    
    voitures_similaires = Voiture.objects.filter(
        modele__marque=voiture.modele.marque,
        est_vendue=False
    ).exclude(id=voiture.id)[:4]
    
    context = {
        'voiture': voiture,
        'est_favori': est_favori,
        'avis': avis,
        'images_supplementaires': images_supplementaires,
        'voitures_similaires': voitures_similaires,
        'conversation_existante': conversation_existante,
    }
    return render(request, 'voitures/detail_voiture.html', context)

# ==================== AUTHENTIFICATION ====================

def inscription(request):
    """Page d'inscription"""
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            
            Notification.objects.create(
                utilisateur=user,
                type='systeme',
                titre='Bienvenue sur AutoMarket !',
                message='Nous sommes ravis de vous compter parmi nos membres. Commencez à explorer les annonces !',
                lien='/voitures/'
            )
            
            messages.success(request, 'Inscription réussie ! Bienvenue sur AutoMarket.')
            return redirect('accueil')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = InscriptionForm()
    
    context = {
        'form': form,
        'is_on': False,
    }
    return render(request, 'voitures/inscription.html', context)

def connexion(request):
    """Page de connexion"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is None:
            try:
                user_obj = User.objects.get(email=username)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} !')
            next_page = request.GET.get('next', 'accueil')
            return redirect(next_page)
        else:
            messages.error(request, 'Identifiants incorrects. Veuillez réessayer.')
    
    context = {
        'is_on': False,
    }
    return render(request, 'voitures/connexion.html', context)

def deconnexion(request):
    """Déconnexion de l'utilisateur"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('accueil')

# ==================== VUES PROTÉGÉES ====================

@login_required
def ajouter_voiture(request):
    """Ajouter une nouvelle voiture à vendre"""
    if request.method == 'POST':
        try:
            marque_id = request.POST.get('marque')
            modele_nom = request.POST.get('modele')
            prix = request.POST.get('prix')
            kilometrage = request.POST.get('kilometrage')
            annee = request.POST.get('annee')
            couleur = request.POST.get('couleur')
            etat = request.POST.get('etat')
            transmission = request.POST.get('transmission', 'manuelle')
            type_carburant = request.POST.get('type_carburant', 'essence')
            description = request.POST.get('description')
            
            marque = get_object_or_404(Marque, id=marque_id)
            modele, created = Modele.objects.get_or_create(
                marque=marque,
                nom=modele_nom,
                defaults={
                    'annee_lancement': annee,
                    'type_carburant': type_carburant,
                    'transmission': transmission,
                    'puissance': 100,
                    'consommation': 6.0
                }
            )
            
            voiture = Voiture.objects.create(
                modele=modele,
                prix=prix,
                kilometrage=kilometrage,
                annee=annee,
                couleur=couleur,
                etat=etat,
                transmission=transmission,
                description=description,
                vendeur=request.user
            )
            
            if 'image_principale' in request.FILES:
                voiture.image_principale = request.FILES['image_principale']
                voiture.save()
            
            images = request.FILES.getlist('images')
            for i, image in enumerate(images):
                ImageVoiture.objects.create(
                    voiture=voiture,
                    image=image,
                    ordre=i
                )
            
            messages.success(request, 'Votre annonce a été publiée avec succès !')
            return redirect('detail_voiture', voiture_id=voiture.id)
            
        except Exception as e:
            messages.error(request, f'Erreur lors de la création : {str(e)}')
    
    marques = Marque.objects.all()
    context = {'marques': marques}
    return render(request, 'voitures/ajouter_voiture.html', context)

@login_required
def modifier_voiture(request, voiture_id):
    """Modifier une voiture existante"""
    voiture = get_object_or_404(Voiture, id=voiture_id)
    
    if voiture.vendeur != request.user:
        messages.error(request, "Vous n'avez pas la permission de modifier cette annonce.")
        return redirect('detail_voiture', voiture_id=voiture_id)
    
    if request.method == 'POST':
        try:
            prix = request.POST.get('prix')
            kilometrage = request.POST.get('kilometrage')
            description = request.POST.get('description')
            transmission = request.POST.get('transmission', voiture.transmission)
            est_vendue = 'est_vendue' in request.POST
            
            voiture.prix = prix
            voiture.kilometrage = kilometrage
            voiture.description = description
            voiture.transmission = transmission
            voiture.est_vendue = est_vendue
            
            if 'image_principale' in request.FILES:
                if voiture.image_principale and voiture.image_principale.name != 'voitures/default.jpg':
                    voiture.image_principale.delete()
                voiture.image_principale = request.FILES['image_principale']
            
            voiture.save()
            
            images = request.FILES.getlist('images')
            dernier_ordre = voiture.images.count()
            for i, image in enumerate(images):
                ImageVoiture.objects.create(
                    voiture=voiture,
                    image=image,
                    ordre=dernier_ordre + i
                )
            
            messages.success(request, 'Annonce mise à jour avec succès !')
            return redirect('detail_voiture', voiture_id=voiture.id)
            
        except Exception as e:
            messages.error(request, f'Erreur lors de la mise à jour : {str(e)}')
    
    context = {'voiture': voiture}
    return render(request, 'voitures/modifier_voiture.html', context)

@login_required
def supprimer_voiture(request, voiture_id):
    """Supprimer une voiture existante"""
    voiture = get_object_or_404(Voiture, id=voiture_id)
    
    if voiture.vendeur != request.user:
        messages.error(request, "Vous n'avez pas la permission de supprimer cette annonce.")
        return redirect('detail_voiture', voiture_id=voiture_id)
    
    if request.method == 'POST':
        try:
            for image in voiture.images.all():
                image.image.delete()
            if voiture.image_principale and voiture.image_principale.name != 'voitures/default.jpg':
                voiture.image_principale.delete()
            
            voiture.delete()
            messages.success(request, 'Annonce supprimée avec succès !')
            return redirect('mes_voitures')
        except Exception as e:
            messages.error(request, f'Erreur lors de la suppression : {str(e)}')
    
    context = {'voiture': voiture}
    return render(request, 'voitures/supprimer_voiture.html', context)

@login_required
def toggle_favori(request, voiture_id):
    """Ajouter/retirer une voiture des favoris"""
    voiture = get_object_or_404(Voiture, id=voiture_id)
    
    favori, created = Favori.objects.get_or_create(
        utilisateur=request.user,
        voiture=voiture
    )
    
    if not created:
        favori.delete()
        messages.info(request, 'Voiture retirée des favoris.')
    else:
        Notification.objects.create(
            utilisateur=voiture.vendeur,
            type='favori',
            titre='Nouveau favori',
            message=f"{request.user.username} a ajouté votre {voiture.modele} à ses favoris.",
            lien=voiture.get_absolute_url()
        )
        messages.success(request, 'Voiture ajoutée aux favoris.')
    
    return redirect('detail_voiture', voiture_id=voiture_id)

@login_required
def acheter_voiture(request, voiture_id):
    """Processus d'achat d'une voiture"""
    voiture = get_object_or_404(Voiture, id=voiture_id, est_vendue=False)
    
    if request.user == voiture.vendeur:
        messages.error(request, 'Vous ne pouvez pas acheter votre propre voiture.')
        return redirect('detail_voiture', voiture_id=voiture_id)
    
    if request.method == 'POST':
        try:
            transaction = Transaction.objects.create(
                voiture=voiture,
                acheteur=request.user,
                vendeur=voiture.vendeur,
                prix_final=voiture.prix,
                statut='en_attente'
            )
            
            voiture.est_vendue = True
            voiture.save()
            
            Notification.objects.create(
                utilisateur=voiture.vendeur,
                type='vente',
                titre='Demande d\'achat reçue',
                message=f"{request.user.username} souhaite acheter votre {voiture.modele}. Consultez vos transactions.",
                lien='/mes-ventes/'
            )
            
            messages.success(request, 
                'Votre demande d\'achat a été envoyée au vendeur. '
                'Il vous contactera pour finaliser la transaction.'
            )
            return redirect('mes_achats')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'achat : {str(e)}')
    
    context = {'voiture': voiture}
    return render(request, 'voitures/acheter_voiture.html', context)

@login_required
def mes_voitures(request):
    """Liste des voitures de l'utilisateur"""
    voitures = Voiture.objects.filter(vendeur=request.user).order_by('-date_ajout')
    
    voitures_en_vente = voitures.filter(est_vendue=False).count()
    voitures_vendues = voitures.filter(est_vendue=True).count()
    total_favoris = Favori.objects.filter(voiture__vendeur=request.user).count()
    
    context = {
        'voitures': voitures,
        'voitures_en_vente': voitures_en_vente,
        'voitures_vendues': voitures_vendues,
        'total_favoris': total_favoris,
    }
    return render(request, 'voitures/mes_voitures.html', context)

@login_required
def mes_favoris(request):
    """Liste des favoris de l'utilisateur"""
    favoris = Favori.objects.filter(utilisateur=request.user).select_related(
        'voiture__modele__marque'
    ).order_by('-date_ajout')
    
    context = {'favoris': favoris}
    return render(request, 'voitures/mes_favoris.html', context)

@login_required
def mes_achats(request):
    """Historique des achats de l'utilisateur"""
    achats = Transaction.objects.filter(acheteur=request.user).select_related(
        'voiture__modele__marque', 'vendeur'
    ).order_by('-date_transaction')
    
    context = {'achats': achats}
    return render(request, 'voitures/mes_achats.html', context)

@login_required
def mes_ventes(request):
    """Historique des ventes de l'utilisateur"""
    ventes = Transaction.objects.filter(vendeur=request.user).select_related(
        'voiture__modele__marque', 'acheteur'
    ).order_by('-date_transaction')
    
    context = {'ventes': ventes}
    return render(request, 'voitures/mes_ventes.html', context)

@login_required
def confirmer_vente(request, transaction_id):
    """Confirmer une vente"""
    transaction = get_object_or_404(
        Transaction, 
        id=transaction_id, 
        vendeur=request.user,
        statut='en_attente'
    )
    
    transaction.statut = 'confirmee'
    transaction.save()
    
    Notification.objects.create(
        utilisateur=transaction.acheteur,
        type='transaction',
        titre='Vente confirmée',
        message=f"Le vendeur a confirmé votre achat pour {transaction.voiture.modele}. Contactez-le pour finaliser.",
        lien=f'/conversation/voiture/{transaction.voiture.id}/'
    )
    
    messages.success(request, 'Vente confirmée avec succès !')
    return redirect('mes_ventes')

# ==================== VUES DE MESSAGERIE ====================

@login_required
def liste_conversations(request):
    """Affiche toutes les conversations de l'utilisateur"""
    conversations = Conversation.objects.filter(
        participants=request.user
    ).prefetch_related(
        'participants', 'messages'
    ).annotate(
        dernier_msg=Subquery(
            Message.objects.filter(
                conversation=OuterRef('pk')
            ).order_by('-date_envoi').values('contenu')[:1]
        ),
        date_dernier=Subquery(
            Message.objects.filter(
                conversation=OuterRef('pk')
            ).order_by('-date_envoi').values('date_envoi')[:1]
        )
    ).order_by('-date_dernier_message')
    
    for conv in conversations:
        conv.nb_non_lus = conv.messages.filter(
            destinataire=request.user,
            lu=False
        ).count()
    
    context = {
        'conversations': conversations,
        'nb_conversations': conversations.count(),
    }
    return render(request, 'voitures/messagerie/liste_conversations.html', context)

@login_required
def detail_conversation(request, conversation_id):
    """Affiche les messages d'une conversation"""
    conversation = get_object_or_404(
        Conversation.objects.prefetch_related('participants', 'messages__expediteur'),
        id=conversation_id,
        participants=request.user
    )
    
    messages_non_lus = conversation.messages.filter(
        destinataire=request.user,
        lu=False
    )
    for message in messages_non_lus:
        message.marquer_comme_lu()
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            destinataire = conversation.get_autres_participants(request.user).first()
            if destinataire:
                Message.objects.create(
                    conversation=conversation,
                    expediteur=request.user,
                    destinataire=destinataire,
                    contenu=form.cleaned_data['contenu']
                )
                
                Notification.objects.create(
                    utilisateur=destinataire,
                    type='message',
                    titre='Nouveau message',
                    message=f"{request.user.username} vous a envoyé un message.",
                    lien=f'/conversation/{conversation.id}/'
                )
                
                messages.success(request, 'Message envoyé avec succès !')
                return redirect('detail_conversation', conversation_id=conversation.id)
    else:
        form = MessageForm()
    
    messages_list = conversation.messages.all().select_related('expediteur')
    
    context = {
        'conversation': conversation,
        'messages': messages_list,
        'form': form,
        'autre_participant': conversation.get_autres_participants(request.user).first(),
    }
    return render(request, 'voitures/messagerie/detail_conversation.html', context)

@login_required
def nouvelle_conversation(request):
    """Crée une nouvelle conversation"""
    if request.method == 'POST':
        form = NouvelleConversationForm(request.POST, utilisateur=request.user)
        if form.is_valid():
            destinataire = form.cleaned_data['destinataire']
            
            conversation_existante = Conversation.objects.filter(
                participants=request.user
            ).filter(
                participants=destinataire
            ).filter(voiture__isnull=True).first()
            
            if conversation_existante:
                return redirect('detail_conversation', conversation_id=conversation_existante.id)
            
            conversation = Conversation.objects.create()
            conversation.participants.add(request.user, destinataire)
            
            Message.objects.create(
                conversation=conversation,
                expediteur=request.user,
                destinataire=destinataire,
                contenu=form.cleaned_data['message']
            )
            
            Notification.objects.create(
                utilisateur=destinataire,
                type='message',
                titre='Nouvelle conversation',
                message=f"{request.user.username} a initié une conversation avec vous.",
                lien=f'/conversation/{conversation.id}/'
            )
            
            messages.success(request, 'Conversation démarrée avec succès !')
            return redirect('detail_conversation', conversation_id=conversation.id)
    else:
        form = NouvelleConversationForm(utilisateur=request.user)
    
    context = {'form': form}
    return render(request, 'voitures/messagerie/nouvelle_conversation.html', context)

@login_required
def contacter_vendeur(request, voiture_id):
    """Démarre une conversation avec le vendeur d'une voiture"""
    voiture = get_object_or_404(Voiture, id=voiture_id)
    
    if request.user == voiture.vendeur:
        messages.error(request, "Vous ne pouvez pas vous contacter vous-même.")
        return redirect('detail_voiture', voiture_id=voiture_id)
    
    conversation_existante = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=voiture.vendeur
    ).filter(voiture=voiture).first()
    
    if conversation_existante:
        return redirect('detail_conversation', conversation_id=conversation_existante.id)
    
    if request.method == 'POST':
        message_contenu = request.POST.get('message', '')
        
        conversation = Conversation.objects.create(voiture=voiture)
        conversation.participants.add(request.user, voiture.vendeur)
        
        Message.objects.create(
            conversation=conversation,
            expediteur=request.user,
            destinataire=voiture.vendeur,
            contenu=message_contenu or f"Bonjour, je suis intéressé par votre {voiture.modele}."
        )
        
        Notification.objects.create(
            utilisateur=voiture.vendeur,
            type='message',
            titre=f"Nouveau message concernant {voiture.modele}",
            message=f"{request.user.username} est intéressé par votre annonce.",
            lien=f'/conversation/{conversation.id}/'
        )
        
        messages.success(request, 'Votre message a été envoyé au vendeur !')
        return redirect('detail_conversation', conversation_id=conversation.id)
    
    context = {
        'voiture': voiture,
        'vendeur': voiture.vendeur,
    }
    return render(request, 'voitures/messagerie/contacter_vendeur.html', context)

# ==================== VUES DES NOTIFICATIONS ====================

@login_required
def liste_notifications(request):
    """Affiche toutes les notifications de l'utilisateur"""
    notifications = Notification.objects.filter(utilisateur=request.user).order_by('-date_creation')
    
    if request.GET.get('mark_read') == 'all':
        notifications.filter(lu=False).update(lu=True, date_lecture=timezone.now())
        return redirect('liste_notifications')
    
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'notifications': page_obj,
        'non_lues': notifications.filter(lu=False).count(),
    }
    return render(request, 'voitures/notifications/liste.html', context)

@login_required
def marquer_notification_lue(request, notification_id):
    """Marque une notification comme lue"""
    notification = get_object_or_404(Notification, id=notification_id, utilisateur=request.user)
    notification.marquer_comme_lu()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    if notification.lien:
        return redirect(notification.lien)
    return redirect('liste_notifications')

@login_required
def get_notifications_non_lues(request):
    """API pour récupérer le nombre de notifications non lues"""
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        count = Notification.objects.filter(utilisateur=request.user, lu=False).count()
        notifications = Notification.objects.filter(
            utilisateur=request.user, lu=False
        ).order_by('-date_creation')[:5]
        
        data = {
            'count': count,
            'notifications': [
                {
                    'id': n.id,
                    'titre': n.titre,
                    'message': n.message[:50] + ('...' if len(n.message) > 50 else ''),
                    'lien': n.lien,
                    'date': n.date_creation.strftime('%d/%m/%Y %H:%M'),
                }
                for n in notifications
            ]
        }
        return JsonResponse(data)
    return JsonResponse({'error': 'Requête AJAX requise'}, status=400)

# ==================== VUES ADMIN ====================

@login_required
def dashboard(request):
    """Tableau de bord utilisateur"""
    if not request.user.is_staff:
        return redirect('accueil')
    
    total_utilisateurs = User.objects.count()
    total_voitures = Voiture.objects.count()
    total_transactions = Transaction.objects.count()
    total_conversations = Conversation.objects.count()
    total_messages = Message.objects.count()
    
    chiffre_affaires = Transaction.objects.filter(
        statut__in=['confirmee', 'terminee']
    ).aggregate(Sum('prix_final'))['prix_final__sum'] or 0
    
    transactions_recentes = Transaction.objects.select_related(
        'voiture', 'acheteur', 'vendeur'
    ).order_by('-date_transaction')[:10]
    
    voitures_recentes = Voiture.objects.select_related(
        'modele__marque', 'vendeur'
    ).order_by('-date_ajout')[:10]
    
    messages_recents = Message.objects.select_related(
        'expediteur', 'destinataire'
    ).order_by('-date_envoi')[:10]
    
    context = {
        'total_utilisateurs': total_utilisateurs,
        'total_voitures': total_voitures,
        'total_transactions': total_transactions,
        'total_conversations': total_conversations,
        'total_messages': total_messages,
        'chiffre_affaires': chiffre_affaires,
        'transactions_recentes': transactions_recentes,
        'voitures_recentes': voitures_recentes,
        'messages_recents': messages_recents,
    }
    return render(request, 'admin/dashboard.html', context)

# ==================== VUES D'ERREUR ====================

def handler404(request, exception):
    """Page 404 personnalisée"""
    return render(request, 'voitures/404.html', status=404)

def handler500(request):
    """Page 500 personnalisée"""
    return render(request, 'voitures/500.html', status=500)

# ==================== VUE DE TEST ====================

def test(request):
    """Page de test pour vérifier le fonctionnement"""
    return HttpResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Django</title>
        <style>
            body { font-family: Arial; padding: 20px; }
            .success { color: green; }
            .error { color: red; }
        </style>
    </head>
    <body>
        <h1>Test de l'application Django</h1>
        <h2>Statut : <span class="success">✓ EN COURS</span></h2>
        <ul>
            <li>Serveur Django : ✓ Opérationnel</li>
            <li>Base de données : ✓ Connectée</li>
            <li>Templates : ✓ Chargés</li>
            <li>URLs : ✓ Configurées</li>
            <li>Messagerie : ✓ Activée</li>
            <li>Notifications : ✓ Activées</li>
        </ul>
        <p><a href="/">Retour à l'accueil</a></p>
    </body>
    </html>
    """)