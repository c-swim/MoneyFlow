from django.contrib import admin
from django.urls import path
from main import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('add/', views.add_entry, name='add_entry'),
    path('add-category/', views.add_category, name='add_category'),
    path('category-sum/', views.catergory_sum, name'category_sum'),
]
