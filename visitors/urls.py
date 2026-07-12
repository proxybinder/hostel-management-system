from django.urls import path
from . import views

urlpatterns = [
    path('',                    views.VisitorLogListView.as_view(),  name='visitor-list'),
    path('request/',            views.VisitorRequestView.as_view(),  name='visitor-request'),
    path('<int:pk>/approve/',   views.VisitorApproveView.as_view(),  name='visitor-approve'),
    path('<int:pk>/reject/',    views.VisitorRejectView.as_view(),   name='visitor-reject'),
    path('<int:pk>/checkout/',  views.VisitorCheckOutView.as_view(), name='visitor-checkout'),
]