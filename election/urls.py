from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Admas Student Union Elections"
admin.site.site_title = "Admas Elections"
admin.site.index_title = "Manage the election"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("students/", include("students.urls")),
    path("results/", include("results.urls")),
    path("", include("nominees.urls")),
]

# Django serves uploads only while DEBUG is on; in production the web server does it.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
