"""
Root URL Configuration for ICDS 2.0 Platform.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django Admin Interface
    path('admin/', admin.site.urls),

    # Authentication
    path('accounts/', include('accounts.urls')),

    # Administrative & Operational Management Portal
    path('portal/dashboard/', include('dashboard.urls')),
    path('portal/centres/', include('centres.urls')),
    path('portal/beneficiaries/', include('beneficiaries.urls')),
    path('portal/growth/', include('growth.urls')),
    path('portal/immunization/', include('immunization.urls')),
    path('portal/maternal/', include('maternal.urls')),
    path('portal/nutrition/', include('nutrition.urls')),
    path('portal/attendance/', include('attendance.urls')),
    path('portal/inventory/', include('inventory.urls')),
    path('portal/followups/', include('followups.urls')),
    path('portal/outcomes/', include('outcomes.urls')),
    path('portal/alerts/', include('notifications.urls')),
    path('portal/reports/', include('reports.urls')),

    # REST APIs (v1)
    path('api/v1/', include('api.urls')),

    # Public Citizen Nutrition, Awareness & GIS Portal (Root Level)
    path('', include('awareness.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
