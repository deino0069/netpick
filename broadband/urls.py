from django.urls import path
from .views import HomeView, ProviderDetailsView,PlanDetailsView, PlanListView, CompareView,RecommendationView, ProviderListView


urlpatterns = [path("", HomeView.as_view(), name="home"),
               path("providers/<slug:slug>/", ProviderDetailsView.as_view(), name="provider_detail"),
               path("plans/<slug:slug>/", PlanDetailsView.as_view(), name="plan_detail"),
               path("plans/", PlanListView.as_view(), name="plan_list"),
               path("compare/", CompareView.as_view(), name="compare"),
               path("recommend/", RecommendationView.as_view(), name = "recommend"),
               path("providers/", ProviderListView.as_view(), name = "provider_list")
               ]


