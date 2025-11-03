from flask import jsonify
from werkzeug.exceptions import HTTPException


def status_class(status_code: int) -> str:
    """Return a human-friendly HTTP status class label for a numeric code.

    Classes mirror RFC ranges:
      100-199 Informational
      200-299 Successful
      300-399 Redirection
      400-499 Client Error
      500-599 Server Error
    """
    try:
        code = int(status_code)
    except Exception:
        return 'Unknown'

    if 100 <= code <= 199:
        return 'Informational'
    if 200 <= code <= 299:
        return 'Successful'
    if 300 <= code <= 399:
        return 'Redirection'
    if 400 <= code <= 499:
        return 'Client Error'
    if 500 <= code <= 599:
        return 'Server Error'
    return 'Unknown'


def register_error_handlers(app):
    """Register JSON error handlers that log with appropriate severity and
    return a consistent JSON payload containing the status code and its class.
    """

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        # HTTPException provides .code and .description
        code = getattr(error, 'code', 500) or 500
        status_cls = status_class(code)
        payload = {
            'error': getattr(error, 'name', 'HTTPError'),
            'message': getattr(error, 'description', str(error)),
            'status': code,
            'status_class': status_cls,
        }

        # Log with different levels depending on the class
        if 400 <= code <= 499:
            app.logger.warning('HTTP %s %s: %s', code, status_cls, payload['message'])
        elif 500 <= code <= 599:
            # include traceback for server errors
            app.logger.error('HTTP %s %s: %s', code, status_cls, payload['message'], exc_info=error)
        else:
            app.logger.info('HTTP %s %s: %s', code, status_cls, payload['message'])

        return jsonify(payload), code


    @app.errorhandler(Exception)
    def handle_uncaught_exception(error):
        # Unhandled exceptions are treated as server errors. Log full traceback.
        app.logger.exception('Unhandled exception: %s', error)
        payload = {
            'error': 'internal_server_error',
            'message': str(error),
            'status': 500,
            'status_class': status_class(500),
        }
        return jsonify(payload), 500
