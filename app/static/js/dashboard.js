/* =========================================================
   TRAVELSENSE - TOURISM DASHBOARD CHARTS
   Data dibaca dari <script id="dashboardData"> di dashboard.html
========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    if (typeof Chart === "undefined") {
        console.error("Chart.js gagal dimuat. Periksa koneksi internet.");
        return;
    }

    const dataElement = document.getElementById("dashboardData");
    if (!dataElement) return;

    const data = JSON.parse(dataElement.textContent);


    // =====================================================
    // TEMA WARNA (sesuai dashboard gelap navy-gold)
    // =====================================================
    const COLORS = {
        positive: "#58C79B",
        negative: "#F27676",
        neutral: "#E8BC65",
        gold: "#D9B56D",
        goldSoft: "rgba(217, 181, 109, 0.85)",
        grid: "rgba(255, 255, 255, 0.08)",
        tick: "#C6C9D2",
        label: "#FFFFFF"
    };

    Chart.defaults.font.family = "'DM Sans', 'Inter', sans-serif";
    Chart.defaults.color = COLORS.tick;

    const tooltipStyle = {
        backgroundColor: "#0D1B2C",
        borderColor: "rgba(217, 181, 109, 0.4)",
        borderWidth: 1,
        padding: 10,
        titleColor: "#FFFFFF",
        bodyColor: "#E3E6EC"
    };

    function horizontalBarOptions() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: "y",
            plugins: {
                legend: { display: false },
                tooltip: tooltipStyle
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: COLORS.grid },
                    ticks: { color: COLORS.tick, precision: 0 }
                },
                y: {
                    grid: { display: false },
                    ticks: {
                        color: COLORS.label,
                        // Potong label panjang supaya tidak menabrak grafik
                        callback: function (value) {
                            const label = this.getLabelForValue(value);
                            return label.length > 22 ? label.slice(0, 21) + "…" : label;
                        }
                    }
                }
            }
        };
    }

    function createChart(id, config) {
        const canvas = document.getElementById(id);
        if (canvas) new Chart(canvas, config);
    }


    // =====================================================
    // 1. SENTIMENT (DOUGHNUT)
    // =====================================================
    createChart("sentimentChart", {
        type: "doughnut",
        data: {
            labels: ["Positive", "Negative", "Neutral"],
            datasets: [{
                data: data.sentiment,
                backgroundColor: [COLORS.positive, COLORS.negative, COLORS.neutral],
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "72%",
            plugins: {
                legend: { display: false },
                tooltip: {
                    ...tooltipStyle,
                    callbacks: {
                        label: function (ctx) {
                            const total = ctx.dataset.data.reduce((a, b) => a + b, 0) || 1;
                            const pct = (ctx.parsed / total * 100).toFixed(1);
                            return ` ${ctx.label}: ${ctx.parsed} (${pct}%)`;
                        }
                    }
                }
            }
        }
    });


    // =====================================================
    // 2. DESTINATION DISTRIBUTION (HORIZONTAL BAR)
    // =====================================================
    createChart("regionChart", {
        type: "bar",
        data: {
            labels: data.region_labels,
            datasets: [{
                label: "Destinations",
                data: data.region_values,
                backgroundColor: COLORS.gold,
                borderRadius: 6,
                borderSkipped: false,
                barThickness: 24
            }]
        },
        options: horizontalBarOptions()
    });


    // =====================================================
    // 3. DESTINATION POPULARITY (TOP 10)
    // =====================================================
    createChart("popularityChart", {
        type: "bar",
        data: {
            labels: data.top_labels,
            datasets: [{
                label: "Ulasan",
                data: data.top_values,
                backgroundColor: COLORS.goldSoft,
                borderRadius: 6,
                borderSkipped: false,
                barThickness: 18
            }]
        },
        options: horizontalBarOptions()
    });


    // =====================================================
    // 4. RATING DISTRIBUTION
    // =====================================================
    createChart("ratingChart", {
        type: "bar",
        data: {
            labels: data.rating_labels.map((r) => `${r} ★`),
            datasets: [{
                label: "Ulasan",
                data: data.rating_values,
                backgroundColor: [
                    "#F27676", "#F29B76", "#E8BC65", "#9BCF7E", "#58C79B"
                ],
                borderRadius: 6,
                borderSkipped: false,
                maxBarThickness: 42
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: tooltipStyle
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: COLORS.label }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: COLORS.grid },
                    ticks: { color: COLORS.tick, precision: 0 }
                }
            }
        }
    });


    // =====================================================
    // 5. REVIEW TOPICS (K-MEANS)
    // =====================================================
    createChart("topicChart", {
        type: "bar",
        data: {
            labels: data.topic_labels,
            datasets: [{
                label: "Ulasan",
                data: data.topic_values,
                backgroundColor: COLORS.gold,
                borderRadius: 6,
                borderSkipped: false,
                barThickness: 18
            }]
        },
        options: horizontalBarOptions()
    });

});