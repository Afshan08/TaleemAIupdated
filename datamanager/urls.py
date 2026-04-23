from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('test/', views.entry_test, name='entry_test'),
    path('results/', views.result_of_entry_test, name='results'),
    path("entry_test_results_api/<str:user_id>/", views.get_entry_test_results_api, name="entry_test_results_api"),
    path("user_test_data_api/<str:user_id>/", views.get_user_test_data_api, name="user_test_data_api"),
    path('students/', views.students, name='students'),
    path('about/', views.contacts, name='about'),
    path('leaderboard', views.leaderboard, name='leaderboard'),
    path('profile/', views.profile, name='profile'),
    path('chat/', views.chat_view, name='chat'),
]
