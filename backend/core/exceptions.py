from rest_framework.views import exception_handler


def first_error_message(value) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        for item in value:
            message = first_error_message(item)
            if message:
                return message
    if isinstance(value, dict):
        for item in value.values():
            message = first_error_message(item)
            if message:
                return message
    return None


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    message = first_error_message(response.data) or "La requête n'a pas pu être traitée."
    response.data = {
        "status": response.status_code,
        "message": message,
        "errors": response.data,
    }
    return response
