import os
import sys
import django
import random
from datetime import date, timedelta

# Configuration de Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from voitures.models import Marque, Modele, Voiture, ImageVoiture
from django.contrib.auth.models import User
from django.core.files import File
from io import BytesIO

# Essayer d'importer requests, l'installer si nécessaire
try:
    import requests
except ImportError:
    print("📦 Installation du module 'requests'...")
    os.system('pip install requests')
    import requests

# URLs d'images de voitures (libres de droits - Pexels)
IMAGE_URLS = [
    'https://images.pexels.com/photos/170811/pexels-photo-170811.jpeg',
    'https://images.pexels.com/photos/337909/pexels-photo-337909.jpeg',
    'https://images.pexels.com/photos/210019/pexels-photo-210019.jpeg',
    'https://images.pexels.com/photos/2365572/pexels-photo-2365572.jpeg',
    'https://images.pexels.com/photos/116675/pexels-photo-116675.jpeg',
    'https://images.pexels.com/photos/909907/pexels-photo-909907.jpeg',
    'https://images.pexels.com/photos/112460/pexels-photo-112460.jpeg',
    'https://images.pexels.com/photos/919073/pexels-photo-919073.jpeg',
    'https://images.pexels.com/photos/3802508/pexels-photo-3802508.jpeg',
    'https://images.pexels.com/photos/3836423/pexels-photo-3836423.jpeg',
    'https://images.pexels.com/photos/3836424/pexels-photo-3836424.jpeg',
    'https://images.pexels.com/photos/3836425/pexels-photo-3836425.jpeg',
    'https://images.pexels.com/photos/3836426/pexels-photo-3836426.jpeg',
    'https://images.pexels.com/photos/3836427/pexels-photo-3836427.jpeg',
    'https://images.pexels.com/photos/3836428/pexels-photo-3836428.jpeg',
]

