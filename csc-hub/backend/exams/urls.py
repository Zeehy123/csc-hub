from django.urls import path

from . import views

urlpatterns = [
    path('attempts/', views.AttemptListCreateView.as_view()),
    path('attempts/<int:pk>/', views.AttemptDetailView.as_view()),
    path('attempts/<int:pk>/submit/', views.AttemptSubmitView.as_view()),
    path('items/<int:pk>/model/', views.ItemModelAnswerView.as_view()),
    path('progress/', views.ProgressView.as_view()),
]
