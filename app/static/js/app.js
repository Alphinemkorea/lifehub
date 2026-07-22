document.addEventListener("DOMContentLoaded", function () {

    // Dynamic Date
    const dateElement = document.getElementById("current-date");

    if (dateElement) {

        const today = new Date();

        dateElement.textContent = today.toLocaleDateString(
            "en-GB",
            {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            }
        );

    }

});