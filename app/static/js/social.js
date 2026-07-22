document.addEventListener("DOMContentLoaded", () => {
    // Mood selection logic
    const moodInput = document.getElementById("selectedMood");
    document.querySelectorAll(".mood-chip").forEach(chip => {
        chip.addEventListener("click", () => {
            document.querySelectorAll(".mood-chip").forEach(c => c.classList.remove("active"));
            chip.classList.add("active");
            if (moodInput) {
                moodInput.value = chip.dataset.value;
            }
        });
    });

    // Journal character counter
    const journal = document.getElementById("journalContent");
    const counter = document.getElementById("charCounter");
    if (journal && counter) {
        journal.addEventListener("input", () => {
            counter.innerHTML = `${journal.value.length} / 1000`;
        });
    }

    // Gratitude character counter
    const gratitude = document.getElementById("gratitudeText");
    const gratitudeCounter = document.getElementById("gratitudeCounter");
    if (gratitude && gratitudeCounter) {
        gratitude.addEventListener("input", () => {
            gratitudeCounter.innerHTML = `${gratitude.value.length} / 300`;
        });
    }

    // Form submission loading state handler
    document.querySelectorAll("form").forEach(form => {
        form.addEventListener("submit", () => {
            const btn = form.querySelector("button[type='submit'],input[type='submit']");
            if (btn) {
                btn.dataset.original = btn.innerHTML || btn.value;
                if (btn.tagName === "BUTTON") {
                    btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Saving...';
                } else {
                    btn.value = "Saving...";
                }
                btn.disabled = true;
            }
        });
    });
});