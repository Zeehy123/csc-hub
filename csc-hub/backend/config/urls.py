from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/', include('courses.urls')),
    path('api/', include('community.urls')),
    path('api/', include('materials.urls')),
    path('api/exams/', include('exams.urls')),
]
