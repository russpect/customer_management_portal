"""
ViewModels package.
Shapes domain/ORM entities into presentation-ready objects for Jinja2 views.
"""
from view_models.navigation import AccountTabViewModel, NavbarViewModel
from view_models.account_vm import (
    PhoneViewModel,
    EmailViewModel,
    AddressViewModel,
    AccountDetailViewModel,
    SearchStateViewModel,
)
from view_models.user_vm import (
    UserRowViewModel,
    RoleOptionViewModel,
    UserManagementViewModel,
)

__all__ = [
    'AccountTabViewModel',
    'NavbarViewModel',
    'PhoneViewModel',
    'EmailViewModel',
    'AddressViewModel',
    'AccountDetailViewModel',
    'SearchStateViewModel',
    'UserRowViewModel',
    'RoleOptionViewModel',
    'UserManagementViewModel',
]
