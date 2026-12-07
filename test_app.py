"""
Tests for the Cabot Financial Customer Account Lookup application.
Covers search-only home page, repository lookups, Standard vs Admin permissions,
and CRUD operations on phone numbers, email addresses, addresses, and customer details.
"""
import unittest
from app import create_app
from models import db, Role, User, Customer, Account, PhoneNumber, EmailAddress, Address
from repository import AccountRepository, UserRepository, RoleRepository
from config import Config
from view_models import AccountDetailViewModel, UserManagementViewModel, NavbarViewModel


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class CabotFinancialTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def login(self, username, password):
        return self.client.post('/login', data={
            'username': username,
            'password': password
        }, follow_redirects=True)

    def test_authentication_required(self):
        """Unauthenticated requests redirect to /login and invalid credentials are rejected."""
        for path in ('/', '/search?q=10001', '/account/10001', '/users'):
            res = self.client.get(path, follow_redirects=False)
            self.assertEqual(res.status_code, 302)
            self.assertTrue(res.headers['Location'].endswith('/login'))

        bad_login = self.client.post('/login', data={
            'username': 'wrong',
            'password': 'wrong'
        }, follow_redirects=True)
        self.assertEqual(bad_login.status_code, 200)
        self.assertIn(b'Invalid username or password.', bad_login.data)

    def test_login_and_logout_flow(self):
        """Logging in grants access with a temporary toast, and logging out clears the session."""
        res = self.client.get('/account/10001', follow_redirects=True)
        self.assertIn(b'Sign In - Cabot Financial', res.data)

        login_res = self.login('jbloggs', 'testuser123!')
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Joe Bloggs (Standard Agent)', login_res.data)
        self.assertIn(b'auto-hide-toast', login_res.data)

        logout_res = self.client.get('/logout', follow_redirects=False)
        self.assertEqual(logout_res.status_code, 302)
        self.assertTrue(logout_res.headers['Location'].endswith('/login'))

        after_logout = self.client.get('/', follow_redirects=False)
        self.assertEqual(after_logout.status_code, 302)
        self.assertTrue(after_logout.headers['Location'].endswith('/login'))

    def test_roles_table_and_user_foreign_key(self):
        """Roles are stored in a separate roles table with RoleId FK on users."""
        admin_role = RoleRepository.get_by_name('admin')
        standard_role = RoleRepository.get_by_name('standard')
        self.assertIsNotNone(admin_role)
        self.assertIsNotNone(standard_role)

        jbloggs = UserRepository.get_by_username('jbloggs')
        self.assertIsNotNone(jbloggs)
        self.assertEqual(jbloggs.role_id, standard_role.id)
        self.assertEqual(jbloggs.role.name, 'standard')
        self.assertEqual(jbloggs.full_name, 'Joe Bloggs (Standard Agent)')

        fk_info = db.session.execute(db.text("PRAGMA foreign_key_list(users)")).fetchall()
        self.assertTrue(any(row[2] == 'roles' and row[3] == 'RoleId' and row[4] == 'id' for row in fk_info))

    def test_home_page_shows_no_customer_list(self):
        """Home page only displays the navbar lookup bar and blank workspace without customer records."""
        self.login('jbloggs', 'testuser123!')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Customer Management Portal', response.data)
        self.assertIn(b'navbar-search-input', response.data)
        self.assertIn(b'portal-logo.svg', response.data)
        self.assertNotIn(b'James Holloway', response.data)
        self.assertNotIn(b'Eleanor Pemberton', response.data)

    def test_multi_account_tabs(self):
        """Searching multiple accounts opens tabs for each and allows toggling and closing."""
        self.login('jbloggs', 'testuser123!')
        # Open first account tab
        res1 = self.client.get('/search?q=10001', follow_redirects=True)
        self.assertEqual(res1.status_code, 200)
        self.assertIn(b'#10001', res1.data)
        self.assertIn(b'James Holloway', res1.data)

        # Open second account tab without closing the first
        res2 = self.client.get('/search?q=10002', follow_redirects=True)
        self.assertEqual(res2.status_code, 200)
        self.assertIn(b'Eleanor Pemberton', res2.data)
        # Both tabs appear in the tab bar
        self.assertIn(b'Switch to account #10001', res2.data)
        self.assertIn(b'Switch to account #10002', res2.data)

        # Toggle back to #10001
        res_toggle = self.client.get('/account/10001')
        self.assertEqual(res_toggle.status_code, 200)
        self.assertIn(b'James Holloway', res_toggle.data)
        self.assertIn(b'Switch to account #10002', res_toggle.data)

        # Close active tab #10001 -> switches to remaining open tab #10002
        res_close = self.client.get('/account/10001/close?current=10001', follow_redirects=True)
        self.assertEqual(res_close.status_code, 200)
        self.assertIn(b'Eleanor Pemberton', res_close.data)
        self.assertNotIn(b'Switch to account #10001', res_close.data)

        # Close last tab #10002 -> returns to clean empty lookup page with no tabs
        res_close_last = self.client.get('/account/10002/close?current=10002', follow_redirects=True)
        self.assertEqual(res_close_last.status_code, 200)
        self.assertIn(b'navbar-search-input', res_close_last.data)
        self.assertNotIn(b'Switch to account #10002', res_close_last.data)

    def test_search_by_account_reference(self):
        """Searching an exact numeric account reference opens that account's details."""
        self.login('jbloggs', 'testuser123!')
        response = self.client.get('/search?q=10001', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'James Holloway', response.data)
        self.assertIn(b'#10001', response.data)
        self.assertIn(b'42 Highfield Road', response.data)
        self.assertIn(b'ME14 2TF', response.data)
        self.assertIn(b'07700 900142', response.data)
        self.assertIn(b'01622 754321', response.data)
        self.assertIn(b'01622 754300', response.data)
        self.assertIn(b'james.holloway@example.co.uk', response.data)

    def test_search_invalid_or_missing_account(self):
        """Non-numeric or unknown account numbers do not display any customer records."""
        self.login('jbloggs', 'testuser123!')
        res_bad = self.client.get('/search?q=abc')
        self.assertEqual(res_bad.status_code, 200)
        self.assertIn(b'must be purely numeric', res_bad.data)

        res_missing = self.client.get('/search?q=99999')
        self.assertEqual(res_missing.status_code, 200)
        self.assertIn(b'No customer account was found', res_missing.data)

    def test_standard_user_can_edit_accounts_but_not_manage_users(self):
        """Standard role can view and edit searched accounts, but gets 403 on admin user management."""
        self.login('jbloggs', 'testuser123!')

        res = self.client.get('/account/10001')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'role-badge-standard', res.data)
        self.assertNotIn(b'Manage Users', res.data)
        self.assertIn(b'Edit Details', res.data)
        self.assertIn(b'Add Phone', res.data)
        self.assertIn(b'Add Address', res.data)
        self.assertIn(b'Add Email', res.data)

        # Standard user can update customer contact details
        add_phone_res = self.client.post('/account/10001/phones/add', data={
            'phone_type': 'Mobile', 'phone_number': '07700 900777'
        }, follow_redirects=True)
        self.assertEqual(add_phone_res.status_code, 200)
        self.assertIn(b'07700 900777', add_phone_res.data)

        # Blocked from admin-only user management
        self.assertEqual(self.client.get('/users').status_code, 403)
        self.assertEqual(self.client.post('/users/add', data={
            'username': 'newuser', 'full_name': 'New User', 'password': 'pw', 'role_id': 2
        }).status_code, 403)
        self.assertEqual(self.client.post('/users/2/toggle-status').status_code, 403)

    def test_admin_user_management(self):
        """Admin role can view, add, edit, reset passwords, and disable/enable users."""
        self.login('admin', 'testadmin123!')

        home_res = self.client.get('/')
        self.assertIn(b'Manage Users', home_res.data)

        users_res = self.client.get('/users')
        self.assertEqual(users_res.status_code, 200)
        self.assertIn(b'jbloggs', users_res.data)

        # Loading an account, visiting Manage Users, then returning to '/' reopens the active account tab
        self.client.get('/account/10001')
        users_with_tab = self.client.get('/users')
        self.assertIn(b'Back to Account', users_with_tab.data)
        back_res = self.client.get('/', follow_redirects=True)
        self.assertEqual(back_res.status_code, 200)
        self.assertIn(b'James Holloway', back_res.data)
        self.assertIn(b'#10001', back_res.data)

        standard_role = RoleRepository.get_by_name('standard')
        admin_role = RoleRepository.get_by_name('admin')

        # 1. Add new user
        self.client.post('/users/add', data={
            'username': 'asmith',
            'full_name': 'Alice Smith',
            'password': 'initial_password',
            'role_id': standard_role.id,
            'is_active': 'on'
        }, follow_redirects=True)
        new_user = UserRepository.get_by_username('asmith')
        self.assertIsNotNone(new_user)
        self.assertEqual(new_user.full_name, 'Alice Smith')
        self.assertTrue(new_user.is_active)

        # 2. Edit user (promote to admin and update name)
        self.client.post(f'/users/{new_user.id}/update', data={
            'username': 'asmith',
            'full_name': 'Alice Smith-Lead',
            'role_id': admin_role.id,
            'is_active': 'on'
        }, follow_redirects=True)
        updated_user = UserRepository.get_by_id(new_user.id)
        self.assertEqual(updated_user.full_name, 'Alice Smith-Lead')
        self.assertEqual(updated_user.role_name, 'admin')

        # 3. Reset password
        self.client.post(f'/users/{new_user.id}/reset-password', data={
            'new_password': 'new_password_123',
            'confirm_password': 'new_password_123'
        }, follow_redirects=True)
        self.assertTrue(UserRepository.get_by_id(new_user.id).check_password('new_password_123'))

        # 4. Disable user and verify login is blocked
        self.client.post(f'/users/{new_user.id}/toggle-status', follow_redirects=True)
        self.assertFalse(UserRepository.get_by_id(new_user.id).is_active)

        self.client.get('/logout')
        disabled_login = self.login('asmith', 'new_password_123')
        self.assertIn(b'This account has been disabled.', disabled_login.data)

        # Re-login as admin and re-enable user
        self.login('admin', 'testadmin123!')
        self.client.post(f'/users/{new_user.id}/toggle-status', follow_redirects=True)
        self.assertTrue(UserRepository.get_by_id(new_user.id).is_active)

        self.client.get('/logout')
        enabled_login = self.login('asmith', 'new_password_123')
        self.assertIn(b'Alice Smith-Lead', enabled_login.data)

    def test_admin_cannot_downgrade_own_role(self):
        """Logged-in admin cannot change their own role away from admin."""
        self.login('admin', 'testadmin123!')

        admin_user = UserRepository.get_by_username('admin')
        standard_role = RoleRepository.get_by_name('standard')

        res = self.client.post(f'/users/{admin_user.id}/update', data={
            'username': admin_user.username,
            'full_name': admin_user.full_name,
            'role_id': standard_role.id,
            'is_active': 'on'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'You cannot remove Admin role from your own active account.', res.data)

        refreshed_admin = UserRepository.get_by_id(admin_user.id)
        self.assertEqual(refreshed_admin.role_name, 'admin')

    def test_admin_crud_on_account_details(self):
        """Admin role can update customer info and perform CRUD on phones, emails, and addresses."""
        self.login('admin', 'testadmin123!')

        # 1. Update customer name (creditor and balance remain non-editable)
        res = self.client.post('/account/10001/update', data={
            'first_name': 'James',
            'last_name': 'Holloway-Updated',
            'original_creditor': 'Changed Creditor',
            'current_balance': '0.00'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        account = AccountRepository.get_by_account_reference(10001)
        self.assertEqual(account.customer.last_name, 'Holloway-Updated')
        self.assertEqual(account.original_creditor, 'Barclays Bank UK')
        self.assertEqual(account.current_balance, 2450.75)

        # 2. Phone Number CRUD (Insert -> Update -> Delete)
        self.client.post('/account/10001/phones/add', data={
            'phone_type': 'Work',
            'phone_number': '020 7946 0111'
        }, follow_redirects=True)
        new_phone = PhoneNumber.query.filter_by(customer_id=account.customer_id, phone_number='020 7946 0111').first()
        self.assertIsNotNone(new_phone)

        self.client.post(f'/account/10001/phones/{new_phone.id}/update', data={
            'phone_type': 'Mobile',
            'phone_number': '07700 900999'
        }, follow_redirects=True)
        updated_phone = db.session.get(PhoneNumber, new_phone.id)
        self.assertEqual(updated_phone.phone_type, 'Mobile')
        self.assertEqual(updated_phone.phone_number, '07700 900999')

        self.client.post(f'/account/10001/phones/{new_phone.id}/delete', follow_redirects=True)
        self.assertIsNone(db.session.get(PhoneNumber, new_phone.id))

        # 3. Email CRUD (Insert -> Update -> Delete)
        self.client.post('/account/10001/emails/add', data={
            'email_type': 'Work',
            'email_address': 'j.holloway@company.co.uk'
        }, follow_redirects=True)
        new_email = EmailAddress.query.filter_by(customer_id=account.customer_id, email_address='j.holloway@company.co.uk').first()
        self.assertIsNotNone(new_email)

        self.client.post(f'/account/10001/emails/{new_email.id}/update', data={
            'email_type': 'Personal',
            'email_address': 'james.new@example.co.uk'
        }, follow_redirects=True)
        updated_email = db.session.get(EmailAddress, new_email.id)
        self.assertEqual(updated_email.email_address, 'james.new@example.co.uk')

        self.client.post(f'/account/10001/emails/{new_email.id}/delete', follow_redirects=True)
        self.assertIsNone(db.session.get(EmailAddress, new_email.id))

        # 4. Address CRUD (Insert -> Update -> Delete)
        self.client.post('/account/10001/addresses/add', data={
            'address_type': 'Correspondence',
            'address_line_1': '10 Market Street',
            'address_line_2': 'Suite 2',
            'town': 'Canterbury',
            'county': 'Kent',
            'postcode': 'CT1 2AB'
        }, follow_redirects=True)
        new_addr = Address.query.filter_by(customer_id=account.customer_id, postcode='CT1 2AB').first()
        self.assertIsNotNone(new_addr)

        self.client.post(f'/account/10001/addresses/{new_addr.id}/update', data={
            'address_type': 'Home',
            'address_line_1': '12 Market Street',
            'address_line_2': '',
            'town': 'Canterbury',
            'county': 'Kent',
            'postcode': 'CT1 2CD'
        }, follow_redirects=True)
        updated_addr = db.session.get(Address, new_addr.id)
        self.assertEqual(updated_addr.address_line_1, '12 Market Street')
        self.assertEqual(updated_addr.postcode, 'CT1 2CD')

        self.client.post(f'/account/10001/addresses/{new_addr.id}/delete', follow_redirects=True)
        self.assertIsNone(db.session.get(Address, new_addr.id))

    def test_blueprints_and_view_models(self):
        """Controllers are registered as Blueprints and ViewModels shape data for views."""
        self.assertIn('auth', self.app.blueprints)
        self.assertIn('account', self.app.blueprints)
        self.assertIn('users', self.app.blueprints)

        account = AccountRepository.get_by_account_reference(10001)
        account_vm = AccountDetailViewModel.from_account(account)
        self.assertEqual(account_vm.account_reference, 10001)
        self.assertEqual(account_vm.full_name, 'James Holloway')
        self.assertTrue(account_vm.formatted_balance.startswith('£'))
        self.assertGreater(len(account_vm.phones), 0)

        users = UserRepository.get_all()
        roles = RoleRepository.get_all()
        admin_user = UserRepository.get_by_username('admin')
        users_vm = UserManagementViewModel.from_records(
            users=users,
            roles=roles,
            current_user_id=admin_user.id,
            has_open_tabs=True,
        )
        self.assertEqual(users_vm.total_users, len(users))
        self.assertTrue(any(u.is_current_user for u in users_vm.users))

        nav_vm = NavbarViewModel.from_user_and_tabs(admin_user, [account])
        self.assertTrue(nav_vm.is_authenticated)
        self.assertTrue(nav_vm.is_admin)
        self.assertEqual(len(nav_vm.open_tabs), 1)
        self.assertEqual(nav_vm.open_tabs[0].account_reference, 10001)

    def test_user_pagination(self):
        """User management paginates users according to ITEMS_PER_PAGE (10 per page)."""
        self.login('admin', 'testadmin123!')
        standard_role = RoleRepository.get_by_name('standard')

        # Seed enough users to exceed 10 per page
        for i in range(1, 11):
            UserRepository.create_user(
                username=f'bulkuser{i}',
                password='password123',
                full_name=f'Bulk User {i}',
                role_id=standard_role.id,
            )

        total_users = len(UserRepository.get_all())
        self.assertGreater(total_users, 10)

        page1 = self.client.get('/users?page=1')
        self.assertEqual(page1.status_code, 200)
        self.assertIn(b'Page 1 of 2', page1.data)
        self.assertEqual(page1.data.count(b'btn-edit-user'), 10)

        page2 = self.client.get('/users?page=2')
        self.assertEqual(page2.status_code, 200)
        self.assertIn(b'Page 2 of 2', page2.data)
        self.assertEqual(page2.data.count(b'btn-edit-user'), total_users - 10)

    def test_tab_limit_auto_closes_oldest_tab(self):
        """Opening more than MAX_OPEN_TABS (5) auto-closes the oldest tab with a notification."""
        self.login('jbloggs', 'testuser123!')

        # Create 6 accounts so the test is independent of seed data count
        customer = Customer(first_name='Test', last_name='Customer')
        db.session.add(customer)
        db.session.flush()
        refs = [90001, 90002, 90003, 90004, 90005, 90006]
        for ref in refs:
            db.session.add(Account(
                account_reference=ref,
                customer_id=customer.id,
                original_creditor='Test Bank',
                current_balance=100.00,
            ))
        db.session.commit()

        # Open first 5 tabs without auto-closing
        for ref in refs[:5]:
            res = self.client.get(f'/search?q={ref}', follow_redirects=True)
            self.assertEqual(res.status_code, 200)

        # Opening 6th tab auto-closes the oldest (#90001) and shows notification
        res6 = self.client.get('/search?q=90006', follow_redirects=True)
        self.assertEqual(res6.status_code, 200)
        self.assertIn(b'Maximum of 5 open tabs reached', res6.data)
        self.assertIn(b'#90001', res6.data)
        self.assertNotIn(b'Switch to account #90001', res6.data)
        for ref in refs[1:]:
            self.assertIn(f'Switch to account #{ref}'.encode(), res6.data)

    def test_email_validation(self):
        """Adding or updating an email requires a valid local@domain.tld format."""
        self.login('jbloggs', 'testuser123!')
        account = AccountRepository.get_by_account_reference(10001)

        for bad_email in ('notanemail', 'user@', 'user@domain', 'user name@example.com'):
            res = self.client.post('/account/10001/emails/add', data={
                'email_type': 'Personal',
                'email_address': bad_email,
            }, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            self.assertIn(b'Please enter a valid email address', res.data)
            self.assertIsNone(
                EmailAddress.query.filter_by(customer_id=account.customer_id, email_address=bad_email).first()
            )

        # Valid email succeeds
        res_ok = self.client.post('/account/10001/emails/add', data={
            'email_type': 'Personal',
            'email_address': 'valid.user@example.co.uk',
        }, follow_redirects=True)
        self.assertEqual(res_ok.status_code, 200)
        created = EmailAddress.query.filter_by(
            customer_id=account.customer_id,
            email_address='valid.user@example.co.uk',
        ).first()
        self.assertIsNotNone(created)

        # Invalid email on update is also rejected
        res_bad_update = self.client.post(f'/account/10001/emails/{created.id}/update', data={
            'email_type': 'Personal',
            'email_address': 'invalid@nodot',
        }, follow_redirects=True)
        self.assertIn(b'Please enter a valid email address', res_bad_update.data)
        self.assertEqual(db.session.get(EmailAddress, created.id).email_address, 'valid.user@example.co.uk')


if __name__ == '__main__':
    unittest.main()
