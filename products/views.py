from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db import models
from django.db.models import Sum, Count
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.utils import timezone
from .models import Product, Category, Transaction, Sale, UserProfile
from .forms import ProductForm, TransactionForm
import json



@login_required
def dashboard(request):
    # Key metrics
    total_products = Product.objects.count()
    low_stock_products = Product.objects.filter(stock_quantity__lte=models.F('min_stock_level')).count()
    total_stock_value = Product.objects.aggregate(
        total=Sum(models.F('stock_quantity') * models.F('cost_price'))
    )['total'] or 0

    # Recent transactions
    recent_transactions = Transaction.objects.select_related('product').order_by('-date')[:5]

    # Today's sales (simplified - in real app would filter by date)
    todays_sales = Sale.objects.aggregate(total=Sum('total_amount'))['total'] or 0

    # Chart data - Stock by category
    stock_by_category = Product.objects.values('category__name').annotate(
        total_stock=Sum('stock_quantity')
    ).order_by('category__name')

    # Chart data - Top selling products (all time, fallback to recent)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.now() - timedelta(days=30)
    top_products = Transaction.objects.filter(
        transaction_type='SALE'
    ).values('product__name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]

    # If no recent sales, get all sales data
    if not top_products:
        top_products = Transaction.objects.filter(
            transaction_type='SALE'
        ).values('product__name').annotate(
            total_sold=Sum('quantity')
        ).order_by('-total_sold')[:5]

    # Chart data - Sales over time (last 7 days, or hourly for today if no historical data)
    sales_over_time = []
    seven_days_ago = datetime.now() - timedelta(days=7)

    # First try to get daily data for the last 7 days
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).date()
        daily_total = Sale.objects.filter(
            created_at__date=date
        ).aggregate(total=Sum('total_amount'))['total'] or 0

        if daily_total > 0:
            sales_over_time.append({
                'date': date.isoformat(),
                'daily_sales': float(daily_total)
            })

    # If we only have today's data, show hourly breakdown for today
    if len(sales_over_time) <= 1:
        sales_over_time = []
        today = datetime.now().date()
        for hour in range(24):
            start_time = datetime.combine(today, datetime.min.time()) + timedelta(hours=hour)
            end_time = start_time + timedelta(hours=1)

            hourly_total = Sale.objects.filter(
                created_at__gte=start_time,
                created_at__lt=end_time
            ).aggregate(total=Sum('total_amount'))['total'] or 0

            if hourly_total > 0:
                sales_over_time.append({
                    'date': f'{hour}:00',
                    'daily_sales': float(hourly_total)
                })

    # Sort by date/time
    sales_over_time.sort(key=lambda x: x['date'])

    context = {
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'total_stock_value': total_stock_value,
        'todays_sales': todays_sales,
        'recent_transactions': recent_transactions,
        'stock_by_category': list(stock_by_category),
        'top_products': list(top_products),
        'sales_over_time': list(sales_over_time),
    }
    return render(request, 'products/dashboard.html', context)

@method_decorator(login_required, name='dispatch')
class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 10

    def get_queryset(self):
        queryset = Product.objects.select_related('category')
        search = self.request.GET.get('search')
        category = self.request.GET.get('category')

        if search:
            queryset = queryset.filter(name__icontains=search)
        if category:
            queryset = queryset.filter(category_id=category)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

@method_decorator(login_required, name='dispatch')
class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('product_list')

    def form_valid(self, form):
        # Generate barcode for new product
        import random
        import string

        while True:
            barcode = ''.join(random.choices(string.digits, k=12))
            if not Product.objects.filter(barcode=barcode).exists():
                form.instance.barcode = barcode
                break

        messages.success(self.request, 'Product created successfully!')
        return super().form_valid(form)

class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('product_list')

    def form_valid(self, form):
        messages.success(self.request, 'Product updated successfully!')
        return super().form_valid(form)

class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'products/product_confirm_delete.html'
    success_url = reverse_lazy('product_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Product deleted successfully!')
        return super().delete(request, *args, **kwargs)

def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related('category'), pk=pk)
    recent_transactions = Transaction.objects.filter(product=product).order_by('-date')[:10]

    # Calculate total inventory value
    total_value = product.stock_quantity * product.cost_price

    context = {
        'product': product,
        'recent_transactions': recent_transactions,
        'total_value': total_value,
    }
    return render(request, 'products/product_detail.html', context)

