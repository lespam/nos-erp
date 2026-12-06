import pytest
from django.core.management import call_command
from django.urls import reverse


@pytest.mark.parametrize("name", ["home", "leads", "contacts", "tasks", "data", "opportunity_new"])
def test_pages_render(client, user, name):
    call_command("seed_demo")
    client.force_login(user)
    assert client.get(reverse(name)).status_code == 200


def test_login_required(client, db):
    assert client.get(reverse("home")).status_code == 302


def test_opportunity_page_and_export(client, user):
    call_command("seed_demo")
    client.force_login(user)
    assert client.get(reverse("opportunity", args=[1])).status_code == 200
    resp = client.get(reverse("export_xlsx"))
    assert resp.status_code == 200 and resp["Content-Type"].startswith("application/vnd")
