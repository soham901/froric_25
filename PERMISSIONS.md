# User Roles & Permissions Matrix

This document outlines the role-based access control system for the Stonks Inventory Management System.

## User Roles

The system supports three distinct user roles with different levels of access and permissions:

### 1. **Owner** 👑
- **Description**: Full system access with administrative privileges
- **Responsibilities**: Complete oversight of business operations
- **Access Level**: All features and administrative functions

### 2. **Manager** 👔
- **Description**: Senior staff with elevated permissions
- **Responsibilities**: Oversee daily operations and manage staff
- **Access Level**: Most features with some administrative capabilities

### 3. **Staff** 👷
- **Description**: Standard employee with basic operational access
- **Responsibilities**: Handle day-to-day inventory and sales operations
- **Access Level**: Core operational features only

## Permissions Matrix

| Feature/Module | Owner | Manager | Staff | Description |
|---------------|-------|---------|-------|-------------|
| **Authentication** | | | | |
| Login/Logout | ✅ | ✅ | ✅ | All users can authenticate |
| Profile Management | ✅ | ✅ | ✅ | Users can update their own profiles |
| User Management | ✅ | ❌ | ❌ | Only owners can manage user accounts |
| | | | | |
| **Dashboard** | | | | |
| View Dashboard | ✅ | ✅ | ✅ | All authenticated users can view dashboard |
| System Metrics | ✅ | ✅ | ✅ | Access to all dashboard metrics |
| | | | | |
| **Product Management** | | | | |
| View Products | ✅ | ✅ | ✅ | All users can view product catalog |
| Add Products | ✅ | ✅ | ❌ | Managers and owners can add products |
| Edit Products | ✅ | ✅ | ❌ | Managers and owners can modify products |
| Delete Products | ✅ | ❌ | ❌ | Only owners can delete products |
| | | | | |
| **Inventory Transactions** | | | | |
| View Transactions | ✅ | ✅ | ✅ | All users can view transaction history |
| Stock In/Out | ✅ | ✅ | ✅ | All users can manage inventory movements |
| Process Sales | ✅ | ✅ | ✅ | All users can process sales transactions |
| | | | | |
| **Point of Sale (POS)** | | | | |
| Access POS Interface | ✅ | ✅ | ✅ | All users can use POS for sales |
| Process Payments | ✅ | ✅ | ✅ | All users can handle customer payments |
| Apply Discounts | ✅ | ✅ | ❌ | Only managers and owners can apply discounts |
| | | | | |
| **Sales Management** | | | | |
| View Sales History | ✅ | ✅ | ✅ | All users can view sales records |
| Sales Reports | ✅ | ✅ | ❌ | Managers and owners can access detailed reports |
| | | | | |
| **Reporting** | | | | |
| Inventory Reports | ✅ | ✅ | ❌ | Managers and owners can generate reports |
| Sales Reports | ✅ | ✅ | ❌ | Managers and owners can access sales analytics |
| Export Data | ✅ | ✅ | ❌ | Managers and owners can export data |
| | | | | |
| **System Administration** | | | | |
| Django Admin Access | ✅ | ❌ | ❌ | Only owners have admin panel access |
| User Role Management | ✅ | ❌ | ❌ | Only owners can change user roles |
| System Settings | ✅ | ❌ | ❌ | Only owners can modify system settings |
| | | | | |
| **Data Access** | | | | |
| View All Records | ✅ | ✅ | ❌ | Managers and owners see all data |
| Personal Data Only | ❌ | ❌ | ✅ | Staff see only their own transactions |
| Audit Trail | ✅ | ✅ | ❌ | Managers and owners can view audit logs |

## Permission Implementation

### Technical Implementation
- **Backend**: Django's authentication and permission system
- **Frontend**: Template-level permission checks
- **Database**: Role-based data filtering
- **Security**: CSRF protection and secure sessions

### Permission Checks
```python
# Example permission check in views
@login_required
def some_view(request):
    if request.user.userprofile.role in ['owner', 'manager']:
        # Allow access
        pass
    else:
        # Deny access
        return redirect('dashboard')
```

### Role Hierarchy
```
Owner (Full Access)
├── Manager (Most Access)
    ├── Staff (Basic Access)
```

## Security Considerations

### Data Protection
- **Confidentiality**: Users can only access data appropriate to their role
- **Integrity**: All changes are logged with user attribution
- **Availability**: System remains accessible to authorized users

### Access Control
- **Principle of Least Privilege**: Users get minimum required access
- **Role-Based Access**: Permissions tied to user roles, not individuals
- **Regular Audits**: Permission matrices reviewed regularly

## Sample User Accounts

For testing and demonstration purposes, the following sample accounts are available:

| Username | Password | Role | Description |
|----------|----------|------|-------------|
| `owner` | `owner123` | Owner | Full system access |
| `manager` | `manager123` | Manager | Management level access |
| `staff1` | `staff123` | Staff | Basic operational access |
| `staff2` | `staff123` | Staff | Basic operational access |
| `admin` | `admin123` | Owner | Django superuser account |

## Usage Instructions

1. **Login** with appropriate credentials
2. **Access** features based on your role permissions
3. **Contact** system administrator for permission changes
4. **Report** any access issues immediately

## Future Enhancements

- **Granular Permissions**: More specific permission controls
- **Department-Based Access**: Role variations by department
- **Time-Based Access**: Restrict access during certain hours
- **Audit Logging**: Enhanced tracking of user activities

---

**Last Updated**: September 2025
**Version**: 1.0
**System**: Stonks Inventory Management
