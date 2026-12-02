from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("students", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="student",
            old_name="name",
            new_name="jrbv_name",
        ),
        migrations.RenameField(
            model_name="student",
            old_name="age",
            new_name="jrbv_age",
        ),
        migrations.RenameField(
            model_name="student",
            old_name="course",
            new_name="jrbv_course",
        ),
        migrations.RenameField(
            model_name="student",
            old_name="email",
            new_name="jrbv_email",
        ),
    ]
