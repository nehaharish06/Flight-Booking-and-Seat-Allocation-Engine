document.addEventListener("DOMContentLoaded", function () {
    const search = document.getElementById("searchInput");

    if (search) {
        search.addEventListener("keyup", function () {
            let value = this.value.toLowerCase();
            let rows = document.querySelectorAll("#bookingTable tbody tr");

            rows.forEach(row => {
                row.style.display = row.innerText.toLowerCase().includes(value) ? "" : "none";
            });
        });
    }
});