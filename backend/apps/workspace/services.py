from .models import Activity, Project


def log_activity(project: Project, actor, action: str, entity_type: str, entity_id=None, **metadata) -> Activity:
    return Activity.objects.create(
        project=project,
        actor=actor if actor and actor.is_authenticated else None,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata=metadata,
    )
