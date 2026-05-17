from django.urls import path
from core.views import ai_chat, ai_check, clear_chat_history
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('news/', views.news_list, name='news_list'),
    path('news/<slug:slug>/', views.news_detail, name='article_detail'), 
    path('catalog/', views.catalog_home, name='catalog_home'),
    path('catalog/category/<slug:slug>/', views.product_category, name='product_category'),
    path('catalog/category/<slug:category_slug>/<slug:subcategory_slug>/', views.product_subcategory, name='product_subcategory'),
    path('catalog/product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('search/', views.search, name='search'),
    path('contacts/', views.contacts, name='contacts'),
    path('about/', views.about, name='about'),
    path('ai/chat/', ai_chat, name='ai_chat'),
    path('ai/check/', ai_check, name='ai_check'),
    path('ai/clear/', clear_chat_history, name='clear_chat_history'),
]