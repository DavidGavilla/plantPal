from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # API docs: /api/schema/ is the raw OpenAPI file, /api/docs/ is the Swagger page to try endpoints.
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('admin/', admin.site.urls),
    # Accounts: register, login, refresh, me (see user/urls.py).
    # include() joins the prefixes: 'api/auth/' + 'login/' -> /api/auth/login/
    path('api/auth/', include('user.urls')),
    path('api/', include('plant.urls')),
    path('api/', include('diagnosis.urls')),
    path('api/', include('schedule.urls')),
]
