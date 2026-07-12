from django.urls import path
from . import views

urlpatterns = [
    path('register/',     views.RegisterView.as_view(),     name='student-register'),
    path('profile/',      views.ProfileView.as_view(),      name='student-profile'),
    path('admin/stats/',  views.AdminStatsView.as_view(),   name='admin-stats'),
    path('',              views.StudentListView.as_view(),   name='student-list'),
]