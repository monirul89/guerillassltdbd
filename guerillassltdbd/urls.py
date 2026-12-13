

from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.home, name='home'),  
    path('gallery/', views.gallery, name='gallery'),  
    path('services/', views.our_services, name='our_services'), 
    path('services/<slug:slug>/', views.services_detail, name='services_detail'),
    path('blogs/', views.blogs, name='blogs'),  
    path('pricing/', views.pricing, name='pricing'),  
    path('about/', views.about_us, name='about_us'),  
    path('contact/', views.contact_us, name='contact_us'),  
    path('blogs/', views.blogs, name='blogs'),  
    path('blogs/<str:category_slug>/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('news_letter/', views.news_letter, name='news_letter'),  
    path('submit-consultation/', views.submit_consultation, name='submit_consultation'),
    path('mail_send_b/', views.mail_send_b, name='mail_send_b'),    

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

