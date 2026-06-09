from django.db import models
from django.urls import reverse
from django.conf import settings


# ---------------------------------------------------------------------------
# Category
# ---------------------------------------------------------------------------

class Category(models.Model):
    """
    Top-level grouping for products.
    The default categories are: Hoodies, Posters, Figurines, Keychains, T-Shirts, Joggers.
    Admin can add more via the Django admin panel.
    """

    # Predefined category name choices
    HOODIES   = "Hoodies"
    POSTERS   = "Posters"
    FIGURINES = "Figurines"
    KEYCHAINS = "Keychains"
    TSHIRTS   = "T-Shirts"
    JOGGERS   = "Joggers"

    NAME_CHOICES = [
        (HOODIES,   "Hoodies"),
        (POSTERS,   "Posters"),
        (FIGURINES, "Figurines"),
        (KEYCHAINS, "Keychains"),
        (TSHIRTS,   "T-Shirts"),
        (JOGGERS,   "Joggers"),
    ]

    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Category name (e.g. Hoodies, Posters, Figures, Keychains).",
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        help_text="URL-friendly identifier — auto-filled in admin.",
    )
    description = models.TextField(
        blank=True,
        help_text="Optional short description shown on the category page.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = "Category"
        verbose_name_plural = "Categories"
        ordering            = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Returns the URL for the product list filtered by this category."""
        return reverse("store:product_list") + f"?category={self.slug}"


# ---------------------------------------------------------------------------
# Product
# ---------------------------------------------------------------------------

class Product(models.Model):
    """
    An individual product available in the store.
    Linked to a Category via a ForeignKey.
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
        help_text="The category this product belongs to.",
    )
    name = models.CharField(
        max_length=255,
        help_text="Full product name (e.g. 'Naruto Hokage Hoodie').",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="URL-friendly identifier — auto-filled in admin.",
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed product description shown on the product page.",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Selling price in INR (e.g. 499.00).",
    )
    stock = models.PositiveIntegerField(
        default=0,
        help_text="Number of units currently available.",
    )
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True,
        help_text="Product thumbnail — stored under MEDIA_ROOT/products/.",
    )
    is_available = models.BooleanField(
        default=True,
        help_text="Uncheck to hide the product from the storefront.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the product was first added.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp of the most recent update.",
    )

    class Meta:
        verbose_name        = "Product"
        verbose_name_plural = "Products"
        ordering            = ["-created_at"]

    # ── String representation ──────────────────────────────────

    def __str__(self):
        return f"{self.name} ({self.category.name})"

    # ── Helpers ───────────────────────────────────────────────

    def get_absolute_url(self):
        """Canonical URL for the product detail page."""
        return reverse("store:product_detail", kwargs={"slug": self.slug})

    @property
    def is_in_stock(self):
        """True when at least one unit is available."""
        return self.stock > 0

    @property
    def display_price(self):
        """Returns price formatted as a rupee string (e.g. '₹499.00')."""
        return f"₹{self.price:,.2f}"

class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,  # <-- use this, not User
        on_delete=models.CASCADE,
        related_name="cart"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    @property                          
    def total_items(self):
        return sum(item.quantity for item in self.items.all())
    @property
    def total_price(self):
        return sum(item.item_total for item in self.items.all())
    def __str__(self):                 
        return f"Cart of {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.PositiveIntegerField(default=1)
    @property
    def item_total(self):
        return self.quantity * self.product.price

    class Meta:
        unique_together = ("cart", "product")  # <-- prevents duplicates

    def __str__(self):
        return f"{self.quantity} × {self.product.name}"

# ---------------------------------------------------------------------------
# Order
# ---------------------------------------------------------------------------

class Order(models.Model):
    """
    A permanent record of a completed purchase.
    Created after the user checks out and pays.
    """

    STATUS_CHOICES = [
        ("pending",   "Pending"),      # Order placed, payment not yet confirmed
        ("paid",      "Paid"),         # Payment successful
        ("shipped",   "Shipped"),      # Dispatched to courier
        ("delivered", "Delivered"),    # Received by customer
        ("cancelled", "Cancelled"),    # Order cancelled / refunded
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
        help_text="Customer who placed this order.",
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Final amount paid (sum of all order items).",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text="Current fulfilment status.",
    )
    shipping_address = models.TextField(
        blank=True,
        help_text="Full delivery address for this order.",
    )
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        help_text="Contact number for delivery.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = "Order"
        verbose_name_plural = "Orders"
        ordering            = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())


# ---------------------------------------------------------------------------
# OrderItem
# ---------------------------------------------------------------------------

class OrderItem(models.Model):
    """
    Individual line item inside an Order.
    Stores its own 'price' snapshot so the order total never changes
    even if the Product price is updated later.
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="The order this item belongs to.",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_entries",
        help_text="The product purchased (kept even if product is later deleted).",
    )
    product_name = models.CharField(
        max_length=255,
        help_text="Snapshot of the product name at time of purchase.",
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Price per unit at the time of purchase (snapshot).",
    )

    class Meta:
        verbose_name        = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        return f"{self.quantity} × {self.product_name} (Order #{self.order.id})"

    @property
    def item_total(self):
        return self.quantity * self.price
