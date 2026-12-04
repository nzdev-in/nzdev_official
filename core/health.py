from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_safe


@require_safe
def healthz(request):
    """Keep-alive / uptime endpoint. Fast and database-free by default, so pinging it
    every few minutes keeps Render awake WITHOUT keeping the Neon database awake.
    Add ?db=1 for a deeper check that also tests the database."""
    data = {"status": "ok"}
    if request.GET.get("db"):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            data["db"] = "ok"
        except Exception:  # noqa: BLE001
            return JsonResponse({"status": "error", "db": "unreachable"}, status=503)
    response = JsonResponse(data)
    response["Cache-Control"] = "no-store"
    return response