class TransactionListView(ListView):
    model = Transaction
    template_name = 'products/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 20

    def get_queryset(self):
        queryset = Transaction.objects.select_related('product').order_by('-date')
        product = self.request.GET.get('product')
        transaction_type = self.request.GET.get('type')

        if product:
            queryset = queryset.filter(product_id=product)
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['products'] = Product.objects.all()
        return context

def transaction_create(request, transaction_type, product_id=None):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.transaction_type = transaction_type.upper()
            transaction.save()

            # Update product stock
            product = transaction.product
            if transaction_type in ['IN', 'SALE']:
                if transaction_type == 'IN':
                    product.stock_quantity += transaction.quantity
                else:  # SALE
                    product.stock_quantity -= transaction.quantity
                product.save()

            messages.success(request, f'Transaction created successfully!')
            return redirect('transaction_list')
    else:
        # Check for product_id from URL or query parameter
        initial_data = {}
        selected_product_id = product_id or request.GET.get('product')

        if selected_product_id:
            try:
                product = Product.objects.get(pk=selected_product_id)
                initial_data['product'] = product
            except Product.DoesNotExist:
                pass
        form = TransactionForm(initial=initial_data)

    return render(request, 'products/transaction_form.html', {
        'form': form,
        'transaction_type': transaction_type,
        'title': f'Stock {transaction_type.title()}'
    })

