# Architecture de NexaBoard

## Principes

L'application sépare clairement l'interface, l'API et la persistance. La SPA Vue ne contient aucune règle d'autorisation critique : chaque règle est également appliquée par Django REST Framework.

## Frontend

- `src/api/client.ts` centralise Axios, l'access token en mémoire et le renouvellement automatique.
- `src/api/index.ts` expose des services typés par domaine.
- Pinia sépare les sessions, projets, tâches, indicateurs et notifications.
- Vue Router protège les routes privées et les routes réservées aux visiteurs.
- Les composants Kanban manipulent une copie locale ordonnée, puis appellent l'action atomique `/tasks/{id}/move/`.
- Nginx sert les fichiers statiques et reverse-proxy `/api/` vers Django.

## Backend

### `accounts`

Le modèle utilisateur étend `AbstractUser`, utilise l'e-mail comme identifiant et ajoute un rôle métier. Les endpoints personnalisés créent des paires JWT, placent le refresh token dans un cookie HTTP-only et ne renvoient que l'access token au navigateur.

### `workspace`

- `Project` représente le projet et calcule sa progression.
- `ProjectMembership` matérialise l'appartenance et le rôle au niveau du projet.
- `Task` stocke le statut, la priorité et la position Kanban.
- `Comment` porte les conversations liées à une tâche.
- `Activity` maintient un journal fonctionnel léger.

Les querysets sont filtrés selon les projets accessibles. Les permissions objet distinguent lecture, gestion du projet, édition des tâches et propriété des commentaires.

### `dashboard`

Le dashboard agrège uniquement les projets visibles par l'utilisateur connecté. Les données sont renvoyées dans une réponse conçue pour les cartes et graphiques du frontend.

## Déplacement Kanban

Le déplacement s'exécute dans une transaction :

1. verrouillage des tâches de la colonne cible ;
2. retrait de la tâche déplacée ;
3. insertion à la position demandée ;
4. normalisation des positions ;
5. normalisation de l'ancienne colonne si le statut change ;
6. écriture d'une activité.

## Évolutions possibles

La structure permet d'ajouter des espaces de travail multi-organisations, pièces jointes S3, notifications WebSocket, calendrier, export CSV, audit avancé ou recherche PostgreSQL sans réécrire les domaines existants.
