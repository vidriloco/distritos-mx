from django.shortcuts import render

def map_admin_page(request):
    return render(request, 'map-admin/index.html', {})