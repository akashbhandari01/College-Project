from .models import Enrollment


def enrollment_count(request):
    if request.user.is_authenticated and request.user.is_student:
        return {"active_enrollment_count": Enrollment.objects.filter(user=request.user).count()}
    return {"active_enrollment_count": 0}
