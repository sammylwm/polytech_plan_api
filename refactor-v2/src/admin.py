from fastapi import FastAPI
from sqladmin import Admin, ModelView

from core.models import Deadline, GroupSubjects, WeekSchedule, db_helper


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


class GroupSubjectsAdmin(ModelView, model=GroupSubjects):
    name_plural = "Group subjects"
    column_list = (
        GroupSubjects.id,
        GroupSubjects.group,
        GroupSubjects.kind,
        GroupSubjects.subjects,
        GroupSubjects.updated_at,
    )
    column_searchable_list = (GroupSubjects.group,)
    column_sortable_list = (GroupSubjects.group, GroupSubjects.updated_at)
    column_default_sort = (GroupSubjects.updated_at, True)
    can_create = False
    can_edit = False


def setup_admin(app: FastAPI) -> Admin:
    admin = Admin(app, db_helper.engine, title="Polytech Plan")
    admin.add_view(WeekScheduleAdmin)
    admin.add_view(GroupSubjectsAdmin)
    admin.add_view(DeadlineAdmin)
    return admin
