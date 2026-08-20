import random
from django.contrib.auth.models import User
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import FormView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.contrib import messages
from django.views import View
from .forms import SignupForm, LoginForm, OTPVerificationForm
from .models import FavoritePlan,EmailOtp
from django.http import JsonResponse
from broadband.models import Plan

def send_email_otp(user):

    otp = str(random.randint(1000, 9999))

    EmailOtp.objects.update_or_create(
        user=user,
        defaults={
            "otp": make_password(otp)
        }
    )

    send_mail(
        subject="NetPick Email Verification OTP",
        message=(
            f"Hello {user.username},\n\n"
            f"Your NetPick verification OTP is: {otp}\n\n"
            f"This OTP is valid for 5 minutes.\n\n"
            f"If you did not request this OTP, please ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

class SignupView(FormView):

    template_name = "accounts/signup.html"
    form_class = SignupForm

    def form_valid(self, form):

        user = form.save(commit=False)

        user.email = form.cleaned_data["email"]
        user.is_active = False

        user.save()

        # Send verification OTP
        send_email_otp(user)

        # Remember user for OTP verification
        self.request.session["otp_user_id"] = user.id

        return redirect("verify_email")

class VerifyEmailOTPView(FormView):

    template_name = "accounts/verify_email.html"
    form_class = OTPVerificationForm

    def form_valid(self, form):

        user_id = self.request.session.get("otp_user_id")

        if not user_id:

            messages.error(
                self.request,
                "Your verification session has expired. Please login again."
            )

            return redirect("login")

        try:

            user = User.objects.get(id=user_id)
            otp_record = EmailOtp.objects.get(user=user)

        except (User.DoesNotExist, EmailOtp.DoesNotExist):

            messages.error(
                self.request,
                "Invalid verification request."
            )

            return redirect("signup")

        # OTP expires after 5 minutes
        expiry_time = (
            otp_record.created_at +
            timezone.timedelta(minutes=5)
        )

        if timezone.now() > expiry_time:

            otp_record.delete()

            messages.error(
                self.request,
                "Your OTP has expired."
            )

            return redirect("verify_email")

        # Verify OTP
        if not check_password(
            form.cleaned_data["otp"],
            otp_record.otp
        ):

            messages.error(
                self.request,
                "Invalid OTP. Please try again."
            )

            return self.form_invalid(form)

        # Activate account
        user.is_active = True

        user.save(
            update_fields=["is_active"]
        )

        # Remove OTP
        otp_record.delete()

        # Remove OTP session
        self.request.session.pop(
            "otp_user_id",
            None
        )

        login(
            self.request,
            user,
            backend="accounts.authentication.EmailOrUsernameBackend"
        )

        messages.success(
            self.request,
            "Email verified successfully!"
        )

        return redirect("home")

class UserLoginView(LoginView):

    template_name = "accounts/login.html"
    authentication_form = LoginForm
    next_page = "home"

    def form_invalid(self, form):

        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password")

        if username and password:

            try:

                try:
                    user = User.objects.get(
                        username=username
                    )

                except User.DoesNotExist:

                    user = User.objects.get(
                        email__iexact=username
                    )

                # Check password manually
                if user.check_password(password):

                    # Password is correct but account is inactive
                    if not user.is_active:

                        send_email_otp(user)

                        self.request.session[
                            "otp_user_id"
                        ] = user.id

                        messages.info(
                            self.request,
                            "Your email is not verified. "
                            "A new OTP has been sent to your email."
                        )

                        return redirect("verify_email")

            except User.DoesNotExist:
                pass

        return super().form_invalid(form)

class UserLogoutView(LogoutView):

    next_page = "/"


class ProfileView(LoginRequiredMixin, TemplateView):

    template_name = "accounts/profile.html"


class ToggleFavoriteView(LoginRequiredMixin, View):

    def post(self, request, plan_id):

        plan = get_object_or_404(
            Plan,
            pk=plan_id,
            is_active=True
        )

        favorite, created = FavoritePlan.objects.get_or_create(
            user=request.user,
            plan=plan
        )

        if not created:
            favorite.delete()
            is_favorite = False

        else:
            is_favorite = True

        # AJAX request
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":

            return JsonResponse({
                "is_favorite": is_favorite
            })


        return redirect(
            request.META.get(
                "HTTP_REFERER",
                "plan_list"
            )
        )
class FavoritePlanView(LoginRequiredMixin, TemplateView):

    template_name = "accounts/favorite_plans.html"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["favorite_plans"] = (
            FavoritePlan.objects
            .filter(user=self.request.user)
            .select_related(
                "plan",
                "plan__provider"
            )
            .order_by("-created_at")
        )

        return context