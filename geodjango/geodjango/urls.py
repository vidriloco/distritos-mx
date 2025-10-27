from django.contrib import admin
from django.urls import path, include, re_path
from world import api
from world.views import *
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static
from world import api
from world.views_categorized.management import *
from django.views.generic import RedirectView
from django.contrib.staticfiles.storage import staticfiles_storage
from world.admin import transportation_admin
from world.views_categorized.transports import *
from world.views_categorized.api import bike_report_favorite, vote_on_review, get_business_categories, get_business_location_stats, get_business_indicators, get_phone_locations_by_date, get_phone_locations_by_date_range, get_phone_locations_batches
from world.views_categorized.risks import *
from django.views.static import serve
import os

urlpatterns = [
    re_path(r'^media/(?P<path>.*)$', serve,{'document_root': settings.MEDIA_ROOT}),
    re_path(r'^static/(?P<path>.*)$', serve,{'document_root': settings.STATIC_ROOT}),
    path('', map_admin_page, name='map_admin_page'),
    path('explorar', map_admin_page, name='explorar_page'),
    path('explorar/', map_admin_page, name='explorar_page_with_slash'),
    path('negocios', map_admin_page, name='negocios_page'),
    path('negocios/review', map_admin_page, name='negocios_page'),
    path('negocios/stats', map_admin_page, name='negocios_page'),
    path('transporte', map_admin_page, name='transporte_page'),
    path('vivienda', map_admin_page, name='negocios_indicators_page'),
    path('negocios/', map_admin_page, name='negocios_page_with_slash'),
    path('acerca-de', map_admin_page, name='acerca_de_page'),
    path('acerca-de/', map_admin_page, name='acerca_de_page_with_slash'),

    # API for AGEBs
    path('api/agebs/all', get_all_agebs, name='get_all_agebs'),
    path('api/neighborhoods/all', get_all_neighborhoods, name='get_all_neighborhoods'),


    path('api/business/location/stats', get_business_location_stats, name='get_business_location_stats'),
    path('api/business/indicators', get_business_indicators, name='get_business_indicators'),
    
    # API for Business
    path('api/business/categories', get_business_categories, name='get_business_categories'),

    # API for Phone Locations
    path('api/phones/day/<str:date>', get_phone_locations_by_date, name='get_phone_locations_by_date'),
    path('api/phones/day/<str:date>.geojson', get_phone_locations_by_date, name='get_phone_locations_by_date_geojson'),
    path('api/phones/day/<str:date>.csv', get_phone_locations_by_date, name='get_phone_locations_by_date_csv'),
    path('api/phones/range/<str:start_date>/<str:end_date>', get_phone_locations_by_date_range, name='get_phone_locations_by_date_range'),
    path('api/phones/range/<str:start_date>/<str:end_date>.geojson', get_phone_locations_by_date_range, name='get_phone_locations_by_date_range_geojson'),
    path('api/phones/range/<str:start_date>/<str:end_date>.csv', get_phone_locations_by_date_range, name='get_phone_locations_by_date_range_csv'),
    path('api/phones/range/zip/<int:hour_num>/<str:start_date>/<str:end_date>.zip', get_phone_locations_batches, name='get_phone_locations_batches'),

    # Domain validation endpoint for SSL certificate
    path('.well-known/pki-validation/<str:filename>', serve_domain_validation, name='domain_validation'),

    # Serve JSON files from data/agebs/ directory
    re_path(r'^data/agebs/(?P<path>.*)$', serve, {
        'document_root': os.path.join(settings.BASE_DIR, 'data', 'agebs')
    }),

    re_path(r'^data/transports/(?P<path>.*)$', serve, {
        'document_root': os.path.join(settings.BASE_DIR, 'data', 'transports')
    }),
    
    path('admin/', admin.site.urls),
]   

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)