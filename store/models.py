from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# store/models.py - Make sure Brick model exists
class Brick(models.Model):
    BRICK_TYPES = [
        ("clay", "Clay Brick"),
        ("concrete", "Concrete Brick"),
        ("flyash", "Fly Ash Brick"),
        ("hollow", "Hollow Brick"),
        ("paver", "Paver Block"),
    ]

    name = models.CharField(max_length=200)
    brick_type = models.CharField(max_length=20, choices=BRICK_TYPES)
    description = models.TextField()
    price_per_1000 = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    stock = models.IntegerField(default=0)
    image = models.ImageField(upload_to="bricks/", blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_discounted_price(self):
        if self.discount_percent > 0:
            discount = (self.price_per_1000 * self.discount_percent) / 100
            return self.price_per_1000 - discount
        return self.price_per_1000

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Brick"
        verbose_name_plural = "Bricks"


class Offer(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2)
    applicable_bricks = models.ManyToManyField(Brick, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    code = models.CharField(max_length=20, unique=True)

    def is_valid(self):
        today = timezone.now().date()
        return self.is_active and self.start_date <= today <= self.end_date

    def __str__(self):
        return self.title


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    brick = models.ForeignKey(Brick, on_delete=models.CASCADE)
    trips = models.PositiveIntegerField(default=1)
    total_bricks = models.PositiveIntegerField(default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_applied = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    final_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    offer = models.ForeignKey(Offer, on_delete=models.SET_NULL, null=True, blank=True)
    customer_name = models.CharField(max_length=100, default="Unknown")
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    special_instructions = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.final_price:
            self.final_price = self.total_price - self.discount_applied
        if not self.total_bricks:
            self.total_bricks = self.trips * 2000
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.id} - {self.brick.name}"

    class Meta:
        ordering = ["-created_at"]


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    profile_picture = models.ImageField(
        upload_to="profile_pics/", blank=True, null=True
    )
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class Review(models.Model):
    RATING_CHOICES = [(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    brick = models.ForeignKey(Brick, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "brick"]

    def __str__(self):
        return f"{self.user.username} - {self.brick.name} - {self.rating} stars"


# store/models.py


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wishlist")
    brick = models.ForeignKey(Brick, on_delete=models.CASCADE)
    added_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "brick"]  # Prevent duplicates
        verbose_name = "Wishlist"
        verbose_name_plural = "Wishlists"

    def __str__(self):
        return f"{self.user.username}'s wishlist - {self.brick.name}"
