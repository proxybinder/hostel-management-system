from rest_framework import generics, permissions
from rest_framework.response import Response
from django.utils import timezone
from .models import Complaint
from rest_framework import serializers


class ComplaintSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    room_number  = serializers.CharField(source='room.room_number', read_only=True)

    class Meta:
        model = Complaint
        fields = '__all__'
        # ADD 'room' to read_only_fields
        read_only_fields = ['student', 'room', 'status', 'created_at', 'updated_at', 'resolved_at']


class ComplaintListCreateView(generics.ListCreateAPIView):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Complaint.objects.all()
        return Complaint.objects.filter(student=user)

    def perform_create(self, serializer):
        user = self.request.user
        room = None
        
        # 1. Check if the user has a StudentProfile (student_data)
        if hasattr(user, 'student_data'):
            # 2. Look for the active allocation via the profile
            # Note: Ensure the ForeignKey in rooms.models.Allocation 
            # points to StudentProfile and has related_name='allocations'
            allocation = user.student_data.allocations.filter(status='active').first()
            if allocation:
                room = allocation.room
        
        # 3. Save with the student and the (optional) room
        serializer.save(student=user, room=room)


class ComplaintDetailView(generics.RetrieveAPIView):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Complaint.objects.all()


class ComplaintStatusUpdateView(generics.UpdateAPIView):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Complaint.objects.all()
    http_method_names = ['patch']

    def patch(self, request, *args, **kwargs):
        complaint = self.get_object()
        new_status = request.data.get('status')
        resolution_note = request.data.get('resolution_note', '')

        if new_status:
            complaint.status = new_status
            if new_status in ('resolved', 'closed'):
                from django.utils import timezone
                complaint.resolved_at = timezone.now()
            if resolution_note:
                complaint.resolution_note = resolution_note
            complaint.save()

        serializer = self.get_serializer(complaint)
        return Response(serializer.data)

    def perform_update(self, serializer):
        status = self.request.data.get('status')
        resolved_at = timezone.now() if status in ('resolved', 'closed') else None
        serializer.save(resolved_at=resolved_at)