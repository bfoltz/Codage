// =========================================================================
// 1. OUVERTURE AUTOMATIQUE D'UN PARCOURS VIA L'URL (#parcours1, #parcours2...)
// =========================================================================
function ouvrirRubriqueDepuisUrl() {
    const hash = window.location.hash;
    if (hash) {
        const cible = document.querySelector(hash);
        if (cible && cible.tagName.toLowerCase() === "details") {
            document
                .querySelectorAll("details.parcours-drawer")
                .forEach((d) => {
                    d.open = false;
                });
            cible.open = true;
            cible.scrollIntoView({ behavior: "smooth" });
        }
    }
}

window.addEventListener("DOMContentLoaded", ouvrirRubriqueDepuisUrl);
window.addEventListener("hashchange", ouvrirRubriqueDepuisUrl);

// =========================================================================
// 2. MOTEUR DE RECHERCHE INSTANTANÉ & NAVIGATION AU CLAVIER
// =========================================================================
const searchInput = document.getElementById("filtreCours");
const suggestionsListe = document.getElementById("suggestionsListe");
let indexSelection = -1;

function normaliserTexte(texte) {
    return texte
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "");
}

function mettreAJourSelection(liens) {
    liens.forEach((lien, idx) => {
        lien.classList.toggle("active", idx === indexSelection);
    });
    if (indexSelection >= 0 && liens[indexSelection]) {
        liens[indexSelection].scrollIntoView({ block: "nearest" });
    }
}

if (searchInput && suggestionsListe) {
    searchInput.addEventListener("input", function () {
        const terme = normaliserTexte(this.value.trim());
        suggestionsListe.innerHTML = "";
        indexSelection = -1;

        if (terme.length < 2) {
            suggestionsListe.style.display = "none";
            return;
        }

        const motsRecherches = terme.split(/\s+/);
        const resultats = catalogueRessources.filter((item) => {
            const texteComplet = normaliserTexte(
                item.titre + " " + item.parcours + " " + item.motsCles,
            );
            return motsRecherches.every((mot) => texteComplet.includes(mot));
        });

        if (resultats.length === 0) {
            suggestionsListe.innerHTML = `<li class="suggestion-vide">Aucune fiche trouvée pour « ${this.value} »</li>`;
        } else {
            resultats.forEach((res) => {
                const li = document.createElement("li");
                li.innerHTML = `
          <a href="${res.url}" class="suggestion-lien">
            <span class="suggestion-titre">${res.titre}</span>
            <span class="suggestion-parcours">${res.parcours}</span>
          </a>
        `;
                suggestionsListe.appendChild(li);
            });
        }

        suggestionsListe.style.display = "block";
    });

    searchInput.addEventListener("keydown", function (e) {
        const liens = suggestionsListe.querySelectorAll(".suggestion-lien");
        if (!liens.length || suggestionsListe.style.display === "none") return;

        if (e.key === "ArrowDown") {
            e.preventDefault();
            indexSelection = (indexSelection + 1) % liens.length;
            mettreAJourSelection(liens);
        } else if (e.key === "ArrowUp") {
            e.preventDefault();
            indexSelection = (indexSelection - 1 + liens.length) % liens.length;
            mettreAJourSelection(liens);
        } else if (e.key === "Enter" && indexSelection >= 0) {
            e.preventDefault();
            liens[indexSelection].click();
        } else if (e.key === "Escape") {
            suggestionsListe.style.display = "none";
        }
    });

    document.addEventListener("click", function (e) {
        if (!e.target.closest(".search-box")) {
            suggestionsListe.style.display = "none";
            searchInput.value = "";
            indexSelection = -1;
        }
    });
}

window.addEventListener("pageshow", function () {
    if (searchInput && suggestionsListe) {
        searchInput.value = "";
        suggestionsListe.style.display = "none";
        indexSelection = -1;
    }
});
