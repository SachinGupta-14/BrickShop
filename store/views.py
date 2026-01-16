from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Sum
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from decimal import Decimal
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

from .models import Brick, Order, Offer, Review, Wishlist, UserProfile
from .forms import (
    UserRegisterForm,
    UserLoginForm,
    CheckoutForm,
    ReviewForm,
    UserUpdateForm,
    ProfileUpdateForm,
)
from django.core.mail import send_mail
from twilio.rest import Client
from django.conf import settings


# ==================== HOME & GENERAL PAGES ====================
def home(request):
    bricks = Brick.objects.all()
    featured_bricks = bricks.filter(is_featured=True)[:4]
    discounted_bricks = bricks.filter(discount_percent__gt=0)[:6]
    new_bricks = bricks.order_by("-created_at")[:6]
    active_offers = Offer.objects.filter(
        start_date__lte=date.today(), end_date__gte=date.today(), is_active=True
    )[:3]

    stats = {
        "total_bricks": bricks.count(),
        "total_orders": Order.objects.count(),
        "satisfied_customers": Order.objects.values("customer_name").distinct().count(),
        "bricks_sold": Order.objects.aggregate(total=Sum("total_bricks"))["total"] or 0,
    }

    context = {
        "bricks": bricks,
        "featured_bricks": featured_bricks,
        "discounted_bricks": discounted_bricks,
        "new_bricks": new_bricks,
        "active_offers": active_offers,
        "stats": stats,
    }
    return render(request, "store/home.html", context)


def about(request):
    stats = {
        "years_experience": 15,
        "projects_completed": 1250,
        "happy_customers": 3200,
        "bricks_sold": "5M+",
    }
    team = [
        {"name": "Sachin Gupta", "position": "Founder & CEO", "experience": "20 years"},
    ]
    return render(request, "store/about.html", {"stats": stats, "team": team})


def contact(request):
    if request.method == "POST":
        messages.success(request, "Thank you! We will contact you soon.")
        return redirect("contact")
    return render(request, "store/contact.html")


# ==================== BRICK VIEWS ====================
def brick_detail(request, brick_id):
    brick = get_object_or_404(Brick, id=brick_id)
    reviews = Review.objects.filter(brick=brick)
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    related_bricks = Brick.objects.filter(brick_type=brick.brick_type).exclude(
        id=brick.id
    )[:4]

    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, brick=brick).exists()

    context = {
        "brick": brick,
        "reviews": reviews,
        "avg_rating": round(avg_rating, 1),
        "related_bricks": related_bricks,
        "in_wishlist": in_wishlist,
    }
    return render(request, "store/brick_detail.html", context)


from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings

from .models import Brick, Order, Offer
from .forms import CheckoutForm


