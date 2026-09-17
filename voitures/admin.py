from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Marque, Modele, Voiture, ImageVoiture, Favori, 
    Avis, Transaction, Conversation, Message, Notification
)

@admin.register(Marque)
class MarqueAdmin(admin.ModelAdmin):
    list_display = ['nom', 'pays', 'date_creation', 'nombre_modeles', 'nombre_voitures']
    list_filter = ['pays']
    search_fields = ['nom', 'pays', 'description']
    prepopulated_fields = {'nom': ('nom',)}
    fieldsets = (
        ('Informations générales', {
            'fields': ('nom', 'pays', 'logo', 'date_creation')
        }),
        ('Description', {
            'fields': ('description',),
            'classes': ('collapse',)
        }),
    )
    
    def nombre_modeles(self, obj):
        return obj.modeles.count()
    nombre_modeles.short_description = 'Modèles'
    
    def nombre_voitures(self, obj):
        return Voiture.objects.filter(modele__marque=obj).count()
    nombre_voitures.short_description = 'Voitures'

@admin.register(Modele)
class ModeleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'marque', 'annee_lancement', 'type_carburant', 'transmission', 'puissance', 'nombre_voitures']
    list_filter = ['marque', 'type_carburant', 'transmission', 'annee_lancement']
    search_fields = ['nom', 'marque__nom', 'description']
    autocomplete_fields = ['marque']
    
    def nombre_voitures(self, obj):
        return obj.voitures.count()
    nombre_voitures.short_description = 'Voitures'

class ImageVoitureInline(admin.TabularInline):
    model = ImageVoiture
    extra = 1
    fields = ['image', 'description', 'ordre']

@admin.register(Voiture)
class VoitureAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'vendeur', 'prix', 'kilometrage', 'annee', 'etat', 'est_vendue', 'vue', 'date_ajout']
    list_filter = ['etat', 'est_vendue', 'modele__marque', 'annee', 'couleur']
    search_fields = ['modele__marque__nom', 'modele__nom', 'description', 'vendeur__username']
    list_editable = ['est_vendue']
    readonly_fields = ['date_ajout', 'date_modification', 'vue', 'apercu_image']
    autocomplete_fields = ['modele', 'vendeur']
    inlines = [ImageVoitureInline]
    fieldsets = (
        ('Informations principales', {
            'fields': ('modele', 'vendeur', 'prix', 'kilometrage', 'annee', 'couleur', 'etat')
        }),
        ('Description et image', {
            'fields': ('description', 'image_principale', 'apercu_image')
        }),
        ('Statistiques', {
            'fields': ('vue', 'est_vendue', 'date_ajout', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    def apercu_image(self, obj):
        if obj.image_principale:
            return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.image_principale.url)
        return "Pas d'image"
    apercu_image.short_description = 'Aperçu'

@admin.register(ImageVoiture)
class ImageVoitureAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'voiture', 'ordre', 'apercu_image']
    list_filter = ['voiture__modele__marque']
    search_fields = ['voiture__modele__nom', 'description']
    autocomplete_fields = ['voiture']
    
    def apercu_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 50px; max-width: 50px;" />', obj.image.url)
        return "Pas d'image"
    apercu_image.short_description = 'Aperçu'

@admin.register(Favori)
class FavoriAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'voiture', 'date_ajout']
    list_filter = ['date_ajout']
    search_fields = ['utilisateur__username', 'voiture__modele__nom']
    autocomplete_fields = ['utilisateur', 'voiture']

@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'voiture', 'note', 'approuve', 'date_publication']
    list_filter = ['note', 'approuve', 'date_publication']
    search_fields = ['utilisateur__username', 'voiture__modele__nom', 'commentaire']
    list_editable = ['approuve']
    autocomplete_fields = ['utilisateur', 'voiture']
    actions = ['approuver_avis', 'desapprouver_avis']
    
    def approuver_avis(self, request, queryset):
        queryset.update(approuve=True)
    approuver_avis.short_description = "Approuver les avis sélectionnés"
    
    def desapprouver_avis(self, request, queryset):
        queryset.update(approuve=False)
    desapprouver_avis.short_description = "Désapprouver les avis sélectionnés"

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'voiture', 'acheteur', 'vendeur', 'prix_final', 'statut', 'date_transaction']
    list_filter = ['statut', 'date_transaction']
    search_fields = ['voiture__modele__nom', 'acheteur__username', 'vendeur__username', 'notes']
    autocomplete_fields = ['voiture', 'acheteur', 'vendeur']
    readonly_fields = ['date_transaction', 'date_mise_a_jour']
    list_editable = ['statut']
    fieldsets = (
        ('Informations transaction', {
            'fields': ('voiture', 'acheteur', 'vendeur', 'prix_final', 'statut')
        }),
        ('Détails', {
            'fields': ('notes', 'date_transaction', 'date_mise_a_jour')
        }),
    )

