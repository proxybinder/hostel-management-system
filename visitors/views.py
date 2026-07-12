from rest_framework import generics, views, permissions
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError # <--- Add this import
from django.utils import timezone
from .models import VisitorLog
from rest_framework import serializers


class VisitorSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.name', read_only=True)
    student_email = serializers.CharField(source='student.user.email', read_only=True)

    class Meta:
        model = VisitorLog
        fields = '__all__'
        # ADD 'student' TO THIS LIST
        read_only_fields = ['student', 'check_in', 'check_out', 'status', 'created_at']


class VisitorLogListView(generics.ListAPIView):
    serializer_class = VisitorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return VisitorLog.objects.all()
        # Student sees only their own visitor requests
        if hasattr(user, 'student_data'):
            return VisitorLog.objects.filter(student=user.student_data)
        return VisitorLog.objects.none()


class VisitorRequestView(generics.CreateAPIView):
    """Student submits a visitor request."""
    serializer_class = VisitorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        if not hasattr(user, 'student_data'):
            from rest_framework.exceptions import ValidationError
            raise ValidationError({'detail': 'Only students can submit visitor requests.'})
        serializer.save(student=user.student_data, status='pending')


class VisitorApproveView(views.APIView):
    """Admin approves a pending visitor request."""
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            log = VisitorLog.objects.get(pk=pk)
        except VisitorLog.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        log.status = 'approved'
        log.check_in = timezone.now()
        log.save()
        return Response({'message': 'Visitor approved and checked in.', 'check_in': log.check_in})


class VisitorRejectView(views.APIView):
    """Admin rejects a pending visitor request."""
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            log = VisitorLog.objects.get(pk=pk)
        except VisitorLog.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        log.status = 'rejected'
        log.notes = request.data.get('notes', '')
        log.save()
        return Response({'message': 'Visitor request rejected.'})


class VisitorCheckOutView(views.APIView):
    """Admin checks out an approved visitor."""
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            log = VisitorLog.objects.get(pk=pk)
        except VisitorLog.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        log.check_out = timezone.now()
        log.status = 'checked_out'
        log.save()
        return Response({'message': 'Visitor checked out.', 'check_out': log.check_out})