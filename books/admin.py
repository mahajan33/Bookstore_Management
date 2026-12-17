from django.contrib import admin
from .models import (
    Author, Genre, Book, Review,
    Cart, CartItem, Order, OrderItem, Wishlist
)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'created_at']
    search_fields = ['name']


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'author', 'genre',
        'price', 'stock', 'low_stock', 'is_active'
    ]

    list_filter = [
        'genre', 'author', 'is_active',
        'is_featured', 'is_bestseller'
    ]

    search_fields = ['title', 'isbn', 'author__name']

    prepopulated_fields = {'slug': ('title',)}

    @admin.display(boolean=True, description='Low Stock')
    def low_stock(self, obj):
        return obj.is_low_stock


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'rating', 'created_at']
    list_filter = ['rating']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_id', 'user', 'total_amount',
        'payment_status', 'order_status', 'created_at'
    ]

    list_filter = ['order_status', 'payment_status']
    search_fields = ['order_id', 'user__username']
    readonly_fields = ['order_id']


admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(OrderItem)
admin.site.register(Wishlist)


admin.site.site_header = "Bookstore Management System"
admin.site.site_title = "Bookstore Admin"
admin.site.index_title = "Administration Dashboard"
