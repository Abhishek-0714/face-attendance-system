document.addEventListener("DOMContentLoaded", function () {
    fetch("/records", {
        headers: { "X-Requested-With": "XMLHttpRequest" }
    })
        .then(response => response.json())
        .then(data => {
            const table = document.getElementById("recordTable");

            if (data.length === 0) {
                document.getElementById("no-data").style.display = "block";
                return;
            }

            data.forEach(row => {
                const tr = document.createElement("tr");
                row.forEach(cell => {
                    const td = document.createElement("td");
                    td.textContent = cell;
                    tr.appendChild(td);
                });
                table.appendChild(tr);
            });
        })
        .catch(error => {
            console.error("Failed to load records:", error);
        });
});