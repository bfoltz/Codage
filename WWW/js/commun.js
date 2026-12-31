document.addEventListener("DOMContentLoaded", () => {
    // 1. Uniformisation du pied de page sur 100 % des pages + lien de contribution
    const footer = document.querySelector("footer");
    if (footer) {
        const prefixeRacine = window.location.pathname.includes("/html/")
            ? "../../"
            : "";
        footer.innerHTML = `<div class="container">
            Benoît Foltz • Ressources en Mathématiques, Didactique &amp; Numérique • 
            <a href="${prefixeRacine}proposer.html" style="color: var(--primary); font-weight: 600; text-decoration: none;">Proposer une ressource / Signaler une erreur</a>
        </div>`;
    }

    // 2. Centralisation des préfixes d'URL
    const basesURL = {
        free: "https://" + "benoit-foltz.pages-perso.free.fr",
        github: "https://" + "bfoltz.github.io",
    };

    document.querySelectorAll("[data-base]").forEach((el) => {
        const base = basesURL[el.dataset.base];
        if (base && el.dataset.path) {
            el.href = base + el.dataset.path;
        }
    });

    // 3. Ouverture automatique des liens externes et PDF dans un nouvel onglet
    document
        .querySelectorAll('a[href^="http"], a[href$=".pdf"]')
        .forEach((lien) => {
            lien.setAttribute("target", "_blank");
            lien.setAttribute("rel", "noopener noreferrer");
        });

    // 4. Uniformisation des pages intérieures (Titre + Bouton Retour)
    const chemin = window.location.pathname;
    if (chemin.includes("/html/")) {
        const h1 = document.querySelector("h1");
        if (h1) {
            document.title = `${h1.textContent.trim()} — Mathématiques & Numérique`;
        }

        // Ne modifie le bouton retour que s'il n'a pas déjà un lien explicite (ex: retour vers notions.html)
        const lienRetour = document.querySelector(".back-link");
        if (lienRetour && !lienRetour.getAttribute("href")) {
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
    // 5. Désactivation automatique des liens et accordéons en attente (.card-todo)
    document.querySelectorAll(".card-todo").forEach((el) => {
        el.addEventListener("click", (e) => e.preventDefault());
    });
});
