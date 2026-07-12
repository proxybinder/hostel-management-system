from rest_framework import generics, permissions, serializers
from rest_framework.exceptions import ValidationError, PermissionDenied
from .models import Room, Allocation

# 1. SERIALIZERS
class RoomSerializer(serializers.ModelSerializer):
    occupied_count = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = '__all__'

    def get_occupied_count(self, obj):
        return obj.occupied_count()

class AllocationSerializer(serializers.ModelSerializer):
    # Access: Allocation -> StudentProfile -> User -> Name
    student_name = serializers.CharField(source='student.user.name', read_only=True)
    room_number  = serializers.CharField(source='room.room_number', read_only=True)

    class Meta:
        model = Allocation
        fields = '__all__'

# 2. ROOM VIEWS
class RoomListCreateView(generics.ListCreateAPIView):
    serializer_class = RoomSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = Room.objects.all()
        room_type = self.request.query_params.get('type')
        floor = self.request.query_params.get('floor')
        if room_type:
            qs = qs.filter(room_type=room_type)
        if floor:
            qs = qs.filter(floor=floor)
        return qs

class RoomDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Room.objects.all()

# 3. ALLOCATION VIEWS
class AllocationListCreateView(generics.ListCreateAPIView):
    serializer_class = AllocationSerializer
    # Allow students to hit the endpoint so they can see their own data
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Admins see everything
        if user.is_staff or user.role == 'admin':
            return Allocation.objects.all()
        
        # Students see only their active allocation
        if hasattr(user, 'student_data'):
            return Allocation.objects.filter(student=user.student_data, status='active')
        
        return Allocation.objects.none()

    def perform_create(self, serializer):
        # Only admins can actually perform the creation/allocation
        if not self.request.user.is_staff:
            raise PermissionDenied("Only admins can allocate rooms.")
            
        try:
            serializer.save()
        except ValueError as e:
            raise ValidationError({'detail': str(e)})

class AllocationDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = AllocationSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Allocation.objects.all()

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Allocation.objects.all()
        # Ensure students can only see details of their own allocation
        return Allocation.objects.filter(student__user=user)