from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from crm import views as crm
from erp import views as erp
from exchange import views as exchange

urlpatterns = [
    path("", erp.home, name="home"),
    path("opportunities/new/", erp.opportunity_new, name="opportunity_new"),
    path("opportunities/<int:pk>/", erp.opportunity_detail, name="opportunity"),
    path("opportunities/<int:pk>/edit/", erp.opportunity_edit, name="opportunity_edit"),
    path("opportunities/<int:pk>/stage/", erp.opportunity_stage, name="opportunity_stage"),
    path("opportunities/<int:pk>/activity/", erp.opportunity_activity, name="opportunity_activity"),
    path("opportunities/<int:pk>/task/", erp.opportunity_work_item, name="opportunity_task"),
    path("tasks/", erp.tasks, name="tasks"),
    path("tasks/<int:pk>/status/", erp.work_item_status, name="task_status"),
    path("leads/", crm.leads, name="leads"),
    path("leads/<int:pk>/qualify/", crm.lead_qualify, name="lead_qualify"),
    path("leads/<int:pk>/close/", crm.lead_close, name="lead_close"),
    path("contacts/", crm.contacts, name="contacts"),
    path("contacts/new/", crm.contact_new, name="contact_new"),
    path("contacts/<int:pk>/", crm.contact_detail, name="contact"),
    path("data/", exchange.data_home, name="data"),
    path("data/export.xlsx", exchange.export_xlsx, name="export_xlsx"),
    path("data/import/", exchange.import_xlsx, name="import_xlsx"),
    path("data/backup.zip", exchange.backup_zip, name="backup_zip"),
    path("data/restore/", exchange.restore_zip, name="restore_zip"),
    path("hub/", exchange.demo_page, {"section": "hub"}, name="hub"),
    path("swipe/", exchange.demo_page, {"section": "swipe"}, name="swipe"),
    path("<str:section>/<str:filename>", exchange.demo_page),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
]
