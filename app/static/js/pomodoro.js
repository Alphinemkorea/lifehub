let duration = 10; // Change back to 25 * 60 after testing
let timer = duration;
let interval = null;

function updateDisplay() {
    const minutes = Math.floor(timer / 60);
    const seconds = timer % 60;

    document.getElementById("timer").textContent =
        `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

function startTimer() {
    if (interval !== null) return;
    interval = setInterval(() => {
        timer--;
        updateDisplay();
        if (timer <= 0) {
            clearInterval(interval);
            interval = null;
            
            fetch("/education/pomodoro/complete", {
                method: "POST",
                headers: {
                    'Content-Type': 'application/json',
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Update dashboard values
                    const xp = document.getElementById("xp");
                    if (xp) xp.textContent = data.xp;

                    const level = document.getElementById("level");
                    if (level) level.textContent = data.level;

                    const sessions = document.getElementById("study-sessions");
                    if (sessions) sessions.textContent = data.sessions;

                    const hours = document.getElementById("total-hours");
                    if (hours) hours.textContent = data.hours;

                    const goalHours = document.getElementById("goal-hours");
                    if (goalHours) goalHours.textContent = Math.round(data.hours);

                    const progressBar = document.getElementById("goal-progress-bar");
                    const progressText = document.getElementById("goal-progress-text");

                    if (progressBar) {
                        progressBar.style.width = data.goal_progress + "%";
                    }

                    if (progressText) {
                        progressText.textContent = data.goal_progress + "%";
                    }

                    alert(
                        "🎉 Pomodoro Complete!\n\n" +
                        "You earned 25 XP!\n" +
                        "Level: " + data.level
                    );
                }
            });
        }
    }, 1000);
}

function pauseTimer() {
    clearInterval(interval);
    interval = null;
}

function resetTimer() {
    clearInterval(interval);
    interval = null;
    timer = duration;
    updateDisplay();
}

updateDisplay();