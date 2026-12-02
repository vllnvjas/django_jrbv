from django.test import TestCase

from django.urls import reverse

from .models import Student, Teacher


class StudentCRUDTests(TestCase):
    def setUp(self):
        self.jrbv_student = Student.objects.create(
            first_name="Alex",
            middle_name=None,
            last_name="Rivera",
            jrbv_age=20,
            year_level=2,
            jrbv_course="BSIT",
            jrbv_email="alex.rivera@example.com",
        )

    def test_create_student(self):
        response = self.client.post(
            reverse("student_create"),
            {
                "first_name": "Jamie",
                "middle_name": "",
                "last_name": "Cruz",
                "jrbv_age": 19,
                "year_level": "1",
                "jrbv_course": "BSCS",
                "jrbv_email": "jamie.cruz@example.com",
            },
        )

        self.assertRedirects(response, reverse("student_list"))
        jrbv_created = Student.objects.get(jrbv_email="jamie.cruz@example.com")
        self.assertEqual(jrbv_created.student_id, "23-SC-0002")
        self.assertEqual(jrbv_created.year_level, 1)

    def test_create_student_form_previews_next_automatic_id(self):
        response = self.client.get(reverse("student_create"))

        self.assertContains(response, "23-SC-0002")
        self.assertContains(response, "name=\"year_level\"")
        self.assertContains(response, "4th year")

    def test_student_form_uses_clean_field_labels(self):
        response = self.client.get(reverse("student_create"))

        self.assertContains(response, "Age<span")
        self.assertContains(response, "Course<span")
        self.assertNotContains(response, "Jrbv")

    def test_student_list_separates_name_columns(self):
        response = self.client.get(reverse("student_list"))

        self.assertContains(response, "Campus Information System")
        self.assertContains(response, 'aria-label="Footer navigation"')
        self.assertContains(response, "First name")
        self.assertContains(response, "Middle name")
        self.assertContains(response, "Last name")
        self.assertContains(response, "2nd year")
        self.assertContains(response, ">Alex</span>")
        self.assertContains(response, ">Rivera</td>")
        self.assertContains(response, 'aria-label="Edit Alex Rivera"')
        self.assertContains(response, 'aria-label="Delete Alex Rivera"')

    def test_invalid_student_is_not_created(self):
        response = self.client.post(
            reverse("student_create"),
            {
                "first_name": "Jamie",
                "middle_name": "",
                "last_name": "Cruz",
                "jrbv_age": "not-a-number",
                "year_level": "1",
                "jrbv_course": "BSCS",
                "jrbv_email": "jamie.cruz@example.com",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a whole number.")
        self.assertFalse(
            Student.objects.filter(jrbv_email="jamie.cruz@example.com").exists()
        )

    def test_update_student(self):
        jrbv_response = self.client.post(
            reverse("student_update", args=[self.jrbv_student.pk]),
            {
                "first_name": "Alex",
                "middle_name": "",
                "last_name": "Rivera",
                "jrbv_age": 21,
                "year_level": "3",
                "jrbv_course": "BSCS",
                "jrbv_email": "alex.rivera@example.com",
            },
        )

        self.assertRedirects(jrbv_response, reverse("student_list"))
        self.jrbv_student.refresh_from_db()
        self.assertEqual(self.jrbv_student.jrbv_age, 21)
        self.assertEqual(self.jrbv_student.year_level, 3)
        self.assertEqual(self.jrbv_student.jrbv_course, "BSCS")
        self.assertEqual(self.jrbv_student.full_name, "Alex Rivera")

    def test_delete_requires_confirmation_post(self):
        delete_url = reverse("student_delete", args=[self.jrbv_student.pk])

        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Student.objects.filter(pk=self.jrbv_student.pk).exists())

        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("student_list"))
        self.assertFalse(Student.objects.filter(pk=self.jrbv_student.pk).exists())

    def test_student_ids_increment_and_middle_name_is_optional(self):
        jrbv_student = Student.objects.create(
            first_name="Jamie",
            last_name="Cruz",
            jrbv_age=19,
            jrbv_course="BSCS",
            jrbv_email="jamie.cruz@example.com",
        )

        self.assertEqual(self.jrbv_student.student_id, "23-SC-0001")
        self.assertEqual(jrbv_student.student_id, "23-SC-0002")
        self.assertEqual(jrbv_student.full_name, "Jamie Cruz")

    def test_name_length_validation_and_unique_email(self):
        response = self.client.post(
            reverse("student_create"),
            {
                "first_name": "Alex",
                "middle_name": "",
                "last_name": "Rivera",
                "jrbv_age": 19,
                "year_level": "1",
                "jrbv_course": "BSCS",
                "jrbv_email": self.jrbv_student.jrbv_email.upper(),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("jrbv_email", response.context["jrbv_form"].errors)
        self.assertEqual(Student.objects.count(), 1)

    def test_name_maximum_length_validation(self):
        response = self.client.post(
            reverse("student_create"),
            {
                "first_name": "A" * 51,
                "middle_name": "",
                "last_name": "Cruz",
                "jrbv_age": 19,
                "year_level": "1",
                "jrbv_course": "BSCS",
                "jrbv_email": "long.name@example.com",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("first_name", response.context["jrbv_form"].errors)
        self.assertContains(response, "Ensure this value has at most 50 characters")
        self.assertEqual(Student.objects.count(), 1)

    def test_existing_duplicate_email_is_preserved_when_editing(self):
        jrbv_student = Student.objects.create(
            first_name="Jamie",
            last_name="Cruz",
            legacy_email="shared@example.com",
            jrbv_age=19,
            jrbv_course="BSCS",
        )
        response = self.client.post(
            reverse("student_update", args=[jrbv_student.pk]),
            {
                "first_name": "Jamie",
                "middle_name": "",
                "last_name": "Cruz",
                "jrbv_age": 20,
                "year_level": "1",
                "jrbv_course": "BSCS",
                "jrbv_email": "shared@example.com",
            },
        )

        self.assertRedirects(response, reverse("student_list"))
        jrbv_student.refresh_from_db()
        self.assertEqual(jrbv_student.jrbv_age, 20)
        self.assertIsNone(jrbv_student.jrbv_email)
        self.assertEqual(jrbv_student.display_email, "shared@example.com")

    def test_course_filter_and_pagination(self):
        for index in range(11):
            Student.objects.create(
                first_name="Student",
                last_name=f"Person{index:02d}",
                jrbv_age=18,
                jrbv_course="BSCS" if index == 0 else "BSIT",
                jrbv_email=f"person{index}@example.com",
            )

        first_page = self.client.get(reverse("student_list"))
        self.assertEqual(len(first_page.context["jrbv_students"]), 10)
        self.assertEqual(first_page.context["jrbv_page"].paginator.count, 12)

        second_page = self.client.get(reverse("student_list"), {"page": 2})
        self.assertEqual(len(second_page.context["jrbv_students"]), 2)

        course_page = self.client.get(
            reverse("student_list"),
            {"course": "BSIT"},
        )
        self.assertEqual(course_page.context["jrbv_student_count"], 11)
        self.assertEqual(
            course_page.context["jrbv_students"][0].jrbv_course,
            "BSIT",
        )
        self.assertContains(course_page, "course=BSIT&amp;page=2")


class TeacherCRUDTests(TestCase):
    def test_teacher_list_separates_name_columns(self):
        Teacher.objects.create(
            first_name="Taylor",
            middle_name="Lee",
            last_name="Morgan",
            jrbv_subject="Science",
            jrbv_email="taylor.morgan@example.com",
        )
        response = self.client.get(reverse("teacher_list"))

        self.assertContains(response, "First name")
        self.assertContains(response, "Middle name")
        self.assertContains(response, "Last name")
        self.assertContains(response, ">Lee</td>")
        self.assertContains(response, ">Morgan</td>")
        self.assertContains(response, 'aria-label="Edit Taylor Lee Morgan"')
        self.assertContains(response, 'aria-label="Delete Taylor Lee Morgan"')

    def test_teacher_form_uses_clean_field_labels(self):
        response = self.client.get(reverse("teacher_create"))

        self.assertContains(response, "Subject<span")
        self.assertContains(response, "Email<span")
        self.assertNotContains(response, "Jrbv")

    def test_teacher_create_update_and_delete(self):
        create_response = self.client.post(
            reverse("teacher_create"),
            {
                "first_name": "Taylor",
                "middle_name": "",
                "last_name": "Morgan",
                "jrbv_subject": "Science",
                "jrbv_email": "taylor.morgan@example.com",
            },
        )
        self.assertRedirects(create_response, reverse("teacher_list"))

        teacher = Teacher.objects.get(jrbv_email="taylor.morgan@example.com")
        self.assertEqual(teacher.full_name, "Taylor Morgan")

        update_response = self.client.post(
            reverse("teacher_update", args=[teacher.pk]),
            {
                "first_name": "Taylor",
                "middle_name": "Lee",
                "last_name": "Morgan",
                "jrbv_subject": "Biology",
                "jrbv_email": "taylor.morgan@example.com",
            },
        )
        self.assertRedirects(update_response, reverse("teacher_list"))
        teacher.refresh_from_db()
        self.assertEqual(teacher.jrbv_subject, "Biology")
        self.assertEqual(teacher.full_name, "Taylor Lee Morgan")

        delete_response = self.client.post(
            reverse("teacher_delete", args=[teacher.pk])
        )
        self.assertRedirects(delete_response, reverse("teacher_list"))
        self.assertFalse(Teacher.objects.filter(pk=teacher.pk).exists())

    def test_teacher_email_is_unique(self):
        Teacher.objects.create(
            first_name="Taylor",
            last_name="Morgan",
            jrbv_subject="Science",
            jrbv_email="taylor.morgan@example.com",
        )
        response = self.client.post(
            reverse("teacher_create"),
            {
                "first_name": "Terry",
                "middle_name": "",
                "last_name": "Morgan",
                "jrbv_subject": "Math",
                "jrbv_email": "TAYLOR.MORGAN@example.com",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 1)

    def test_teacher_list_paginates_ten_records(self):
        for index in range(11):
            Teacher.objects.create(
                first_name="Teacher",
                last_name=f"Person{index:02d}",
                jrbv_subject="Science",
                jrbv_email=f"teacher{index}@example.com",
            )

        first_page = self.client.get(reverse("teacher_list"))
        self.assertEqual(len(first_page.context["jrbv_teachers"]), 10)
        self.assertEqual(first_page.context["jrbv_page"].paginator.count, 11)
