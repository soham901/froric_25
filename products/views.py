from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db import models
from django.db.models import Sum, Count
from django.contrib import messages
from .models import Product, Category, Transaction, Sale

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
