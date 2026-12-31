<?php
header("Content-Type: text/html; charset=UTF-8");
$messageStatut = "";
$typeStatut = "";

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    if (!empty($_POST["website_check"])) {
        exit;
    }

    $objet       = trim(isset($_POST["objetDemande"]) ? $_POST["objetDemande"] : "");
    $titre       = trim(isset($_POST["titreRessource"]) ? $_POST["titreRessource"] : "");
    $categorie   = trim(isset($_POST["categorie"]) ? $_POST["categorie"] : "");
    $types       = (isset($_POST["types"]) && is_array($_POST["types"])) ? implode(", ", $_POST["types"]) : "Non précisé";
    $publicCible = trim(!empty($_POST["publicCible"]) ? $_POST["publicCible"] : "Non précisé");
    $description = trim(isset($_POST["description"]) ? $_POST["description"] : "");
    $lien        = trim(!empty($_POST["lienUrl"]) ? $_POST["lienUrl"] : "Aucun");
    $motsCles    = trim(!empty($_POST["motsCles"]) ? $_POST["motsCles"] : "Aucun");

    if ($titre !== "" && $description !== "") {
        $date = date("d/m/Y H:i");
        $entree = "=== [$date] $objet ===\n"
                . "Titre / Page : $titre\n"
                . "Parcours     : $categorie\n"
                . "Type(s)      : $types\n"
                . "Public       : $publicCible\n"
                . "URL          : $lien\n"
                . "Mots-clés    : $motsCles\n"
                . "Description  :\n$description\n"
                . "----------------------------------------\n\n";

        // Écriture sans LOCK_EX (compatible NFS Free)
        $fp = @fopen("contributions_recues.txt", "a");
        if ($fp) {
            fwrite($fp, $entree);
            fclose($fp);
        }

        // Envoi vers l'adresse Free
        $destinataireFree = "benoit.foltz" . "@" . "free.fr";
        $sujet = "=?UTF-8?B?" . base64_encode("[Site Maths] $objet : $titre") . "?=";
        $entetes = "From: $destinataireFree\r\n"
                 . "Reply-To: $destinataireFree\r\n"
                 . "MIME-Version: 1.0\r\n"
                 . "Content-Type: text/plain; charset=UTF-8\r\n";

        @mail($destinataireFree, $sujet, $entree, $entetes, "From: $destinataireFree");

        echo "<script>alert('Merci ! Votre message a bien \u00e9t\u00e9 enregistr\u00e9 et transmis.'); window.location.href = 'index.html';</script>";
        exit;
    } else {
        $messageStatut = "Veuillez remplir tous les champs obligatoires (*).";
        $typeStatut = "erreur";
    }
}
?>
<!doctype html>
<html lang="fr">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>
            Proposer une ressource — Espace de formation — Benoît Foltz
        </title>
        <meta
            name="description"
            content="Contribuez à l'espace de formation en proposant des ressources en mathématiques, didactique ou outils numériques pour le CRPE et l'école primaire."
        />
        <link
            rel="canonical"
            href="https://benoit-foltz.pages-perso.free.fr/proposer.php"
        />
        <link rel="icon" type="image/svg+xml" href="images/favicon.svg" />
        <link rel="stylesheet" href="style.css" />
        <style>
            .form-card {
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: var(--radius);
                padding: 2rem;
                max-width: 750px;
                margin: 0 auto;
            }
            .form-group {
                margin-bottom: 1.25rem;
            }
            .form-group label {
                display: block;
                font-weight: 700;
                margin-bottom: 0.4rem;
                color: var(--primary);
            }
            .form-group input,
            .form-group select,
            .form-group textarea {
                width: 100%;
                padding: 0.75rem 0.9rem;
                border: 1px solid var(--border);
                border-radius: 8px;
                font-family: inherit;
                font-size: 0.95rem;
                background: var(--bg);
            }
            .form-group input:focus,
            .form-group select:focus,
            .form-group textarea:focus {
                outline: none;
                border-color: var(--accent);
                box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.15);
            }
            .checkbox-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
                gap: 0.5rem;
            }
            .checkbox-item {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                font-size: 0.9rem;
            }
            .checkbox-item input {
                width: auto;
            }
            .btn-submit {
                background: var(--primary);
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 0.9rem 1.5rem;
                font-size: 1rem;
                font-weight: 700;
                cursor: pointer;
                transition: background-color 0.2s ease;
            }
            .btn-submit:hover {
                background: var(--accent);
            }
            .alert-box {
                padding: 1rem 1.25rem;
                border-radius: 8px;
                margin-bottom: 1.5rem;
                font-weight: 600;
            }
            .alert-succes {
                background-color: #ecfdf5;
                border: 1px solid #6ee7b7;
                color: #065f46;
            }
            .alert-erreur {
                background-color: #fef2f2;
                border: 1px solid #fca5a5;
                color: #991b1b;
            }
            .honeypot-field {
                display: none !important;
            }
        </style>
    </head>
    <body class="theme-didac">
        <header class="chapter-header">
            <div class="container">
                <a href="index.html" class="back-link">← Retour à l'accueil</a>
                <h1 class="chapter-title">
                    Proposer une ressource ou signaler une erreur
                </h1>
            </div>
        </header>

        <main class="container">
            <div class="form-card">
                <?php if ($messageStatut !== ""): ?>
                    <div class="alert-box <?php echo ($typeStatut === 'succes') ? 'alert-succes' : 'alert-erreur'; ?>">
                        <?php echo $messageStatut; ?>
                    </div>
                <?php endif; ?>

                <p style="margin-bottom: 1.5rem; color: var(--text-muted)">
                    Ce formulaire permet de soumettre une ressource pédagogique
                    (article, site, jeu, outil numérique...) ou de signaler un
                    lien cassé ou une coquille sur le site.
                </p>

                <form method="POST" action="proposer.php" id="formContribution">
                    <!-- Champ piège invisible anti-spam -->
                    <div class="honeypot-field" aria-hidden="true">
                        <label for="website_check">Ne pas remplir ce champ</label>
                        <input type="text" id="website_check" name="website_check" tabindex="-1" autocomplete="off" />
                    </div>

                    <div class="form-group">
                        <label for="objetDemande">Objet du message *</label>
                        <select id="objetDemande" name="objetDemande" required>
                            <option value="Proposition de ressource">
                                📄 Proposer une nouvelle ressource
                            </option>
                            <option value="Signalement d'erreur">
                                ⚠️ Signaler une erreur ou un lien cassé
                            </option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="titreRessource" id="labelTitre"
                            >Titre de la ressource *</label
                        >
                        <input
                            type="text"
                            id="titreRessource"
                            name="titreRessource"
                            placeholder="Ex. : Jeu de numération au CE1"
                            required
                        />
                    </div>

                    <div class="form-group">
                        <label for="categorie">Parcours concerné *</label>
                        <select id="categorie" name="categorie" required>
                            <option value="Parcours 1 - Préparation CRPE">
                                Parcours 1 • Se préparer au concours (CRPE)
                            </option>
                            <option value="Parcours 2 - Didactique & Classe">
                                Parcours 2 • Conduire sa classe (Élémentaire /
                                Maternelle)
                            </option>
                            <option value="Parcours 3 - Formation & Culture">
                                Parcours 3 • Continuer à se former (Culture &
                                Outils)
                            </option>
                        </select>
                    </div>

                    <div id="champsProposition">
                        <div class="form-group">
                            <label>Type de ressource (si applicable)</label>
                            <div class="checkbox-grid">
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Document / Article"
                                    />
                                    Document &amp; article</label
                                >
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Production pédagogique"
                                    />
                                    Production pédagogique</label
                                >
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Jeu pédagogique"
                                    />
                                    Jeu pédagogique</label
                                >
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Site Internet"
                                    />
                                    Site Internet</label
                                >
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Vidéo"
                                    />
                                    Vidéo</label
                                >
                                <label class="checkbox-item"
                                    ><input
                                        type="checkbox"
                                        name="types[]"
                                        value="Logiciel / Application"
                                    />
                                    Logiciel &amp; application</label
                                >
                            </div>
                        </div>

                        <div class="form-group">
                            <label for="publicCible"
                                >Cycle(s), niveau(x) et notion(s)</label
                            >
                            <input
                                type="text"
                                id="publicCible"
                                name="publicCible"
                                placeholder="Ex. : Cycle 2 (CP-CE1) — Numération décimale"
                            />
                        </div>
                    </div>

                    <div class="form-group">
                        <label for="description" id="labelDescription"
                            >Description et intérêt pédagogique *</label
                        >
                        <textarea
                            id="description"
                            name="description"
                            rows="5"
                            placeholder="Présentez brièvement le contenu, son auteur et son intérêt pour la classe..."
                            required
                        ></textarea>
                    </div>

                    <div class="form-group">
                        <label for="lienUrl" id="labelUrl"
                            >Lien Internet (URL)</label
                        >
                        <input
                            type="url"
                            id="lienUrl"
                            name="lienUrl"
                            placeholder="https://..."
                        />
                    </div>

                    <div class="form-group" id="groupeMotsCles">
                        <label for="motsCles">Mots-clés suggérés</label>
                        <input
                            type="text"
                            id="motsCles"
                            name="motsCles"
                            placeholder="Ex. : manipulation, dizaine, calcul mental, rituel"
                        />
                    </div>

                    <button type="submit" class="btn-submit">
                        Envoyer le message
                    </button>
                </form>
            </div>
        </main>

        <footer></footer>
        <script src="js/commun.js"></script>
        <script>
            const selectObjet = document.getElementById("objetDemande");
            const champsProposition = document.getElementById("champsProposition");
            const groupeMotsCles = document.getElementById("groupeMotsCles");
            const labelTitre = document.getElementById("labelTitre");
            const inputTitre = document.getElementById("titreRessource");
            const labelDescription = document.getElementById("labelDescription");
            const textareaDescription = document.getElementById("description");
            const labelUrl = document.getElementById("labelUrl");

            selectObjet.addEventListener("change", function () {
                const estSignalement = this.value === "Signalement d'erreur";
                champsProposition.style.display = estSignalement ? "none" : "block";
                groupeMotsCles.style.display = estSignalement ? "none" : "block";

                if (estSignalement) {
                    labelTitre.textContent = "Page ou ressource concernée *";
                    inputTitre.placeholder = "Ex. : Page Nombres et calculs / Fiche TD2";
                    labelDescription.textContent = "Détail de l'erreur ou du lien cassé *";
                    textareaDescription.placeholder = "Indiquez la coquille repérée ou le lien qui ne fonctionne pas...";
                    labelUrl.textContent = "Adresse de la page concernée (URL)";
                } else {
                    labelTitre.textContent = "Titre de la ressource *";
                    inputTitre.placeholder = "Ex. : Jeu de numération au CE1";
                    labelDescription.textContent = "Description et intérêt pédagogique *";
                    textareaDescription.placeholder = "Présentez brièvement le contenu, son auteur et son intérêt pour la classe...";
                    labelUrl.textContent = "Lien Internet (URL)";
                }
            });
        </script>
    </body>
</html>