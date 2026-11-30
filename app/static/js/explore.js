/* =========================================================
   TRAVELSENSE - EXPLORE FUNCTIONALITY
========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    // =========================
    // ELEMENTS
    // =========================

    const searchInput = document.getElementById("searchDestination");
    const clearSearch = document.getElementById("clearSearch");

    const filterButtons = document.querySelectorAll(".filter-btn");
    const categoryButtons = document.querySelectorAll(".category-btn");
    const destinationCards = document.querySelectorAll(".destination-card");

    const resultCount = document.getElementById("resultCount");

    const emptyState = document.getElementById("emptyState");
    const resetFilter = document.getElementById("resetFilter");


    // =========================
    // STATE
    // =========================

    let activeRegion = "all";
    let activeCategory = "all";
    let searchKeyword = "";


    // =========================
    // NORMALIZE TEXT
    // =========================

    function normalizeText(text) {
        return text
            .toLowerCase()
            .trim()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "");
    }


    // =========================
    // FILTER DESTINATIONS
    // =========================

    function filterDestinations() {

        let visibleCount = 0;

        const normalizedSearch = normalizeText(searchKeyword);
        const normalizedRegion = normalizeText(activeRegion);

        destinationCards.forEach(function (card) {

            const destinationName = normalizeText(
                card.dataset.name || ""
            );

            const destinationRegion = normalizeText(
                card.dataset.region || ""
            );

            const destinationCategory = card.dataset.category || "";


            // SEARCH MATCH
            const matchesSearch =
                destinationName.includes(normalizedSearch) ||
                destinationRegion.includes(normalizedSearch);


            // REGION MATCH
            const matchesRegion =
                normalizedRegion === "all" ||
                destinationRegion === normalizedRegion;


            // CATEGORY MATCH
            const matchesCategory =
                activeCategory === "all" ||
                destinationCategory === activeCategory;


            // DISPLAY
            if (matchesSearch && matchesRegion && matchesCategory) {

                card.style.display = "";

                visibleCount++;

            } else {

                card.style.display = "none";

            }

        });


        // UPDATE COUNTER
        if (resultCount) {
            resultCount.textContent = visibleCount;
        }


        // EMPTY STATE
        if (emptyState) {

            if (visibleCount === 0) {
                emptyState.classList.add("show");
            } else {
                emptyState.classList.remove("show");
            }

        }

    }


    // =========================
    // SEARCH INPUT
    // =========================

    if (searchInput) {

        searchInput.addEventListener("input", function () {

            searchKeyword = this.value;

            filterDestinations();


            // SHOW / HIDE CLEAR BUTTON
            if (clearSearch) {

                if (this.value.length > 0) {
                    clearSearch.classList.add("show");
                } else {
                    clearSearch.classList.remove("show");
                }

            }

        });

    }


    // =========================
    // CLEAR SEARCH
    // =========================

    if (clearSearch) {

        clearSearch.addEventListener("click", function () {

            if (searchInput) {
                searchInput.value = "";
            }

            searchKeyword = "";

            clearSearch.classList.remove("show");

            filterDestinations();

            if (searchInput) {
                searchInput.focus();
            }

        });

    }


    // =========================
    // REGION FILTER
    // =========================

    filterButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            // REMOVE ACTIVE FROM ALL BUTTONS
            filterButtons.forEach(function (btn) {
                btn.classList.remove("active");
            });


            // ACTIVE BUTTON
            this.classList.add("active");


            // SELECT REGION
            activeRegion = this.dataset.region || "all";


            // FILTER
            filterDestinations();

        });

    });


    // =========================
    // CATEGORY FILTER
    // =========================

    categoryButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            categoryButtons.forEach(function (btn) {
                btn.classList.remove("active");
            });

            this.classList.add("active");

            activeCategory = this.dataset.category || "all";

            filterDestinations();

        });

    });


    // =========================
    // RESET FILTER
    // =========================

    if (resetFilter) {

        resetFilter.addEventListener("click", function () {

            // RESET SEARCH
            searchKeyword = "";

            if (searchInput) {
                searchInput.value = "";
            }

            if (clearSearch) {
                clearSearch.classList.remove("show");
            }


            // RESET REGION & CATEGORY
            activeRegion = "all";
            activeCategory = "all";

            categoryButtons.forEach(function (button) {
                button.classList.toggle("active", button.dataset.category === "all");
            });


            // RESET BUTTON
            filterButtons.forEach(function (button) {

                button.classList.remove("active");

                if (button.dataset.region === "all") {
                    button.classList.add("active");
                }

            });


            // UPDATE DESTINATIONS
            filterDestinations();


            // SCROLL TO SEARCH
            const searchWrapper = document.querySelector(".search-wrapper");

            if (searchWrapper) {

                searchWrapper.scrollIntoView({
                    behavior: "smooth",
                    block: "center"
                });

            }

        });

    }


    // =========================
    // INITIALIZE
    // =========================

    filterDestinations();


    // =========================
    // CARD ANIMATION
    // =========================

    const cards = document.querySelectorAll(".destination-card");

    if ("IntersectionObserver" in window) {

        const observer = new IntersectionObserver(function (entries) {

            entries.forEach(function (entry) {

                if (entry.isIntersecting) {

                    entry.target.classList.add("visible");

                    observer.unobserve(entry.target);

                }

            });

        }, {
            threshold: 0.08
        });


        cards.forEach(function (card) {
            observer.observe(card);
        });

    } else {

        cards.forEach(function (card) {
            card.classList.add("visible");
        });

    }

});