var 	bouton_plus = document.getElementsByClassName('plus'), 
		bouton_moins = document.getElementsByClassName('moins'), 
		nb_chiffres=bouton_plus.length, 
		origine=0, //---- Position de départ de la bande : 9ème chiffre 
		ecart=3,/* Ecart de la bande entête des unites de mesure par rapport aux cases : 3 signifie qu'il y a 3 cellule à gauche de la dernière unité*/
		unite_choisie=0,/* Index de l'Unité de mesure choisie*/
		saut=50;
//---- Placement initial de la bande du Glisse nombre 
$(".glisse_mesure").css("left",saut*origine);
$(".mesures").css("left",saut*(origine+ecart));

//---- Position de départ 
courant=-origine;
//-----------------------------------------------
//---- Ajout des fonctions aux boutons 
//-----------------------------------------------
//---- Ajout de la fonction sur le bouton tirant la bande vers la droite
$(".gauche").click(function(){
	courant++;
	unite_choisie--;
	glisse(-courant*saut);
});

//---- Ajout de la fonction sur le bouton tirant la bande vers la gauche
$(".droite").click(function(){
	courant--;
	unite_choisie++;
	glisse(-courant*saut);
});

//----------------------------------------------------------------------------
//---- Fonctionnalités des boutons + et - sur les chiffres du glisse_mesure 
//----------------------------------------------------------------------------
//---- Bouton + 
for(var i=0;i<bouton_plus.length;i++){
	//---- Externalisation de l'ajout en raison d'un bug d'indexage 
	//---- Les fonctions ne seraient pas ajoutées au bon bouton 
	ajoute_fonction_plus(bouton_plus[i],i);
}
//---- Bouton - 
for(var j=0;j<bouton_moins.length;j++){
	//---- Externalisation de l'ajout en raison d'un bug d'indexage 
	//---- Les fonctions ne seraient pas ajoutées au bon bouton 
	ajoute_fonction_moins(bouton_moins[j],j);
}

//------------------------
//---- Boutons du menu 
//------------------------
//---- Retour à la position de départ du Glisse Nombre 
$(".recommencer").click(function(){
	courant=-origine; //---- Les unités redeviennent des unités 
	glisse(-courant*saut);
	unite_choisie=0;
});
//---- Effacement du Glisse Nombre 
$(".effacer").click(function(){
	$("input").each(function(){$(this).val("");});//---- On vide toutes les cases 
});
//---- Ouverture de la boite de dialogue 
$(".apropos").click(function(){
	$("#aide").dialog("open");
});
//----- Clic sur les cellules contenant les unités
//----- On place l'unité cliquée en position initiale
$(".mesures td").click(function(){
	//~ alert(courant);
	courant-=this.id-unite_choisie; //---- On décalle en fonction de la cellule cliquée
	unite_choisie=this.id;
	glisse(-courant*saut);
});
//---- Changemant des mesures
$("#choix_mesures").change(function(){
	var choix="#"+this.value;
	/* On cache toutes les entêtes */
	$(".type_mesure").css("display","none");
	/* on affiche celle sélectionnée */
	$(choix).css("display","inline");
});
//--------------------------------------
//---- Coulissement du Glisse nombre 
//--------------------------------------
//---- Fonction permettant de glisser le nombre vers la gauche ou la droite 
function glisse(decallage){
	//---- Décalle la bande du glisse_mesure 
	$(".mesures ").animate({left:decallage+ecart*saut},1000);
	$(".glisse_mesure ").animate({left:decallage},1000);
}    
//---- Ajout de la fonction d'incrémentation à tous les boutons + 
function ajoute_fonction_plus(bouton,no){
	//-----     No Modulo 1 car les chiffres sont par paquets de 1
	bouton.addEventListener('click', function(){increment(this.parentNode.getElementsByTagName('input')[no%1]);},false);
}
//---- Ajout de la fonction de décrémentation à tous les boutons -     
    function ajoute_fonction_moins(bouton,no){
	//-----     No Modulo 1 car les chiffres sont par paquets de 1
	bouton.addEventListener('click', function(){decrement(this.parentNode.getElementsByTagName('input')[no%1]);}, false);
}
//--------------------------------------------------------------------------------
//----- Fonctions permettant de modifier les chiffres du nombre
//--------------------------------------------------------------------------------
//---- Incrémentation du chiffre de la case     
function increment(selectedNode){
	//---- Fonction permettant d'augmenter le chiffre de la case 
	var chiffre=selectedNode.value;
	switch (chiffre){
		case "": //---- Si la case est vide
			selectedNode.value=0; //---- on passe à 0
			break;
		case "9": //---- Si elle contient 9
			selectedNode.value=""; //---- on revient à la casse vide
			break;
		default: //---- Sinon on ajoute 1 au chiffre de la case
			selectedNode.value++;
	}
}
//---- Décrémentation du chiffre de la case 	
function decrement(selectedNode){
	//---- Fonction permettant de diminuer le chiffre de la case 
	//---- Possibilité de revenir à une case vide 
	var chiffre=selectedNode.value;
	switch (chiffre){
		case "": //---- Si la case est vide
			selectedNode.value=9; //---- on passe à 9
			break;
	case "0": //---- Si le chiffre est 0
		selectedNode.value=""; //---- on passe à une case vide
		break;
	default:
		selectedNode.value--; //---- Sinon on enlève 1 au chiffre de la case
		}
}

//---------------------------------------
//----- Boite de dialogue "A propos"
//---------------------------------------
$("#aide").dialog({ 
	autoOpen: false, 
	show: { effect: 'fade', duration: 500 },
	hide: { effect: 'fade', duration: 250 },
	maxWidth:800,
        maxHeight: 500,
        width: '800',
        height: 'auto',
	position: { my: "left top", at: "right top", of: ".apropos" },
        closeText : "Fermer"
});