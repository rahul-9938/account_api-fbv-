from django.urls import path
from . import views

urlpatterns = [
    # DRF APIs
    path('api/todos/', views.todo_list_create, name='api-todo-list-create'),
    path('api/todos/<int:pk>/', views.todo_detail, name='api-todo-detail'),

    # Full-stack pages (HTML + AJAX)
    path('', views.todo_page, name='todo-page'),  # 👈 Add this line
    path('todos/', views.todo_page, name='todo-page'),
    path('create/', views.create_todo, name='create-todo'),
    path('update/<int:pk>/', views.update_todo, name='update-todo'),
    path('delete/<int:pk>/', views.delete_todo, name='delete-todo'),
]
