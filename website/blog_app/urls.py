from django.urls import path

from . import views


urlpatterns = [
    path('', views.render_home_page, name='home'),
    path('about/', views.render_about_page, name='about'),
    path('products/', views.render_products_page, name='products'),
    path('registration/', views.render_registration_page, name='registration'),
    path('login/', views.render_login_page, name='login'),
    path('products/<slug:slug>/', views.render_product_detail_page,name='product_detail'),
    path('logout/', views.user_logout, name='logout'),
    path('search/', views.search, name='search'),
    path('profile/', views.profile_page, name='profile'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('favorites/toggle/<int:pk>/', views.add_to_favorites, name='toggle_favorite'),
    path('favorites/', views.favorites_view, name='favorites_view'),
    path('favorites/remove/<int:pk>/', views.remove_from_favorites, name='remove_favorite'),
    path('cart/update/<int:pk>/<str:action>/', views.update_cart_item, name='update_cart_item')

    
]