def download_image(url):
    """Télécharge une image depuis une URL"""
    try:
        response = requests.get(url, timeout=10, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        if response.status_code == 200:
            return BytesIO(response.content)
    except Exception as e:
        print(f"⚠️ Erreur téléchargement {url}: {e}")
    return None

def creer_marques():
    """Crée les marques de voitures"""
    marques_data = [
        {'nom': 'Renault', 'pays': 'France', 'date_creation': date(1899, 2, 25)},
        {'nom': 'Peugeot', 'pays': 'France', 'date_creation': date(1810, 9, 26)},
        {'nom': 'Citroën', 'pays': 'France', 'date_creation': date(1919, 6, 4)},
        {'nom': 'Volkswagen', 'pays': 'Allemagne', 'date_creation': date(1937, 5, 28)},
        {'nom': 'BMW', 'pays': 'Allemagne', 'date_creation': date(1916, 3, 7)},
        {'nom': 'Mercedes-Benz', 'pays': 'Allemagne', 'date_creation': date(1926, 6, 28)},
        {'nom': 'Audi', 'pays': 'Allemagne', 'date_creation': date(1909, 7, 16)},
        {'nom': 'Toyota', 'pays': 'Japon', 'date_creation': date(1937, 8, 28)},
        {'nom': 'Honda', 'pays': 'Japon', 'date_creation': date(1948, 9, 24)},
        {'nom': 'Nissan', 'pays': 'Japon', 'date_creation': date(1933, 12, 26)},
        {'nom': 'Ford', 'pays': 'États-Unis', 'date_creation': date(1903, 6, 16)},
        {'nom': 'Chevrolet', 'pays': 'États-Unis', 'date_creation': date(1911, 11, 3)},
        {'nom': 'Fiat', 'pays': 'Italie', 'date_creation': date(1899, 7, 11)},
    ]
    
    marques_crees = 0
    for data in marques_data:
        try:
            marque, created = Marque.objects.get_or_create(
                nom=data['nom'],
                defaults={
                    'pays': data['pays'],
                    'date_creation': data['date_creation'],
                    'description': f"Marque {data['nom']} - {data['pays']}"
                }
            )
            if created:
                marques_crees += 1
                print(f"  ✅ Marque créée: {data['nom']}")
        except Exception as e:
            print(f"  ⚠️ Erreur pour {data['nom']}: {e}")
    
    print(f"✅ {marques_crees} nouvelles marques créées!")
    return marques_crees

def creer_modeles():
    """Crée les modèles de voitures"""
    marques = {m.nom: m for m in Marque.objects.all()}
    
    modeles_data = [
        # Renault
        {'marque': 'Renault', 'nom': 'Clio', 'annee_lancement': 1990, 'type_carburant': 'essence', 'transmission': 'manuelle', 'puissance': 90, 'consommation': 5.2},
        {'marque': 'Renault', 'nom': 'Megane', 'annee_lancement': 1995, 'type_carburant': 'diesel', 'transmission': 'manuelle', 'puissance': 110, 'consommation': 4.5},
        {'marque': 'Renault', 'nom': 'Captur', 'annee_lancement': 2013, 'type_carburant': 'essence', 'transmission': 'automatique', 'puissance': 120, 'consommation': 5.8},
        
        # Peugeot
        {'marque': 'Peugeot', 'nom': '208', 'annee_lancement': 2012, 'type_carburant': 'diesel', 'transmission': 'manuelle', 'puissance': 75, 'consommation': 3.8},
        {'marque': 'Peugeot', 'nom': '308', 'annee_lancement': 2007, 'type_carburant': 'essence', 'transmission': 'manuelle', 'puissance': 130, 'consommation': 5.5},
        {'marque': 'Peugeot', 'nom': '3008', 'annee_lancement': 2009, 'type_carburant': 'hybride', 'transmission': 'automatique', 'puissance': 180, 'consommation': 4.2},
        
        # Citroën
        {'marque': 'Citroën', 'nom': 'C3', 'annee_lancement': 2002, 'type_carburant': 'essence', 'transmission': 'automatique', 'puissance': 82, 'consommation': 5.8},
        {'marque': 'Citroën', 'nom': 'C4', 'annee_lancement': 2004, 'type_carburant': 'diesel', 'transmission': 'manuelle', 'puissance': 110, 'consommation': 4.2},
        
        # Volkswagen
        {'marque': 'Volkswagen', 'nom': 'Golf', 'annee_lancement': 1974, 'type_carburant': 'diesel', 'transmission': 'manuelle', 'puissance': 115, 'consommation': 4.5},
        {'marque': 'Volkswagen', 'nom': 'Polo', 'annee_lancement': 1975, 'type_carburant': 'essence', 'transmission': 'manuelle', 'puissance': 95, 'consommation': 5.0},
        {'marque': 'Volkswagen', 'nom': 'Passat', 'annee_lancement': 1973, 'type_carburant': 'diesel', 'transmission': 'automatique', 'puissance': 150, 'consommation': 4.8},
        
        # BMW
        {'marque': 'BMW', 'nom': 'Serie 1', 'annee_lancement': 2004, 'type_carburant': 'essence', 'transmission': 'automatique', 'puissance': 136, 'consommation': 6.2},
        {'marque': 'BMW', 'nom': 'Serie 3', 'annee_lancement': 1975, 'type_carburant': 'essence', 'transmission': 'automatique', 'puissance': 184, 'consommation': 6.8},
        {'marque': 'BMW', 'nom': 'X3', 'annee_lancement': 2003, 'type_carburant': 'diesel', 'transmission': 'automatique', 'puissance': 190, 'consommation': 5.5},
        
        # Mercedes-Benz
        {'marque': 'Mercedes-Benz', 'nom': 'Classe A', 'annee_lancement': 1997, 'type_carburant': 'essence', 'transmission': 'automatique', 'puissance': 163, 'consommation': 6.5},
        {'marque': 'Mercedes-Benz', 'nom': 'Classe C', 'annee_lancement': 1993, 'type_carburant': 'diesel', 'transmission': 'automatique', 'puissance': 170, 'consommation': 5.2},
        {'marque': 'Mercedes-Benz', 'nom': 'GLC', 'annee_lancement': 2015, 'type_carburant': 'hybride', 'transmission': 'automatique', 'puissance': 211, 'consommation': 4.8},
        
        # Toyota
        {'marque': 'Toyota', 'nom': 'Yaris', 'annee_lancement': 1999, 'type_carburant': 'hybride', 'transmission': 'automatique', 'puissance': 116, 'consommation': 3.8},
        {'marque': 'Toyota', 'nom': 'Corolla', 'annee_lancement': 1966, 'type_carburant': 'essence', 'transmission': 'manuelle', 'puissance': 132, 'consommation': 5.6},
        {'marque': 'Toyota', 'nom': 'RAV4', 'annee_lancement': 1994, 'type_carburant': 'hybride', 'transmission': 'automatique', 'puissance': 218, 'consommation': 4.5},
        
        # Ford
        {'marque': 'Ford', 'nom': 'Fiesta', 'annee_lancement': 1976, 'type_carburant': 'essence', 'transmission': 'manuelle', 'puissance': 100, 'consommation': 5.4},
        {'marque': 'Ford', 'nom': 'Focus', 'annee_lancement': 1998, 'type_carburant': 'diesel', 'transmission': 'manuelle', 'puissance': 120, 'consommation': 4.2},
        {'marque': 'Ford', 'nom': 'Kuga', 'annee_lancement': 2008, 'type_carburant': 'hybride', 'transmission': 'automatique', 'puissance': 150, 'consommation': 4.9},
    ]
    
    modeles_crees = 0
    modeles_existants = 0
    
    for data in modeles_data:
        marque_nom = data.pop('marque')
        if marque_nom in marques:
            try:
                # Vérifier si le modèle existe déjà
                existe = Modele.objects.filter(
                    marque=marques[marque_nom],
                    nom=data['nom']
                ).exists()
                
                if not existe:
                    modele = Modele.objects.create(
                        marque=marques[marque_nom],
                        **data
                    )
                    modeles_crees += 1
                    print(f"  ✅ Modèle créé: {marque_nom} {data['nom']}")
                else:
                    modeles_existants += 1
                    
            except Exception as e:
                print(f"  ⚠️ Erreur pour {marque_nom} {data['nom']}: {e}")
    
    print(f"✅ {modeles_crees} nouveaux modèles créés ({modeles_existants} existants ignorés)")
    return modeles_crees

def creer_utilisateur_test():
    """Crée un utilisateur de test"""
    users_data = [
        {'username': 'admin', 'email': 'admin@example.com', 'first_name': 'Admin', 'last_name': 'User', 'is_staff': True, 'is_superuser': True},
        {'username': 'vendeur1', 'email': 'vendeur1@example.com', 'first_name': 'Jean', 'last_name': 'Dupont'},
        {'username': 'vendeur2', 'email': 'vendeur2@example.com', 'first_name': 'Marie', 'last_name': 'Martin'},
        {'username': 'testuser', 'email': 'test@example.com', 'first_name': 'Test', 'last_name': 'User'},
    ]
    
    users_crees = 0
    for data in users_data:
        try:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data.get('first_name', ''),
                    'last_name': data.get('last_name', ''),
                    'is_staff': data.get('is_staff', False),
                    'is_superuser': data.get('is_superuser', False)
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                users_crees += 1
                print(f"  ✅ Utilisateur créé: {data['username']}")
            else:
                print(f"  ℹ️ Utilisateur existant: {data['username']}")
                
        except Exception as e:
            print(f"  ⚠️ Erreur pour {data['username']}: {e}")
    
    print(f"✅ {users_crees} nouveaux utilisateurs créés!")
    return User.objects.all()

def ajouter_photos_voiture(voiture, nb_photos=3):
    """Ajoute des photos à une voiture"""
    photos_ajoutees = 0
    urls = random.sample(IMAGE_URLS, min(nb_photos, len(IMAGE_URLS)))
    
    for i, url in enumerate(urls):
        image_data = download_image(url)
        if image_data:
            try:
                file_name = f"voiture_{voiture.id}_{i+1}.jpg"
                
                if i == 0:
                    voiture.image_principale.save(file_name, File(image_data, name=file_name), save=True)
                    photos_ajoutees += 1
                else:
                    ImageVoiture.objects.create(
                        voiture=voiture,
                        image=File(image_data, name=file_name),
                        description=f"Photo {i+1}",
                        ordre=i
                    )
                    photos_ajoutees += 1
                    
            except Exception as e:
                print(f"    ⚠️ Erreur photo {i+1}: {e}")
    
    return photos_ajoutees

def creer_voitures(nombre=30):
    """Crée des voitures avec photos"""
    users = list(User.objects.all())
    modeles = list(Modele.objects.all())
    
    if not users or not modeles:
        print("❌ Pas d'utilisateurs ou de modèles disponibles!")
        return 0
    
    couleurs = ['blanc', 'noir', 'gris', 'rouge', 'bleu', 'vert', 'jaune', 'argent']
    etats = ['neuf', 'occasion', 'reconditionne']
    transmissions = ['manuelle', 'automatique', 'semi-auto']
    
    descriptions = [
        "Superbe véhicule en parfait état, entretien régulier.",
        "Occasion récente, faible kilométrage, garantie 6 mois.",
        "Modèle très recherché, équipements haut de gamme.",
        "Idéale pour la famille, spacieuse et économique.",
        "Économique en carburant, parfaite pour la ville.",
        "SUV confortable, idéal pour les longs trajets.",
    ]
    
    voitures_crees = 0
    total_photos = 0
    
    print(f"\n🚗 Création de {nombre} voitures...")
    
    for i in range(nombre):
        try:
            modele = random.choice(modeles)
            user = random.choice(users)
            annee = random.randint(2018, 2025)
            prix = random.randint(8000, 65000)
            kilometrage = random.randint(0, 150000)
            
            voiture = Voiture.objects.create(
                modele=modele,
                prix=prix,
                kilometrage=kilometrage,
                annee=annee,
                couleur=random.choice(couleurs),
                etat=random.choice(etats),
                transmission=random.choice(transmissions),
                description=random.choice(descriptions),
                vendeur=user,
                est_vendue=random.choice([True, False, False, False]),
                vue=random.randint(50, 1000)
            )
            
            voitures_crees += 1
            nb_photos = random.randint(3, 5)
            photos = ajouter_photos_voiture(voiture, nb_photos)
            total_photos += photos
            
            if (i + 1) % 5 == 0:
                print(f"  ✅ {i + 1}/{nombre} voitures créées...")
                
        except Exception as e:
            print(f"  ❌ Erreur création voiture {i+1}: {e}")
    
    print(f"✅ {voitures_crees} voitures créées avec {total_photos} photos!")
    return voitures_crees

def creer_voitures_test():
    """Crée des voitures de test avec photos"""
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        print("⚠️ Utilisateur test non trouvé, création...")
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password123',
            first_name='Test',
            last_name='User'
        )
    
    voitures_data = [
        {
            'marque': 'Renault', 'modele': 'Clio',
            'prix': 12500, 'kilometrage': 45000, 'annee': 2020,
            'couleur': 'blanc', 'etat': 'occasion', 'transmission': 'manuelle',
            'description': 'Clio en excellent état, très bien entretenue.',
        },
        {
            'marque': 'Peugeot', 'modele': '208',
            'prix': 18500, 'kilometrage': 15000, 'annee': 2021,
            'couleur': 'gris', 'etat': 'occasion', 'transmission': 'manuelle',
            'description': 'Peugeot 208 presque neuve, garantie constructeur.',
        },
        {
            'marque': 'Volkswagen', 'modele': 'Golf',
            'prix': 22500, 'kilometrage': 35000, 'annee': 2022,
            'couleur': 'bleu', 'etat': 'neuf', 'transmission': 'automatique',
            'description': 'Volkswagen Golf 8, finition haute, toit panoramique.',
        },
        {
            'marque': 'BMW', 'modele': 'Serie 3',
            'prix': 32500, 'kilometrage': 75000, 'annee': 2019,
            'couleur': 'noir', 'etat': 'occasion', 'transmission': 'automatique',
            'description': 'BMW Série 3 full options, intérieur cuir.',
        },
        {
            'marque': 'Mercedes-Benz', 'modele': 'Classe A',
            'prix': 28500, 'kilometrage': 55000, 'annee': 2020,
            'couleur': 'argent', 'etat': 'occasion', 'transmission': 'automatique',
            'description': 'Mercedes Classe A AMG Line, écran large.',
        },
    ]
    
    voitures_crees = 0
    total_photos = 0
    
    for data in voitures_data:
        try:
            modele = Modele.objects.get(
                marque__nom=data.pop('marque'),
                nom=data.pop('modele')
            )
            
            # Vérifier si la voiture existe déjà
            if not Voiture.objects.filter(
                modele=modele,
                prix=data['prix'],
                vendeur=user
            ).exists():
                
                voiture = Voiture.objects.create(
                    modele=modele,
                    vendeur=user,
                    **data
                )
                
                voitures_crees += 1
                photos = ajouter_photos_voiture(voiture, 4)
                total_photos += photos
                print(f"  ✅ Voiture test créée: {voiture}")
            else:
                print(f"  ℹ️ Voiture test existante: {modele}")
            
        except Modele.DoesNotExist:
            print(f"  ⚠️ Modèle non trouvé: {data.get('marque')} {data.get('modele')}")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
    
    print(f"✅ {voitures_crees} voitures de test créées avec {total_photos} photos!")
    return voitures_crees

