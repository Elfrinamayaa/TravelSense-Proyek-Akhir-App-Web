document.addEventListener("DOMContentLoaded", function () {

    console.log("TravelSense Explore JS loaded!");

    const searchInput = document.getElementById("searchDestination");
    const clearSearch = document.getElementById("clearSearch");
    const filterButtons = document.querySelectorAll(".filter-btn");
    const cards = document.querySelectorAll(".destination-card");
    const resultCount = document.getElementById("resultCount");
    const emptyState = document.getElementById("emptyState");
    const resetButton = document.getElementById("resetFilter");

    let activeRegion = "all";


    // NORMALISASI TEKS
    function normalizeText(text) {
        return (text || "")
            .toString()
            .toLowerCase()
            .trim()
            .replace(/\s+/g, " ");
    }


    // FILTER UTAMA
    function filterDestinations() {

        const keyword = normalizeText(searchInput.value);
        let visibleCount = 0;

        cards.forEach(function (card) {

            const name = normalizeText(card.dataset.name);
            const region = normalizeText(card.dataset.region);

            const matchName = name.includes(keyword);

            const matchRegion =
                activeRegion === "all" ||
                region === normalizeText(activeRegion);

            const visible = matchName && matchRegion;

            card.style.display = visible ? "" : "none";

            if (visible) {
                visibleCount++;
            }

        });


        // UPDATE JUMLAH
        if (resultCount) {
            resultCount.textContent =
                visibleCount + " destinasi ditemukan";
        }


        // EMPTY STATE
        if (emptyState) {
            emptyState.style.display =
                visibleCount === 0 ? "block" : "none";
        }


        // CLEAR BUTTON
        if (clearSearch) {
            clearSearch.style.display =
                searchInput.value.length > 0 ? "inline-block" : "none";
        }

    }


    // EVENT SEARCH
    if (searchInput) {
        searchInput.addEventListener("input", function () {
            filterDestinations();
        });
    }


    // CLEAR SEARCH
    if (clearSearch) {
        clearSearch.addEventListener("click", function () {
            searchInput.value = "";
            filterDestinations();
            searchInput.focus();
        });
    }


    // FILTER WILAYAH
    filterButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            filterButtons.forEach(function (btn) {
                btn.classList.remove("active");
            });

            button.classList.add("active");

            activeRegion = normalizeText(button.dataset.region);

            filterDestinations();

        });

    });


    // RESET
    if (resetButton) {

        resetButton.addEventListener("click", function () {

            searchInput.value = "";
            activeRegion = "all";

            filterButtons.forEach(function (button) {

                button.classList.remove("active");

                if (normalizeText(button.dataset.region) === "all") {
                    button.classList.add("active");
                }

            });

            filterDestinations();

            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });

        });

    }


    // FILTER AWAL
    filterDestinations();

});