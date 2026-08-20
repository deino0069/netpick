from django.views.generic import TemplateView, DetailView, ListView
from .models import Provider, Plan, ServiceArea
from django.db.models import Q, Max, Min
from accounts.models import FavoritePlan
from .models import Provider

class HomeView(TemplateView):

    template_name = "home.html"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["providers"] = Provider.objects.filter(is_active=True).order_by("name")

        return context


class ProviderListView(ListView):
    model = Provider
    template_name = "broadband/provider_list.html"
    context_object_name = "providers"


class ProviderDetailsView(DetailView):

    model = Provider

    template_name = "broadband/provider_detail.html"

    context_object_name = "provider"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        plans = self.object.plans.filter(
            is_active=True
        ).order_by("monthly_price")


        context["plans"] = plans

        context["max_speed"] = plans.aggregate(
            Max("speed_mbps")
        )["speed_mbps__max"]


        context["min_validity"] = plans.aggregate(
            Min("validity_days")
        )["validity_days__min"]


        return context

class PlanDetailsView(DetailView):

    model = Plan

    template_name = "broadband/plan_detail.html"

    context_object_name = "plan"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        is_favorite = False

        if self.request.user.is_authenticated:

            is_favorite = FavoritePlan.objects.filter(
                user=self.request.user, plan=self.object
            ).exists()

        context["is_favorite"] = is_favorite

        context["similar_plans"] = Plan.objects.filter(
            provider=self.object.provider, is_active=True
        ).exclude(pk = self.object.pk).order_by("monthly_price")[:3]
        return context


class PlanListView(ListView):

    model = Plan
    template_name = "broadband/plan_list.html"
    context_object_name = "plans"

    def get_queryset(self):

        queryset = (
            Plan.objects
            .filter(is_active=True)
            .order_by("monthly_price")
        )

        search = self.request.GET.get("search")
        provider_slug = self.request.GET.get("provider")
        max_price = self.request.GET.get("max_price")
        min_speed = self.request.GET.get("min_speed")
        unlimited = self.request.GET.get("unlimited")
        city = self.request.GET.get("city")

        # Search filter
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(provider__name__icontains=search)
            )

        # City / Service Area filter
        if city:
            queryset = queryset.filter(
                available_areas__service_area__city__iexact=city,
                available_areas__is_active=True,
                available_areas__service_area__is_active=True,
            ).distinct()

        # Provider filter
        if provider_slug:
            queryset = queryset.filter(
                provider__slug=provider_slug
            )

        # Maximum budget filter
        if max_price:
            queryset = queryset.filter(
                monthly_price__lte=max_price
            )

        # Minimum speed filter
        if min_speed:
            queryset = queryset.filter(
                speed_mbps__gte=min_speed
            )

        # Unlimited data filter
        if unlimited:
            queryset = queryset.filter(
                data_cap_gb__isnull=True
            )

        return queryset

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        # Active providers
        context["providers"] = (
            Provider.objects
            .filter(is_active=True)
            .order_by("name")
        )

        # Available cities
        context["service_areas"] = (
            ServiceArea.objects
            .filter(is_active=True)
            .values("city", "state")
            .distinct()
            .order_by("city")
        )

        # Selected provider
        context["selected_provider"] = (
            self.request.GET.get("provider", "")
        )

        # Selected city
        context["selected_city"] = (
            self.request.GET.get("city", "")
        )

        # Favorite plans
        favorite_plan_ids = set()

        if self.request.user.is_authenticated:
            favorite_plan_ids = set(
                FavoritePlan.objects
                .filter(user=self.request.user)
                .values_list(
                    "plan_id",
                    flat=True
                )
            )

        context["favorite_plan_ids"] = favorite_plan_ids

        return context
    
class CompareView(TemplateView):

    template_name = "broadband/compare.html"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        plan_ids = self.request.GET.getlist("plans")

        valid_plan_ids = []

        for plan_id in plan_ids:
            try:
                plan_id = int(plan_id)

                if plan_id > 0:
                    valid_plan_ids.append(plan_id)

            except (ValueError, TypeError):
                continue

        context["plans"] = Plan.objects.filter(
            id__in=valid_plan_ids,
            is_active=True
        )

        return context

def calculate_plan_score(plan, plans, priority):

    max_price = max(p.monthly_price for p in plans)

    min_price = min(p.monthly_price for p in plans)

    max_speed = max(p.speed_mbps for p in plans)

    if max_price == min_price:

        price_score = 100

    else:

        price_score = (
            (float(max_price) - float(plan.monthly_price))
            / (float(max_price) - float(min_price))
        ) * 100

    if max_speed == 0:

        speed_score = 0

    else:

        speed_score = (plan.speed_mbps / max_speed) * 100

    if plan.data_cap_gb is None:

        data_score = 100

    else:

        data_score = 50

    if priority == "price":

        price_weight = 0.60
        speed_weight = 0.25
        data_weight = 0.15

    elif priority == "speed":

        price_weight = 0.20
        speed_weight = 0.65
        data_weight = 0.15

    else:

        price_weight = 0.40
        speed_weight = 0.40
        data_weight = 0.20

    final_score = (
        price_score * price_weight
        + speed_score * speed_weight
        + data_score * data_weight
    )

    return round(final_score, 2)


class RecommendationView(TemplateView):

    template_name = "broadband/recommendation.html"

    def get_context_data(self, **kwargs):

        favorite_plan_ids = set()

        if self.request.user.is_authenticated:
            favorite_plan_ids = set(
                FavoritePlan.objects.filter(
                    user=self.request.user
                ).values_list(
                    "plan_id",
                    flat=True
                )
            )

        context = super().get_context_data(**kwargs)

        context["providers"] = (
            Provider.objects
            .filter(is_active=True)
            .order_by("name")
        )

        context["service_areas"] = (
            ServiceArea.objects
            .filter(is_active=True)
            .values("city", "state")
            .distinct()
            .order_by("city")
        )

        max_price = self.request.GET.get("max_price")
        min_speed = self.request.GET.get("min_speed")
        provider_slug = self.request.GET.get("provider")
        unlimited = self.request.GET.get("unlimited")
        priority = self.request.GET.get("priority", "balanced")
        city = self.request.GET.get("city")

        plans = Plan.objects.filter(is_active=True)

        if city:
            plans = plans.filter(
                available_areas__service_area__city__iexact=city,
                available_areas__is_active=True,
                available_areas__service_area__is_active=True,
            ).distinct()

        if max_price:
            plans = plans.filter(
                monthly_price__lte=max_price
            )

        if min_speed:
            plans = plans.filter(
                speed_mbps__gte=min_speed
            )

        if provider_slug:
            plans = plans.filter(
                provider__slug=provider_slug
            )

        if unlimited:
            plans = plans.filter(
                data_cap_gb__isnull=True
            )

        plans = list(
            plans.order_by("monthly_price")
        )

        scored_plans = []

        if plans:

            for plan in plans:

                score = calculate_plan_score(
                    plan,
                    plans,
                    priority
                )

                scored_plans.append(
                    {
                        "plan": plan,
                        "score": score,
                        "is_favorite": (
                            plan.pk in favorite_plan_ids
                        ),
                    }
                )

        scored_plans.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        context["recommendations"] = scored_plans[:3]

        context["selected_provider"] = (
            provider_slug or ""
        )

        context["selected_priority"] = priority

        context["selected_city"] = city or ""

        return context