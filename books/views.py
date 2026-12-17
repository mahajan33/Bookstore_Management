from django.views.generic import TemplateView, ListView, DetailView
from django.db.models import Q
from .models import Book, Genre
from .models import Wishlist, Review
import stripe

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST
from .models import Book
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph,
    Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from io import BytesIO
from xml.sax.saxutils import escape
stripe.api_key = settings.STRIPE_SECRET_KEY


# Home Page
class HomeView(TemplateView):
    template_name = 'books/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['featured_books'] = Book.objects.filter(
            is_active=True,
            is_featured=True
        )[:8]

        context['latest_books'] = Book.objects.filter(
            is_active=True
        )[:8]

        context['bestseller_books'] = Book.objects.filter(
            is_active=True,
            is_bestseller=True
        )[:8]

        context['genres'] = Genre.objects.all()

        return context


# Book Listing, Search and Filter
class BookListView(ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        books = Book.objects.filter(
            is_active=True
        ).select_related('author', 'genre')

        search = self.request.GET.get('q', '').strip()
        genre = self.request.GET.get('genre', '')
        sort = self.request.GET.get('sort', '')

        if search:
            books = books.filter(
                Q(title__icontains=search) |
                Q(author__name__icontains=search) |
                Q(isbn__icontains=search)
            )

        if genre:
            books = books.filter(genre__slug=genre)

        if sort == 'price_low':
            books = books.order_by('price')

        elif sort == 'price_high':
            books = books.order_by('-price')

        elif sort == 'rating':
            books = books.order_by('-average_rating')

        else:
            books = books.order_by('-created_at')

        return books

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['genres'] = Genre.objects.all()
        context['search'] = self.request.GET.get('q', '')
        context['selected_genre'] = self.request.GET.get('genre', '')
        context['selected_sort'] = self.request.GET.get('sort', '')

        return context


# Book Details
class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_queryset(self):
        return Book.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['reviews'] = self.object.reviews.all()

        context['related_books'] = Book.objects.filter(
            genre=self.object.genre,
            is_active=True
        ).exclude(id=self.object.id)[:4]

        return context


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.contrib import messages


from .forms import RegisterForm


def register_view(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Registration successful!'
            )

            return redirect('books:home')

    else:

        form = RegisterForm()

    return render(
        request,
        'books/register.html',
        {'form': form}
    )

from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem


# View Cart
@login_required
def cart_view(request):

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.select_related('book').all()

    return render(request, 'books/cart.html', {
        'cart': cart,
        'items': items,
        'total': cart.get_total()
    })


# Add to Cart
@login_required
@require_POST
def add_to_cart(request, book_id):

    book = get_object_or_404(
        Book, id=book_id, is_active=True
    )

    cart, _ = Cart.objects.get_or_create(
        user=request.user
    )

    item = CartItem.objects.filter(
        cart=cart, book=book
    ).first()

    current_quantity = item.quantity if item else 0

    if current_quantity + 1 > book.stock:

        messages.error(request, 'Not enough stock available.')

    else:

        if item:
            item.quantity += 1
            item.save(update_fields=['quantity'])
        else:
            CartItem.objects.create(
                cart=cart,
                book=book,
                quantity=1
            )

        messages.success(
            request, 'Book added to cart successfully!'
        )

    return redirect('books:cart')


# Update Cart Quantity
@login_required
@require_POST
def update_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(request, 'Invalid quantity.')
        return redirect('books:cart')

    if 1 <= quantity <= item.book.stock:

        item.quantity = quantity
        item.save(update_fields=['quantity'])

        messages.success(request, 'Cart updated successfully.')

    else:

        messages.error(request, 'Invalid quantity or insufficient stock.')

    return redirect('books:cart')


# Remove Book from Cart
@login_required
@require_POST
def remove_from_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    item.delete()

    messages.success(request, 'Book removed from cart.')

    return redirect('books:cart')


from django.db import transaction
from .models import Order, OrderItem
from decimal import Decimal


@login_required
def checkout_view(request):

    cart, _ = Cart.objects.get_or_create(
        user=request.user
    )

    if not cart.items.exists():

        messages.error(request, 'Your cart is empty.')

        return redirect('books:cart')

    if request.method == 'POST':

        full_name = request.POST.get(
            'full_name', ''
        ).strip()

        phone = request.POST.get(
            'phone', ''
        ).strip()

        shipping_address = request.POST.get(
            'shipping_address', ''
        ).strip()

        payment_method = request.POST.get(
            'payment_method', 'COD'
        )

        if not full_name or not phone or not shipping_address:

            messages.error(
                request,
                'Please fill all required fields.'
            )

            return redirect('books:checkout')

        if not phone.isdigit() or len(phone) != 10:

            messages.error(
                request,
                'Enter a valid mobile number.'
            )

            return redirect('books:checkout')

        if payment_method not in ['COD', 'STRIPE']:

            messages.error(request, 'Invalid payment method.')

            return redirect('books:checkout')

        with transaction.atomic():

            cart = Cart.objects.select_for_update().get(
                id=cart.id
            )

            items = list(
                cart.items.select_for_update()
                .order_by('book_id')
            )

            if not items:
                return redirect('books:cart')

            locked_books = {
                book.id: book
                for book in Book.objects.select_for_update()
                .filter(id__in=[item.book_id for item in items])
                .order_by('id')
            }

            total = Decimal('0.00')

            for item in items:

                book = locked_books[item.book_id]

                if not book.is_active or book.stock < item.quantity:

                    messages.error(
                        request,
                        f'{book.title} has insufficient stock.'
                    )

                    return redirect('books:cart')

                total += (
                    book.get_discount_price()
                    * item.quantity
                )

            order = Order.objects.create(

                user=request.user,

                total_amount=total,

                shipping_address=(
                    f'{full_name}\n'
                    f'{phone}\n'
                    f'{shipping_address}'
                ),

                payment_method=(
                    'Stripe'
                    if payment_method == 'STRIPE'
                    else 'Cash on Delivery'
                ),

                payment_status='pending',

                order_status='pending'
            )

            for item in items:

                book = locked_books[item.book_id]

                OrderItem.objects.create(

                    order=order,

                    book=book,

                    quantity=item.quantity,

                    price=book.get_discount_price()
                )

                if payment_method == 'COD':

                    book.stock -= item.quantity

                    book.save(
                        update_fields=['stock', 'updated_at']
                    )

            if payment_method == 'COD':

                cart.items.all().delete()

        # Cash on Delivery

        if payment_method == 'COD':

            messages.success(
                request,
                'Order placed successfully!'
            )

            return redirect(
                'books:order_success',
                order_id=order.order_id
            )

        # Stripe Online Payment

        stripe.api_key = settings.STRIPE_SECRET_KEY

        line_items = []

        for item in order.items.select_related('book'):

            line_items.append({

                'price_data': {

                    'currency': 'inr',

                    'product_data': {
                        'name': item.book.title
                    },

                    'unit_amount': int(item.price * 100)
                },

                'quantity': item.quantity
            })

        try:

            checkout_session = stripe.checkout.Session.create(

                allowed_payment_method_types=['card'],

                line_items=line_items,

                mode='payment',

                metadata={
                    'order_id': order.order_id
                },

                success_url=request.build_absolute_uri(
                    reverse('books:payment_success')
                ) + '?session_id={CHECKOUT_SESSION_ID}',

                cancel_url=request.build_absolute_uri(
                    reverse('books:payment_cancel')
                ),

                idempotency_key=order.order_id
            )

            order.stripe_session_id = checkout_session.id

            order.save(
                update_fields=['stripe_session_id']
            )

            return redirect(checkout_session.url)

        except stripe.StripeError:

            messages.error(
                request,
                'Unable to start payment. Please try again.'
            )

            return redirect('books:checkout')

    return render(
        request,
        'books/checkout.html',
        {
            'cart': cart,
            'items': cart.items.select_related('book'),
            'total': cart.get_total()
        }
    )
# Order Success
@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    return render(
        request,
        'books/order_success.html',
        {'order': order}
    )


# Order History
@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'books/order_history.html',
        {'orders': orders}
    )


