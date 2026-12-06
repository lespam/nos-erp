from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from exchange import services


class Command(BaseCommand):
    help = "Import or update opportunities from a grants tracker .xlsx."

    def add_arguments(self, parser):
        parser.add_argument("xlsx")
        parser.add_argument("--user", required=True, help="Username recorded as the importer")

    def handle(self, *args, xlsx, user, **opts):
        try:
            u = get_user_model().objects.get(username=user)
        except get_user_model().DoesNotExist as exc:
            raise CommandError(f"No user named {user}") from exc
        result = services.import_tracker(Path(xlsx).read_bytes(), user=u)
        self.stdout.write(
            self.style.SUCCESS(
                f"{len(result.created)} created, {len(result.updated)} updated, "
                f"{len(result.unchanged)} unchanged"
            )
        )
