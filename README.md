# Stonks - Inventory Management System

A comprehensive Django-based inventory management system with role-based user authentication and secure access control.

## 🚀 Features

- **User Authentication & Roles**: Secure login system with Owner, Manager, and Staff roles
- **Product Management**: Complete CRUD operations for inventory items
- **Point of Sale (POS)**: User-friendly sales interface with cart functionality
- **Transaction Tracking**: Detailed inventory movement history
- **Reporting**: Comprehensive reports with export capabilities (CSV, Excel, PDF)
- **Dashboard**: Real-time metrics and analytics
- **Barcode Generation**: Automatic barcode creation for products
- **Responsive Design**: Bootstrap-based UI that works on all devices

## 📋 User Roles & Permissions

The system implements a hierarchical role-based access control system:

### 👑 Owner
- Full system access including Django admin
- User management and role assignments
- All product and transaction operations
- Complete reporting and analytics access

### 👔 Manager
- Product management (add/edit)
- Transaction processing and POS operations
- Access to reports and analytics
- Staff supervision capabilities

### 👷 Staff
- Basic POS and transaction operations
- View product catalog and transaction history
- Limited access to sensitive operations

For detailed permissions, see [PERMISSIONS.md](PERMISSIONS.md)

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Django 5.0+
- SQLite (default) or PostgreSQL/MySQL

### Quick Start

1. **Clone and Setup**:
   ```bash
   git clone <repository-url>
   cd froric_25
   pip install -r requirements.txt
   ```

2. **Database Setup**:
   ```bash
   python manage.py migrate
   python manage.py populate_sample_data
   ```

3. **Create Superuser** (Optional):
   ```bash
   python manage.py createsuperuser
   ```

4. **Run Development Server**:
   ```bash
   python manage.py runserver
   ```

5. **Access the Application**:
   - Main App: http://127.0.0.1:8000/
   - Admin Panel: http://127.0.0.1:8000/admin/

## 👥 Sample User Accounts

After running `populate_sample_data`, the following test accounts are available:

| Username | Password | Role | Access Level |
|----------|----------|------|--------------|
| `owner` | `owner123` | Owner | Full Access |
| `manager` | `manager123` | Manager | Management Access |
| `staff1` | `staff123` | Staff | Basic Access |
| `staff2` | `staff123` | Staff | Basic Access |
| `admin` | `admin123` | Owner | Superuser Access |

## 📊 System Architecture

### Models
- **UserProfile**: Extends Django User with roles and contact info
- **Category**: Product categorization
- **Product**: Inventory items with pricing and stock levels
- **Transaction**: Stock movements and sales records
- **Sale**: Sales transactions with payment details

### Key Features
- **Automatic Barcode Generation**: Unique barcodes for each product
- **Stock Level Monitoring**: Low stock alerts and minimum thresholds
- **Real-time Dashboard**: Live metrics and charts
- **Export Capabilities**: Multiple format support (CSV, Excel, PDF)
- **Responsive POS Interface**: Touch-friendly sales interface

## 🔧 Management Commands

### Populate Sample Data
```bash
python manage.py populate_sample_data
```
Creates sample products, categories, transactions, and user accounts for testing.

### Generate Barcodes
```bash
python manage.py generate_barcodes
```
Generates unique barcodes for products without them.

## 🌐 API Endpoints

### Authentication
- `GET/POST /login/` - User login
- `POST /logout/` - User logout
- `GET/POST /profile/` - User profile management

### Core Features
- `GET /` - Dashboard
- `GET /products/` - Product listing
- `GET /pos/` - Point of Sale interface
- `GET /transactions/` - Transaction history
- `GET /reports/` - Reporting dashboard

## 🔒 Security Features

- **CSRF Protection**: All forms protected against cross-site request forgery
- **Session Management**: Secure session handling with timeouts
- **Password Hashing**: Django's PBKDF2 password hashing
- **Role-Based Access**: Granular permission controls
- **Input Validation**: Comprehensive form validation

## 📱 User Interface

### Dashboard
- Real-time inventory metrics
- Sales analytics with charts
- Recent transactions overview
- Low stock alerts

### Product Management
- Product catalog with search and filtering
- CRUD operations with image upload
- Barcode display and generation
- Category organization

### Point of Sale
- Intuitive cart interface
- Barcode scanning support
- Payment method selection
- Receipt generation

### Reporting
- Inventory reports
- Sales analytics
- Export functionality
- Date range filtering

## 🧪 Testing

### Running Tests
```bash
python manage.py test
```

### Sample Data
Use the `populate_sample_data` command to create test data for development and demonstration.

## 📈 Performance

- **Database Optimization**: Select related queries and indexing
- **Caching**: Template fragment caching for improved performance
- **Pagination**: Efficient handling of large datasets
- **Lazy Loading**: Optimized image and asset loading

## 🚀 Deployment

### Production Settings
- Update `DEBUG = False` in settings.py
- Configure production database
- Set up static file serving
- Enable HTTPS
- Configure proper logging

### Environment Variables
```bash
export DJANGO_SETTINGS_MODULE=froric_25.settings
export SECRET_KEY=your-secret-key-here
export DEBUG=False
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Check the [PERMISSIONS.md](PERMISSIONS.md) for role information
- Review the Django documentation
- Create an issue in the repository

## 🔄 Recent Updates

- ✅ User authentication and role-based access control
- ✅ Sample data population with test users
- ✅ Comprehensive permissions matrix documentation
- ✅ Secure login/logout system
- ✅ User profile management

---

**Version**: 1.0.0
**Django Version**: 5.0.2
**Last Updated**: September 2025
