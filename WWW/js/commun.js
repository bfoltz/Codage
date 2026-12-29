document.addEventListener("DOMContentLoaded", () => {
    // 1. Uniformisation du pied de page sur 100 % des pages
    const footer = document.querySelector("footer");
    if (footer) {
        footer.innerHTML = `<div class="container">Benoît Foltz — Ressources en Mathématiques, Didactique &amp; Numérique</div>`;
    }

    // 2. Ouverture automatique des liens externes et PDF dans un nouvel onglet
    document
        .querySelectorAll('a[href^="http"], a[href$=".pdf"]')
        .forEach((lien) => {
            lien.setAttribute("target", "_blank");
            lien.setAttribute("rel", "noopener noreferrer");
        });

    // 3. Uniformisation des pages intérieures (Titre + Bouton Retour)
    const chemin = window.location.pathname;
    if (chemin.includes("/html/")) {
        const h1 = document.querySelector("h1");
        if (h1) {
            document.title = `${h1.textContent.trim()} — Mathématiques & Numérique`;
        }

        const lienRetour = document.querySelector(".back-link");
        if (lienRetour) {
            let ancreParcours = "";
            if (chemin.includes("parcours_1")) ancreParcours = "#parcours1";
            else if (chemin.includes("parcours_2"))
                ancreParcours = "#parcours2";
            else if (chemin.includes("parcours_3"))
                ancreParcours = "#parcours3";

            lienRetour.href = `../../index.html${ancreParcours}`;
            lienRetour.textContent = "← Retour à l'accueil";
        }
    }
});