# Order Details
@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    return render(request, 'books/order_detail.html', {
        'order': order,
        'items': order.items.select_related('book')
    })

from .forms import ProfileForm


@login_required
def profile_view(request):

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('books:profile')

    else:

        form = ProfileForm(
            instance=request.user
        )

    context = {
        'form': form,
        'total_orders': Order.objects.filter(
            user=request.user
        ).count(),
        'total_wishlist': Wishlist.objects.filter(
            user=request.user
        ).count(),
    }

    return render(
        request,
        'books/profile.html',
        context
    )
# View Wishlist
@login_required
def wishlist_view(request):

    items = Wishlist.objects.filter(
        user=request.user,
        book__is_active=True
    ).select_related('book', 'book__author', 'book__genre')

    return render(
        request,
        'books/wishlist.html',
        {'items': items}
    )


# Add to Wishlist
@login_required
@require_POST
def add_to_wishlist(request, book_id):

    book = get_object_or_404(
        Book,
        id=book_id,
        is_active=True
    )

    item, created = Wishlist.objects.get_or_create(
        user=request.user,
        book=book
    )

    if created:

        messages.success(
            request,
            'Book added to wishlist!'
        )

    else:

        messages.info(
            request,
            'Book is already in your wishlist.'
        )

    return redirect(
        'books:book_detail',
        slug=book.slug
    )


