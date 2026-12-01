
const CATEGORIES = [
    "digital",
    "mixed",
    "photoshop",
    "photographs",
    "tattoo",
    "traditional",
    "crafts"
];

// Randomize an array using Fisher-Yates shuffle

function shuffle(array) {
    const result = [...array];

    for (let i = result.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));

        [result[i], result[j]] = [result[j], result[i]];
    }

    return result;
}

// Create one artwork element

function createArtwork(artwork) {
    const container = document.createElement("div");
    container.className = "artwork";

    const image = document.createElement("img");

    image.src = artwork.src;
    image.alt = artwork.alt || artwork.caption || "Artwork";
    image.loading = "lazy";
    image.decoding = "async";

    const caption = document.createElement("p");
    caption.className = "artwork-caption";
    caption.textContent = artwork.caption || "";

    container.appendChild(image);

    if (artwork.caption) {
        container.appendChild(caption);
    }

    return container;
}

// Display the artwork

async function loadGallery() {
    const gallery = document.getElementById("gallery");
    const status = document.getElementById("gallery-status");

    if (!gallery) return;

    try {
        const response = await fetch("./gallery.json");

        if (!response.ok) {
            throw new Error(`Could not load gallery.json (${response.status})`);
        }

        const data = await response.json();

        let artworks = data.artworks || [];

        const isCategoryPage = document.body.classList.contains("category-page");

        if (isCategoryPage) {
            const params = new URLSearchParams(window.location.search);
            const category = params.get("category");

            const heading = document.getElementById("category-heading");

            if (!CATEGORIES.includes(category)) {
                if (heading) heading.textContent = "Category not found";
                status.textContent = "Please select a category from the menu.";
                return;
            }

            artworks = artworks.filter(
                artwork => artwork.category === category
            );

            if (heading) {
                heading.textContent = category;
            }
        } else {
            // Randomize the homepage every time it loads
            artworks = shuffle(artworks);
        }

        gallery.innerHTML = "";

        if (artworks.length === 0) {
            status.textContent = "No artwork found in this category yet.";
            return;
        }

        const fragment = document.createDocumentFragment();

        artworks.forEach(artwork => {
            fragment.appendChild(createArtwork(artwork));
        });

        gallery.appendChild(fragment);

        status.textContent = "";

    } catch (error) {
        console.error("Gallery loading error:", error);

        status.textContent =
            "Unable to load artwork. Try opening the site using Live Server.";
    }
}

// -------------------------
// NAVIGATION MENU
// -------------------------

function setupMenu() {
    const navigation = document.querySelector(".navigation");
    const toggle = document.querySelector(".menu-toggle");

    if (!navigation || !toggle) return;

    toggle.addEventListener("click", () => {
        const isOpen = navigation.classList.toggle("open");

        toggle.setAttribute("aria-expanded", String(isOpen));
    });

    document.addEventListener("click", event => {
        if (!navigation.contains(event.target)) {
            navigation.classList.remove("open");
            toggle.setAttribute("aria-expanded", "false");
        }
    });

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            navigation.classList.remove("open");
            toggle.setAttribute("aria-expanded", "false");
        }
    });
}

// -------------------------
// SCROLL ANIMATION FOR 10
// -------------------------

function setupLogoAnimation() {
    const logo = document.querySelector(".logo");

    if (!logo) return;

    function updateLogo() {
        const progress = Math.min(
            window.scrollY / (window.innerHeight * 1.2),
            1
        );

        const spread = window.innerWidth * 0.42 * progress;

        logo.style.setProperty("--spread", `${spread}px`);
    }

    window.addEventListener("scroll", updateLogo, { passive: true });
    window.addEventListener("resize", updateLogo);

    updateLogo();
}

// Start everything

setupMenu();
setupLogoAnimation();
loadGallery();
