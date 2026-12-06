"""Prepare a local install: optional seed restore, prototype pages and a sign-in password."""

import getpass
import shutil
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from exchange import backup


class Command(BaseCommand):
    help = "First-run setup. --seed DIR may hold a backup .zip and a demo_pages/ folder."

    def add_arguments(self, parser):
        parser.add_argument("--seed", default=None)

    def handle(self, *args, seed=None, **opts):
        seed_dir = Path(seed) if seed else None
        if seed_dir and seed_dir.is_dir():
            self._restore_seed(seed_dir)
            self._copy_pages(seed_dir)
        self._ensure_password()

    def _restore_seed(self, seed_dir: Path):
        zips = sorted(seed_dir.glob("nos-backup-*.zip"))
        if not zips:
            return
        if not backup.database_is_empty():
            self.stdout.write("Database already has data; seed backup not restored.")
            return
        manifest = backup.restore_zip(zips[-1].read_bytes())
        self.stdout.write(
            self.style.SUCCESS(f"Restored {zips[-1].name} ({manifest['created_at']})")
        )

    def _copy_pages(self, seed_dir: Path):
        src = seed_dir / "demo_pages"
        if src.is_dir():
            shutil.copytree(src, settings.DATA_DIR / "demo_pages", dirs_exist_ok=True)
            self.stdout.write("Prototype pages installed (Projects, Volunteer tasks).")

    def _ensure_password(self):
        User = get_user_model()
        if any(u.has_usable_password() for u in User.objects.filter(is_superuser=True)):
            return
        user = User.objects.filter(is_superuser=True).first()
        if user is None:
            name = input("Choose a username: ").strip() or "admin"
            user = User(username=name, is_staff=True, is_superuser=True)
        self.stdout.write(f"Set a password for '{user.username}' (stored only on this computer).")
        while True:
            pw = getpass.getpass("Password: ")
            if len(pw) >= 8 and pw == getpass.getpass("Again: "):
                break
            self.stdout.write("Use at least 8 characters and type it twice.")
        user.set_password(pw)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"Sign in as {user.username}."))
