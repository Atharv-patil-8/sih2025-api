from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import check_password
from .models import (
    College, Department, Users, Roles, Notification,
    Class, Subjects, Student, TeacherAssignment, Session,
    Attendance, VirtualRoom
)
from .serializers import (
    CollegeSerializer, DepartmentSerializer, UsersSerializer, RolesSerializer,
    NotificationSerializer, ClassSerializer, SubjectsSerializer,
    StudentSerializer, TeacherAssignmentSerializer, SessionSerializer,
    AttendanceSerializer, VirtualRoomSerializer
)

# ---------------- College ----------------
class CollegeViewSet(viewsets.ModelViewSet):
    queryset = College.objects.all()
    serializer_class = CollegeSerializer

# ---------------- Department ----------------
class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

# ---------------- Roles ----------------
class RolesViewSet(viewsets.ModelViewSet):
    queryset = Roles.objects.all()
    serializer_class = RolesSerializer

# ---------------- Users ----------------
class UsersViewSet(viewsets.ModelViewSet):
    queryset = Users.objects.all()
    serializer_class = UsersSerializer

    def perform_create(self, serializer):
        password = serializer.validated_data.get('password')
        if password:
            serializer.save(password=make_password(password))
        else:
            serializer.save()

# ---------------- Login with JWT ----------------
class LoginViewSet(viewsets.ViewSet):
    """
    Authentication using Users table and JWT token generation.
    """

    @action(detail=False, methods=["post"])
    def authenticate(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response(
                {"success": False, "error": "Email and password required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = Users.objects.filter(email=email).first()
        if user and check_password(password, user.password):
            # Manually generate JWT token since Users is not an AbstractBaseUser
            refresh = RefreshToken()
            refresh["user_id"] = user.id
            refresh["email"] = user.email
            refresh["role"] = user.role_id if user.role else None
            refresh["college_id"] = user.college_id if user.college else None

            return Response(
                {
                    "success": True,
                    "user_id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "college_id": user.college.id if user.college else None,
                    "access_token": str(refresh.access_token),
                    "refresh_token": str(refresh),
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {"success": False, "error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

# ---------------- Notification ----------------
class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

# ---------------- Class ----------------
class ClassViewSet(viewsets.ModelViewSet):
    queryset = Class.objects.all()
    serializer_class = ClassSerializer

# ---------------- Subjects ----------------
class SubjectsViewSet(viewsets.ModelViewSet):
    queryset = Subjects.objects.all()
    serializer_class = SubjectsSerializer

# ---------------- Student ----------------
class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('user', 'class_obj').all()
    serializer_class = StudentSerializer

# ---------------- Teacher Assignment ----------------
class TeacherAssignmentViewSet(viewsets.ModelViewSet):
    queryset = TeacherAssignment.objects.select_related('teacher', 'class_obj', 'subject').all()
    serializer_class = TeacherAssignmentSerializer

# ---------------- Session ----------------
class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.select_related('class_obj', 'subject', 'teacher').all()
    serializer_class = SessionSerializer

# ---------------- Attendance ----------------
class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related('student', 'session', 'college').all()
    serializer_class = AttendanceSerializer

    def create(self, request, *args, **kwargs):
        session_id = request.data.get('session')
        student_id = request.data.get('student')

        if Attendance.objects.filter(session_id=session_id, student_id=student_id).exists():
            return Response({"success": False, "error": "Attendance already marked for this session"},
                            status=status.HTTP_400_BAD_REQUEST)

        return super().create(request, *args, **kwargs)

# ---------------- Virtual Room ----------------
class VirtualRoomViewSet(viewsets.ModelViewSet):
    queryset = VirtualRoom.objects.all()
    serializer_class = VirtualRoomSerializer

    @action(detail=True, methods=["get"])
    def check_access(self, request, pk=None):
        room = self.get_object()
        lat = request.query_params.get("lat")
        lng = request.query_params.get("lng")

        if not lat or not lng:
            return Response({"can_access": False, "reason": "Location not provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            lat = float(lat)
            lng = float(lng)
        except ValueError:
            return Response({"can_access": False, "reason": "Invalid latitude/longitude"}, status=status.HTTP_400_BAD_REQUEST)

        # Simple circular boundary check
        distance_sq = (lat - room.center_lat) ** 2 + (lng - room.center_long) ** 2
        can_access = distance_sq <= room.radius ** 2

        return Response({
            "can_access": can_access,
            "reason": "Inside virtual room" if can_access else "Outside virtual room"
        }, status=status.HTTP_200_OK)
