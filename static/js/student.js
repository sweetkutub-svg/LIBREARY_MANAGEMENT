// client side book filter for student
window.addEventListener('DOMContentLoaded', function () {
    var input = document.querySelector('.search-input-wrap input');
    if (input) {
        input.addEventListener('keyup', function () {
            var val = this.value.toLowerCase();
            var rows = document.querySelectorAll('tbody tr');
            rows.forEach(function (row) {
                var text = row.innerText.toLowerCase();
                row.style.display = text.includes(val) ? '' : 'none';
            });
        });
    }
});
