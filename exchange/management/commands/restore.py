import shutil
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connections
from django.utils import timezone

from exchange import backup


class Command(BaseCommand):
    help = "Restore a backup zip. With --fresh, the current database is moved aside first."

    def add_arguments(self, parser):
        parser.add_argument("zipfile")
        parser.add_argument("--fresh", action="store_true")

    def handle(self, *args, zipfile, fresh, **opts):
        blob = Path(zipfile).read_bytes()
        backup.read_zip(blob)  # validate before touching anything
        if fresh:
            db_path = Path(settings.DATABASES["default"]["NAME"])
            connections.close_all()
            if db_path.exists():
                bak = db_path.with_name(f"{db_path.stem}-{timezone.now():%Y%m%d-%H%M%S}.bak")
                shutil.move(db_path, bak)
                self.stdout.write(f"Previous database kept as {bak}")
            call_command("migrate", verbosity=0)
        try:
            manifest = backup.restore_zip(blob)
        except backup.BackupError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS(f"Restored backup from {manifest['created_at']}"))
        self.stdout.write(
            "Restored users have no password: set one with "
            "`python manage.py changepassword <username>`."
        )