# Remove from Wishlist
@login_required
@require_POST
def remove_from_wishlist(request, item_id):

    item = get_object_or_404(
        Wishlist,
        id=item_id,
        user=request.user
    )

    item.delete()

    messages.success(
        request,
        'Book removed from wishlist.'
    )

    return redirect('books:wishlist')

from django.db.models import Avg, Count


@login_required
@require_POST
def add_review(request, book_id):

    book = get_object_or_404(
        Book,
        id=book_id,
        is_active=True
    )

    comment = request.POST.get(
        'comment', ''
    ).strip()

    try:

        rating = int(
            request.POST.get('rating', 0)
        )

    except (ValueError, TypeError):

        rating = 0

    if not 1 <= rating <= 5:

        messages.error(
            request,
            'Please select a valid rating.'
        )

        return redirect(
            'books:book_detail',
            slug=book.slug
        )

    if not comment or len(comment) > 2000:

        messages.error(
            request,
            'Enter a review between 1 and 2000 characters.'
        )

        return redirect(
            'books:book_detail',
            slug=book.slug
        )

    with transaction.atomic():

        book = Book.objects.select_for_update().get(
            id=book.id
        )

        review, created = Review.objects.update_or_create(
            book=book,
            user=request.user,
            defaults={
                'rating': rating,
                'comment': comment
            }
        )

        result = Review.objects.filter(
            book=book
        ).aggregate(
            average=Avg('rating'),
            total=Count('id')
        )

        book.average_rating = round(
            result['average'] or 0, 2
        )

        book.total_reviews = result['total']

        book.save(
            update_fields=[
                'average_rating',
                'total_reviews'
            ]
        )

    messages.success(
        request,
        'Your review has been saved!'
    )

    return redirect(
        'books:book_detail',
        slug=book.slug
    )

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.core.serializers.json import DjangoJSONEncoder
import json


