from django import forms

from .models import Student, Teacher


class PersonForm(forms.ModelForm):
    first_name = forms.CharField(
        label="First name",
        min_length=2,
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "given-name"}),
    )
    middle_name = forms.CharField(
        label="Middle name",
        required=False,
        empty_value=None,
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "additional-name"}),
    )
    last_name = forms.CharField(
        label="Last name",
        min_length=3,
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "family-name"}),
    )
    jrbv_email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email"}),
    )

    def clean_jrbv_email(self):
        return self.cleaned_data["jrbv_email"].strip().lower()


class StudentForm(PersonForm):
    year_level = forms.ChoiceField(
        choices=Student.YEAR_LEVEL_CHOICES,
        label="Year level",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Student
        fields = (
            "first_name",
            "middle_name",
            "last_name",
            "jrbv_age",
            "year_level",
            "jrbv_course",
            "jrbv_email",
        )
        widgets = {
            "jrbv_age": forms.NumberInput(attrs={"class": "form-control"}),
            "jrbv_course": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.legacy_email and not self.instance.jrbv_email:
            self.fields["jrbv_email"].required = False
            self.initial["jrbv_email"] = self.instance.legacy_email

    def clean_jrbv_email(self):
        email = self.cleaned_data.get("jrbv_email")
        if self.instance.legacy_email and (
            not email or email.strip().lower() == self.instance.legacy_email.strip().lower()
        ):
            return None
        return email.strip().lower() if email else email

    def save(self, commit=True):
        student = super().save(commit=False)
        if student.jrbv_email:
            student.legacy_email = None
        if commit:
            student.save()
            self.save_m2m()
        return student


class TeacherForm(PersonForm):
    class Meta:
        model = Teacher
        fields = ("first_name", "middle_name", "last_name", "jrbv_subject", "jrbv_email")
        widgets = {
            "jrbv_subject": forms.TextInput(attrs={"class": "form-control"}),
        }
