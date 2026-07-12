from django.urls import path
from . import views

urlpatterns = [
    path('',
         views.FeeListCreateView.as_view(),
         name='fee-list-create'),

    path('<int:pk>/',
         views.FeeDetailView.as_view(),
         name='fee-detail'),

    path('<int:pk>/pay/',
         views.FeePayView.as_view(),
         name='fee-pay'),

    path('<int:pk>/receipt/',
         views.FeeReceiptView.as_view(),
         name='fee-receipt'),
]