from pathlib import Path

from django.core.management.base import BaseCommand

from exchange import services


class Command(BaseCommand):
    help = "Export opportunities to a grants tracker .xlsx."

    def add_arguments(self, parser):
        parser.add_argument("out")

    def handle(self, *args, out, **opts):
        Path(out).write_bytes(services.export_tracker(user="system"))
        self.stdout.write(self.style.SUCCESS(f"Written: {out}"))
