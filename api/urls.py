from django.urls import path, include
from rest_framework import routers
from .views import (
    CollegeViewSet, DepartmentViewSet, UsersViewSet, RolesViewSet,
    LoginViewSet, NotificationViewSet, ClassViewSet, SubjectsViewSet,
    StudentViewSet, TeacherAssignmentViewSet, SessionViewSet,
    AttendanceViewSet, VirtualRoomViewSet
)
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

router = routers.DefaultRouter()
router.register(r'colleges', CollegeViewSet)
router.register(r'departments', DepartmentViewSet)
router.register(r'users', UsersViewSet)
router.register(r'roles', RolesViewSet)
router.register(r'notifications', NotificationViewSet)
router.register(r'classes', ClassViewSet)
router.register(r'subjects', SubjectsViewSet)
router.register(r'students', StudentViewSet)
router.register(r'teacher-assignments', TeacherAssignmentViewSet)
router.register(r'sessions', SessionViewSet)
router.register(r'attendance', AttendanceViewSet)
router.register(r'virtual-rooms', VirtualRoomViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('login/authenticate/', LoginViewSet.as_view({'post': 'authenticate'}), name='login-authenticate'),
    path('login/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('login/verify/', TokenVerifyView.as_view(), name='token-verify'),
]