# ========== NOUVEAUX ADMIN POUR LA MESSAGERIE ==========

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'date_creation', 'date_dernier_message', 'voiture_liee', 'nombre_participants', 'nombre_messages']
    list_filter = ['date_creation', 'date_dernier_message']
    search_fields = ['participants__username']
    filter_horizontal = ['participants']
    autocomplete_fields = ['voiture']
    
    def voiture_liee(self, obj):
        if obj.voiture:
            return str(obj.voiture)
        return "Générale"
    voiture_liee.short_description = 'Voiture concernée'
    
    def nombre_participants(self, obj):
        return obj.participants.count()
    nombre_participants.short_description = 'Participants'
    
    def nombre_messages(self, obj):
        return obj.messages.count()
    nombre_messages.short_description = 'Messages'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'expediteur', 'destinataire', 'extrait_contenu', 'date_envoi', 'lu', 'date_lecture']
    list_filter = ['lu', 'date_envoi', 'date_lecture']
    search_fields = ['expediteur__username', 'destinataire__username', 'contenu']
    autocomplete_fields = ['expediteur', 'destinataire', 'conversation']
    readonly_fields = ['date_envoi', 'date_lecture']
    list_editable = ['lu']
    
    def extrait_contenu(self, obj):
        if len(obj.contenu) > 50:
            return obj.contenu[:50] + '...'
        return obj.contenu
    extrait_contenu.short_description = 'Message'
    
    actions = ['marquer_comme_lu', 'marquer_comme_non_lu']
    
    def marquer_comme_lu(self, request, queryset):
        for message in queryset:
            message.marquer_comme_lu()
    marquer_comme_lu.short_description = "Marquer comme lu"
    
    def marquer_comme_non_lu(self, request, queryset):
        queryset.update(lu=False, date_lecture=None)
    marquer_comme_non_lu.short_description = "Marquer comme non lu"

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'utilisateur', 'type', 'titre_court', 'lu', 'date_creation', 'date_lecture']
    list_filter = ['type', 'lu', 'date_creation']
    search_fields = ['utilisateur__username', 'titre', 'message']
    autocomplete_fields = ['utilisateur']
    readonly_fields = ['date_creation', 'date_lecture']
    list_editable = ['lu']
    
    def titre_court(self, obj):
        if len(obj.titre) > 30:
            return obj.titre[:30] + '...'
        return obj.titre
    titre_court.short_description = 'Titre'
    
    actions = ['marquer_comme_lue', 'marquer_comme_non_lue']
    
    def marquer_comme_lue(self, request, queryset):
        for notification in queryset:
            notification.marquer_comme_lu()
    marquer_comme_lue.short_description = "Marquer comme lue"
    
    def marquer_comme_non_lue(self, request, queryset):
        queryset.update(lu=False, date_lecture=None)
    marquer_comme_non_lue.short_description = "Marquer comme non lue"