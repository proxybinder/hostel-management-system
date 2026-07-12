from django.urls import path
from . import views

urlpatterns = [
    path('',
         views.RoomListCreateView.as_view(),
         name='room-list-create'),

    path('<int:pk>/',
         views.RoomDetailView.as_view(),
         name='room-detail'),

    path('allocations/',
         views.AllocationListCreateView.as_view(),
         name='allocation-list-create'),

    path('allocations/<int:pk>/',
         views.AllocationDetailView.as_view(),
         name='allocation-detail'),
]