@login_required
def place_order(request, brick_id):
    brick = get_object_or_404(Brick, id=brick_id)

    if request.method == "POST":
        form = CheckoutForm(request.POST)

        if form.is_valid():
            # ---------------------------
            # CALCULATE ORDER
            # ---------------------------
            trips = int(request.POST.get("trips", 1))
            total_bricks = trips * 2000
            price_per_brick = brick.get_discounted_price() / Decimal(1000)
            total_price = price_per_brick * total_bricks

            offer_code = form.cleaned_data.get("offer_code")
            discount_applied = Decimal("0")
            offer = None

            if offer_code:
                try:
                    offer = Offer.objects.get(code=offer_code.upper(), is_active=True)
                    if (
                        offer.applicable_bricks.filter(id=brick.id).exists()
                        or offer.applicable_bricks.count() == 0
                    ):
                        discount_applied = (
                            total_price * offer.discount_percent
                        ) / Decimal(100)
                except Offer.DoesNotExist:
                    messages.error(request, "Invalid offer code")

            final_price = total_price - discount_applied

            # ---------------------------
            # CREATE ORDER
            # ---------------------------
            order = Order.objects.create(
                user=request.user,
                brick=brick,
                trips=trips,
                total_bricks=total_bricks,
                total_price=total_price,
                discount_applied=discount_applied,
                final_price=final_price,
                offer=offer,
                customer_name=form.cleaned_data["name"],
                phone=form.cleaned_data["phone"],
                email=form.cleaned_data.get("email", ""),
                address=form.cleaned_data["address"],
                special_instructions=form.cleaned_data.get("special_instructions", ""),
            )

            # ---------------------------
            # SEND EMAIL ALERTS
            # ---------------------------
            # Admin notification
            send_mail(
                subject=f"🧱 New Order #{order.id} - BrickShop",
                message=(
                    f"New order received!\n\n"
                    f"Order ID: {order.id}\n"
                    f"Customer: {order.customer_name}\n"
                    f"Phone: {order.phone}\n"
                    f"Email: {order.email}\n\n"
                    f"Brick: {brick.name}\n"
                    f"Trips: {trips}\n"
                    f"Total Bricks: {total_bricks}\n"
                    f"Final Price: Rs. {final_price}\n\n"
                    f"Delivery Address:\n{order.address}\n\n"
                    f"Special Instructions:\n{order.special_instructions}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=False,
            )

            # Customer notification
            if order.email:
                send_mail(
                    subject=f"Your Order #{order.id} - BrickShop",
                    message=(
                        f"Dear {order.customer_name},\n\n"
                        f"Thank you for your order!\n\n"
                        f"Brick: {brick.name}\n"
                        f"Trips: {trips}\n"
                        f"Total Bricks: {total_bricks}\n"
                        f"Final Price: Rs. {final_price}\n\n"
                        f"We will contact you shortly for delivery.\n\n"
                        f"- BrickShop"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[order.email],
                    fail_silently=True,
                )

            # ---------------------------
            # SUCCESS MESSAGE & REDIRECT
            # ---------------------------
            messages.success(request, f"Order #{order.id} placed successfully!")
            return redirect("order_success", order_id=order.id)

    else:
        form = CheckoutForm()

    return render(request, "store/place_order.html", {"brick": brick, "form": form})


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    # Calculate stats
    total_orders = orders.count()
    completed_orders = orders.filter(status="delivered").count()
    processing_orders = orders.filter(
        status__in=["confirmed", "processing", "shipped"]
    ).count()
    cancelled_orders = orders.filter(status="cancelled").count()

    context = {
        "orders": orders,
        "orders_count": total_orders,
        "completed_orders": completed_orders,
        "processing_orders": processing_orders,
        "cancelled_orders": cancelled_orders,
    }
    return render(request, "store/my_orders.html", context)


# ==================== WISHLIST ====================
@login_required
def wishlist(request):
    """View wishlist items"""
    wishlist_items = Wishlist.objects.filter(user=request.user)
    bricks = [item.brick for item in wishlist_items]
    return render(request, "store/wishlist.html", {"bricks": bricks})


@login_required
def add_to_wishlist(request, brick_id):
    """Add item to wishlist (works for both AJAX and regular requests)"""
    brick = get_object_or_404(Brick, id=brick_id)

    # Check if already in wishlist
    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user, brick=brick
    )

    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    if created:
        message = "Added to wishlist!"
    else:
        message = "Already in wishlist!"

    # Check if it's an AJAX request
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "success": True,
                "created": created,
                "wishlist_count": wishlist_count,
                "message": message,
                "brick_id": brick_id,
                "action": "added" if created else "already_exists",
            }
        )

    # For regular form submission
    messages.success(request, message)
    return redirect(request.META.get("HTTP_REFERER", "home"))


@login_required
def remove_from_wishlist(request, brick_id):
    """Remove item from wishlist"""
    brick = get_object_or_404(Brick, id=brick_id)

    # Remove from database
    deleted_count, _ = Wishlist.objects.filter(user=request.user, brick=brick).delete()

    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    if deleted_count > 0:
        message = "Removed from wishlist!"
        success = True
    else:
        message = "Item not found in wishlist!"
        success = False

    # Check if it's an AJAX request
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "success": success,
                "wishlist_count": wishlist_count,
                "message": message,
                "brick_id": brick_id,
                "action": "removed" if success else "not_found",
            }
        )

    # For regular form submission
    messages.success(request, message)
    return redirect("wishlist")


