"""
Repository layer for Cabot Financial database interactions.
Encapsulates all SQLAlchemy queries and persistence logic away from Flask routes.
"""
from models import db, Role, User, Customer, Account, Address, PhoneNumber, EmailAddress


class RoleRepository:
    """Handles database queries for access roles."""

    @staticmethod
    def get_all():
        return Role.query.order_by(Role.id).all()

    @staticmethod
    def get_by_id(role_id):
        return db.session.get(Role, role_id)

    @staticmethod
    def get_by_name(name):
        return Role.query.filter_by(name=name).first()


class UserRepository:
    """Handles database queries and management operations for staff users."""

    @staticmethod
    def get_all():
        return User.query.order_by(User.id).all()

    @staticmethod
    def get_paginated(page=1, per_page=10):
        return User.query.order_by(User.id).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_by_id(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_username(username):
        return User.query.filter_by(username=username).first()

    @staticmethod
    def create_user(username, password, full_name, role_id, is_active=True):
        user = User(
            username=username,
            full_name=full_name,
            role_id=role_id,
            is_active=is_active
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def update_user(user, username, full_name, role_id, is_active):
        user.username = username
        user.full_name = full_name
        user.role_id = role_id
        user.is_active = is_active
        db.session.commit()
        return user

    @staticmethod
    def reset_password(user, new_password):
        user.set_password(new_password)
        db.session.commit()
        return user

    @staticmethod
    def set_active(user, is_active):
        user.is_active = is_active
        db.session.commit()
        return user


class AccountRepository:
    """Handles all customer, account, address, phone, and email database operations."""

    @staticmethod
    def get_by_account_reference(account_ref):
        """Fetch an account (and its linked customer data) by exact numeric reference."""
        return Account.query.filter_by(account_reference=account_ref).first()

    @staticmethod
    def get_by_references(account_refs):
        """Fetch multiple accounts by reference list, preserving the caller's tab order."""
        if not account_refs:
            return []
        accounts = Account.query.filter(Account.account_reference.in_(account_refs)).all()
        by_ref = {acc.account_reference: acc for acc in accounts}
        return [by_ref[ref] for ref in account_refs if ref in by_ref]

    @staticmethod
    def update_customer_name(account, first_name, last_name):
        """Update customer first and last name (account fields stay read-only)."""
        account.customer.first_name = first_name
        account.customer.last_name = last_name
        db.session.commit()
        return account

    # --- Phone Numbers CRUD ---

    @staticmethod
    def get_phone(phone_id, customer_id):
        return PhoneNumber.query.filter_by(id=phone_id, customer_id=customer_id).first()

    @staticmethod
    def add_phone(customer_id, phone_type, phone_number):
        phone = PhoneNumber(
            customer_id=customer_id,
            phone_type=phone_type,
            phone_number=phone_number
        )
        db.session.add(phone)
        db.session.commit()
        return phone

    @staticmethod
    def update_phone(phone, phone_type, phone_number):
        phone.phone_type = phone_type
        phone.phone_number = phone_number
        db.session.commit()
        return phone

    @staticmethod
    def delete_phone(phone):
        db.session.delete(phone)
        db.session.commit()

    # --- Addresses CRUD ---

    @staticmethod
    def get_address(address_id, customer_id):
        return Address.query.filter_by(id=address_id, customer_id=customer_id).first()

    @staticmethod
    def add_address(customer_id, address_type, address_line_1, address_line_2, town, county, postcode):
        address = Address(
            customer_id=customer_id,
            address_type=address_type,
            address_line_1=address_line_1,
            address_line_2=address_line_2,
            town=town,
            county=county,
            postcode=postcode
        )
        db.session.add(address)
        db.session.commit()
        return address

    @staticmethod
    def update_address(address, address_type, address_line_1, address_line_2, town, county, postcode):
        address.address_type = address_type
        address.address_line_1 = address_line_1
        address.address_line_2 = address_line_2
        address.town = town
        address.county = county
        address.postcode = postcode
        db.session.commit()
        return address

    @staticmethod
    def delete_address(address):
        db.session.delete(address)
        db.session.commit()

    # --- Email Addresses CRUD ---

    @staticmethod
    def get_email(email_id, customer_id):
        return EmailAddress.query.filter_by(id=email_id, customer_id=customer_id).first()

    @staticmethod
    def add_email(customer_id, email_type, email_address):
        email = EmailAddress(
            customer_id=customer_id,
            email_type=email_type,
            email_address=email_address
        )
        db.session.add(email)
        db.session.commit()
        return email

    @staticmethod
    def update_email(email, email_type, email_address):
        email.email_type = email_type
        email.email_address = email_address
        db.session.commit()
        return email

    @staticmethod
    def delete_email(email):
        db.session.delete(email)
        db.session.commit()
