from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from students.views import EmailTokenObtainPairView
import core_views   # <-- import the views file you created

urlpatterns = [
    # Frontend pages
    path('',           core_views.login_view,      name='home'),
    path('login/',     core_views.login_view,       name='login'),
    path('dashboard/', core_views.dashboard_view,   name='dashboard'),
    path('rooms/',     core_views.rooms_view,        name='rooms'),
    path('fees/',      core_views.fees_view,         name='fees'),
    path('complaints/', core_views.complaints_view,  name='complaints'),
    path('visitors/',  core_views.visitors_view,     name='visitors'),

    # Django admin
    path('admin/', admin.site.urls),

    # API endpoints
    path('api/auth/token/',         EmailTokenObtainPairView.as_view(), name='token_obtain'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(),         name='token_refresh'),
    path('api/students/',           include('students.urls')),
    path('api/rooms/',              include('rooms.urls')),
    path('api/fees/',               include('fees.urls')),
    path('api/complaints/',         include('complaints.urls')),
    path('api/visitors/',           include('visitors.urls')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)