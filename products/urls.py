from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/add/', views.ProductCreateView.as_view(), name='product_add'),
    path('products/<int:pk>/edit/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
    path('transactions/', views.TransactionListView.as_view(), name='transaction_list'),
    path('transactions/<str:transaction_type>/add/', views.transaction_create, name='transaction_add'),
    path('transactions/<str:transaction_type>/add/<int:product_id>/', views.transaction_create, name='transaction_add_with_product'),
    path('transactions/<int:pk>/edit/', views.TransactionUpdateView.as_view(), name='transaction_edit'),
    path('pos/', views.pos_interface, name='pos'),
    path('sales/', views.SaleListView.as_view(), name='sale_list'),
    path('sales/<int:pk>/', views.sale_detail, name='sale_detail'),
    path('reports/', views.reports, name='reports'),
    path('reports/inventory/csv/', views.export_inventory_csv, name='export_inventory_csv'),
    path('reports/inventory/excel/', views.export_inventory_excel, name='export_inventory_excel'),
    path('reports/inventory/pdf/', views.export_inventory_pdf, name='export_inventory_pdf'),
    path('reports/sales/csv/', views.export_sales_csv, name='export_sales_csv'),
    path('reports/sales/excel/', views.export_sales_excel, name='export_sales_excel'),
    path('reports/sales/pdf/', views.export_sales_pdf, name='export_sales_pdf'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.user_profile, name='user_profile'),
]
