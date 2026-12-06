from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from exchange import backup


class Command(BaseCommand):
    help = "Write a backup zip (default folder: NOS_DATA_DIR/backups)."

    def add_arguments(self, parser):
        parser.add_argument("--out", default=None)

    def handle(self, *args, out=None, **opts):
        name, data = backup.build_zip(user="system")
        folder = Path(out) if out else settings.DATA_DIR / "backups"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_bytes(data)
        self.stdout.write(self.style.SUCCESS(f"Backup written: {path}"))
