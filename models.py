from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Ensure SQLite enforces foreign key constraints."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


class Role(db.Model):
    """Access role definitions (e.g. standard, admin) referenced by users."""
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False, index=True)
    description = db.Column(db.String(100), nullable=True)

    users = db.relationship('User', back_populates='role', lazy=True)

    def __repr__(self):
        return f'<Role {self.id}: {self.name}>'


class User(db.Model):
    """Staff user accounts for role-based access control."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column('RoleId', db.Integer, db.ForeignKey('roles.id'), nullable=False, index=True)
    full_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    role = db.relationship('Role', back_populates='users', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def role_name(self):
        return self.role.name if self.role else None

    @property
    def is_admin(self):
        return self.role_name == 'admin'

    def __repr__(self):
        return f'<User {self.username} ({self.role_name})>'


class Customer(db.Model):
    """Core customer identity entity (1:N with accounts, addresses, phone_numbers, email_addresses)."""
    __tablename__ = 'customers'

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(60), nullable=False)
    last_name = db.Column(db.String(60), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Normalised 1-to-many relationships
    accounts = db.relationship('Account', backref='customer', lazy=True, cascade='all, delete-orphan')
    addresses = db.relationship('Address', backref='customer', lazy=True, cascade='all, delete-orphan')
    phone_numbers = db.relationship('PhoneNumber', backref='customer', lazy=True, cascade='all, delete-orphan')
    email_addresses = db.relationship('EmailAddress', backref='customer', lazy=True, cascade='all, delete-orphan')

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f'<Customer {self.id} - {self.full_name}>'


class Account(db.Model):
    """Financial account belonging to a customer, looked up by numeric account_reference."""
    __tablename__ = 'accounts'

    id = db.Column(db.Integer, primary_key=True)
    account_reference = db.Column(db.Integer, unique=True, nullable=False, index=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False, index=True)
    current_balance = db.Column(db.Float, nullable=False, default=0.0)
    original_creditor = db.Column(db.String(100), nullable=False, default='Cabot Financial Portfolio')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def formatted_balance(self):
        return f"£{self.current_balance:,.2f}"

    def __repr__(self):
        return f'<Account #{self.account_reference} - Customer {self.customer_id}>'


class Address(db.Model):
    """Customer address record (supports multiple addresses per customer)."""
    __tablename__ = 'addresses'

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False, index=True)
    address_type = db.Column(db.String(30), nullable=False, default='Home')  # Home, Correspondence, Previous
    address_line_1 = db.Column(db.String(120), nullable=False)
    address_line_2 = db.Column(db.String(120), nullable=True)
    town = db.Column(db.String(80), nullable=False)
    county = db.Column(db.String(80), nullable=True)
    postcode = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Address {self.id} ({self.address_type}) - {self.postcode}>'


class PhoneNumber(db.Model):
    """Customer telephone record separated into Mobile, Home, or Work types."""
    __tablename__ = 'phone_numbers'

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False, index=True)
    phone_type = db.Column(db.String(20), nullable=False, default='Mobile')  # Mobile, Home, Work
    phone_number = db.Column(db.String(30), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<PhoneNumber {self.id} ({self.phone_type}): {self.phone_number}>'


class EmailAddress(db.Model):
    """Customer email address record (supports multiple emails per customer)."""
    __tablename__ = 'email_addresses'

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False, index=True)
    email_type = db.Column(db.String(30), nullable=False, default='Personal')  # Personal, Work
    email_address = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<EmailAddress {self.id} ({self.email_type}): {self.email_address}>'
