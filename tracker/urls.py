from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('log-mood/', views.log_mood, name='log_mood'),
    path('journal/', views.journal, name='journal'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('profile/', views.profile, name='profile'),
    path('achievements/', views.achievements, name='achievements'),
    path('register/', views.register, name='register'),
    path('test-static/', views.test_static, name='test_static'),
]