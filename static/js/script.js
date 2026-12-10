const scanForm = document.getElementById("scanForm");

const urlInput = document.getElementById("urlInput");
const scanButton = document.getElementById("scanButton");

const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");

const resultSection = document.getElementById("resultSection");


scanForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const url = urlInput.value.trim();

    if (!url) {
        showError("Please enter a URL.");
        return;
    }

    // Reset previous results
    resultSection.classList.add("hidden");
    errorMessage.classList.add("hidden");

    loading.classList.remove("hidden");
    scanButton.disabled = true;
    scanButton.textContent = "Analyzing...";

    try {

        const response = await fetch("/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                url: url
            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Analysis failed.");
        }

        displayResults(data);

    }

    catch(error) {

        showError(error.message);

    }

    finally {

        loading.classList.add("hidden");

        scanButton.disabled = false;
        scanButton.textContent = "Analyze URL";

    }

});


// ==================================
// DISPLAY RESULTS
// ==================================

function displayResults(data) {

    document.getElementById("prediction").textContent =
        data.result;

    document.getElementById("riskScore").textContent =
        data.risk_score + "%";

    document.getElementById("riskLevel").textContent =
        "Risk Level: " + data.risk_level;

    document.getElementById("scannedUrl").textContent =
        data.url;

    // Risk progress
    document.getElementById("riskProgress").style.width =
        data.risk_score + "%";

    // Result badge
    const badge = document.getElementById("resultBadge");

    badge.textContent = data.risk_level + " Risk";

    badge.className =
        "result-badge " + data.risk_level.toLowerCase();

    // Indicator list
    const indicatorList =
        document.getElementById("indicatorList");

    indicatorList.replaceChildren();

    data.indicators.forEach(function(item) {

        const indicator = document.createElement("div");
        indicator.className = "indicator";

        const title = document.createElement("strong");
        title.textContent = item.name;

        const description = document.createElement("p");
        description.textContent = item.description;

        indicator.appendChild(title);
        indicator.appendChild(description);

        indicatorList.appendChild(indicator);

    });

    resultSection.classList.remove("hidden");

    loadStats();
    loadHistory();

    resultSection.scrollIntoView({
        behavior: "smooth"
    });

}


// ==================================
// DISPLAY ERRORS
// ==================================

function showError(message) {

    errorMessage.textContent = message;

    errorMessage.classList.remove("hidden");

}

// ==================================
// LOAD DASHBOARD STATISTICS
// ==================================

async function loadStats() {

    try {

        const response = await fetch("/api/stats");

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Unable to load statistics.");
        }

        document.getElementById("totalScans").textContent =
            data.stats.total_scans;

        document.getElementById("phishingCount").textContent =
            data.stats.phishing_count;

        document.getElementById("legitimateCount").textContent =
            data.stats.legitimate_count;

        document.getElementById("highRiskCount").textContent =
            data.stats.high_risk_count;

    }

    catch(error) {
        console.error(error);
    }

}


// ==================================
// LOAD SCAN HISTORY
// ==================================

async function loadHistory() {

    const search = document.getElementById(
        "historySearch"
    ).value.trim();

    const risk = document.getElementById(
        "riskFilter"
    ).value;

    const params = new URLSearchParams({
        search: search,
        risk: risk
    });

    try {

        const response = await fetch(
            "/api/history?" + params.toString()
        );

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Unable to load history.");
        }

        const table = document.getElementById(
            "historyTable"
        );

        table.replaceChildren();

        if (data.history.length === 0) {

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 6;
            cell.textContent = "No scan history found.";

            row.appendChild(cell);
            table.appendChild(row);

            return;
        }

        data.history.forEach(function(item) {

            const row = document.createElement("tr");

            const values = [
                item.id,
                item.url,
                item.result,
                item.risk_score + "%",
                item.risk_level,
                new Date(item.scanned_at).toLocaleString()
            ];

            values.forEach(function(value, index) {

                const cell = document.createElement("td");

                cell.textContent = value;

                if (index === 4) {
                    cell.className =
                        "table-risk " +
                        String(item.risk_level).toLowerCase();
                }

                row.appendChild(cell);

            });

            table.appendChild(row);

        });

    }

    catch(error) {
        console.error(error);
    }

}


// ==================================
// SEARCH AND FILTER
// ==================================

document.getElementById("filterButton")
    .addEventListener("click", function() {

        loadHistory();

    });


// ==================================
// CLEAR HISTORY
// ==================================

document.getElementById("clearHistoryButton")
    .addEventListener("click", async function() {

        const confirmed = confirm(
            "Are you sure you want to delete all scan history?"
        );

        if (!confirmed) {
            return;
        }

        try {

            const response = await fetch(
                "/api/history/clear",
                {
                    method: "POST"
                }
            );

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error("Unable to clear history.");
            }

            await loadStats();
            await loadHistory();

            alert("Scan history cleared successfully!");

        }

        catch(error) {
            alert(error.message);
        }

    });


// ==================================
// INITIAL DASHBOARD LOAD
// ==================================

document.addEventListener("DOMContentLoaded", function() {

    loadStats();
    loadHistory();

});