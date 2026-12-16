from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Existing Account URLs
    path('', include('accounts.urls')),

    # Internship API URLs
    path('', include('internships.urls')),

    # DRF Browsable API Login
    path('api-auth/', include('rest_framework.urls')),
]
