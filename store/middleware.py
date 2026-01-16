from .models import Wishlist


class WishlistMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Add wishlist_count to request
        request.wishlist_count = 0
        if request.user.is_authenticated:
            request.wishlist_count = Wishlist.objects.filter(user=request.user).count()

        response = self.get_response(request)
        return response

    def process_template_response(self, request, response):
        if hasattr(response, "context_data"):
            if response.context_data is None:
                response.context_data = {}
            response.context_data["wishlist_count"] = getattr(
                request, "wishlist_count", 0
            )
        return response
