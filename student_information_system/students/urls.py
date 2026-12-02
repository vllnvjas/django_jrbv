from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("home/", views.home, name="home_page"),
    path("about/", views.about, name="about"),
    path("list/", views.student_list, name="student_list"),
    path("list/add/", views.student_create, name="student_create"),
    path("list/<int:jrbv_pk>/edit/", views.student_update, name="student_update"),
    path("list/<int:jrbv_pk>/delete/", views.student_delete, name="student_delete"),
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("teachers/add/", views.teacher_create, name="teacher_create"),
    path("teachers/<int:jrbv_pk>/edit/", views.teacher_update, name="teacher_update"),
    path("teachers/<int:jrbv_pk>/delete/", views.teacher_delete, name="teacher_delete"),
]