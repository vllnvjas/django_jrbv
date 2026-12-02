from django.contrib import admin
from .models import Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "student_id",
        "full_name",
        "jrbv_age",
        "year_level",
        "jrbv_course",
        "display_email",
    )
    search_fields = (
        "first_name",
        "middle_name",
        "last_name",
        "legacy_name",
        "legacy_email",
        "jrbv_course",
        "jrbv_email",
    )
    list_filter = ("jrbv_course",)
    list_per_page = 10


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "jrbv_subject", "jrbv_email")
    search_fields = ("first_name", "middle_name", "last_name", "jrbv_subject", "jrbv_email")
    list_per_page = 10
