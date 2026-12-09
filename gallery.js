//all art categories 
const CATEGORIES = [
    "digital",
    "mixed",
    "photoshop",
    "photographs",
    "tattoo",
    "traditional",
    "crafts"
];

//randomize artwork array using Fisher-Yates shuffle
function shuffle(array) {
    const result = [...array];

    for (let i = result.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));//gives random index

        [result[i], result[j]] = [result[j], result[i]]; //swapping array elems
    }

    return result;
}

//create html for one piece of artwork <div id="gallery" class="gallery"> is empty
function createArtwork(artwork) {
    const container = document.createElement("div");//DOM
    container.className = "artwork";//CSS class

    const image = document.createElement("img");

    image.src = artwork.src;
    image.alt = artwork.alt || artwork.caption; //for captions if i choose to add later
    image.loading = "lazy";
    image.decoding = "async";//lots of images

    const caption = document.createElement("p");
    caption.className = "artwork-caption";
    caption.textContent = artwork.caption || "";

    container.appendChild(image);

    if (artwork.caption) {
        container.appendChild(caption);
    }

    return container;
}

//loads artwork and displays on webpage 
async function loadGallery() {
    const gallery = document.getElementById("gallery"); //gets the html elem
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
        gallery.classList.toggle("homepage-gallery", !isCategoryPage);

        if (isCategoryPage) {
            const params = new URLSearchParams(window.location.search);

            const category = params.get("category");
            const tag = params.get("tag");

            const heading = document.getElementById("category-heading");

            if (category) {

                if (!CATEGORIES.includes(category)) {
                    if (heading) heading.textContent = "Category not found";
                    status.textContent = "Please select a category from the menu.";
                    return;
                }

                artworks = artworks.filter(
                    artwork => artwork.category === category
                );

                if (heading) heading.textContent = category;

            } else if (tag) {

                artworks = artworks.filter(
                    artwork => artwork.tags?.includes(tag)
                );

                if (heading) heading.textContent = tag;

            } else {

                if (heading) heading.textContent = "Category not found";
                status.textContent = "Please select a category from the menu.";
                return;

            }
        } else {
            //randomize homepage every time it loads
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
            "Unable to load artwork.";
    }
}

//all navigation 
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

//scroll func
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

setupMenu();
setupLogoAnimation();
loadGallery();
