# Validation du projet

## Commandes prévues

```bash
# API
USE_SQLITE=true DJANGO_SECRET_KEY=test python manage.py test
python manage.py check
python manage.py makemigrations --check
python manage.py spectacular --file schema.yml --validate

# Interface
npm test
npm run type-check
npm run build

# Conteneurs
docker compose config
docker compose up --build
```

## Couverture fonctionnelle des tests fournis

- inscription, cookie refresh HTTP-only, rotation et déconnexion ;
- réinitialisation du mot de passe ;
- création d'un projet et synchronisation des membres ;
- isolement des projets et permissions de modification ;
- création, déplacement et assignation d'une tâche ;
- commentaires et progression automatique ;
- KPIs du dashboard ;
- helpers de formatage et composant de progression Vue.

## Limite de l'environnement de génération

L'environnement ayant produit l'archive n'avait pas accès aux registres PyPI/npm et ne disposait pas de Docker. Les dépendances tierces, les tests d'exécution et le build des conteneurs doivent donc être rejoués avec les commandes ci-dessus sur une machine connectée. Les fichiers Python, TypeScript, JSON et la structure du projet font l'objet de contrôles statiques avant création du ZIP.
