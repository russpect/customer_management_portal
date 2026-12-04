/**
 * Cabot Financial - Edit Modal Populators & Confirmation Pop-Up Handlers
 */
document.addEventListener('DOMContentLoaded', function () {
    initAutoHideToasts();
    initEditButtons();
    initConfirmSubmitForms();
});

/**
 * Automatically show and fade out temporary popup toast notifications
 */
function initAutoHideToasts() {
    document.querySelectorAll('.auto-hide-toast').forEach(toastEl => {
        const toast = new bootstrap.Toast(toastEl, { autohide: true, delay: 3000 });
        toast.show();
    });
}

/**
 * Populate Edit Phone, Email, and Address modals when Edit button is clicked
 */
function initEditButtons() {
    document.querySelectorAll('.btn-edit-phone').forEach(btn => {
        btn.addEventListener('click', function () {
            document.getElementById('editPhoneForm').action = this.dataset.action;
            document.getElementById('editPhoneType').value = this.dataset.type;
            document.getElementById('editPhoneNumber').value = this.dataset.number;
        });
    });

    document.querySelectorAll('.btn-edit-email').forEach(btn => {
        btn.addEventListener('click', function () {
            document.getElementById('editEmailForm').action = this.dataset.action;
            document.getElementById('editEmailType').value = this.dataset.type;
            document.getElementById('editEmailAddress').value = this.dataset.email;
        });
    });

    document.querySelectorAll('.btn-edit-address').forEach(btn => {
        btn.addEventListener('click', function () {
            document.getElementById('editAddressForm').action = this.dataset.action;
            document.getElementById('editAddressType').value = this.dataset.type;
            document.getElementById('editAddressLine1').value = this.dataset.line1;
            document.getElementById('editAddressLine2').value = this.dataset.line2;
            document.getElementById('editAddressTown').value = this.dataset.town;
            document.getElementById('editAddressCounty').value = this.dataset.county;
            document.getElementById('editAddressPostcode').value = this.dataset.postcode;
        });
    });

    document.querySelectorAll('.btn-edit-user').forEach(btn => {
        btn.addEventListener('click', function () {
            document.getElementById('editUserForm').action = this.dataset.action;
            document.getElementById('editUserUsername').value = this.dataset.username;
            document.getElementById('editUserFullName').value = this.dataset.fullname;
            document.getElementById('editUserRoleId').value = this.dataset.roleId;
            document.getElementById('editUserIsActive').checked = this.dataset.active === 'true';
        });
    });

    document.querySelectorAll('.btn-reset-password').forEach(btn => {
        btn.addEventListener('click', function () {
            document.getElementById('resetPasswordForm').action = this.dataset.action;
            document.getElementById('resetPasswordUsername').textContent = this.dataset.username;
            document.getElementById('resetNewPassword').value = '';
            document.getElementById('resetConfirmPassword').value = '';
        });
    });
}

/**
 * Intercept every Create, Update, and Delete form submission and prompt with a confirmation pop-up
 */
function initConfirmSubmitForms() {
    const confirmModalEl = document.getElementById('confirmActionModal');
    if (!confirmModalEl) return;

    const modalHeader = document.getElementById('confirmActionModalHeader');
    const modalTitle = document.getElementById('confirmActionModalLabel');
    const modalBody = document.getElementById('confirmActionModalBody');
    const confirmBtn = document.getElementById('btnConfirmAction');
    const confirmModal = new bootstrap.Modal(confirmModalEl);

    let pendingForm = null;
    let parentModalEl = null;

    document.querySelectorAll('.confirm-submit').forEach(form => {
        form.addEventListener('submit', function (e) {
            if (this.dataset.confirmed === 'true') {
                return true;
            }
            e.preventDefault();
            pendingForm = this;
            parentModalEl = this.closest('.modal');

            const title = this.dataset.confirmTitle || 'Confirm Action';
            const message = this.dataset.confirmMessage || 'Are you sure you want to proceed?';
            const variant = this.dataset.confirmVariant || 'primary';
            const customConfirmLabel = this.dataset.confirmButton;

            modalTitle.textContent = title;
            modalBody.textContent = message;

            // Style modal header and confirm button based on action type
            modalHeader.className = 'modal-header';
            confirmBtn.className = 'btn px-4';
            if (variant === 'danger') {
                modalHeader.classList.add('bg-danger', 'text-white');
                confirmBtn.classList.add('btn-danger');
                confirmBtn.textContent = customConfirmLabel || 'Yes, Delete';
            } else if (variant === 'warning') {
                modalHeader.classList.add('bg-warning', 'text-dark');
                confirmBtn.classList.add('btn-warning', 'text-dark');
                confirmBtn.textContent = customConfirmLabel || 'Yes, Save Changes';
            } else {
                modalHeader.classList.add('bg-primary', 'text-white');
                confirmBtn.classList.add('btn-primary');
                confirmBtn.textContent = customConfirmLabel || 'Yes, Confirm';
            }

            if (parentModalEl) {
                const parentModal = bootstrap.Modal.getInstance(parentModalEl);
                if (parentModal) {
                    parentModalEl.addEventListener('hidden.bs.modal', function showConfirmOnce() {
                        parentModalEl.removeEventListener('hidden.bs.modal', showConfirmOnce);
                        confirmModal.show();
                    });
                    parentModal.hide();
                    return;
                }
            }

            confirmModal.show();
        });
    });

    confirmBtn.addEventListener('click', function () {
        if (pendingForm) {
            pendingForm.dataset.confirmed = 'true';
            confirmModal.hide();
            pendingForm.submit();
        }
    });

    // If cancelled, clear pending form reference
    confirmModalEl.addEventListener('hidden.bs.modal', function () {
        if (pendingForm && pendingForm.dataset.confirmed !== 'true') {
            pendingForm = null;
            parentModalEl = null;
        }
    });
}