class TransactionUpdateView(UpdateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'products/transaction_form.html'
    success_url = reverse_lazy('transaction_list')

    def form_valid(self, form):
        messages.success(self.request, 'Transaction updated successfully!')
        return super().form_valid(form)

# Sales Views
def pos_interface(request):
    # Query available products (QuerySet kept for server-side rendering)
    products_qs = Product.objects.filter(stock_quantity__gt=0)

    # JSON-serializable product list for the frontend JS
    products_list = list(products_qs.values(
        'id', 'name', 'selling_price', 'stock_quantity', 'image', 'barcode'
    ))

    # Ensure cart keys are strings (session serialization) and item totals exist
    cart = request.session.get('cart', {})

    # Normalize existing cart items (in case older sessions lack 'total')
    for pid, item in list(cart.items()):
        # ensure numeric types
        item['price'] = float(item.get('price', 0))
        item['quantity'] = int(item.get('quantity', 0))
        item['total'] = float(item.get('total', item['price'] * item['quantity']))
        cart[pid] = item

    # Check for product parameter to auto-add to cart
    product_id = request.GET.get('product')
    if product_id and not request.method == 'POST':
        try:
            product = Product.objects.get(id=product_id, stock_quantity__gt=0)
            product_id_str = str(product_id)

            if product_id_str in cart:
                cart[product_id_str]['quantity'] += 1
            else:
                cart[product_id_str] = {
                    'name': product.name,
                    'price': float(product.selling_price),
                    'quantity': 1,
                }

            # Recompute total for this item
            cart[product_id_str]['total'] = float(cart[product_id_str]['price']) * int(cart[product_id_str]['quantity'])
            request.session['cart'] = cart
            messages.success(request, f'{product.name} added to cart!')
        except Product.DoesNotExist:
            pass

    if request.method == 'POST':
        # Add to cart
        if 'add_to_cart' in request.POST:
            product_id = str(request.POST.get('product_id'))
            quantity = int(request.POST.get('quantity', 1))

            # Load product to validate price/stock
            product = Product.objects.get(id=product_id)

            if product_id in cart:
                cart[product_id]['quantity'] += quantity
            else:
                cart[product_id] = {
                    'name': product.name,
                    'price': float(product.selling_price),
                    'quantity': quantity,
                }

            # Recompute total for this item
            cart[product_id]['total'] = float(cart[product_id]['price']) * int(cart[product_id]['quantity'])

            request.session['cart'] = cart
            messages.success(request, 'Product added to cart!')

        # Remove from cart
        elif 'remove_from_cart' in request.POST:
            product_id = str(request.POST.get('product_id'))
            if product_id in cart:
                del cart[product_id]
                request.session['cart'] = cart
                messages.success(request, 'Product removed from cart!')

        # Checkout
        elif 'checkout' in request.POST:
            if cart:
                # Recalculate totals server-side (defensive)
                subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
                tax_amount = subtotal * 0.1  # 10% tax
                discount_amount = float(request.POST.get('discount', 0))

                sale = Sale.objects.create(
                    total_amount=subtotal,
                    tax_amount=tax_amount,
                    discount_amount=discount_amount,
                    payment_method=request.POST.get('payment_method', 'Cash')
                )

                # Create transactions and decrement stock
                for product_id, item in cart.items():
                    # ensure types
                    item_total = float(item['price']) * int(item['quantity'])
                    item['total'] = item_total

                    product = Product.objects.get(id=product_id)
                    Transaction.objects.create(
                        product=product,
                        transaction_type='SALE',
                        quantity=item['quantity'],
                        price_per_unit=item['price'],
                        notes=f'Sale #{sale.id}'
                    )
                    product.stock_quantity -= item['quantity']
                    product.save()

                # Clear cart
                request.session['cart'] = {}
                messages.success(request, f'Sale completed! Total: ${(subtotal - discount_amount + tax_amount):.2f}')
                return redirect('sale_detail', pk=sale.pk)
            else:
                messages.error(request, 'Cart is empty!')

    # Calculate totals for display (always computed server-side)
    subtotal = sum(item['price'] * item['quantity'] for item in cart.values()) if cart else 0.0
    tax = subtotal * 0.1
    discount = 0.0
    total = subtotal + tax - discount

    context = {
        'products': products_qs,
        'products_list': products_list,   # <-- use this with json_script
        'cart': cart,
        'subtotal': subtotal,
        'tax': tax,
        'discount': discount,
        'total': total,
    }
    return render(request, 'products/pos.html', context)

class SaleListView(ListView):
    model = Sale
    template_name = 'products/sale_list.html'
    context_object_name = 'sales'
    paginate_by = 20

def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    transactions = Transaction.objects.filter(notes__contains=f'Sale #{sale.id}')
    context = {
        'sale': sale,
        'transactions': transactions,
    }
    return render(request, 'products/sale_detail.html', context)

# Reporting Views
def reports(request):
    # Inventory Report
    inventory_report = Product.objects.select_related('category').annotate(
        total_value=models.F('stock_quantity') * models.F('cost_price')
    ).order_by('name')

    # Sales Summary (last 30 days)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.now() - timedelta(days=30)
    sales_summary = Sale.objects.filter(created_at__gte=thirty_days_ago).aggregate(
        total_sales=Sum('total_amount'),
        total_tax=Sum('tax_amount'),
        total_discount=Sum('discount_amount'),
        net_sales=Sum(models.F('total_amount') - models.F('discount_amount') + models.F('tax_amount')),
        sales_count=Count('id')
    )

    # Low Stock Report
    low_stock_report = Product.objects.filter(
        stock_quantity__lte=models.F('min_stock_level')
    ).order_by('stock_quantity')

    context = {
        'inventory_report': inventory_report,
        'sales_summary': sales_summary,
        'low_stock_report': low_stock_report,
    }
    return render(request, 'products/reports.html', context)

def export_inventory_csv(request):
    import csv
    from django.http import HttpResponse

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inventory_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Product Name', 'Category', 'Stock Quantity', 'Cost Price', 'Selling Price', 'Total Value'])

    products = Product.objects.select_related('category').annotate(
        total_value=models.F('stock_quantity') * models.F('cost_price')
    ).order_by('name')

    for product in products:
        writer.writerow([
            product.name,
            product.category.name,
            product.stock_quantity,
            product.cost_price,
            product.selling_price,
            product.total_value
        ])

    return response

def export_sales_csv(request):
    import csv
    from django.http import HttpResponse

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sales_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Sale ID', 'Date', 'Total Amount', 'Tax', 'Discount', 'Net Amount', 'Payment Method'])

    sales = Sale.objects.all().order_by('-created_at')

    for sale in sales:
        writer.writerow([
            sale.id,
            sale.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            sale.total_amount,
            sale.tax_amount,
            sale.discount_amount,
            sale.net_amount,
            sale.payment_method
        ])

    return response

def export_inventory_excel(request):
    from openpyxl import Workbook
    from django.http import HttpResponse

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="inventory_report.xlsx"'

    wb = Workbook()
    ws = wb.active
    ws.title = "Inventory Report"

    # Header
    headers = ['Product Name', 'Category', 'Stock Quantity', 'Cost Price', 'Selling Price', 'Total Value', 'Status']
    for col_num, header in enumerate(headers, 1):
        ws.cell(row=1, column=col_num, value=header)

    # Data
    products = Product.objects.select_related('category').annotate(
        total_value=models.F('stock_quantity') * models.F('cost_price')
    ).order_by('name')

    for row_num, product in enumerate(products, 2):
        ws.cell(row=row_num, column=1, value=product.name)
        ws.cell(row=row_num, column=2, value=product.category.name)
        ws.cell(row=row_num, column=3, value=product.stock_quantity)
        ws.cell(row=row_num, column=4, value=float(product.cost_price))
        ws.cell(row=row_num, column=5, value=float(product.selling_price))
        ws.cell(row=row_num, column=6, value=float(product.total_value))
        ws.cell(row=row_num, column=7, value='Low Stock' if product.is_low_stock else 'In Stock')

    wb.save(response)
    return response

def export_sales_excel(request):
    from openpyxl import Workbook
    from django.http import HttpResponse

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="sales_report.xlsx"'

    wb = Workbook()
    ws = wb.active
    ws.title = "Sales Report"

    # Header
    headers = ['Sale ID', 'Date', 'Total Amount', 'Tax', 'Discount', 'Net Amount', 'Payment Method']
    for col_num, header in enumerate(headers, 1):
        ws.cell(row=1, column=col_num, value=header)

    # Data
    sales = Sale.objects.all().order_by('-created_at')

    for row_num, sale in enumerate(sales, 2):
        ws.cell(row=row_num, column=1, value=sale.id)
        ws.cell(row=row_num, column=2, value=sale.created_at.strftime('%Y-%m-%d %H:%M:%S'))
        ws.cell(row=row_num, column=3, value=float(sale.total_amount))
        ws.cell(row=row_num, column=4, value=float(sale.tax_amount))
        ws.cell(row=row_num, column=5, value=float(sale.discount_amount))
        ws.cell(row=row_num, column=6, value=float(sale.net_amount))
        ws.cell(row=row_num, column=7, value=sale.payment_method)

    wb.save(response)
    return response

def export_inventory_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from django.http import HttpResponse
    from io import BytesIO

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="inventory_report.pdf"'

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Inventory Report", styles['Heading1']))
    elements.append(Spacer(1, 12))

    # Data
    products = Product.objects.select_related('category').annotate(
        total_value=models.F('stock_quantity') * models.F('cost_price')
    ).order_by('name')

    data = [['Product Name', 'Category', 'Stock', 'Cost Price', 'Selling Price', 'Total Value', 'Status']]
    for product in products:
        data.append([
            product.name,
            product.category.name,
            str(product.stock_quantity),
            f'${product.cost_price:.2f}',
            f'${product.selling_price:.2f}',
            f'${product.total_value:.2f}',
            'Low Stock' if product.is_low_stock else 'In Stock'
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

# Authentication Views
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'products/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

@login_required
def user_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.role = request.POST.get('role', profile.role)
        profile.phone = request.POST.get('phone', profile.phone)
        profile.address = request.POST.get('address', profile.address)
        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('user_profile')
    return render(request, 'products/user_profile.html', {'profile': profile})

def export_sales_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from django.http import HttpResponse
    from io import BytesIO

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="sales_report.pdf"'

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Sales Report", styles['Heading1']))
    elements.append(Spacer(1, 12))

    # Data
    sales = Sale.objects.all().order_by('-created_at')

    data = [['Sale ID', 'Date', 'Total Amount', 'Tax', 'Discount', 'Net Amount', 'Payment Method']]
    for sale in sales:
        data.append([
            str(sale.id),
            sale.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            f'${sale.total_amount:.2f}',
            f'${sale.tax_amount:.2f}',
            f'${sale.discount_amount:.2f}',
            f'${sale.net_amount:.2f}',
            sale.payment_method
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response
