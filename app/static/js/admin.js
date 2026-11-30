/* =========================================================
   TRAVELSENSE - ADMIN PANEL JS
========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    // =====================================================
    // GREETING SESUAI JAM
    // =====================================================
    const greeting = document.querySelector(".admin-greeting");

    if (greeting) {

        const name = greeting.dataset.name || "Admin";
        const hour = new Date().getHours();
        let text = "Good Night";

        if (hour >= 5 && hour < 12) text = "Good Morning";
        else if (hour >= 12 && hour < 15) text = "Good Afternoon";
        else if (hour >= 15 && hour < 18) text = "Good Evening";

        const label = greeting.querySelector("span");
        if (label) label.textContent = `${text}, ${name}`;
    }


    // =====================================================
    // TAHUN DI FOOTER
    // =====================================================
    document.querySelectorAll(".current-year").forEach((el) => {
        el.textContent = new Date().getFullYear();
    });


    // =====================================================
    // ANIMASI ANGKA STATISTIK
    // =====================================================
    document.querySelectorAll("[data-count]").forEach((el) => {

        const target = parseInt(el.dataset.count, 10);
        if (isNaN(target) || target <= 0) return;

        const duration = 900;
        const start = performance.now();

        function tick(now) {
            const progress = Math.min((now - start) / duration, 1);
            el.textContent = Math.round(target * progress).toLocaleString("id-ID");
            if (progress < 1) requestAnimationFrame(tick);
        }

        el.textContent = "0";
        requestAnimationFrame(tick);
    });


    // =====================================================
    // FLASH MESSAGE: TUTUP & HILANG OTOMATIS
    // =====================================================
    document.querySelectorAll(".flash-message").forEach((flash) => {

        const remove = () => {
            flash.style.opacity = "0";
            setTimeout(() => flash.remove(), 300);
        };

        const closeBtn = flash.querySelector(".flash-close");
        if (closeBtn) closeBtn.addEventListener("click", remove);

        if (flash.classList.contains("success")) {
            setTimeout(remove, 5000);
        }
    });


    // =====================================================
    // KONFIRMASI LOGOUT
    // =====================================================
    const logoutBtn = document.getElementById("logoutBtn");

    if (logoutBtn) {
        logoutBtn.addEventListener("click", function (event) {
            if (!confirm("Are you sure you want to logout?")) {
                event.preventDefault();
            }
        });
    }


    // =====================================================
    // KONFIRMASI FORM (hapus, analisis ulang, dll)
    // =====================================================
    document.querySelectorAll(".js-confirm-form").forEach((form) => {

        form.addEventListener("submit", function (event) {

            const message = form.dataset.confirm || "Are you sure?";

            if (!confirm(message)) {
                event.preventDefault();
                return;
            }

            const button = form.querySelector("button[type='submit']");
            if (button) {
                button.disabled = true;
                button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
            }
        });
    });


    // =====================================================
    // MODAL HELPER
    // =====================================================
    function openModal(modal) {
        if (!modal) return;
        modal.classList.add("show");
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
    }

    function closeModal(modal) {
        if (!modal) return;
        modal.classList.remove("show");
        modal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
    }

    document.querySelectorAll(".modal").forEach((modal) => {

        modal.addEventListener("click", function (event) {
            if (event.target === modal || event.target.closest(".js-close-modal")) {
                closeModal(modal);
            }
        });
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            document.querySelectorAll(".modal.show").forEach(closeModal);
        }
    });


    // =====================================================
    // FILTER TABEL (dipakai Destinations & Reviews)
    // =====================================================
    function setupTableFilter({ rows, search, select, selectKey, counter, empty, label }) {

        if (!rows.length || !search) return;

        function apply() {

            const keyword = search.value.trim().toLowerCase();
            const selected = select ? select.value : "";
            let visible = 0;

            rows.forEach((row) => {

                const matchesSearch = !keyword || (row.dataset.search || "").includes(keyword);
                const matchesSelect = !selected || (row.dataset[selectKey] || "").toLowerCase() === selected;
                const show = matchesSearch && matchesSelect;

                row.style.display = show ? "" : "none";
                if (show) visible++;
            });

            if (counter) counter.textContent = `${visible} ${label}`;
            if (empty) empty.hidden = visible > 0;
        }

        search.addEventListener("input", apply);
        if (select) select.addEventListener("change", apply);
    }


    // =====================================================
    // HALAMAN DESTINATIONS
    // =====================================================
    const destinationRows = document.querySelectorAll(".destination-row");

    setupTableFilter({
        rows: destinationRows,
        search: document.getElementById("destinationSearch"),
        select: document.getElementById("regionFilter"),
        selectKey: "region",
        counter: document.getElementById("destinationCount"),
        empty: document.getElementById("destinationEmpty"),
        label: "destinations"
    });

    const destinationModal = document.getElementById("destinationModal");
    const destinationForm = document.getElementById("destinationForm");
    const destinationTitle = document.getElementById("destinationModalTitle");
    const destinationSubmit = document.getElementById("destinationSubmit");

    function setField(id, value) {
        const field = document.getElementById(id);
        if (field) field.value = value || "";
    }

    function fillDestinationForm(data) {
        setField("fieldName", data.name);
        setField("fieldRegion", data.region);
        setField("fieldCategory", data.category);
        setField("fieldDescription", data.description);
        setField("fieldLatitude", data.latitude);
        setField("fieldLongitude", data.longitude);
        setField("fieldImage", data.image);
    }

    // Tambah destinasi
    const openAddButton = document.getElementById("openAddDestination");

    if (openAddButton && destinationForm) {

        openAddButton.addEventListener("click", function () {

            destinationForm.reset();
            destinationForm.action = destinationForm.dataset.addAction;
            destinationTitle.textContent = "Add Destination";
            destinationSubmit.querySelector("span").textContent = "Save Destination";

            openModal(destinationModal);
            document.getElementById("fieldName").focus();
        });
    }

    // Edit destinasi
    document.querySelectorAll(".js-edit-destination").forEach((button) => {

        button.addEventListener("click", function () {

            const data = this.closest("tr").dataset;

            destinationForm.reset();
            destinationForm.action = destinationForm.dataset.editAction.replace("__ID__", data.id);
            destinationTitle.textContent = "Edit Destination";
            destinationSubmit.querySelector("span").textContent = "Update Destination";

            fillDestinationForm(data);
            openModal(destinationModal);
        });
    });

    // Cegah submit dobel
    if (destinationForm) {
        destinationForm.addEventListener("submit", function () {
            destinationSubmit.disabled = true;
            destinationSubmit.querySelector("span").textContent = "Saving...";
        });
    }

    // Lihat detail destinasi
    const viewModal = document.getElementById("destinationViewModal");

    document.querySelectorAll(".js-view-destination").forEach((button) => {

        button.addEventListener("click", function () {

            const data = this.closest("tr").dataset;
            const image = document.getElementById("viewImage");

            image.src = data.imageUrl || image.dataset.fallback;
            image.alt = data.name;

            document.getElementById("viewName").textContent = data.name;
            document.getElementById("viewRegion").textContent = data.region;

            const categoryWrap = document.getElementById("viewCategoryWrap");
            document.getElementById("viewCategory").textContent = data.category;
            categoryWrap.hidden = !data.category;

            document.getElementById("viewDescription").textContent =
                data.description || "Belum ada deskripsi.";

            const hasCoords = data.latitude && data.longitude;
            document.getElementById("viewCoords").textContent =
                hasCoords ? `${data.latitude}, ${data.longitude}` : "Koordinat belum diisi";

            const mapLink = document.getElementById("viewMapLink");
            mapLink.hidden = !hasCoords;
            mapLink.href = hasCoords
                ? `https://www.google.com/maps?q=${data.latitude},${data.longitude}`
                : "#";

            openModal(viewModal);
        });
    });


    // =====================================================
    // HALAMAN REVIEWS
    // =====================================================
    setupTableFilter({
        rows: document.querySelectorAll(".review-row-item"),
        search: document.getElementById("reviewSearch"),
        select: document.getElementById("sentimentFilter"),
        selectKey: "sentiment",
        counter: document.getElementById("reviewCount"),
        empty: document.getElementById("reviewEmpty"),
        label: "reviews"
    });

    const reviewModal = document.getElementById("reviewDetailModal");

    document.querySelectorAll(".js-view-review").forEach((button) => {

        button.addEventListener("click", function () {

            const data = this.closest("tr").dataset;
            const rating = parseInt(data.rating, 10) || 0;

            document.getElementById("detailUsername").textContent = data.username;
            document.getElementById("detailDate").textContent = data.date;
            document.getElementById("detailDestination").textContent = data.destination;
            document.getElementById("detailText").textContent = data.text || "-";

            const badge = document.getElementById("detailSentiment");
            badge.className = `sentiment-badge ${data.sentiment}`;
            badge.textContent = data.sentiment.charAt(0).toUpperCase() + data.sentiment.slice(1);

            const stars = document.getElementById("detailStars");
            stars.innerHTML = "";

            for (let i = 1; i <= 5; i++) {
                const star = document.createElement("i");
                star.className = i <= rating ? "fa-solid fa-star" : "fa-regular fa-star empty-star";
                stars.appendChild(star);
            }

            openModal(reviewModal);
        });
    });

});