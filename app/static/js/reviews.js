/* ==========================================
   TRAVELSENSE - TOURISM REVIEWS JS
   FINAL VERSION (disesuaikan dengan reviews.html baru)
========================================== */

document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // STAR RATING
    // ==========================================

    const ratingStars = document.querySelectorAll(".rating-input i");
    const ratingCaption = document.querySelector(".rating-caption");
    const ratingInput = document.getElementById("ratingValue");

    const ratingMessages = {
        1: "Very Dissatisfied",
        2: "Dissatisfied",
        3: "Average",
        4: "Satisfied",
        5: "Excellent Experience"
    };

    let selectedRating = 0;


    // Update tampilan bintang (outline -> penuh)
    function updateStars(rating) {

        ratingStars.forEach((star) => {

            const starRating = parseInt(star.dataset.rating);
            const isActive = starRating <= rating;

            star.classList.toggle("active", isActive);
            star.classList.toggle("fa-solid", isActive);
            star.classList.toggle("fa-regular", !isActive);

        });

    }


    // Klik & hover bintang
    ratingStars.forEach((star) => {

        star.addEventListener("click", function () {

            selectedRating = parseInt(this.dataset.rating);

            if (ratingInput) {
                ratingInput.value = selectedRating;
            }

            updateStars(selectedRating);

            if (ratingCaption) {
                ratingCaption.textContent =
                    ratingMessages[selectedRating];
            }

        });

        star.addEventListener("mouseenter", function () {

            updateStars(parseInt(this.dataset.rating));

        });

    });


    // Reset hover
    const ratingContainer = document.querySelector(".rating-input");

    if (ratingContainer) {

        ratingContainer.addEventListener("mouseleave", function () {

            updateStars(selectedRating);

        });

    }


    // ==========================================
    // CHARACTER COUNTER
    // ==========================================

    const reviewTextarea = document.querySelector(
        'textarea[name="review_text"]'
    );

    const characterCounter = document.getElementById("characterCount");

    const maxCharacters = 1000;


    if (reviewTextarea && characterCounter) {

        reviewTextarea.addEventListener("input", function () {

            const currentLength = this.value.length;

            characterCounter.textContent =
                `${currentLength} / ${maxCharacters}`;

            characterCounter.style.color =
                currentLength >= maxCharacters ? "#c16d67" : "";

        });

    }


    // ==========================================
    // REVIEW FORM VALIDATION
    // ==========================================

    const reviewForm = document.getElementById("reviewForm");


    if (reviewForm) {

        reviewForm.addEventListener("submit", function (event) {

            const destination = document.querySelector(
                'select[name="destination_name"]'
            );

            const reviewText = reviewTextarea
                ? reviewTextarea.value.trim()
                : "";

            const rating = ratingInput
                ? parseInt(ratingInput.value)
                : selectedRating;


            // VALIDASI DESTINASI
            if (!destination || destination.value === "") {

                event.preventDefault();
                alert("Please select a destination first.");

                if (destination) {
                    destination.focus();
                }

                return;

            }


            // VALIDASI RATING
            if (!rating || rating < 1 || rating > 5) {

                event.preventDefault();
                alert("Please select your rating.");
                return;

            }


            // VALIDASI MINIMAL 10 KARAKTER
            if (reviewText.length < 10) {

                event.preventDefault();
                alert("Your review must contain at least 10 characters.");

                if (reviewTextarea) {
                    reviewTextarea.focus();
                }

                return;

            }


            // VALIDASI MAKSIMAL 1000 KARAKTER
            if (reviewText.length > maxCharacters) {

                event.preventDefault();
                alert("Your review cannot exceed 1000 characters.");
                return;

            }


            // LOADING BUTTON
            const submitButton = reviewForm.querySelector(
                ".submit-review-button"
            );

            if (submitButton) {

                submitButton.disabled = true;

                submitButton.innerHTML = `
                    <span>Analyzing Sentiment...</span>
                    <i class="fa-solid fa-spinner fa-spin"></i>
                `;

            }

        });

    }


    // ==========================================
    // TRAVELER STORIES: SEARCH, FILTER & LOAD MORE
    // (section #traveler-stories di reviews.html)
    // ==========================================

    const storyCards = Array.from(
        document.querySelectorAll("#tsGrid .ts-card")
    );

    const storySearch = document.getElementById("tsSearch");
    const storyDestination = document.getElementById("tsDestination");
    const storySentiment = document.getElementById("tsSentiment");
    const storyEmpty = document.getElementById("tsEmpty");
    const storyMore = document.getElementById("tsMore");

    const PAGE_SIZE = 9;
    let visibleLimit = PAGE_SIZE;


    function renderStories() {

        const keyword = storySearch
            ? storySearch.value.trim().toLowerCase()
            : "";

        const destinationValue = storyDestination
            ? storyDestination.value
            : "";

        const sentimentValue = storySentiment
            ? storySentiment.value
            : "";


        const matched = storyCards.filter((card) => {

            const matchesSearch =
                keyword === "" ||
                (card.dataset.search || "").includes(keyword);

            const matchesDestination =
                destinationValue === "" ||
                card.dataset.destination === destinationValue;

            const matchesSentiment =
                sentimentValue === "" ||
                card.dataset.sentiment === sentimentValue;

            return matchesSearch && matchesDestination && matchesSentiment;

        });


        storyCards.forEach((card) => {
            card.style.display = "none";
        });

        matched.slice(0, visibleLimit).forEach((card) => {
            card.style.display = "";
        });


        if (storyEmpty) {
            storyEmpty.style.display =
                matched.length === 0 ? "block" : "none";
        }

        if (storyMore) {
            storyMore.style.display =
                matched.length > visibleLimit ? "" : "none";
        }

    }


    function resetAndRender() {

        visibleLimit = PAGE_SIZE;
        renderStories();

    }


    if (storySearch) {
        storySearch.addEventListener("input", resetAndRender);
    }

    if (storyDestination) {
        storyDestination.addEventListener("change", resetAndRender);
    }

    if (storySentiment) {
        storySentiment.addEventListener("change", resetAndRender);
    }

    if (storyMore) {

        storyMore.addEventListener("click", function () {

            visibleLimit += PAGE_SIZE;
            renderStories();

        });

    }

    if (storyCards.length > 0) {
        renderStories();
    }


    // ==========================================
    // SMOOTH SCROLL - SHARE EXPERIENCE
    // ==========================================

    const shareButton = document.querySelector(".hero-button");
    const reviewSection = document.querySelector(".write-review-section");


    if (shareButton && reviewSection) {

        shareButton.addEventListener("click", function (event) {

            event.preventDefault();

            reviewSection.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        });

    }


    // ==========================================
    // AUTO SCROLL KE FORM SETELAH SUBMIT
    // (supaya pesan "Sentiment: ..." langsung terlihat)
    // ==========================================

    const flashMessage = document.querySelector(".flash-message");

    if (flashMessage && reviewSection) {

        reviewSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }


    // ==========================================
    // BACK TO TOP
    // ==========================================

    const backToTop = document.querySelector(".back-to-top");


    if (backToTop) {

        backToTop.addEventListener("click", function (event) {

            event.preventDefault();

            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });

        });

    }


    // ==========================================
    // INITIALIZE
    // ==========================================

    console.log("TravelSense Reviews JS loaded successfully!");

});