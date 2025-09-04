from django.urls import path
from .views.auth_views import (
    StudentSignupView, 
    CompanySignupView, 
    UserLoginView, 
    UserLogoutView, 
    TokenRefreshView, 
    UserProfileView
)

urlpatterns = [
    path('student/signup/', StudentSignupView.as_view(), name='student_signup'),
    path('company/signup/', CompanySignupView.as_view(), name='company_signup'),
    path('login/', UserLoginView.as_view(), name='user_login'),
    path('logout/', UserLogoutView.as_view(), name='user_logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', UserProfileView.as_view(), name='user_profile'),
]