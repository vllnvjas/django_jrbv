import django.core.validators
from django.db import migrations, models


def backfill_student_records(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    database = schema_editor.connection.alias
    seen_emails = set()

    for sequence, student in enumerate(
        Student.objects.using(database).order_by("pk").iterator(),
        start=1,
    ):
        name_parts = (student.legacy_name or "").split()
        name_values = {
            "first_name": name_parts[0] if name_parts else None,
            "middle_name": (
                " ".join(name_parts[1:-1]) or None if len(name_parts) > 2 else None
            ),
            "last_name": name_parts[-1] if len(name_parts) > 1 else None,
            "student_id": f"23-SC-{sequence:04d}",
        }
        if any(value and len(value) > 50 for key, value in name_values.items() if key != "student_id"):
            name_values["first_name"] = None
            name_values["middle_name"] = None
            name_values["last_name"] = None

        original_email = student.jrbv_email
        email_key = (original_email or "").strip().lower()
        if not email_key:
            email = None
            legacy_email = None
        elif email_key in seen_emails:
            email = None
            legacy_email = original_email
        else:
            seen_emails.add(email_key)
            email = original_email
            legacy_email = None

        Student.objects.using(database).filter(pk=student.pk).update(
            **name_values,
            jrbv_email=email,
            legacy_email=legacy_email,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0002_rename_student_fields"),
    ]

    operations = [
        migrations.RenameField(
            model_name="student",
            old_name="jrbv_name",
            new_name="legacy_name",
        ),
        migrations.AlterField(
            model_name="student",
            name="legacy_name",
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name="student",
            name="legacy_email",
            field=models.EmailField(blank=True, max_length=254, null=True),
        ),
        migrations.AddField(
            model_name="student",
            name="first_name",
            field=models.CharField(
                blank=True,
                max_length=50,
                null=True,
                validators=[django.core.validators.MinLengthValidator(2)],
            ),
        ),
        migrations.AddField(
            model_name="student",
            name="middle_name",
            field=models.CharField(blank=True, max_length=50, null=True),
        ),
        migrations.AddField(
            model_name="student",
            name="last_name",
            field=models.CharField(
                blank=True,
                max_length=50,
                null=True,
                validators=[django.core.validators.MinLengthValidator(3)],
            ),
        ),
        migrations.AddField(
            model_name="student",
            name="student_id",
            field=models.CharField(
                blank=True,
                editable=False,
                max_length=20,
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name="student",
            name="jrbv_email",
            field=models.EmailField(max_length=254, null=True),
        ),
        migrations.RunPython(backfill_student_records, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="student",
            name="student_id",
            field=models.CharField(
                blank=True,
                editable=False,
                max_length=20,
                unique=True,
            ),
        ),
        migrations.AlterField(
            model_name="student",
            name="jrbv_email",
            field=models.EmailField(max_length=254, null=True, unique=True),
        ),
        migrations.CreateModel(
            name="Teacher",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "first_name",
                    models.CharField(
                        blank=True,
                        max_length=50,
                        null=True,
                        validators=[django.core.validators.MinLengthValidator(2)],
                    ),
                ),
                (
                    "middle_name",
                    models.CharField(blank=True, max_length=50, null=True),
                ),
                (
                    "last_name",
                    models.CharField(
                        blank=True,
                        max_length=50,
                        null=True,
                        validators=[django.core.validators.MinLengthValidator(3)],
                    ),
                ),
                ("jrbv_subject", models.CharField(max_length=100)),
                ("jrbv_email", models.EmailField(max_length=254, unique=True)),
            ],
        ),
    ]
