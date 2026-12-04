"""Account controller: search workspace, open tabs, and customer/contact CRUD."""
import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, current_app
from repository import AccountRepository
from controllers.decorators import login_required
from view_models import AccountDetailViewModel, SearchStateViewModel

account_bp = Blueprint('account', __name__)

ALLOWED_PHONE_TYPES = ('Mobile', 'Home', 'Work')
EMAIL_REGEX = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def _is_valid_email(email_address: str) -> bool:
    return bool(email_address and EMAIL_REGEX.match(email_address))


def _add_open_tab(account_ref):
    tabs = list(session.get('open_tabs', []))
    max_tabs = current_app.config.get('MAX_OPEN_TABS', 5)
    if account_ref not in tabs:
        if max_tabs > 0:
            while len(tabs) >= max_tabs:
                closed_ref = tabs.pop(0)
                flash(
                    f'Maximum of {max_tabs} open tabs reached — closed oldest tab (#{closed_ref}).',
                    'info',
                )
        tabs.append(account_ref)
        session['open_tabs'] = tabs
        session.modified = True


def _get_account_or_404(account_ref):
    account = AccountRepository.get_by_account_reference(account_ref)
    if not account:
        abort(404)
    return account


@account_bp.route('/')
@login_required
def index():
    """Home screen: reopen active account tab if any exist, otherwise blank lookup workspace."""
    tabs = session.get('open_tabs', [])
    if tabs:
        active_ref = session.get('active_account_ref')
        target_ref = active_ref if active_ref in tabs else tabs[-1]
        return redirect(url_for('account.account_detail', account_ref=target_ref))
    return render_template('index.html', vm=SearchStateViewModel())


@account_bp.route('/search')
@login_required
def search():
    """Look up a single customer account by exact numeric account reference."""
    query = request.args.get('q', '').strip()
    if not query:
        flash('Please enter a numeric Account Reference Number.', 'info')
        return redirect(url_for('account.index'))

    if not query.isdigit():
        vm = SearchStateViewModel(search_query=query, not_found=True, invalid_format=True)
        return render_template('index.html', vm=vm)

    account = AccountRepository.get_by_account_reference(int(query))
    if not account:
        vm = SearchStateViewModel(search_query=query, not_found=True, invalid_format=False)
        return render_template('index.html', vm=vm)

    _add_open_tab(account.account_reference)
    return redirect(url_for('account.account_detail', account_ref=account.account_reference))


@account_bp.route('/account/<int:account_ref>')
@login_required
def account_detail(account_ref):
    """Display the searched customer and account details in an active tab."""
    account = _get_account_or_404(account_ref)
    _add_open_tab(account.account_reference)
    session['active_account_ref'] = account.account_reference
    vm = AccountDetailViewModel.from_account(account)
    return render_template(
        'account_detail.html',
        vm=vm,
        active_account_ref=account.account_reference,
    )


@account_bp.route('/account/<int:account_ref>/close')
@login_required
def close_account_tab(account_ref):
    """Close an open account tab and switch to another open tab if needed."""
    tabs = [t for t in session.get('open_tabs', []) if t != account_ref]
    session['open_tabs'] = tabs
    if session.get('active_account_ref') == account_ref:
        session.pop('active_account_ref', None)
    session.modified = True

    current_ref = request.args.get('current', type=int)
    if current_ref and current_ref != account_ref and current_ref in tabs:
        return redirect(url_for('account.account_detail', account_ref=current_ref))

    if tabs:
        return redirect(url_for('account.account_detail', account_ref=tabs[-1]))
    return redirect(url_for('account.index'))


# --- CUSTOMER & CONTACT CRUD (STANDARD & ADMIN) ---


