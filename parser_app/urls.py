from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.upload_view, name='upload'),
    path('candidate/delete/<int:pk>/', views.delete_candidate_view, name='delete_candidate'),
    path('result/<int:pk>/', views.result_view, name='result'),
]