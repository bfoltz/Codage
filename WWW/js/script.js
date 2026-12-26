// On attend que la page soit complètement chargée
document.addEventListener('DOMContentLoaded', () => {
    
    const bouton = document.getElementById('monBouton');
    const zoneMessage = document.getElementById('message');
    let compteur = 0;

    bouton.addEventListener('click', () => {
        compteur++;
        zoneMessage.textContent = `Bravo ! Le JavaScript fonctionne (cliqué ${compteur} fois).`;
    });

});