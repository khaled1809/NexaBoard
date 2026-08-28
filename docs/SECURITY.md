# Sécurité

## Authentification

- Les mots de passe utilisent les hasheurs et validateurs Django.
- L'access token JWT expire rapidement et reste uniquement en mémoire dans le navigateur.
- Le refresh token est inaccessible à JavaScript grâce au cookie `HttpOnly`.
- Le refresh token est renouvelé à chaque utilisation et l'ancien est placé en liste noire.
- La déconnexion révoque le refresh token et supprime le cookie.
- `SameSite=Lax` réduit les risques CSRF sur le cookie de session ; HTTPS et `Secure` doivent être activés en production.

## Autorisations

- Un utilisateur ne reçoit que les projets auxquels il appartient.
- Seuls l'administrateur ou le manager courant peuvent modifier la configuration d'un projet.
- Les membres du projet peuvent travailler sur ses tâches.
- La suppression d'une tâche est limitée au manager, à l'administrateur ou au créateur de la tâche.
- Un commentaire ne peut être modifié ou supprimé que par son auteur ou un administrateur.
- Le frontend masque certaines actions, mais l'API reste la source de vérité.

## Réinitialisation du mot de passe

La réponse ne révèle jamais si une adresse existe. Le token utilise le générateur Django, lié à l'état du mot de passe et soumis à expiration. `RETURN_RESET_TOKEN` ne doit jamais être activé en production.

## Configuration de production

- `DJANGO_DEBUG=false`
- `REFRESH_COOKIE_SECURE=true`
- secret Django aléatoire et non versionné
- domaines précis dans `ALLOWED_HOSTS`, CORS et CSRF
- terminaison TLS devant Nginx
- SMTP authentifié
- sauvegardes chiffrées de PostgreSQL
- surveillance des erreurs et tentatives d'authentification
- limitation de débit à ajouter au niveau reverse proxy ou DRF selon le trafic

Aucun secret réel n'est inclus dans le dépôt. Les identifiants de démonstration sont réservés au développement local.