@staff_member_required(login_url='admin:login')
def sales_dashboard(request):

    # Total Books
    total_books = Book.objects.count()

    # Total Customers
    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    # Total Orders
    total_orders = Order.objects.count()

    # Paid and non-cancelled orders
    paid_orders = Order.objects.filter(
        payment_status='paid'
    ).exclude(
        order_status='cancelled'
    )

    # Total Revenue
    total_revenue = paid_orders.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    # Pending Orders
    pending_orders = Order.objects.filter(
        order_status='pending'
    ).count()

    # Delivered Orders
    delivered_orders = Order.objects.filter(
        order_status='delivered'
    ).count()

    # Low Stock Books
    low_stock_books = Book.objects.filter(
        stock__lte=5,
        is_active=True
    ).order_by('stock')

    low_stock_count = low_stock_books.count()

    # Monthly Sales
    monthly_sales = paid_orders.annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        revenue=Sum('total_amount')
    ).order_by('month')

    months = []
    sales = []

    for item in monthly_sales:

        months.append(
            item['month'].strftime('%b %Y')
        )

        sales.append(float(item['revenue']))

    # Order Status Chart
    order_status_data = Order.objects.values(
        'order_status'
    ).annotate(
        total=Count('id')
    ).order_by('order_status')

    status_labels = [
        item['order_status'].title()
        for item in order_status_data
    ]

    status_counts = [
        item['total']
        for item in order_status_data
    ]

    # Best Selling Books
    best_selling_books = OrderItem.objects.filter(
        order__payment_status='paid'
    ).exclude(
        order__order_status='cancelled'
    ).values(
        'book__title'
    ).annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]

    # Recent Orders
    recent_orders = Order.objects.select_related(
        'user'
    ).order_by('-created_at')[:10]

    context = {

        'total_books': total_books,
        'total_customers': total_customers,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,

        'low_stock_books': low_stock_books,
        'low_stock_count': low_stock_count,

        'best_selling_books': best_selling_books,
        'recent_orders': recent_orders,

        'months': months,
        'sales': sales,
        'status_labels': status_labels,
        'status_counts': status_counts,

    }

    return render(
        request,
        'books/sales_dashboard.html',
        context
    )
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from django.http import HttpResponse


@staff_member_required(login_url='admin:login')
def export_sales_excel(request):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = 'Sales Report'

    # Report Title
    sheet.merge_cells('A1:H1')

    sheet['A1'] = 'BookNest - Sales Report'

    sheet['A1'].font = Font(
        bold=True,
        size=18,
        color='FFFFFF'
    )

    sheet['A1'].fill = PatternFill(
        fill_type='solid',
        fgColor='14213D'
    )

    sheet['A1'].alignment = Alignment(
        horizontal='center'
    )

    sheet.row_dimensions[1].height = 35

    # Column Headerss
    headers = [
        'Order ID',
        'Customer',
        'Order Date',
        'Amount',
        'Payment Method',
        'Payment Status',
        'Order Status',
        'Total Quantity'
    ]

    sheet.append(headers)

    for cell in sheet[2]:

        cell.font = Font(
            bold=True,
            color='FFFFFF'
        )

        cell.fill = PatternFill(
            fill_type='solid',
            fgColor='14213D'
        )

        cell.alignment = Alignment(
            horizontal='center'
        )

    orders = Order.objects.select_related(
        'user'
    ).annotate(
        total_quantity=Sum('items__quantity')
    ).order_by('-created_at')

    total_revenue = 0

    for order in orders:

        sheet.append([
            order.order_id,
            order.user.username,
            order.created_at.strftime('%d-%m-%Y'),
            float(order.total_amount),
            order.payment_method,
            order.get_payment_status_display(),
            order.get_order_status_display(),
            order.total_quantity or 0
        ])

        # Calculate actual paid revenue
        if (
            order.payment_status == 'paid'
            and order.order_status != 'cancelled'
        ):

            total_revenue += order.total_amount

    sheet.append([
        'TOTAL PAID REVENUE',
        '',
        '',
        float(total_revenue),
        '',
        '',
        '',
        ''
    ])

    for cell in sheet[sheet.max_row]:

        cell.font = Font(bold=True)

        cell.fill = PatternFill(
            fill_type='solid',
            fgColor='FCA311'
        )

    # Amount formatting
    for row in range(3, sheet.max_row + 1):

        sheet.cell(row=row, column=4).number_format = '₹#,##0.00'

    # Column Width
    widths = [45, 22, 18, 18, 25, 20, 20, 18]

    for index, width in enumerate(widths, 1):

        sheet.column_dimensions[
            get_column_letter(index)
        ].width = width

    sheet.freeze_panes = 'A3'

    sheet.auto_filter.ref = (
        f'A2:H{sheet.max_row - 1}'
    )

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-'
            'officedocument.spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="BookNest_Sales_Report.xlsx"'
    )

    workbook.save(response)

    return response
