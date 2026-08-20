from django.urls import path
from django.contrib.auth import views as auth_views

from .views import (
    SignupView,
    VerifyEmailOTPView,
    UserLoginView,
    ProfileView,
    ToggleFavoriteView,
    FavoritePlanView,
    UserLogoutView,
)


urlpatterns = [

    path(
        "signup/",
        SignupView.as_view(),
        name="signup",
    ),

    path(
        "verify-email/",
        VerifyEmailOTPView.as_view(),
        name="verify_email",
    ),

    path(
        "login/",
        UserLoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        UserLogoutView.as_view(),
        name="logout",
    ),

    path(
        "profile/",
        ProfileView.as_view(),
        name="profile",
    ),

    path(
        "favorites/",
        FavoritePlanView.as_view(),
        name="favorite_plans",
    ),

    path(
        "favorites/<int:plan_id>/toggle/",
        ToggleFavoriteView.as_view(),
        name="toggle_favorite",
    ),

    # ============================================
    # FORGOT PASSWORD
    # ============================================

    path(
        "password/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset.html",
            email_template_name="accounts/password_reset_email.html",
            subject_template_name="accounts/password_reset_subject.txt",
            success_url="/accounts/password-reset/done/",
        ),
        name="password_reset",
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html",
        ),
        name="password_reset_done",
    ),

    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="accounts/password_reset_confirm.html",
            success_url="/accounts/reset/done/",
        ),
        name="password_reset_confirm",
    ),

    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]