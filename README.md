# NexaBoard — gestion de projets et tâches

NexaBoard est une application web full-stack conçue comme un véritable outil d'équipe. Elle permet de créer des projets, constituer des équipes, organiser les tâches dans un Kanban, commenter le travail et suivre les indicateurs opérationnels depuis un tableau de bord.

## Stack

- **Frontend :** Vue.js 3, TypeScript, Pinia, Vue Router, Tailwind CSS 4, Chart.js et vuedraggable.
- **Backend :** Python, Django 5.2 LTS, Django REST Framework, SimpleJWT et drf-spectacular.
- **Données :** PostgreSQL 17 en production Docker ; SQLite peut être activé pour les tests rapides.
- **Infrastructure :** Docker Compose, Nginx, Gunicorn et GitHub Actions.
- **Qualité :** tests Django/DRF, Vitest, contrôle TypeScript, Swagger/OpenAPI et collection Postman.

## Fonctionnalités

### Authentification et rôles

- inscription, connexion et déconnexion ;
- access token JWT de courte durée conservé en mémoire ;
- refresh token dans un cookie `HttpOnly`, rotation et liste noire après usage ;
- réinitialisation du mot de passe par e-mail ;
- profil utilisateur ;
- rôles `ADMIN`, `MANAGER` et `MEMBER` ;
- administration des rôles depuis l'interface pour les administrateurs.

### Projets

- création, consultation, modification et suppression ;
- manager, membres, statut, couleur et calendrier ;
- permissions par projet ;
- progression calculée à partir des tâches terminées ;
- compteur de tâches par statut ;
- journal d'activité ;
- recherche et filtres.

### Tâches et collaboration

- Kanban `À faire`, `En cours`, `Terminées` ;
- glisser-déposer entre colonnes et réorganisation ;
- titre, description, priorité, statut, échéance et assignation ;
- commentaires contextualisés ;
- détection visuelle des retards ;
- historique des créations, modifications et déplacements.

### Dashboard

- nombre de projets ;
- tâches terminées, en cours et en retard ;
- taux global de réalisation ;
- graphique de répartition des tâches ;
- progression des projets ;
- prochaines échéances ;
- activité récente.

## Architecture

```text
Navigateur
   │
   ▼
Nginx ────────────── Vue 3 / TypeScript / Pinia
   │ /api
   ▼
Gunicorn ─────────── Django REST Framework
   │
   ▼
PostgreSQL
```

Le dépôt est organisé ainsi :

```text
nexaboard-project-management/
├── frontend/                 # SPA Vue 3
│   ├── src/api/              # Client HTTP et services REST
│   ├── src/components/       # UI, dashboard, projets et Kanban
│   ├── src/stores/           # Stores Pinia
│   ├── src/views/            # Écrans applicatifs
│   └── Dockerfile
├── backend/                  # API Django
│   ├── apps/accounts/        # Utilisateurs, JWT, profil, reset
│   ├── apps/workspace/       # Projets, tâches, commentaires, activité
│   ├── apps/dashboard/       # Indicateurs consolidés
│   ├── config/               # Paramètres et routes
│   └── Dockerfile
├── docs/                     # Architecture, sécurité, API et Postman
├── docker-compose.yml
└── .env.example
```

## Démarrage avec Docker

Pré-requis : Docker avec Docker Compose.

```bash
cp .env.example .env
docker compose up --build
```

Services :

- application : `http://localhost:8080` ;
- API : `http://localhost:8000/api` ;
- Swagger : `http://localhost:8000/api/docs/` ;
- schéma OpenAPI : `http://localhost:8000/api/schema/` ;
- Django Admin : `http://localhost:8000/admin/` ;
- santé : `http://localhost:8000/api/health/`.

### Comptes de démonstration

Les données sont créées automatiquement lorsque `SEED_DEMO=true`.

| Rôle | E-mail | Mot de passe |
|---|---|---|
| Administrateur | `admin@nexaboard.local` | `Admin123!` |
| Manager | `manager@nexaboard.local` | `Manager123!` |
| Membre | `member@nexaboard.local` | `Member123!` |
| Membre | `karim@nexaboard.local` | `Member123!` |
| Membre | `thomas@nexaboard.local` | `Member123!` |

Le projet de démonstration **Site e-commerce** contient une équipe, des tâches dans les trois colonnes et des commentaires.

## Développement local sans Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
export USE_SQLITE=true
export DJANGO_SECRET_KEY=local-development-secret
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Frontend

Dans un autre terminal :

```bash
cd frontend
npm install
npm run dev
```

Vite redirige automatiquement `/api` vers `http://localhost:8000`.

## Tests

Avec Docker :

```bash
make test
```

Ou séparément :

```bash
# Backend
cd backend
USE_SQLITE=true DJANGO_SECRET_KEY=test python manage.py test
python manage.py check
python manage.py makemigrations --check

# Frontend
cd frontend
npm install
npm test
npm run build
```

La CI GitHub exécute les tests, le contrôle des migrations et le build TypeScript/Vite.

## Postman

Importer :

```text
docs/postman/NexaBoard.postman_collection.json
docs/postman/NexaBoard.local.postman_environment.json
```

La requête de connexion enregistre automatiquement l'access token dans la variable `access`. Postman conserve le cookie de refresh dans son cookie jar.

## Réinitialisation du mot de passe

Par défaut, Django utilise le backend e-mail console : le lien apparaît dans les logs du conteneur backend.

```bash
docker compose logs -f backend
```

En production, configurez un backend SMTP et conservez `RETURN_RESET_TOKEN=false`.

## Mise en production

Avant une exposition publique :

1. remplacez toutes les valeurs de démonstration dans `.env` ;
2. utilisez un secret Django long et aléatoire ;
3. activez HTTPS et `REFRESH_COOKIE_SECURE=true` ;
4. restreignez `DJANGO_ALLOWED_HOSTS`, CORS et CSRF aux domaines réels ;
5. désactivez `SEED_DEMO` et `DJANGO_DEBUG` ;
6. configurez SMTP, sauvegardes PostgreSQL, supervision et rotation des journaux ;
7. exécutez les tests et le contrôle de déploiement Django :

```bash
python manage.py check --deploy
```

Consultez `docs/SECURITY.md` et `docs/ARCHITECTURE.md` pour les détails.
