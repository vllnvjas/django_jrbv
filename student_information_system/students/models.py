import re

from django.core.validators import MinLengthValidator
from django.db import IntegrityError, models, router, transaction


class PersonName(models.Model):
    first_name = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        validators=[MinLengthValidator(2)],
    )
    middle_name = models.CharField(max_length=50, null=True, blank=True)
    last_name = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        validators=[MinLengthValidator(3)],
    )

    class Meta:
        abstract = True

    @property
    def full_name(self):
        name_parts = (self.first_name, self.middle_name, self.last_name)
        name = " ".join(part for part in name_parts if part)
        return name or getattr(self, "legacy_name", "")


class Student(PersonName):
    YEAR_LEVEL_CHOICES = (
        (1, "1st year"),
        (2, "2nd year"),
        (3, "3rd year"),
        (4, "4th year"),
    )

    student_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        editable=False,
    )
    legacy_name = models.CharField(max_length=100, null=True, blank=True)
    legacy_email = models.EmailField(null=True, blank=True)
    jrbv_age = models.IntegerField(verbose_name="Age")
    year_level = models.PositiveSmallIntegerField(
        choices=YEAR_LEVEL_CHOICES,
        null=True,
        blank=True,
        verbose_name="Year level",
    )
    jrbv_course = models.CharField(max_length=100, verbose_name="Course")
    jrbv_email = models.EmailField(
        unique=True,
        null=True,
        verbose_name="Email",
    )

    @property
    def display_email(self):
        return self.jrbv_email or self.legacy_email or ""

    @classmethod
    def next_student_id(cls, using=None):
        database = using or router.db_for_read(cls)
        existing_ids = (
            cls.objects.using(database)
            .filter(student_id__startswith="23-SC-")
            .values_list("student_id", flat=True)
        )
        next_number = max(
            (
                int(match.group(1))
                for student_id in existing_ids
                if (match := re.fullmatch(r"23-SC-(\d+)", student_id))
            ),
            default=0,
        ) + 1
        return f"23-SC-{next_number:04d}"

    def save(self, *args, **kwargs):
        if self.jrbv_email:
            self.jrbv_email = self.jrbv_email.strip().lower()

        if self.pk is not None:
            return super().save(*args, **kwargs)

        using = kwargs.get("using") or router.db_for_write(type(self), instance=self)
        for _ in range(5):
            try:
                with transaction.atomic(using=using):
                    self.student_id = type(self).next_student_id(using=using)
                    return super().save(*args, **kwargs)
            except IntegrityError:
                if not type(self).objects.using(using).filter(
                    student_id=self.student_id
                ).exists():
                    raise
                self.pk = None
                self.student_id = None

        raise IntegrityError("Could not allocate a unique student ID after 5 attempts.")

    def __str__(self):
        return self.full_name


class Teacher(PersonName):
    jrbv_subject = models.CharField(max_length=100, verbose_name="Subject")
    jrbv_email = models.EmailField(unique=True, verbose_name="Email")

    def save(self, *args, **kwargs):
        if self.jrbv_email:
            self.jrbv_email = self.jrbv_email.strip().lower()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name
