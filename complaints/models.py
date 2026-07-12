from django.db import models
from django.conf import settings
from rooms.models import Room


class Complaint(models.Model):
    CATEGORY_CHOICES = [
        ('plumbing',     'Plumbing'),
        ('electrical',   'Electrical'),
        ('furniture',    'Furniture'),
        ('housekeeping', 'Housekeeping'),
        ('internet',     'Internet / Network'),
        ('other',        'Other'),
    ]
    STATUS_CHOICES = [
        ('submitted',   'Submitted'),
        ('assigned',    'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved',    'Resolved'),
        ('closed',      'Closed'),
    ]
    PRIORITY_CHOICES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')]

    student         = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints')
    room            = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints')
    category        = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    priority        = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    description     = models.TextField()
    status          = models.CharField(max_length=15, choices=STATUS_CHOICES, default='submitted')
    resolution_note = models.TextField(blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)
    resolved_at     = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"[{self.priority.upper()}] {self.category} — {self.student.name} ({self.status})"

    class Meta:
        db_table = 'complaints'
        ordering = ['-created_at']


# ── Views ──────────────────────────────────────────────────────────────────────
from rest_framework import serializers, generics, permissions
from rest_framework.response import Response
from django.utils import timezone


class ComplaintSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    room_number  = serializers.CharField(source='room.room_number', read_only=True)

    class Meta:
        model = Complaint
        fields = '__all__'
        read_only_fields = ['student', 'status', 'created_at', 'updated_at', 'resolved_at']


class ComplaintListCreateView(generics.ListCreateAPIView):
    """GET: list own complaints. POST: submit new complaint."""
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Complaint.objects.all()
        return Complaint.objects.filter(student=user)

    def perform_create(self, serializer):
        # Auto-link current room
        allocation = self.request.user.allocations.filter(status='active').first()
        room = allocation.room if allocation else None
        serializer.save(student=self.request.user, room=room)


class ComplaintStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/complaints/{id}/status/ — admin only"""
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Complaint.objects.all()

    def perform_update(self, serializer):
        status = self.request.data.get('status')
        resolved_at = timezone.now() if status in ('resolved', 'closed') else None
        serializer.save(resolved_at=resolved_at)
