# store/context_processors.py
from .models import Wishlist


def wishlist_context(request):
    context = {}
    if request.user.is_authenticated:
        # Get all brick IDs in user's wishlist
        wishlist_ids = Wishlist.objects.filter(user=request.user).values_list(
            "brick_id", flat=True
        )
        context["wishlist_ids"] = list(wishlist_ids)
    else:
        context["wishlist_ids"] = []
    return context
