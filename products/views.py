from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db import models
from django.db.models import Sum, Count
from django.contrib import messages
from django import forms
from .models import Product, Category, Transaction, Sale

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['product', 'quantity', 'price_per_unit', 'notes']
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 1}),
            'price_per_unit': forms.NumberInput(attrs={'step': '0.01'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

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

    context = {
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'total_stock_value': total_stock_value,
        'todays_sales': todays_sales,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'products/dashboard.html', context)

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

class ProductCreateView(CreateView):
    model = Product
    template_name = 'products/product_form.html'
    fields = ['name', 'category', 'cost_price', 'selling_price', 'stock_quantity', 'min_stock_level', 'image']
    success_url = reverse_lazy('product_list')

    def form_valid(self, form):
        messages.success(self.request, 'Product created successfully!')
        return super().form_valid(form)

class ProductUpdateView(UpdateView):
    model = Product
    template_name = 'products/product_form.html'
    fields = ['name', 'category', 'cost_price', 'selling_price', 'stock_quantity', 'min_stock_level', 'image']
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

def transaction_create(request, transaction_type):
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
        form = TransactionForm()

    return render(request, 'products/transaction_form.html', {
        'form': form,
        'transaction_type': transaction_type,
        'title': f'Stock {transaction_type.title()}'
    })

class TransactionUpdateView(UpdateView):
    model = Transaction
    template_name = 'products/transaction_form.html'
    fields = ['product', 'quantity', 'price_per_unit', 'notes']
    success_url = reverse_lazy('transaction_list')

    def form_valid(self, form):
        messages.success(self.request, 'Transaction updated successfully!')
        return super().form_valid(form)

# Sales Views
def pos_interface(request):
    products = Product.objects.filter(stock_quantity__gt=0)
    cart = request.session.get('cart', {})

    if request.method == 'POST':
        if 'add_to_cart' in request.POST:
            product_id = request.POST.get('product_id')
            quantity = int(request.POST.get('quantity', 1))

            if product_id in cart:
                cart[product_id]['quantity'] += quantity
            else:
                product = Product.objects.get(id=product_id)
                cart[product_id] = {
                    'name': product.name,
                    'price': float(product.selling_price),
                    'quantity': quantity
                }

            request.session['cart'] = cart
            messages.success(request, 'Product added to cart!')

        elif 'remove_from_cart' in request.POST:
            product_id = request.POST.get('product_id')
            if product_id in cart:
                del cart[product_id]
                request.session['cart'] = cart
                messages.success(request, 'Product removed from cart!')

        elif 'checkout' in request.POST:
            if cart:
                # Create sale record
                total_amount = sum(item['price'] * item['quantity'] for item in cart.values())
                tax_amount = total_amount * 0.1  # 10% tax
                discount_amount = float(request.POST.get('discount', 0))

                sale = Sale.objects.create(
                    total_amount=total_amount,
                    tax_amount=tax_amount,
                    discount_amount=discount_amount,
                    payment_method=request.POST.get('payment_method', 'Cash')
                )

                # Create transactions for each item
                for product_id, item in cart.items():
                    item['total'] = float(item['price']) * int(item['quantity'])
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
                messages.success(request, f'Sale completed! Total: ${(total_amount - discount_amount + tax_amount):.2f}')
                return redirect('sale_detail', pk=sale.pk)
            else:
                messages.error(request, 'Cart is empty!')

    # Calculate totals
    subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
    tax = subtotal * 0.1
    discount = 0
    total = subtotal + tax - discount

    context = {
        'products': products,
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
