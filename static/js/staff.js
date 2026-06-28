// search books in table
window.addEventListener('DOMContentLoaded', function () {
    var searchInput = document.getElementById('bookSearch');
    if (searchInput) {
        searchInput.addEventListener('keyup', function () {
            var val = this.value.toLowerCase();
            var rows = document.querySelectorAll('tbody tr');
            rows.forEach(function (row) {
                var text = row.innerText.toLowerCase();
                row.style.display = text.includes(val) ? '' : 'none';
            });
        });
    }
});