from .forms import RegisterForm




@require_POST
def create_checkout_session(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    checkout_session = stripe.checkout.Session.create(

        allowed_payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "inr",
                    "product_data": {
                        "name": book.title,
                    },
                    "unit_amount": int(book.price * 100),
                },
                "quantity": 1,
            }
        ],

        mode="payment",

        success_url=request.build_absolute_uri(
            reverse("books:payment_success")
        ) + "?session_id={CHECKOUT_SESSION_ID}",

        cancel_url=request.build_absolute_uri(
            reverse("books:payment_cancel")
        ),
    )

    return redirect(checkout_session.url)


def payment_success(request):

    stripe.api_key = settings.STRIPE_SECRET_KEY

    session_id = request.GET.get('session_id')

    paid = False

    error = None

    try:

        if session_id:

            session = stripe.checkout.Session.retrieve(
                session_id
            )

            paid = session.payment_status == 'paid'

            order_id = session.metadata.to_dict().get('order_id')

            # Cart Order Payment

            if order_id:

                if not request.user.is_authenticated:

                    return redirect(
                        settings.LOGIN_URL
                    )

                with transaction.atomic():

                    order = get_object_or_404(

                        Order.objects.select_for_update(),

                        order_id=order_id,

                        user=request.user,

                        stripe_session_id=session_id
                    )

                    if (
                        paid
                        and session.currency == 'inr'
                        and session.amount_total
                        == int(order.total_amount * 100)
                    ):

                        if order.payment_status != 'paid':

                            order_items = list(
                                order.items.order_by('book_id')
                            )

                            books = {
                                book.id: book
                                for book in Book.objects
                                .select_for_update()
                                .filter(
                                    id__in=[
                                        item.book_id
                                        for item in order_items
                                    ]
                                )
                                .order_by('id')
                            }

                            stock_available = all(
                                books[item.book_id].stock
                                >= item.quantity
                                for item in order_items
                            )

                            order.payment_status = 'paid'

                            if stock_available:

                                for item in order_items:

                                    book = books[item.book_id]

                                    book.stock -= item.quantity

                                    book.save(
                                        update_fields=[
                                            'stock',
                                            'updated_at'
                                        ]
                                    )

                                    cart_item = CartItem.objects.filter(
                                        cart__user=request.user,
                                        book_id=item.book_id
                                    ).first()

                                    if cart_item:

                                        if cart_item.quantity <= item.quantity:

                                            cart_item.delete()

                                        else:

                                            cart_item.quantity -= item.quantity

                                            cart_item.save(
                                                update_fields=['quantity']
                                            )

                                order.order_status = 'processing'

                            else:

                                order.notes = (
                                    'Payment received. '
                                    'Stock unavailable. '
                                    'Manual review required.'
                                )

                            order.save()

                        return redirect(

                            'books:order_success',

                            order_id=order.order_id
                        )

                    paid = False

    except stripe.APIConnectionError:

        error = (
            'Network error. Please refresh '
            'to verify your payment.'
        )

    except stripe.StripeError:

        error = 'Unable to verify payment.'

    return render(

        request,

        'books/payment_success.html',

        {
            'paid': paid,
            'error': error
        }
    )
def payment_cancel(request):

    return render(
        request,
        'books/payment_cancel.html'
    )
