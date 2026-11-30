/* =========================================================
   TRAVELSENSE - DESTINATION DETAIL
========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    // =========================
    // TAMPILKAN SEMUA ULASAN
    // =========================
    const showMore = document.getElementById("showMoreReviews");

    if (showMore) {
        showMore.addEventListener("click", function () {
            document.querySelectorAll(".review-item.is-hidden").forEach(function (item) {
                item.classList.remove("is-hidden");
            });
            showMore.remove();
        });
    }


    // =========================
    // RATING BINTANG
    // =========================
    const starButtons = document.querySelectorAll("#starInput button");
    const ratingInput = document.getElementById("detailRating");
    const caption = document.getElementById("starCaption");

    const captions = {
        1: "Sangat tidak puas",
        2: "Kurang puas",
        3: "Biasa saja",
        4: "Puas",
        5: "Luar biasa"
    };

    let selected = 0;

    function paintStars(value) {
        starButtons.forEach(function (button) {
            const active = parseInt(button.dataset.value, 10) <= value;
            button.classList.toggle("active", active);

            const icon = button.querySelector("i");
            icon.classList.toggle("fa-solid", active);
            icon.classList.toggle("fa-regular", !active);
        });
    }

    starButtons.forEach(function (button) {

        button.addEventListener("click", function () {
            selected = parseInt(button.dataset.value, 10);
            ratingInput.value = selected;
            caption.textContent = captions[selected];
            paintStars(selected);
        });

        button.addEventListener("mouseenter", function () {
            paintStars(parseInt(button.dataset.value, 10));
        });
    });

    const starInput = document.getElementById("starInput");

    if (starInput) {
        starInput.addEventListener("mouseleave", function () {
            paintStars(selected);
        });
    }


    // =========================
    // PENGHITUNG KARAKTER
    // =========================
    const textarea = document.getElementById("detailText");
    const counter = document.getElementById("detailCounter");

    if (textarea && counter) {
        textarea.addEventListener("input", function () {
            counter.textContent = textarea.value.length + " / 1000";
        });
    }


    // =========================
    // VALIDASI FORM
    // =========================
    const form = document.getElementById("detailReviewForm");
    const submit = document.getElementById("detailSubmit");

    if (form) {
        form.addEventListener("submit", function (event) {

            if (!selected) {
                event.preventDefault();
                caption.textContent = "Pilih rating dulu sebelum mengirim.";
                caption.style.color = "#c05454";
                return;
            }

            if (textarea.value.trim().length < 10) {
                event.preventDefault();
                alert("Ulasan minimal 10 karakter.");
                textarea.focus();
                return;
            }

            submit.disabled = true;
            submit.innerHTML = 'Menganalisis sentimen... <i class="fa-solid fa-spinner fa-spin"></i>';
        });
    }

});