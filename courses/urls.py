from django.urls import path

from .views import (
    CourseCreateView,
    CourseDeleteView,
    CourseDetailView,
    CourseListView,
    CourseUpdateView,
    EnrollCourseView,
    EnrolledStudentsView,
    LessonCreateView,
    LessonDetailView,
    MarkLessonCompleteView,
    ModuleCreateView,
    QuizDetailView,
    QuizSubmitView,
    ReviewCreateView,
)

app_name = "courses"

urlpatterns = [
    path("", CourseListView.as_view(), name="list"),
    path("create/", CourseCreateView.as_view(), name="create"),
    path("<int:pk>/", CourseDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", CourseUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", CourseDeleteView.as_view(), name="delete"),
    path("<int:pk>/enroll/", EnrollCourseView.as_view(), name="enroll"),
    path("<int:pk>/review/", ReviewCreateView.as_view(), name="review"),
    path("<int:pk>/students/", EnrolledStudentsView.as_view(), name="students"),
    path("<int:course_pk>/modules/add/", ModuleCreateView.as_view(), name="module_add"),
    path("modules/<int:module_pk>/lessons/add/", LessonCreateView.as_view(), name="lesson_add"),
    path("lessons/<int:pk>/", LessonDetailView.as_view(), name="lesson_detail"),
    path("lessons/<int:pk>/complete/", MarkLessonCompleteView.as_view(), name="lesson_complete"),
    path("quizzes/<int:pk>/", QuizDetailView.as_view(), name="quiz_detail"),
    path("quizzes/<int:pk>/submit/", QuizSubmitView.as_view(), name="quiz_submit"),
]
