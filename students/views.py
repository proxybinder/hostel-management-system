from rest_framework import serializers, generics, permissions, views
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, StudentProfile
import django.contrib.auth as auth

# 1. Registration Serializer (Handles User + Profile Creation)
class StudentRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    # These fields go into the StudentProfile table
    phone = serializers.CharField(required=False, allow_blank=True)
    course = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'password', 'phone', 'course']

    def create(self, validated_data):
        # Extract profile-specific data
        phone = validated_data.pop('phone', '')
        course = validated_data.pop('course', '')
        password = validated_data.pop('password')
        
        # 1. Create the User account
        user = User.objects.create_user(
            password=password, 
            role='student', 
            **validated_data
        )
        
        # 2. Create the associated StudentProfile 
        # (This triggers the sequential ID/Roll No logic in models.py)
        StudentProfile.objects.create(
            user=user, 
            phone=phone, 
            course=course
        )
        
        return user

# 2. Login View
class EmailTokenObtainPairView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({'error': 'Email and password are required.'}, status=400)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'No account found with these credentials'}, status=401)

        if not user.check_password(password):
            return Response({'detail': 'Invalid credentials'}, status=401)

        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })

# 3. Profile Serializer (For viewing/updating data)
class StudentProfileSerializer(serializers.ModelSerializer):
    student_id = serializers.CharField(source='student_data.student_id', read_only=True)
    roll_number = serializers.CharField(source='student_data.roll_number', read_only=True)
    phone = serializers.CharField(source='student_data.phone', required=False)
    course = serializers.CharField(source='student_data.course', required=False)
    profile_id = serializers.SerializerMethodField()

    def get_profile_id(self, obj):
        if hasattr(obj, 'student_data'):
            return obj.student_data.id
        return None

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'phone', 'roll_number', 'course', 'role', 'student_id', 'is_staff', 'profile_id']
        read_only_fields = ['id', 'email', 'role']

# 4. Final Views
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = StudentRegisterSerializer
    permission_classes = [permissions.AllowAny]

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

class StudentListView(generics.ListAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = User.objects.filter(role='student').order_by('name')

class AdminStatsView(views.APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        from rooms.models import Room
        from complaints.models import Complaint
        return Response({
            'total_students': User.objects.filter(role='student').count(),
            'available_rooms': Room.objects.filter(status='available').count(),
            'full_rooms': Room.objects.filter(status='full').count(),
            'open_complaints': Complaint.objects.exclude(status__in=['resolved', 'closed']).count(),
        })