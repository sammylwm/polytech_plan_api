from uuid import uuid4

from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver


class Group(models.Model):
    objects = models.Manager()
    name = models.CharField(max_length=7, unique=True)


class Deadline(models.Model):
    objects = models.Manager()
    date = models.DateField()
    subject = models.CharField()
    deadline = models.CharField()
    group = models.ForeignKey(
        Group,
        on_delete=models.PROTECT,
        related_name="deadlines",
    )


class SessionTask(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.PROTECT,
        related_name="session_tasks",
    )
    semester = models.CharField(max_length=6)
    subject = models.CharField(max_length=200)
    text = models.TextField()
    due_date = models.DateField(null=True, blank=True)


class DeadlineAttachment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    deadline = models.ForeignKey(
        Deadline,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    legacy_file = models.FileField(upload_to="deadline-attachments/", blank=True)
    telegram_file_id = models.CharField(max_length=1024, blank=True)
    unique_id = models.CharField(max_length=256, blank=True)
    content_type = models.CharField(max_length=128, default="application/octet-stream")
    media_type = models.CharField(max_length=16, default="document")
    name = models.CharField(max_length=255)
    size = models.PositiveBigIntegerField()


@receiver(post_delete, sender=DeadlineAttachment)
def delete_attachment_file(sender, instance, using, **kwargs):
    storage, name = instance.legacy_file.storage, instance.legacy_file.name
    if name:
        transaction.on_commit(lambda: storage.delete(name), using=using, robust=True)
