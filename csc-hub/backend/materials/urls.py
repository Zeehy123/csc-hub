from django.urls import path

from . import views

urlpatterns = [
    path('materials/', views.MaterialListCreateView.as_view()),
    path('materials/ai-status/', views.AIStatusView.as_view()),
    path('materials/questions/<int:pk>/', views.GeneratedQuestionDeleteView.as_view()),
    path('materials/<int:pk>/', views.MaterialDetailView.as_view()),
    path('materials/<int:pk>/insight/', views.InsightView.as_view()),
    path('materials/<int:pk>/ask/', views.AskView.as_view()),
    path('materials/<int:pk>/generate/', views.GenerateView.as_view()),
    path('materials/<int:pk>/questions/', views.MaterialQuestionsView.as_view()),
]
