// Webverse Starter JavaScript

document.addEventListener("DOMContentLoaded", function () {

    console.log("Webverse Starter is running successfully!");

    // Smooth scrolling for internal links
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {

        link.addEventListener("click", function (event) {

            const target = document.querySelector(this.getAttribute("href"));

            if (target) {
                event.preventDefault();

                target.scrollIntoView({
                    behavior: "smooth"
                });
            }

        });

    });

});
// =========================================
// SMARTRESCUE AI - INCIDENT SEARCH & FILTER
// =========================================

document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("incidentSearch");
    const priorityFilter = document.getElementById("priorityFilter");

    const incidentItems = document.querySelectorAll(".incident-item");

    // Stop if the current page does not contain the dashboard
    if (!searchInput || !priorityFilter) {
        return;
    }

    function filterIncidents() {

        const searchValue = searchInput.value.toLowerCase().trim();
        const selectedPriority = priorityFilter.value.toLowerCase();

        incidentItems.forEach(function (incident) {

            const incidentText = incident.textContent.toLowerCase();
            const incidentPriority = incident.dataset.priority;

            const matchesSearch = incidentText.includes(searchValue);

            const matchesPriority =
                selectedPriority === "all" ||
                incidentPriority === selectedPriority;

            if (matchesSearch && matchesPriority) {
                incident.style.display = "";
            } else {
                incident.style.display = "none";
            }

        });

    }

    searchInput.addEventListener("input", filterIncidents);
    priorityFilter.addEventListener("change", filterIncidents);

});