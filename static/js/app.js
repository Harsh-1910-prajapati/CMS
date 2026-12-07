/* College ERP — shared UI interactions (vanilla JavaScript) */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    setupSidebar();
    setupConfirmModal();
    setupAlerts();
  });

  function setupSidebar() {
    var toggle = document.getElementById('menuToggle');
    var sidebar = document.getElementById('sidebar');
    if (!toggle || !sidebar) return;

    toggle.addEventListener('click', function () {
      sidebar.classList.toggle('open');
    });

    document.addEventListener('click', function (event) {
      if (window.innerWidth <= 900 && sidebar.classList.contains('open') &&
          !sidebar.contains(event.target) && !toggle.contains(event.target)) {
        sidebar.classList.remove('open');
      }
    });
  }

  function setupConfirmModal() {
    var modal = document.getElementById('confirmModal');
    if (!modal) return;
    var yes = document.getElementById('confirmYes');
    var cancel = document.getElementById('confirmCancel');
    var title = document.getElementById('confirmTitle');
    var message = document.getElementById('confirmMessage');
    var pendingForm = null;

    document.addEventListener('submit', function (event) {
      var form = event.target;
      if (!form.hasAttribute('data-confirm')) return;
      event.preventDefault();
      pendingForm = form;
      message.textContent = form.getAttribute('data-confirm') || 'Are you sure?';
      title.textContent = 'Please confirm';
      modal.classList.add('open');
    });

    function close() {
      modal.classList.remove('open');
      pendingForm = null;
    }

    cancel.addEventListener('click', close);
    modal.addEventListener('click', function (event) {
      if (event.target === modal) close();
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && modal.classList.contains('open')) close();
    });
    yes.addEventListener('click', function () {
      if (!pendingForm) return close();
      var form = pendingForm;
      close();
      // Submit without triggering the intercepting listener again.
      form.submit();
    });
  }

  function setupAlerts() {
    var alerts = document.querySelectorAll('.alert.success, .alert.info');
    if (!alerts.length) return;
    alerts.forEach(function (alert) {
      window.setTimeout(function () {
        alert.style.transition = 'opacity .3s';
        alert.style.opacity = '0';
        window.setTimeout(function () { alert.remove(); }, 320);
      }, 7000);
    });
  }
})();
