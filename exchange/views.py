import mimetypes

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from audit.models import AuditEvent

from . import backup, services, tracker_xlsx

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@login_required
def data_home(request):
    return render(
        request,
        "exchange/data.html",
        {
            "data_dir": settings.DATA_DIR,
            "db_empty": backup.database_is_empty(),
            "events": AuditEvent.objects.all()[:50],
        },
    )


@login_required
def export_xlsx(request):
    data = services.export_tracker(user=request.user)
    resp = HttpResponse(data, content_type=XLSX)
    name = f"Grants tracker {timezone.localdate():%Y-%m-%d}.xlsx"
    resp["Content-Disposition"] = f'attachment; filename="{name}"'
    return resp


@login_required
@require_POST
def import_xlsx(request):
    upload = request.FILES.get("file")
    if not upload:
        messages.error(request, "Choose an .xlsx file first.")
        return redirect("data")
    try:
        result = services.import_tracker(upload.read(), user=request.user)
    except tracker_xlsx.TrackerFormatError as exc:
        messages.error(request, str(exc))
        return redirect("data")
    messages.success(
        request,
        f"Imported: {len(result.created)} new, {len(result.updated)} updated, "
        f"{len(result.unchanged)} unchanged.",
    )
    return redirect("home")


@login_required
def backup_zip(request):
    name, data = backup.build_zip(user=request.user)
    resp = HttpResponse(data, content_type="application/zip")
    resp["Content-Disposition"] = f'attachment; filename="{name}"'
    return resp


@login_required
@require_POST
def restore_zip(request):
    upload = request.FILES.get("file")
    if not upload:
        messages.error(request, "Choose a backup .zip first.")
        return redirect("data")
    try:
        backup.restore_zip(upload.read(), user=request.user)
    except backup.BackupError as exc:
        messages.error(request, str(exc))
        return redirect("data")
    messages.success(request, "Backup restored.")
    return redirect("home")


DEMO_PAGES = {"hub": "hub/projects-demo.html", "swipe": "swipe/swipe-demo.html"}


@login_required
def demo_page(request, section, filename=None):
    """Serve the local-only prototype pages (Projects hub, Volunteer tasks).

    They are copied into NOS_DATA_DIR/demo_pages because they contain internal names.
    """
    rel = DEMO_PAGES.get(section)
    if rel is None or (filename and f"{section}/{filename}" != rel):
        raise Http404
    path = settings.DATA_DIR / "demo_pages" / rel
    if not path.exists():
        return render(request, "exchange/demo_missing.html", {"path": path}, status=404)
    ctype = mimetypes.guess_type(path.name)[0] or "text/html"
    return FileResponse(open(path, "rb"), content_type=ctype)
