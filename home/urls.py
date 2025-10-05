from django.contrib import admin
from django.urls import path


from home import views
urlpatterns = [
    path("", views.home, name='home'),
    path("upload/", views.upload, name='upload'),
    path("view_data/", views.view_data, name='view_data'),
    path("train/", views.train, name='train'),
    path("predict/", views.predict, name='predict'),
    path("register/", views.register, name='register'),
    path("login/", views.login, name='login'),
     path("services/", views.services, name='services'),
    path("about/", views.about, name='about'),
    path("contactus/", views.contactus, name='contactus'),
    path("links/", views.links, name='links'),
    path("graph/", views.graph, name='graph'),
     path("admin/", views.graph, name='admin'),
]



