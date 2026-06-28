// password show/hide
function togglePass(id, icon) {
    var input = document.getElementById(id);
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

window.addEventListener('DOMContentLoaded', function () {
    // auto hide flash
    var flash = document.querySelector('.flash-msg');
    if (flash) {
        setTimeout(function () {
            flash.style.transition = 'opacity 0.5s';
            flash.style.opacity = '0';
            setTimeout(function () { flash.remove(); }, 500);
        }, 3000);
    }

    // fix active nav - only exact path match
    var current = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(function (link) {
        link.classList.remove('active');
        try {
            if (new URL(link.href).pathname === current) {
                link.classList.add('active');
            }
        } catch(e) {}
    });
});