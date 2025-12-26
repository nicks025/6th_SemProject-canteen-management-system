from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', include('base.urls')),
    path('canteen/', include('canteen.urls')),
    path('admin/', admin.site.urls),
] + static(settings.STATIC_URL, document_root=settings.BASE_DIR / "static") + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
