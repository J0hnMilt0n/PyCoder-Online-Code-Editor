import hmac
import os

from django.http import HttpResponseForbidden


ALLOWED_BROWSER_ORIGINS = {
    "https://propycoder.com",
    "https://www.propycoder.com",
    "https://propycoder.pythonanywhere.com",
}


class PyCoderAccessMiddleware:
    """
    Restrict browser API origins and protect code execution endpoints.
    Set PYCODER_WORKER_SECRET to the same private value in Django and the
    Cloudflare Worker environment. Never expose it to browser JavaScript.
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
            # Allow the editor hosted on this same PythonAnywhere origin to
            # call its own endpoints directly. LMS requests still must pass
            # through the authenticated Cloudflare Worker.
            origin = request.headers.get("Origin", "").rstrip("/")
            is_same_pythonanywhere_origin = (
                origin == "https://propycoder.pythonanywhere.com"
            )
            if not is_same_pythonanywhere_origin:
                expected = os.environ.get("PYCODER_WORKER_SECRET", "")
                supplied = request.headers.get("X-PyCoder-Worker-Secret", "")
                if not expected or not supplied or not hmac.compare_digest(supplied, expected):
                    return HttpResponseForbidden("Code execution must use the ProPyCoder edge proxy")

        response = self.get_response(request)

        # The editor is intentionally embeddable only by the two LMS hosts.
        if path == "/" and "text/html" in response.get("Content-Type", ""):
            response["Content-Security-Policy"] = (
                "frame-ancestors https://propycoder.com https://www.propycoder.com"
            )
            response.headers.pop("X-Frame-Options", None)

        return response
