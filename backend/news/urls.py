from django.urls import path
from . import views


urlpatterns = [
    path('search/', views.search_news, name="search_news"),
    path('', views.get_news_list),
]