def afficher_statistiques():
    """Affiche les statistiques finales"""
    print("\n" + "="*50)
    print("📊 STATISTIQUES FINALES")
    print("="*50)
    print(f"Marques: {Marque.objects.count()}")
    print(f"Modèles: {Modele.objects.count()}")
    print(f"Utilisateurs: {User.objects.count()}")
    print(f"Voitures: {Voiture.objects.count()}")
    print(f"  ├─ En vente: {Voiture.objects.filter(est_vendue=False).count()}")
    print(f"  └─ Vendues: {Voiture.objects.filter(est_vendue=True).count()}")
    print(f"Images: {ImageVoiture.objects.count()}")
    print(f"  ├─ Images principales: {Voiture.objects.exclude(image_principale='').count()}")
    print(f"  └─ Images supplémentaires: {ImageVoiture.objects.count()}")
    print("="*50)

def main():
    """Fonction principale"""
    print("\n" + "="*50)
    print("🚀 INITIALISATION COMPLÈTE DE LA BASE DE DONNÉES")
    print("="*50)
    
    # 1. Créer les marques
    print("\n📌 ÉTAPE 1: Création des marques")
    creer_marques()
    
    # 2. Créer les modèles
    print("\n📌 ÉTAPE 2: Création des modèles")
    creer_modeles()
    
    # 3. Créer les utilisateurs
    print("\n📌 ÉTAPE 3: Création des utilisateurs")
    creer_utilisateur_test()
    
    # 4. Créer les voitures de test
    print("\n📌 ÉTAPE 4: Création des voitures de test")
    creer_voitures_test()
    
    # 5. Demander combien de voitures supplémentaires créer
    print("\n📌 ÉTAPE 5: Création de voitures supplémentaires")
    try:
        nb_supp = input("Combien de voitures supplémentaires voulez-vous créer ? (défaut: 20, 'n' pour ignorer) ").strip()
        if nb_supp.lower() == 'n':
            print("⏸️  Création de voitures ignorée")
        else:
            nb_supp = int(nb_supp) if nb_supp else 20
            if nb_supp > 0:
                creer_voitures(nb_supp)
    except ValueError:
        print("⚠️ Nombre invalide, création de 20 voitures par défaut")
        creer_voitures(20)
    except KeyboardInterrupt:
        print("\n⏸️  Création de voitures annulée")
    
    # 6. Afficher les statistiques
    afficher_statistiques()
    
    print("\n✅ INITIALISATION TERMINÉE AVEC SUCCÈS!")
    print("\n🔑 Identifiants de connexion:")
    print("   Admin:     admin / password123")
    print("   Vendeur 1: vendeur1 / password123")
    print("   Vendeur 2: vendeur2 / password123")
    print("   Test:      testuser / password123")

if __name__ == '__main__':
    main()