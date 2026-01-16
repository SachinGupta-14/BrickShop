from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Main Pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("search/", views.search_bricks, name="search_bricks"),
    # Brick Related
    path("brick/<int:brick_id>/", views.brick_detail, name="brick_detail"),
    path("brick/<int:brick_id>/order/", views.place_order, name="place_order"),
    path("brick/<int:brick_id>/review/", views.add_review, name="add_review"),
    # Orders
    path("order/success/<int:order_id>/", views.order_success, name="order_success"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("export-orders/", views.export_orders_excel, name="export_orders"),
    # Wishlist (Session + AJAX)
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/add/<int:brick_id>/", views.add_to_wishlist, name="add_to_wishlist"),
    path(
        "wishlist/remove/<int:brick_id>/",
        views.remove_from_wishlist,
        name="remove_from_wishlist",
    ),
    path(
        "wishlist/toggle/<int:brick_id>/", views.toggle_wishlist, name="toggle_wishlist"
    ),
    path("wishlist/clear/", views.clear_wishlist, name="clear_wishlist"),
    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("profile/", views.profile, name="profile"),
    path("password-change/", views.password_change, name="password_change"),
    # API Endpoints
    path("api/validate-offer/", views.validate_offer, name="validate_offer"),
    path("api/calculate-price/", views.calculate_price, name="calculate_price"),
    # Password Reset
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="store/password_reset.html",
            success_url="/password-reset/done/",
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="store/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "password-reset-confirm/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="store/password_reset_confirm.html",
            success_url="/password-reset-complete/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "password-reset-complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="store/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
]
