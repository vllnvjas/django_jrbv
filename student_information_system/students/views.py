from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


def home(jrbv_request):
    return render(
        jrbv_request,
        "home.html",
        {
            "jrbv_student_count": Student.objects.count(),
            "jrbv_teacher_count": Teacher.objects.count(),
        },
    )


def about(jrbv_request):
    return render(jrbv_request, "about.html")


def student_list(jrbv_request):
    jrbv_students = Student.objects.all().order_by("last_name", "first_name", "pk")
    jrbv_courses = list(
        Student.objects.order_by("jrbv_course")
        .values_list("jrbv_course", flat=True)
        .distinct()
    )
    jrbv_selected_course = jrbv_request.GET.get("course", "")
    if jrbv_selected_course:
        jrbv_students = jrbv_students.filter(jrbv_course=jrbv_selected_course)

    jrbv_count = jrbv_students.count()
    jrbv_page = Paginator(jrbv_students, 10).get_page(jrbv_request.GET.get("page"))
    return render(
        jrbv_request,
        "student_list.html",
        {
            "jrbv_students": jrbv_page,
            "jrbv_page": jrbv_page,
            "jrbv_student_count": jrbv_count,
            "jrbv_total_student_count": Student.objects.count(),
            "jrbv_courses": jrbv_courses,
            "jrbv_selected_course": jrbv_selected_course,
        },
    )


def student_create(jrbv_request):
    if jrbv_request.method == "POST":
        jrbv_form = StudentForm(jrbv_request.POST)
        if jrbv_form.is_valid():
            jrbv_form.save()
            return redirect("student_list")
    else:
        jrbv_form = StudentForm()

    return render(
        jrbv_request,
        "student_form.html",
        {
            "jrbv_form": jrbv_form,
            "jrbv_page_title": "Add student",
            "jrbv_submit_label": "Add student",
            "jrbv_list_url": "student_list",
            "jrbv_student_id_preview": Student.next_student_id(),
        },
    )


def student_update(jrbv_request, jrbv_pk):
    jrbv_student = get_object_or_404(Student, pk=jrbv_pk)
    if jrbv_request.method == "POST":
        jrbv_form = StudentForm(jrbv_request.POST, instance=jrbv_student)
        if jrbv_form.is_valid():
            jrbv_form.save()
            return redirect("student_list")
    else:
        jrbv_form = StudentForm(instance=jrbv_student)

    return render(
        jrbv_request,
        "student_form.html",
        {
            "jrbv_form": jrbv_form,
            "jrbv_student": jrbv_student,
            "jrbv_page_title": "Edit student",
            "jrbv_submit_label": "Save changes",
            "jrbv_list_url": "student_list",
        },
    )


def student_delete(jrbv_request, jrbv_pk):
    jrbv_student = get_object_or_404(Student, pk=jrbv_pk)
    if jrbv_request.method == "POST":
        jrbv_student.delete()
        return redirect("student_list")

    return render(
        jrbv_request,
        "student_confirm_delete.html",
        {"jrbv_student": jrbv_student},
    )


def teacher_list(jrbv_request):
    jrbv_teachers = Teacher.objects.all().order_by("last_name", "first_name", "pk")
    jrbv_count = jrbv_teachers.count()
    jrbv_page = Paginator(jrbv_teachers, 10).get_page(jrbv_request.GET.get("page"))
    return render(
        jrbv_request,
        "teacher_list.html",
        {
            "jrbv_teachers": jrbv_page,
            "jrbv_page": jrbv_page,
            "jrbv_teacher_count": jrbv_count,
        },
    )


def teacher_create(jrbv_request):
    if jrbv_request.method == "POST":
        jrbv_form = TeacherForm(jrbv_request.POST)
        if jrbv_form.is_valid():
            jrbv_form.save()
            return redirect("teacher_list")
    else:
        jrbv_form = TeacherForm()

    return render(
        jrbv_request,
        "teacher_form.html",
        {
            "jrbv_form": jrbv_form,
            "jrbv_page_title": "Add teacher",
            "jrbv_submit_label": "Add teacher",
        },
    )


def teacher_update(jrbv_request, jrbv_pk):
    jrbv_teacher = get_object_or_404(Teacher, pk=jrbv_pk)
    if jrbv_request.method == "POST":
        jrbv_form = TeacherForm(jrbv_request.POST, instance=jrbv_teacher)
        if jrbv_form.is_valid():
            jrbv_form.save()
            return redirect("teacher_list")
    else:
        jrbv_form = TeacherForm(instance=jrbv_teacher)

    return render(
        jrbv_request,
        "teacher_form.html",
        {
            "jrbv_form": jrbv_form,
            "jrbv_teacher": jrbv_teacher,
            "jrbv_page_title": "Edit teacher",
            "jrbv_submit_label": "Save changes",
        },
    )


def teacher_delete(jrbv_request, jrbv_pk):
    jrbv_teacher = get_object_or_404(Teacher, pk=jrbv_pk)
    if jrbv_request.method == "POST":
        jrbv_teacher.delete()
        return redirect("teacher_list")

    return render(
        jrbv_request,
        "teacher_confirm_delete.html",
        {"jrbv_teacher": jrbv_teacher},
    )
