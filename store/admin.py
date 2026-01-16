from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Brick, Order, Offer, Review, Wishlist, UserProfile


@admin.register(Brick)
class BrickAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "brick_type",
        "price_per_1000",
        "discount_percent",
        "stock",
        "is_featured",
    )
    list_filter = ("brick_type", "is_featured")
    search_fields = ("name", "description")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_name",
        "brick",
        "trips",
        "total_bricks",
        "final_price",
        "status",
    )
    list_filter = ("status",)
    search_fields = ("customer_name", "phone", "email")


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "code",
        "discount_percent",
        "start_date",
        "end_date",
        "is_active",
    )
    list_filter = ("is_active",)
    filter_horizontal = ("applicable_bricks",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "brick", "rating", "created_at")
    list_filter = ("rating",)


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "brick",
        "added_date",
    ]  # Changed 'product' to 'brick', 'added_at' to 'added_date'
    list_filter = ["added_date", "user"]  # Changed 'added_at' to 'added_date'
    search_fields = ["user__username", "brick__name"]
    list_per_page = 20

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user", "brick")