@login_required
def clear_wishlist(request):
    if request.method == "POST":
        # Clear all wishlist items for this user
        deleted_count, _ = Wishlist.objects.filter(user=request.user).delete()

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse(
                {
                    "success": True,
                    "deleted_count": deleted_count,
                    "wishlist_count": 0,
                    "message": "Wishlist cleared!",
                }
            )

        messages.success(request, f"Cleared {deleted_count} items from wishlist!")
        return redirect("wishlist")

    return redirect("wishlist")


@login_required
def test_wishlist(request):
    """Debug view to test wishlist functionality"""
    from django.db import connection

    # Test database connection
    print("Testing wishlist...")

    # Check if user has Wishlist entries
    wishlist_items = Wishlist.objects.filter(user=request.user)

    # Print SQL queries
    for query in connection.queries:
        print(query)

    context = {
        "user": request.user,
        "wishlist_count": wishlist_items.count(),
        "wishlist_items": list(wishlist_items.values("id", "brick__name")),
        "session_wishlist": request.session.get("wishlist", []),
    }

    return JsonResponse(context)


@login_required
def toggle_wishlist(request, brick_id):
    """Simple toggle wishlist status - returns consistent JSON"""
    try:
        brick = get_object_or_404(Brick, id=brick_id)

        # Check if item exists in wishlist
        wishlist_item = Wishlist.objects.filter(user=request.user, brick=brick).first()

        if wishlist_item:
            # If exists, remove it
            wishlist_item.delete()
            added = False
            message = "Removed from wishlist"
        else:
            # If doesn't exist, add it
            Wishlist.objects.create(user=request.user, brick=brick)
            added = True
            message = "Added to wishlist"

        wishlist_count = Wishlist.objects.filter(user=request.user).count()

        # Always return consistent JSON structure
        response_data = {
            "success": True,
            "added": added,
            "wishlist_count": wishlist_count,
            "message": message,
            "brick_id": brick_id,
        }

        return JsonResponse(response_data)

    except Exception as e:
        # Log the error but return a clean response
        import logging

        logger = logging.getLogger(__name__)
        logger.error(f"Wishlist toggle error: {e}")

        return JsonResponse(
            {
                "success": False,
                "error": "An error occurred",
                "message": "Failed to update wishlist",
            },
            status=500,
        )


# ==================== REVIEWS ====================
@login_required
def add_review(request, brick_id):
    brick = get_object_or_404(Brick, id=brick_id)

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            Review.objects.update_or_create(
                user=request.user,
                brick=brick,
                defaults={
                    "rating": form.cleaned_data["rating"],
                    "comment": form.cleaned_data["comment"],
                },
            )
            messages.success(request, "Review submitted successfully!")
            return redirect("brick_detail", brick_id=brick_id)
    else:
        form = ReviewForm()

    return render(request, "store/add_review.html", {"form": form, "brick": brick})


# ==================== SEARCH ====================
def search_bricks(request):
    query = request.GET.get("q", "")
    brick_type = request.GET.get("type", "")
    min_price = request.GET.get("min_price", "")
    max_price = request.GET.get("max_price", "")
    sort_by = request.GET.get("sort", "-created_at")

    bricks = Brick.objects.all()

    # Apply filters
    if query:
        bricks = bricks.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    if brick_type:
        bricks = bricks.filter(brick_type=brick_type)

    if min_price:
        bricks = bricks.filter(price_per_1000__gte=min_price)

    if max_price:
        bricks = bricks.filter(price_per_1000__lte=max_price)

    # Apply sorting
    bricks = bricks.order_by(sort_by)

    # Pagination
    paginator = Paginator(bricks, 12)
    page_number = request.GET.get("page")
    bricks_page = paginator.get_page(page_number)

    context = {
        "bricks": bricks_page,
        "query": query,
    }
    return render(request, "store/search.html", context)


