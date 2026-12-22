from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import path, include
from django.views.i18n import JavaScriptCatalog

admin.site.site_header = 'Sale Point Admin'
admin.site.site_title = 'Sale Point Admin'
admin.site.index_title = 'Sale Point Admin'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('', include('crm.urls')),
    path('', include('stock.urls')),
    path('', include('sale.urls')),
    path('', include('report.urls')),
    path('', include('finance.urls')),
    path('', include('purchase.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='main/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('jsi18n/', JavaScriptCatalog.as_view(), name='javascript-catalog'),  # for date time wizards
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
