from django.shortcuts import render

def login_view(request):
    return render(request, 'hostel/login.html')

def dashboard_view(request):
    return render(request, 'hostel/dashboard.html')

def rooms_view(request):
    return render(request, 'hostel/rooms.html')

def fees_view(request):
    return render(request, 'hostel/fees.html')

def complaints_view(request):
    return render(request, 'hostel/complaints.html')

def visitors_view(request):
    return render(request, 'hostel/visitors.html')
