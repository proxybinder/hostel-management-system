from rest_framework import generics, permissions, views
from rest_framework.response import Response
from django.http import HttpResponse
from .models import FeeRecord, generate_receipt_pdf
from rest_framework import serializers


class FeeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = FeeRecord
        fields = '__all__'
        read_only_fields = ['status', 'paid_date', 'receipt_no']


class FeeListCreateView(generics.ListCreateAPIView):
    serializer_class = FeeSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return FeeRecord.objects.all()
        return FeeRecord.objects.filter(student=user)


class FeeDetailView(generics.RetrieveAPIView):
    serializer_class = FeeSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = FeeRecord.objects.all()


class FeePayView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            fee = FeeRecord.objects.get(pk=pk, student=request.user)
        except FeeRecord.DoesNotExist:
            return Response({'error': 'Fee record not found.'}, status=404)
        if fee.status == 'paid':
            return Response({'error': 'This fee has already been paid.'}, status=400)
        fee.mark_paid()
        return Response({'message': 'Payment successful.', 'receipt_no': fee.receipt_no})


class FeeReceiptView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            fee = FeeRecord.objects.get(pk=pk, student=request.user)
        except FeeRecord.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        if fee.status != 'paid':
            return Response({'error': 'Receipt only available for paid fees.'}, status=400)
        pdf = generate_receipt_pdf(fee)
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="receipt_{fee.receipt_no}.pdf"'
        return response