// ==========================
// PASSWORD TOGGLE
// ==========================

const password = document.getElementById("password");
const toggle = document.getElementById("togglePassword");

if (password && toggle) {

    toggle.addEventListener("click", function () {

        if (password.type === "password") {

            password.type = "text";

            this.innerHTML =
                '<i class="fa-solid fa-eye-slash"></i>';

        } else {

            password.type = "password";

            this.innerHTML =
                '<i class="fa-solid fa-eye"></i>';

        }

    });

}

// ==========================================
// Anti Drug Club Management System
// script.js
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // PASSWORD SHOW / HIDE
    // ======================================

    const password = document.getElementById("password");
    const togglePassword = document.getElementById("togglePassword");

    if (password && togglePassword) {

        togglePassword.addEventListener("click", function () {

            if (password.type === "password") {

                password.type = "text";

                this.innerHTML =
                    '<i class="fa-solid fa-eye-slash"></i>';

            } else {

                password.type = "password";

                this.innerHTML =
                    '<i class="fa-solid fa-eye"></i>';

            }

        });

    }

    // ======================================
    // AUTO HIDE FLASH MESSAGE
    // ======================================

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            alert.style.transition = "0.5s";

            alert.style.opacity = "0";

            alert.style.transform = "translateY(-20px)";

            setTimeout(function () {

                alert.remove();

            }, 500);

        }, 3000);

    });

    // ======================================
    // IMAGE PREVIEW
    // ======================================

    const imageInput = document.getElementById("profile_image");
    const previewImage = document.getElementById("previewImage");

    if (imageInput && previewImage) {

        imageInput.addEventListener("change", function () {

            const file = this.files[0];

            if (file) {

                const reader = new FileReader();

                reader.onload = function (e) {

                    previewImage.src = e.target.result;

                };

                reader.readAsDataURL(file);

            }

        });

    }

    // ======================================
    // CONFIRM DELETE
    // ======================================

    const deleteButtons = document.querySelectorAll(".delete-btn");

    deleteButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {

            const confirmDelete = confirm(
                "Are you sure you want to delete this record?"
            );

            if (!confirmDelete) {

                event.preventDefault();

            }

        });

    });

    // ======================================
    // BACK TO TOP BUTTON
    // ======================================

    const topButton = document.getElementById("topBtn");

    if (topButton) {

        window.addEventListener("scroll", function () {

            if (window.scrollY > 300) {

                topButton.style.display = "block";

            } else {

                topButton.style.display = "none";

            }

        });

        topButton.addEventListener("click", function () {

            window.scrollTo({

                top: 0,

                behavior: "smooth"

            });

        });

    }

    // ======================================
    // TABLE SEARCH
    // ======================================

    const searchInput = document.getElementById("searchInput");

    if (searchInput) {

        searchInput.addEventListener("keyup", function () {

            const filter = this.value.toLowerCase();

            const rows = document.querySelectorAll("tbody tr");

            rows.forEach(function (row) {

                const text = row.innerText.toLowerCase();

                row.style.display =
                    text.includes(filter) ? "" : "none";

            });

        });

    }

    // ======================================
    // LOADER
    // ======================================

    const loader = document.getElementById("loader");

    if (loader) {

        window.addEventListener("load", function () {

            loader.style.display = "none";

        });

    }

    // ======================================
    // BUTTON LOADING
    // ======================================

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            const button = form.querySelector("button[type='submit']");

            if (button) {

                button.disabled = true;

                button.innerHTML =
                    '<i class="fa-solid fa-spinner fa-spin"></i> Please Wait...';

            }

        });

    });

    // ======================================
    // ACTIVE NAVIGATION
    // ======================================

    const currentPage = window.location.pathname;

    const navLinks = document.querySelectorAll(".sidebar a");

    navLinks.forEach(function (link) {

        if (link.getAttribute("href") === currentPage) {

            link.classList.add("active");

        }

    });

});