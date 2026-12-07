from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [("deadlines", "0003_sessiontask")]

    operations = [
        migrations.RenameField(
            model_name="deadlineattachment",
            old_name="file",
            new_name="legacy_file",
        ),
        migrations.AddField(
            model_name="deadlineattachment",
            name="telegram_file_id",
            field=models.CharField(blank=True, max_length=1024),
        ),
        migrations.AddField(
            model_name="deadlineattachment",
            name="unique_id",
            field=models.CharField(blank=True, max_length=256),
        ),
        migrations.AddField(
            model_name="deadlineattachment",
            name="content_type",
            field=models.CharField(default="application/octet-stream", max_length=128),
        ),
        migrations.AddField(
            model_name="deadlineattachment",
            name="media_type",
            field=models.CharField(default="document", max_length=16),
        ),
        migrations.AlterField(
            model_name="deadlineattachment",
            name="legacy_file",
            field=models.FileField(blank=True, upload_to="deadline-attachments/"),
        ),
    ]