# ==================== API ENDPOINTS ====================
def validate_offer(request):
    code = request.GET.get("code", "").upper()
    brick_id = request.GET.get("brick_id")

    response = {"valid": False, "discount": 0, "message": ""}

    try:
        offer = Offer.objects.get(code=code, is_active=True)
        if brick_id:
            brick = Brick.objects.get(id=brick_id)
            if (
                offer.applicable_bricks.filter(id=brick.id).exists()
                or offer.applicable_bricks.count() == 0
            ):
                response["valid"] = True
                response["discount"] = float(offer.discount_percent)
                response["message"] = f'Offer "{offer.title}" applied successfully!'
            else:
                response["message"] = "This offer is not valid for this brick."
        else:
            response["valid"] = True
            response["discount"] = float(offer.discount_percent)
            response["message"] = f'Offer "{offer.title}" is valid!'
    except Offer.DoesNotExist:
        response["message"] = "Invalid offer code."

    return JsonResponse(response)


def calculate_price(request):
    brick_id = request.GET.get("brick_id")
    trips = int(request.GET.get("trips", 1))
    offer_code = request.GET.get("offer_code", "")

    brick = get_object_or_404(Brick, id=brick_id)
    total_bricks = trips * 2000
    price_per_brick = brick.get_discounted_price() / Decimal(1000)
    total_price = price_per_brick * total_bricks
    discount_applied = Decimal(0)
    message = ""

    if offer_code:
        try:
            offer = Offer.objects.get(code=offer_code.upper(), is_active=True)
            if (
                offer.applicable_bricks.filter(id=brick.id).exists()
                or offer.applicable_bricks.count() == 0
            ):
                discount_applied = (total_price * offer.discount_percent) / 100
                message = f"Discount applied: {offer.discount_percent}%"
        except Offer.DoesNotExist:
            message = "Invalid offer code."

    final_price = total_price - discount_applied

    return JsonResponse(
        {
            "total_bricks": total_bricks,
            "total_price": float(total_price),
            "discount_applied": float(discount_applied),
            "final_price": float(final_price),
            "message": message,
        }
    )


# ==================== USER PROFILE ====================
@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    orders_count = Order.objects.filter(user=request.user).count()
    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    if request.method == "POST":
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("profile")
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        "u_form": u_form,
        "p_form": p_form,
        "profile": profile,
        "orders_count": orders_count,
        "wishlist_count": wishlist_count,
    }
    return render(request, "store/profile.html", context)


@login_required
def password_change(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password was successfully updated!")
            return redirect("profile")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "store/password_change.html", {"form": form})


# ==================== AUTHENTICATION ====================
def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f"Account created for {user.username}")
            return redirect("home")
    else:
        form = UserRegisterForm()

    return render(request, "store/register.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}")

            next_page = request.POST.get("next") or request.GET.get("next")
            if next_page:
                return redirect(next_page)
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "store/login.html")


def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully")
    return redirect("home")


# ==================== EXPORT ORDERS ====================
@login_required
def export_orders_excel(request):
    if not request.user.is_staff:
        messages.error(request, "You do not have permission to export orders.")
        return redirect("home")

    orders = Order.objects.select_related("user", "brick").all().order_by("-created_at")
    wb = Workbook()
    ws = wb.active
    ws.title = "Orders"

    headers = [
        "Order ID",
        "Customer",
        "Brick",
        "Trips",
        "Total Bricks",
        "Total Price",
        "Status",
        "Date",
    ]
    ws.append(headers)

    for order in orders:
        ws.append(
            [
                order.id,
                order.customer_name,
                order.brick.name,
                order.trips,
                order.total_bricks,
                float(order.final_price),
                order.get_status_display(),
                order.created_at.strftime("%Y-%m-%d %H:%M"),
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="orders.xlsx"'
    wb.save(response)
    return response
