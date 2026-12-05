from django.urls import path

from . import views

urlpatterns = [
    path('', views.check_search, name='check_search'),
    path('event/<str:event_id>/', views.event_comments, name='event_comments'),
    path('comment/<int:id>/edit/', views.update_comment, name='update_comment'),
    path('comment/<int:id>/delete/', views.delete_comment, name='delete_comment'),
    path('comments/', views.all_comments, name='all_comments')]