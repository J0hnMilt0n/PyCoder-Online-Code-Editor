import hmac
import os

from django.http import HttpResponseForbidden
from django.middleware.csrf import CsrfViewMiddleware


ALLOWED_BROWSER_ORIGINS = {
    "https://propycoder.com",
    "https://www.propycoder.com",
    "https://propycoder.pythonanywhere.com",
}


class WorkerAwareCsrfViewMiddleware(CsrfViewMiddleware):
    """Skip CSRF only after the private Cloudflare Worker header is verified."""

    def process_view(self, request, callback, callback_args, callback_kwargs):
        if getattr(request, "worker_authenticated", False):
            return None
        return super().process_view(request, callback, callback_args, callback_kwargs)


class PyCoderAccessMiddleware:
    """
    Restrict browser API origins and authenticate Worker-only code endpoints.
    Keep PYCODER_WORKER_SECRET identical in Django and the Cloudflare Worker.
    Never expose it to browser JavaScript.
    """

    API_PATHS = {
        "/run_code/",
        "/check_syntax/",
        "/api/questions/",
        "/api/test-solution/",
    }
    WORKER_ONLY_PATHS = {"/run_code/", "/check_syntax/"}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path in self.API_PATHS:
            origin = request.headers.get("Origin")
            if origin and origin not in ALLOWED_BROWSER_ORIGINS:
                return HttpResponseForbidden("API origin not allowed")

        if path in self.WORKER_ONLY_PATHS and request.method == "POST":
            supplied = request.headers.get("X-PyCoder-Worker-Secret", "")
            if supplied:
                expected = os.environ.get("PYCODER_WORKER_SECRET", "")
                if not expected or not hmac.compare_digest(supplied, expected):
                    return HttpResponseForbidden("Invalid Worker authentication")
                request.worker_authenticated = True
            # Without the private header, normal Django CSRF validation applies.

        response = self.get_response(request)

        if path == "/" and "text/html" in response.get("Content-Type", ""):
            response["Content-Security-Policy"] = (
                "frame-ancestors https://propycoder.com https://www.propycoder.com"
            )
            response.headers.pop("X-Frame-Options", None)

        return response
