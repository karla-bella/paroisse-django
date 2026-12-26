# Application paroissiale — Python / Django

Cette version est un vrai projet Python que tu peux ouvrir et modifier dans VS Code. Elle utilise Django pour les pages et les comptes, et SQLite au démarrage pour que tu puisses commencer sans créer une base de données en ligne.

## Ce que l’application contient

- inscription des membres avec prénom, nom, courriel, téléphone et mot de passe ;
- espace membre avec communiqués, programme, méditation du jour et profil ;
- espace administrateur avec le répertoire, le nombre de membres, les communiqués, le programme et le suivi des présences ;
- création des communiqués, activités, méditations et présences ;
- QR imprimable qui ouvre le formulaire d’inscription ;
- panneau Django pour modifier ou supprimer les données ;
- page d’accueil publique de la paroisse Saint-Jean/Kamalondo ;
- rubriques : messes, communiqués, espace des jeunes, historique, liturgie, sacrements et galerie ;
- contenus de ces rubriques modifiables par l’administration.

Dans l’espace administrateur, **Gérer les rubriques** permet d’ajouter, rechercher, filtrer, modifier, publier/dépublier et supprimer les contenus des pages. Une photo peut être téléversée pour chaque contenu de galerie. Les mots de passe créés ou modifiés par le formulaire doivent contenir au moins 8 caractères.

En local, les photos téléversées sont enregistrées dans `media/`. Sur un hébergeur, configure un stockage persistant pour les fichiers envoyés par les utilisateurs avant de t’en servir comme galerie de production ; le disque local temporaire d’un service web peut être réinitialisé lors d’un redéploiement.

Les classes Python (`ParishUser`, `Announcement`, `ParishEvent`, `DailyMeditation`, `Attendance`) représentent les données. Les vues utilisent les classes de vues de Django. Les requêtes regroupées sont dans `community/services.py`.

## Ouvrir et lancer le projet dans VS Code sur Windows

### 1. Installer Python

Installe [Python 3.12 ou plus récent](https://www.python.org/downloads/). Pendant l’installation, coche **Add Python to PATH**. Django 6 demande Python 3.12 ou plus récent.

### 2. Ouvrir le bon dossier

Dans VS Code, choisis **File → Open Folder…**, puis ouvre le dossier `paroisse-django` téléchargé depuis ce projet. Ouvre ensuite **Terminal → New Terminal**.

### 3. Installer Django et préparer la base locale

Colle ces commandes dans le terminal PowerShell de VS Code :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
```

Si PowerShell bloque l’activation de l’environnement, exécute d’abord cette commande dans ce terminal, puis réessaie l’activation :

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

### 4. Créer ton compte administrateur et lancer le site

```powershell
python manage.py createsuperuser
python manage.py runserver
```

La commande te demande ton adresse courriel et un mot de passe. Ce compte obtient les droits administrateur. Garde le terminal ouvert, puis visite [http://127.0.0.1:8000](http://127.0.0.1:8000).

Tu peux ensuite inscrire un membre sur `/inscription/`. Le compte administrateur accède à `/administration/` et le QR imprimable se trouve sur `/administration/qr/`. Les outils avancés de Django sont sur `/django-admin/`.

Après une mise à jour du code qui ajoute une migration, lance `python manage.py migrate` dans le terminal avant de relancer le site.

## Réglages du projet

Le fichier `.env` contient les réglages locaux. Le site démarre avec SQLite; les données sont enregistrées dans `db.sqlite3` à côté de `manage.py`. La migration de la base est déjà incluse.

Pour le vrai site, modifie `TIME_ZONE` dans `.env` selon le fuseau de la paroisse. Exemples : `Africa/Kinshasa`, `Africa/Dakar`, `Europe/Paris`. Renseigne aussi `PUBLIC_SITE_URL` avec le domaine public afin que le QR ouvre le vrai site. Configure `EMAIL_HOST` et les autres paramètres SMTP pour envoyer les courriels depuis l’adresse de la paroisse.

## Déploiement sur Vercel

Vercel détecte directement Django à partir de `manage.py` et de `config.wsgi`. Les fichiers statiques sont collectés et servis par le CDN Vercel. Aucun serveur Waitress ni fichier de routage Vercel spécial n’est nécessaire.

Le site doit utiliser une base PostgreSQL persistante. Dans Vercel, configure les variables `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `PUBLIC_SITE_URL`, `TIME_ZONE` et les paramètres SMTP. Vercel ajoute automatiquement le domaine `.vercel.app` aux hôtes et origines CSRF autorisés. Le démarrage échoue volontairement si Vercel n’a pas reçu `DATABASE_URL`, pour éviter d’enregistrer les données dans un SQLite temporaire.

Pour synchroniser avec les données actuelles, réutilise la base Render uniquement si elle est PostgreSQL et accepte les connexions externes. Sinon, exporte les données de Render puis importe-les dans une base PostgreSQL durable avant de basculer le domaine. Ne supprime pas la base Render avant d’avoir vérifié les comptes, les contenus, les connexions et les images sur Vercel.

Les images téléversées dans `media/` ont besoin d’un stockage d’objets durable distinct. Le disque local des fonctions Vercel ne doit pas servir de stockage permanent pour les photos.

## Organisation des fichiers

```text
paroisse-django/
  manage.py                 commandes Django
  config/                   réglages et routes générales
  community/                modèles, formulaires, vues et services
    migrations/             création des tables
  templates/                pages HTML
  static/css/app.css        apparence mobile et ordinateur
  requirements.txt          dépendances Python
  .env.example              exemple de réglages locaux
```

## Contrôles utiles

```powershell
python manage.py check
python manage.py check --deploy
```

Le second contrôle signale les réglages de sécurité qui restent à adapter avant la mise en ligne.
