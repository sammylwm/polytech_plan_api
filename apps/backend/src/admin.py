from fastapi import FastAPI
from sqladmin import Admin, ModelView

from core.models import Deadline, OwnerSubjects, WeekSchedule, db_helper
from core.models.user import User


class UserAdmin(ModelView, model=User):
    column_list = (
        User.id,
        User.tg_uid,
        User.group,
        User.reminder_enabled,
        User.reminder_time,
        User.fio,
    )
    column_searchable_list = (User.tg_uid, User.fio)
    column_sortable_list = (User.id, User.tg_uid)


class DeadlineAdmin(ModelView, model=Deadline):
    column_list = (
        Deadline.id,
        Deadline.group,
        Deadline.date,
        Deadline.subject,
        Deadline.description,
    )
    column_searchable_list = (Deadline.group, Deadline.subject)
    column_sortable_list = (Deadline.id, Deadline.date, Deadline.group)


class WeekScheduleAdmin(ModelView, model=WeekSchedule):
    name_plural = "Week schedules"
    column_list = (
        WeekSchedule.id,
        WeekSchedule.owner,
        WeekSchedule.kind,
        WeekSchedule.week_start,
        WeekSchedule.updated_at,
    )
    column_details_list = (
        WeekSchedule.id,
        WeekSchedule.owner,
        WeekSchedule.kind,
        WeekSchedule.week_start,
        WeekSchedule.updated_at,
        WeekSchedule.lessons,
    )
    column_searchable_list = (WeekSchedule.owner,)
    column_sortable_list = (
        WeekSchedule.week_start,
        WeekSchedule.updated_at,
        WeekSchedule.owner,
    )
    column_default_sort = (WeekSchedule.week_start, True)
    can_create = False
    can_edit = False


class OwnerSubjectsAdmin(ModelView, model=OwnerSubjects):
    name_plural = "Owner subjects"
    column_list = (
        OwnerSubjects.id,
        OwnerSubjects.owner,
        OwnerSubjects.subjects,
        OwnerSubjects.updated_at,
    )
    column_searchable_list = (OwnerSubjects.owner,)
    column_sortable_list = (OwnerSubjects.owner, OwnerSubjects.updated_at)
    column_default_sort = (OwnerSubjects.updated_at, True)
    can_create = False
    can_edit = False


def setup_admin(app: FastAPI) -> Admin:
    admin = Admin(app, db_helper.engine, title="Polytech Plan")
    admin.add_view(WeekScheduleAdmin)
    admin.add_view(UserAdmin)
    admin.add_view(OwnerSubjectsAdmin)
    admin.add_view(DeadlineAdmin)
    return admin
