from django.contrib import admin
from .models import Category, Product, WishlistItem, Order, OrderItem, ReturnRequest
admin.site.register(Category)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name","brand","category","price","stock","featured")
    list_filter = ("category","brand","featured")
    search_fields = ("name","brand")
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number","user","total","status","created_at")
    list_filter = ("status","payment_method")
    inlines = [OrderItemInline]
admin.site.register([WishlistItem, ReturnRequest])