@login_required
def download_invoice(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    items = order.items.select_related('book')

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    elements = []

    # Company Name

    elements.append(
        Paragraph(
            "<b>BookNest</b>",
            styles['Title']
        )
    )

    elements.append(
        Paragraph(
            "Online Bookstore Management System",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 20))

    # Invoice Heading

    elements.append(
        Paragraph(
            "<b>ORDER INVOICE</b>",
            styles['Heading1']
        )
    )

    elements.append(Spacer(1, 15))

    # Order Information

    order_details = [

        ['Order ID', order.order_id],

        [
            'Order Date',
            order.created_at.strftime('%d-%m-%Y')
        ],

        [
            'Customer',
            order.user.get_full_name()
            or order.user.username
        ],

        ['Email', order.user.email],

        ['Payment Method', order.payment_method],

        [
            'Payment Status',
            order.get_payment_status_display()
        ],

        [
            'Order Status',
            order.get_order_status_display()
        ],

    ]

    details_table = Table(
        [
            [
                Paragraph(escape(str(label)), styles['Normal']),
                Paragraph(escape(str(value)), styles['Normal'])
            ]
            for label, value in order_details
        ],
        colWidths=[135, 385]
    )

    details_table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (0, -1),
         colors.HexColor('#F1F5F9')),

        ('FONTNAME', (0, 0), (0, -1),
         'Helvetica-Bold'),

        ('VALIGN', (0, 0), (-1, -1), 'TOP'),

        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),

        ('TOPPADDING', (0, 0), (-1, -1), 8),

        ('GRID', (0, 0), (-1, -1), 0.4,
         colors.lightgrey),

    ]))

    elements.append(details_table)

    elements.append(Spacer(1, 20))

    # Shipping Address

    elements.append(
        Paragraph(
            "<b>Shipping Address</b>",
            styles['Heading2']
        )
    )

    address = escape(
        order.shipping_address
    ).replace('\n', '<br/>')

    elements.append(
        Paragraph(address, styles['Normal'])
    )

    elements.append(Spacer(1, 20))

    # Books Table

    data = [

        [
            'Sr.',
            'Book Name',
            'Qty',
            'Price (INR)',
            'Total (INR)'
        ]

    ]

    for index, item in enumerate(items, start=1):

        data.append([

            str(index),

            Paragraph(
                escape(item.book.title),
                styles['Normal']
            ),

            str(item.quantity),

            f'{item.price:,.2f}',

            f'{item.get_total():,.2f}'

        ])

    # Total Amount

    data.append([

        '',

        'Grand Total',

        '',

        '',

        f'{order.total_amount:,.2f}'

    ])

    book_table = Table(
        data,
        colWidths=[35, 215, 45, 110, 115],
        repeatRows=1
    )

    book_table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0),
         colors.HexColor('#14213D')),

        ('TEXTCOLOR', (0, 0), (-1, 0),
         colors.white),

        ('FONTNAME', (0, 0), (-1, 0),
         'Helvetica-Bold'),

        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),

        ('VALIGN', (0, 0), (-1, -1), 'TOP'),

        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),

        ('TOPPADDING', (0, 0), (-1, -1), 10),

        ('ROWBACKGROUNDS', (0, 1), (-1, -2),
         [colors.white, colors.HexColor('#F8FAFC')]),

        ('GRID', (0, 0), (-1, -1), 0.5,
         colors.lightgrey),

        ('BACKGROUND', (0, -1), (-1, -1),
         colors.HexColor('#FCA311')),

        ('FONTNAME', (0, -1), (-1, -1),
         'Helvetica-Bold'),

    ]))

    elements.append(book_table)

    elements.append(Spacer(1, 30))

    # Footer

    elements.append(
        Paragraph(
            "<b>Thank you for shopping with BookNest!</b>",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "This is a computer-generated order invoice "
            "for demonstration purposes.",
            styles['Normal']
        )
    )

    doc.build(elements)

    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="Invoice_{order.order_id}.pdf"'
    )

    buffer.close()

    return response