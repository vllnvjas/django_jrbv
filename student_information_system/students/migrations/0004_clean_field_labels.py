from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0003_people_management"),
    ]

    operations = [
        migrations.AlterField(
            model_name="student",
            name="jrbv_age",
            field=models.IntegerField(verbose_name="Age"),
        ),
        migrations.AlterField(
            model_name="student",
            name="jrbv_course",
            field=models.CharField(max_length=100, verbose_name="Course"),
        ),
        migrations.AlterField(
            model_name="student",
            name="jrbv_email",
            field=models.EmailField(
                max_length=254,
                null=True,
                unique=True,
                verbose_name="Email",
            ),
        ),
        migrations.AlterField(
            model_name="teacher",
            name="jrbv_subject",
            field=models.CharField(max_length=100, verbose_name="Subject"),
        ),
        migrations.AlterField(
            model_name="teacher",
            name="jrbv_email",
            field=models.EmailField(
                max_length=254,
                unique=True,
                verbose_name="Email",
            ),
        ),
    ]
