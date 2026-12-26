document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("filtreCours");
  const boutons = document.querySelectorAll("#filtresPublic .pill");
  const sections = document.querySelectorAll("main .section");
  const messageVide = document.getElementById("aucunResultat");

  let categorieActive = "tous";

  function filtrer() {
    const terme = input.value.toLowerCase().trim();
    let totalCartesVisibles = 0;

    sections.forEach((section) => {
      const catSection = section.dataset.categorie;
      const matchCategorie =
        categorieActive === "tous" || catSection === categorieActive;
      const cartes = section.querySelectorAll(".card");
      let cartesVisiblesDansSection = 0;

      cartes.forEach((carte) => {
        const texte = carte.textContent.toLowerCase();
        const tags = (carte.dataset.tags || "").toLowerCase();
        const matchTexte = texte.includes(terme) || tags.includes(terme);

        const afficher = matchCategorie && matchTexte;
        carte.style.display = afficher ? "flex" : "none";

        if (afficher) {
          cartesVisiblesDansSection++;
          totalCartesVisibles++;
        }
      });

      // Cache la rubrique entière si aucune de ses cartes n'est affichée
      section.style.display = cartesVisiblesDansSection > 0 ? "block" : "none";
    });

    messageVide.hidden = totalCartesVisibles > 0;
  }

  // Écoute de la saisie texte
  input.addEventListener("input", filtrer);

  // Écoute des boutons de parcours
  boutons.forEach((btn) => {
    btn.addEventListener("click", () => {
      boutons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      categorieActive = btn.dataset.filter;
      filtrer();
    });
  });
});
