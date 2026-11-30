from django.urls import path

from . import views

app_name = 'books'

urlpatterns = [
    path('', views.catalog_view, name='catalog'),
    path('my-books/', views.my_listings, name='my_listings'),
    path('books/new/', views.book_create, name='create'),
    path('books/<int:pk>/', views.book_detail, name='detail'),
    path('books/<int:pk>/edit/', views.book_update, name='update'),
    path('books/<int:pk>/delete/', views.book_delete, name='delete'),
    path('books/<int:pk>/inquiries/<int:inquiry_id>/', views.update_inquiry_status, name='inquiry_action'),
]
