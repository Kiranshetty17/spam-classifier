from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),

    # 🔐 Auth
    path('login/', views.login_view),
    path('register/', views.register_view),
    path('logout/', views.logout_view),

    # 🤖 Prediction
    path('predict/', views.predict_view),

    # 📊 History
    path('history/', views.history_view),
]
