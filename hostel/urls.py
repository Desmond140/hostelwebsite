"""
URL configuration for podlux project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views

urlpatterns = [
    path('book/', views.book_a_bed, name='book_a_bed'),
    path('account/', views.account, name='account'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('manager/update/<int:booking_id>/<str:new_status>/', views.update_booking_status, name='update_status'),
    path('payment/<int:booking_id>/', views.initiate_payment, name='payment'),
    path('invoice/<int:booking_id>/', views.download_invoice, name='download_invoice'),
    path('contact/', views.contact_us, name='contact_us'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('amenities/', views.amenities_page, name='amenities'),
    path('book/', views.book_a_bed, name='book_a_bed'),
    path('calendar/', views.room_calendar, name='room_calendar'),
]

