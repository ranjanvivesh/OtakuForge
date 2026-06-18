"""Admin configuration for the store app.
Provides custom list displays, inlines, and actions for Category, Product, and Order models.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Order, OrderItem


# ---------------------------------------------------------------------------
# Inline — show products directly inside the Category admin page
# ---------------------------------------------------------------------------

class ProductInline(admin.TabularInline):
    """
    Displays a compact table of products beneath each Category record,
    allowing quick edits without leaving the category page.
    """
    model          = Product
    extra          = 1
    fields         = ["name", "slug", "price", "stock", "is_available"]
    prepopulated_fields = {"slug": ("name",)}
    show_change_link = True


# ---------------------------------------------------------------------------
# Inline — show order items inside the Order admin page
# ---------------------------------------------------------------------------

class OrderItemInline(admin.TabularInline):
    """
    Displays order items directly inside each Order record.
    Read-only to prevent accidental price changes after order is placed.
    """
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'get_total')
    can_delete = False

    def get_total(self, obj):
        return obj.get_total()
    get_total.short_description = 'Total'


# ---------------------------------------------------------------------------
# CategoryAdmin
# ---------------------------------------------------------------------------

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for the Category model.
    """
    list_display        = ["name", "slug", "product_count", "created_at"]
    search_fields       = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    ordering            = ["name"]
    inlines             = [ProductInline]

    @admin.display(description="# Products")
    def product_count(self, obj) -> int:
        return obj.products.count()


# ---------------------------------------------------------------------------
# Custom admin actions for Product
# ---------------------------------------------------------------------------

@admin.action(description="Mark selected products as available")
def make_available(modeladmin, request, queryset):
    queryset.update(is_available=True)


@admin.action(description="Mark selected products as unavailable")
def make_unavailable(modeladmin, request, queryset):
    queryset.update(is_available=False)


# ---------------------------------------------------------------------------
# ProductAdmin
# ---------------------------------------------------------------------------

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Admin interface for the Product model.
    """
    list_display = [
        "thumbnail_preview",
        "name",
        "category",
        "price",
        "stock",
        "is_available",
        "created_at",
    ]
    list_display_links  = ["thumbnail_preview", "name"]
    list_editable       = ["price", "stock", "is_available"]
    list_filter         = ["is_available", "category", "created_at"]
    list_select_related = ["category"]
    search_fields       = ["name", "description", "category__name"]
    prepopulated_fields = {"slug": ("name",)}
    ordering            = ["-created_at"]
    date_hierarchy      = "created_at"
    actions             = [make_available, make_unavailable]
    readonly_fields     = ["image_preview"]

    fieldsets = (
        ("Basic Information", {
            "fields": ("category", "name", "slug", "description"),
        }),
        ("Pricing & Inventory", {
            "fields": ("price", "stock", "is_available"),
        }),
        ("Media", {
            "fields": ("image", "image_preview"),
        }),
    )

    @admin.display(description="Image")
    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:48px;width:48px;'
                'object-fit:cover;border-radius:6px;" />',
                obj.image.url,
            )
        return "—"

    @admin.display(description="Preview")
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:160px;width:160px;'
                'object-fit:cover;border-radius:8px;border:1px solid #ddd;" />',
                obj.image.url,
            )
        return "—"


# ---------------------------------------------------------------------------
# OrderAdmin — Admin can manage order status here
# ---------------------------------------------------------------------------

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin interface for the Order model.
    
    Features:
        - Edit status directly from the list view
        - Inline order items
        - Filter by status and date
        - Search by order ID, user email, phone
    """
    list_display = (
        'order_id', 'user', 'status', 'total_amount',
        'phone', 'created_at', 'updated_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('order_id', 'user__email', 'user__name', 'phone')
    list_editable = ('status',)  # Admin can change status directly in list
    readonly_fields = ('order_id', 'user', 'total_amount', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'status', 'total_amount')
        }),
        ('Shipping Details', {
            'fields': ('shipping_address', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ---------------------------------------------------------------------------
# OrderItemAdmin
# ---------------------------------------------------------------------------

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """
    Admin interface for individual Order Items.
    """
    list_display = ('order', 'product', 'quantity', 'price', 'get_total')
    list_filter = ('order__status',)
    search_fields = ('order__order_id', 'product__name')