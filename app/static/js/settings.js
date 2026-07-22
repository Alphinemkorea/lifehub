document.addEventListener("DOMContentLoaded", () => {

    const links = document.querySelectorAll(".settings-link");
    const sections = document.querySelectorAll(".settings-card[id]");

    // Smooth scrolling
    links.forEach(link => {
        link.addEventListener("click", function (e) {
            e.preventDefault();

            const target = document.querySelector(this.getAttribute("href"));

            if (target) {
                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    });

    // Active sidebar item while scrolling
    window.addEventListener("scroll", () => {

        let current = "";

        sections.forEach(section => {

            const top = section.offsetTop - 150;

            if (window.scrollY >= top) {
                current = section.getAttribute("id");
            }

        });

        links.forEach(link => {

            link.classList.remove("active");

            if (link.getAttribute("href") === "#" + current) {
                link.classList.add("active");
            }

        });

    });

});

const themeSelect = document.querySelector("select[name='theme']");
if (themeSelect) {

    themeSelect.addEventListener("change", function () {

        document.documentElement.setAttribute(
            "data-theme",
            this.value
        );

    });

}