from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

app_name = 'books'

urlpatterns = [

    path('', views.HomeView.as_view(), name='home'),

    path('books/', views.BookListView.as_view(),
         name='book_list'),

    path('books/<slug:slug>/',
         views.BookDetailView.as_view(),
         name='book_detail'),

    # Authentication
    path('register/', views.register_view,
         name='register'),

    path('login/', auth_views.LoginView.as_view(
        template_name='books/login.html'
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(),
         name='logout'),

    # Shopping Cart
    path('cart/', views.cart_view,
         name='cart'),

    path('cart/add/<int:book_id>/',
         views.add_to_cart,
         name='add_to_cart'),

    path('cart/update/<int:item_id>/',
         views.update_cart,
         name='update_cart'),

    path('cart/remove/<int:item_id>/',
         views.remove_from_cart,
         name='remove_from_cart'),

     # Checkout
path(
    'checkout/',
    views.checkout_view,
    name='checkout'
),

# Order Success
path(
    'order-success/<str:order_id>/',
    views.order_success,
    name='order_success'
),

# Order History
path(
    'orders/',
    views.order_history,
    name='order_history'
),

# Order Details
path(
    'orders/<str:order_id>/',
    views.order_detail,
    name='order_detail'
),
# Customer Profile
path(
    'profile/',
    views.profile_view,
    name='profile'
),

# Wishlist
path(
    'wishlist/',
    views.wishlist_view,
    name='wishlist'
),

path(
    'wishlist/add/<int:book_id>/',
    views.add_to_wishlist,
    name='add_to_wishlist'
),

path(
    'wishlist/remove/<int:item_id>/',
    views.remove_from_wishlist,
    name='remove_from_wishlist'
),

# Reviews
path(
    'review/add/<int:book_id>/',
    views.add_review,
    name='add_review'
),
# Sales Dashboard
path(
    'sales-dashboard/',
    views.sales_dashboard,
    name='sales_dashboard'
),

# Excel Report
path(
    'sales-report/excel/',
    views.export_sales_excel,
    name='export_sales_excel'
),
# Forgot Password

path(
    'password-reset/',
    auth_views.PasswordResetView.as_view(
        template_name='books/password_reset.html',
        email_template_name='books/password_reset_email.html',
        success_url=reverse_lazy('books:password_reset_done')
    ),
    name='password_reset'
),

path(
    'password-reset/done/',
    auth_views.PasswordResetDoneView.as_view(
        template_name='books/password_reset_done.html'
    ),
    name='password_reset_done'
),

path(
    'reset/<uidb64>/<token>/',
    auth_views.PasswordResetConfirmView.as_view(
        template_name='books/password_reset_confirm.html',
        success_url=reverse_lazy('books:password_reset_complete')
    ),
    name='password_reset_confirm'
),

path(
    'reset/done/',
    auth_views.PasswordResetCompleteView.as_view(
        template_name='books/password_reset_complete.html'
    ),
    name='password_reset_complete'
),

# Change Password

path(
    'change-password/',
    auth_views.PasswordChangeView.as_view(
        template_name='books/change_password.html',
        success_url=reverse_lazy('books:password_change_done')
    ),
    name='password_change'
),

path(
    'change-password/done/',
    auth_views.PasswordChangeDoneView.as_view(
        template_name='books/password_change_done.html'
    ),
    name='password_change_done'
),
path(
    "checkout/<int:book_id>/",
    views.create_checkout_session,
    name="create_checkout_session"
),

path(
    "payment-success/",
    views.payment_success,
    name="payment_success"
),

path(
    "payment-cancel/",
    views.payment_cancel,
    name="payment_cancel"
),
path(
    'invoice/<str:order_id>/',
    views.download_invoice,
    name='download_invoice'
),
]