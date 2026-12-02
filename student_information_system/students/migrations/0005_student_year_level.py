from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0004_clean_field_labels"),
    ]

    operations = [
        migrations.AddField(
            model_name="student",
            name="year_level",
            field=models.PositiveSmallIntegerField(
                blank=True,
                choices=[
                    (1, "1st year"),
                    (2, "2nd year"),
                    (3, "3rd year"),
                    (4, "4th year"),
                ],
                null=True,
                verbose_name="Year level",
            ),
        ),
    ]
