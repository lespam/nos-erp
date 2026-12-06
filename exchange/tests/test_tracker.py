import datetime as dt
import io
from decimal import Decimal

from openpyxl import load_workbook

from erp import services as erp
from erp.models import FundingOpportunity, Stage
from exchange import grezzia_xlsx, services


def _opp(user, **kw):
    base = dict(
        title="Example Fund — Seed Grant",
        amount_text="Up to $500",
        description="Up to $500; supports early projects.",
        link="https://example.org",
    )
    base.update(kw)
    return erp.create_opportunity(user=user, **base)


def test_export_matches_tracker_layout(user):
    _opp(user, opens_note="now", deadline=dt.date(2026, 12, 31))
    wb = load_workbook(io.BytesIO(services.export_tracker(user=user)))
    ws = wb["Assignments"]
    assert ws["B2"].value == "GRANTS TRACKER"
    assert "C2:E2" in {str(r) for r in ws.merged_cells.ranges}
    assert [ws.cell(3, c).value for c in range(2, 8)] == grezzia_xlsx.HEADERS
    assert ws["B6"].value == "Example Fund — Seed Grant"
    assert ws["C6"].value == "Not started"
    assert ws["D6"].value == "now"
    assert ws["E6"].value.date() == dt.date(2026, 12, 31)
    assert ws["G6"].hyperlink.target == "https://example.org"
    assert ws.freeze_panes == "A5"
    dv = ws.data_validations.dataValidation[0]
    assert dv.formula1 == '"Not started,In progress,Skipped,Done"'


def test_parse_dates_and_amounts():
    assert grezzia_xlsx._parse_date("TBD") == (None, "TBD")
    assert grezzia_xlsx._parse_date("March 12, 2027, at 5 p.m. ET") == (
        dt.date(2027, 3, 12),
        "March 12, 2027, at 5 p.m. ET",
    )
    assert grezzia_xlsx._parse_date("12/31/2026") == (dt.date(2026, 12, 31), "")
    assert grezzia_xlsx._parse_amount("$2,000-$10,000; funds things") == (
        "$2,000-$10,000",
        Decimal("10000"),
    )
    assert grezzia_xlsx._parse_amount("Grant Varies; local") == ("Grant Varies", None)


def test_round_trip_is_idempotent_and_maps_status(user):
    _opp(user, deadline_note="TBD", opens_note="Opens February 2027")
    data = services.export_tracker(user=user)
    FundingOpportunity.objects.update(title="other")  # force create on import
    result = services.import_tracker(data, user=user)
    assert result.created == ["Example Fund — Seed Grant"]
    again = services.import_tracker(data, user=user)
    assert again.unchanged == ["Example Fund — Seed Grant"]
    opp = FundingOpportunity.objects.get(title="Example Fund — Seed Grant")
    assert opp.stage == Stage.PROSPECT and opp.funder.organization_name == "Example Fund"
    assert opp.amount_requested == Decimal("500")


def test_won_is_not_moved_back_by_import(user):
    opp = _opp(user)
    erp.change_stage(opp, user=user, to_stage=Stage.WON, amount_awarded=Decimal("500"))
    data = services.export_tracker(user=user)  # exported as "Done"
    services.import_tracker(data, user=user)
    opp.refresh_from_db()
    assert opp.stage == Stage.WON
