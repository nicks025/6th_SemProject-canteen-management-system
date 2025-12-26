document.addEventListener('DOMContentLoaded', function () {
    // Add Account Button
    const addAccountBtn = document.getElementById('addAccountBtn');
    if (addAccountBtn) {
        addAccountBtn.addEventListener('click', function () {
            var myModal = new bootstrap.Modal(document.getElementById('addAccountModal'));
            myModal.show();
        });
    }

    // Edit and Delete Buttons
    // Since these are dynamically generated or inside a table, we can attach event listeners to them directly 
    // or delegate. For simplicity, we'll queryAll.

    const editBtns = document.querySelectorAll('.editBtn');
    editBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const tr = this.closest('tr');
            const userId = tr.getAttribute('data-user-id');
            const username = tr.getAttribute('data-username');
            const email = tr.getAttribute('data-email');
            const isStaff = tr.getAttribute('data-is-staff') === 'True'; // Python bool to string
            const isActive = tr.getAttribute('data-is-active') === 'True';

            // Populate the modal
            document.getElementById('edit_username').value = username;
            document.getElementById('edit_email').value = email;
            document.getElementById('edit_is_staff').checked = isStaff;
            document.getElementById('edit_is_active').checked = isActive;

            // Update form action URL
            // Assuming the URL pattern is /admin/accounts/edit/<int:user_id>/
            // We can construct it. Note: 'base' namespace is used in urls.py.
            const form = document.getElementById('editAccountForm');
            form.action = `/admin/accounts/edit/${userId}/`;

            var myModal = new bootstrap.Modal(document.getElementById('editAccountModal'));
            myModal.show();
        });
    });

    const deleteBtns = document.querySelectorAll('.deleteBtn');
    deleteBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const tr = this.closest('tr');
            const userId = tr.getAttribute('data-user-id');
            const username = tr.getAttribute('data-username');

            document.getElementById('delete_username_display').textContent = username;

            const form = document.getElementById('deleteAccountForm');
            form.action = `/admin/accounts/delete/${userId}/`;

            var myModal = new bootstrap.Modal(document.getElementById('deleteAccountModal'));
            myModal.show();
        });
    });
});
