from django.contrib import admin
from django.urls import path
from dmr.openapi import build_schema
from dmr.openapi.views import OpenAPIJsonView, SwaggerView
from dmr.routing import Router

from . import views

router = Router(
    "api/",
    [
        path(
            "user/auth/",
            views.UserAuthController.as_view(),
            name="user-auth",
        ),
        path(
            "user/exit/",
            views.UserExitController.as_view(),
            name="user-exit",
        ),
        path(
            "schedule/",
            views.ScheduleController.as_view(),
            name="schedule",
        ),
        path(
            "deadline/",
            views.DeadlineContoller.as_view(),
            name="deadline",
        ),
        path(
            "session-task/",
            views.SessionTaskController.as_view(),
            name="session-task",
        ),
        path(
            "deadline/parse/",
            views.DeadlineParseController.as_view(),
            name="deadline-parse",
        ),
        path(
            "deadline/confirm/",
            views.DeadlineConfirmController.as_view(),
            name="deadline-confirm",
        ),
    ],
)

schema = build_schema(router)

urlpatterns = [
    router.to_urlpatterns(),
    path(
        "api/deadline/attachments/<uuid:attachment_id>/",
        views.download_attachment,
        name="deadline-attachment",
    ),
    path("admin/", admin.site.urls),
    path("docs/openapi.json/", OpenAPIJsonView.as_view(schema), name="openapi"),
    path("docs/swagger/", SwaggerView.as_view(schema), name="swagger"),
]
