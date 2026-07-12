from django.urls import path
from . import views

urlpatterns = [
    path('',
         views.ComplaintListCreateView.as_view(),
         name='complaint-list-create'),

    path('<int:pk>/',
         views.ComplaintDetailView.as_view(),
         name='complaint-detail'),

    path('<int:pk>/status/',
         views.ComplaintStatusUpdateView.as_view(),
         name='complaint-status'),
]