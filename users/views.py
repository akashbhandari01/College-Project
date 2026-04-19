from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, RedirectView, TemplateView

from courses.models import Course, Enrollment

from .forms import BootstrapAuthenticationForm, UserRegisterForm


class RegisterView(CreateView):
    template_name = "registration/register.html"
    form_class = UserRegisterForm
    success_url = reverse_lazy("users:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Welcome to StudyBuddy. Your account is ready.")
        return response


class RoleAwareLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = BootstrapAuthenticationForm

    def get_success_url(self):
        return self.request.user.get_dashboard_url()


class DashboardRedirectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        return self.request.user.get_dashboard_url()


class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "users/student_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_instructor:
            return redirect("users:instructor_dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["enrollments"] = (
            Enrollment.objects.select_related("course", "course__instructor")
            .filter(user=self.request.user)
            .order_by("-enrolled_at")
        )
        return context


class InstructorDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "users/instructor_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_student:
            return redirect("users:student_dashboard")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        courses = Course.objects.filter(instructor=self.request.user)
        context["courses"] = courses
        context["total_students"] = Enrollment.objects.filter(course__in=courses).count()
        return context
