# Guide de l'API

Base locale : `http://localhost:8000/api`

Toutes les routes privées utilisent :

```http
Authorization: Bearer <access-token>
```

Le refresh token est envoyé automatiquement dans un cookie HTTP-only sur les routes `/api/auth/`.

## Authentification

| Méthode | Route | Description |
|---|---|---|
| POST | `/auth/register/` | Inscription et ouverture de session |
| POST | `/auth/login/` | Connexion |
| POST | `/auth/refresh/` | Rotation du refresh token |
| POST | `/auth/logout/` | Révocation et suppression du cookie |
| GET/PATCH | `/auth/me/` | Profil connecté |
| POST | `/auth/password-reset/` | Demande de réinitialisation |
| POST | `/auth/password-reset/confirm/` | Nouveau mot de passe |

## Projets

| Méthode | Route | Description |
|---|---|---|
| GET/POST | `/projects/` | Liste ou création |
| GET/PATCH/DELETE | `/projects/{id}/` | Détail, modification, suppression |
| GET | `/projects/{id}/members/` | Membres et rôles projet |
| POST | `/projects/{id}/members/add/` | Ajout ou promotion d'un membre |
| POST | `/projects/{id}/members/remove/` | Retrait d'un membre |
| GET | `/projects/{id}/activity/` | Activité récente |

Filtres : `status`, `manager`, `search`, `ordering`, `page`, `page_size`.

## Tâches et commentaires

| Méthode | Route | Description |
|---|---|---|
| GET/POST | `/tasks/` | Liste ou création |
| GET/PATCH/DELETE | `/tasks/{id}/` | Détail, modification, suppression |
| POST | `/tasks/{id}/move/` | Changement atomique de colonne/position |
| GET/POST | `/tasks/{id}/comments/` | Liste ou ajout d'un commentaire |
| GET/PATCH/DELETE | `/comments/{id}/` | Gestion d'un commentaire existant |

Filtres : `project`, `status`, `priority`, `assigned_to`, `search`, `ordering`.

Exemple de déplacement :

```json
{
  "status": "IN_PROGRESS",
  "position": 0
}
```

## Dashboard et utilisateurs

| Méthode | Route | Description |
|---|---|---|
| GET | `/dashboard/` | KPIs, graphique, échéances et activité |
| GET | `/users/` | Annuaire et recherche |
| PATCH | `/users/{id}/` | Modification du rôle par un administrateur |

La documentation interactive complète est disponible sur `/api/docs/`.