@account_bp.route('/account/<int:account_ref>/update', methods=['POST'])
@login_required
def update_customer_account(account_ref):
    account = _get_account_or_404(account_ref)

    first_name = request.form.get('first_name', '').strip()
    last_name = request.form.get('last_name', '').strip()

    if not first_name or not last_name:
        flash('First name and last name are required.', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.update_customer_name(account, first_name, last_name)
    flash(f'Customer details updated for account #{account_ref}.', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


# Phone Numbers CRUD

@account_bp.route('/account/<int:account_ref>/phones/add', methods=['POST'])
@login_required
def add_phone(account_ref):
    account = _get_account_or_404(account_ref)

    phone_type = request.form.get('phone_type', 'Mobile').strip()
    phone_number = request.form.get('phone_number', '').strip()

    if phone_type not in ALLOWED_PHONE_TYPES or not phone_number:
        flash('Please select a valid phone type (Mobile, Home, Work) and enter a number.', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.add_phone(account.customer_id, phone_type, phone_number)
    flash(f'Added {phone_type} phone number ({phone_number}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/phones/<int:phone_id>/update', methods=['POST'])
@login_required
def update_phone(account_ref, phone_id):
    account = _get_account_or_404(account_ref)
    phone = AccountRepository.get_phone(phone_id, account.customer_id)
    if not phone:
        abort(404)

    phone_type = request.form.get('phone_type', 'Mobile').strip()
    phone_number = request.form.get('phone_number', '').strip()

    if phone_type not in ALLOWED_PHONE_TYPES or not phone_number:
        flash('Valid phone type and number are required.', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.update_phone(phone, phone_type, phone_number)
    flash(f'Updated {phone_type} phone number.', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/phones/<int:phone_id>/delete', methods=['POST'])
@login_required
def delete_phone(account_ref, phone_id):
    account = _get_account_or_404(account_ref)
    phone = AccountRepository.get_phone(phone_id, account.customer_id)
    if not phone:
        abort(404)

    removed_num = phone.phone_number
    AccountRepository.delete_phone(phone)
    flash(f'Deleted phone number ({removed_num}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


# Addresses CRUD

@account_bp.route('/account/<int:account_ref>/addresses/add', methods=['POST'])
@login_required
def add_address(account_ref):
    account = _get_account_or_404(account_ref)

    address_type = request.form.get('address_type', 'Home').strip()
    line_1 = request.form.get('address_line_1', '').strip()
    line_2 = request.form.get('address_line_2', '').strip()
    town = request.form.get('town', '').strip()
    county = request.form.get('county', '').strip()
    postcode = request.form.get('postcode', '').strip().upper()

    if not line_1 or not town or not postcode:
        flash('Address Line 1, Town, and Postcode are required.', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.add_address(
        account.customer_id, address_type, line_1, line_2, town, county, postcode
    )
    flash(f'Added {address_type} address ({postcode}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/addresses/<int:address_id>/update', methods=['POST'])
@login_required
def update_address(account_ref, address_id):
    account = _get_account_or_404(account_ref)
    address = AccountRepository.get_address(address_id, account.customer_id)
    if not address:
        abort(404)

    address_type = request.form.get('address_type', 'Home').strip()
    line_1 = request.form.get('address_line_1', '').strip()
    line_2 = request.form.get('address_line_2', '').strip()
    town = request.form.get('town', '').strip()
    county = request.form.get('county', '').strip()
    postcode = request.form.get('postcode', '').strip().upper()

    if not line_1 or not town or not postcode:
        flash('Address Line 1, Town, and Postcode are required.', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.update_address(
        address, address_type, line_1, line_2, town, county, postcode
    )
    flash(f'Updated address ({postcode}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/addresses/<int:address_id>/delete', methods=['POST'])
@login_required
def delete_address(account_ref, address_id):
    account = _get_account_or_404(account_ref)
    address = AccountRepository.get_address(address_id, account.customer_id)
    if not address:
        abort(404)

    removed_postcode = address.postcode
    AccountRepository.delete_address(address)
    flash(f'Deleted address ({removed_postcode}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


# Email Addresses CRUD

@account_bp.route('/account/<int:account_ref>/emails/add', methods=['POST'])
@login_required
def add_email(account_ref):
    account = _get_account_or_404(account_ref)

    email_type = request.form.get('email_type', 'Personal').strip()
    email_address = request.form.get('email_address', '').strip()

    if not _is_valid_email(email_address):
        flash('Please enter a valid email address (e.g., name@example.com).', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.add_email(account.customer_id, email_type, email_address)
    flash(f'Added email address ({email_address}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/emails/<int:email_id>/update', methods=['POST'])
@login_required
def update_email(account_ref, email_id):
    account = _get_account_or_404(account_ref)
    email = AccountRepository.get_email(email_id, account.customer_id)
    if not email:
        abort(404)

    email_type = request.form.get('email_type', 'Personal').strip()
    email_address = request.form.get('email_address', '').strip()

    if not _is_valid_email(email_address):
        flash('Please enter a valid email address (e.g., name@example.com).', 'danger')
        return redirect(url_for('account.account_detail', account_ref=account_ref))

    AccountRepository.update_email(email, email_type, email_address)
    flash(f'Updated email address ({email_address}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))


@account_bp.route('/account/<int:account_ref>/emails/<int:email_id>/delete', methods=['POST'])
@login_required
def delete_email(account_ref, email_id):
    account = _get_account_or_404(account_ref)
    email = AccountRepository.get_email(email_id, account.customer_id)
    if not email:
        abort(404)

    removed_email = email.email_address
    AccountRepository.delete_email(email)
    flash(f'Deleted email address ({removed_email}).', 'success')
    return redirect(url_for('account.account_detail', account_ref=account_ref))
