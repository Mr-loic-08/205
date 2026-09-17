from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import Voiture, Avis, Conversation, Message
import re

# ==================== FORMULAIRES D'AUTHENTIFICATION ====================

class InscriptionForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30,
        required=True,
        label='Prénom',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre prénom'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        label='Nom',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom'})
    )
    email = forms.EmailField(
        required=True,
        label='Adresse email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'exemple@email.com'})
    )
    conditions = forms.BooleanField(
        required=True,
        label="J'accepte les conditions générales",
        error_messages={'required': 'Vous devez accepter les conditions générales'}
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Choisissez un pseudo'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Créez un mot de passe sécurisé'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmez votre mot de passe'})
        
        # Personnaliser les labels
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['password1'].label = "Mot de passe"
        self.fields['password2'].label = "Confirmation du mot de passe"
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Cet email est déjà utilisé.")
        return email
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError("Ce nom d'utilisateur est déjà pris.")
        
        # Vérifier que le username ne contient que des caractères valides
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValidationError("Le nom d'utilisateur ne peut contenir que des lettres, chiffres et underscores.")
        
        return username
    
    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        
        # Vérifications supplémentaires
        if len(password) < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        
        if password.isdigit():
            raise ValidationError("Le mot de passe ne peut pas être entièrement numérique.")
        
        # Vérifier les mots de passe courants
        common_passwords = ['password', '12345678', 'qwertyui', 'azertyui', 'motdepasse']
        if password.lower() in common_passwords:
            raise ValidationError("Ce mot de passe est trop commun.")
        
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            self.add_error('password2', "Les mots de passe ne correspondent pas.")
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        
        if commit:
            user.save()
        
        return user

# ==================== FORMULAIRES DES VOITURES ====================

class VoitureForm(forms.ModelForm):
    class Meta:
        model = Voiture
        fields = ['modele', 'prix', 'kilometrage', 'annee', 'couleur', 'etat', 'description', 'image_principale']
        widgets = {
            'modele': forms.Select(attrs={'class': 'form-control'}),
            'prix': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Prix en FCFA'}),
            'kilometrage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Kilométrage'}),
            'annee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Année'}),
            'couleur': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Couleur'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description détaillée'}),
            'image_principale': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'modele': 'Modèle',
            'prix': 'Prix (FCFA)',
            'kilometrage': 'Kilométrage',
            'annee': 'Année',
            'couleur': 'Couleur',
            'etat': 'État',
            'description': 'Description',
            'image_principale': 'Image principale',
        }
    
    def clean_prix(self):
        prix = self.cleaned_data.get('prix')
        if prix and prix <= 0:
            raise ValidationError("Le prix doit être supérieur à 0.")
        return prix
    
    def clean_kilometrage(self):
        kilometrage = self.cleaned_data.get('kilometrage')
        if kilometrage and kilometrage < 0:
            raise ValidationError("Le kilométrage ne peut pas être négatif.")
        return kilometrage
    
    def clean_annee(self):
        annee = self.cleaned_data.get('annee')
        current_year = 2026  # À remplacer par date actuelle si besoin
        if annee and (annee < 1900 or annee > current_year + 1):
            raise ValidationError(f"L'année doit être comprise entre 1900 et {current_year + 1}.")
        return annee

# ==================== FORMULAIRES DES AVIS ====================

class AvisForm(forms.ModelForm):
    class Meta:
        model = Avis
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.Select(attrs={'class': 'form-control'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Votre commentaire'}),
        }
        labels = {
            'note': 'Note',
            'commentaire': 'Commentaire',
        }
    
    def clean_note(self):
        note = self.cleaned_data.get('note')
        if note and (note < 1 or note > 5):
            raise ValidationError("La note doit être comprise entre 1 et 5.")
        return note

# ==================== FORMULAIRES DE MESSAGERIE ====================

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3, 
                'placeholder': 'Votre message...',
                'required': True
            }),
        }
        labels = {
            'contenu': 'Message',
        }

class NouvelleConversationForm(forms.Form):
    destinataire = forms.ModelChoiceField(
        queryset=User.objects.none(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Destinataire"
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Votre message...'}),
        label="Message"
    )
    
    def __init__(self, *args, **kwargs):
        utilisateur = kwargs.pop('utilisateur', None)
        super().__init__(*args, **kwargs)
        if utilisateur:
            self.fields['destinataire'].queryset = User.objects.exclude(id=utilisateur.id)

class ReponseMessageForm(forms.Form):
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Votre réponse...'}),
        label=""
    )