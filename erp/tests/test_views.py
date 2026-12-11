import pytest
from django.urls import reverse

from crm import services as crm
from erp import services as erp


@pytest.fixture
def opp(user):
    funder, _ = crm.get_or_create_organization(user=user, name="Test Funder")
    return erp.create_opportunity(user=user, title="Test grant", funder=funder, owner=user)


@pytest.mark.parametrize("name", ["home", "leads", "contacts", "tasks", "data", "opportunity_new"])
def test_pages_render(client, user, opp, name):
    client.force_login(user)
    assert client.get(reverse(name)).status_code == 200


def test_login_required(client, db):
    assert client.get(reverse("home")).status_code == 302


def test_opportunity_page_and_export(client, user, opp):
    client.force_login(user)
    assert client.get(reverse("opportunity", args=[opp.pk])).status_code == 200
    resp = client.get(reverse("export_xlsx"))
    assert resp.status_code == 200 and resp["Content-Type"].startswith("application/vnd")
