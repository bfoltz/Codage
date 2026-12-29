var 	bouton_plus = document.getElementsByClassName('plus'), 
		bouton_moins = document.getElementsByClassName('moins'), 
		nb_chiffres=bouton_plus.length, 
		origine=9; //---- Position de départ de la bande : 9ème chiffre 
		saut=50;
//---- Placement initial de la bande du Glisse nombre 
$(".glisse_nombre").css("left",saut*origine);

//---- Position de départ 
courant=-origine;
//-----------------------------------------------
//---- Ajout des fonctions aux boutons 
//-----------------------------------------------
//---- Ajout de la fonction Multiplier sur le bouton 
$(".multiplie").click(function(){
	courant++;
	glisse(-courant*saut);
});
//---- Ajout de la fonction Multiplier par 10 sur le bouton 
$(".fois_10").click(function(){
	courant+=1; //---- Les unités deviennent des dizaines 
	glisse(-courant*saut);
});
//---- Ajout de la fonction Multiplier par 100 sur le bouton 
$(".fois_100").click(function(){
	courant+=2; //---- Les unités deviennent des centaines 
	glisse(-courant*saut);
});
//---- Ajout de la fonction Multiplier par 1 000 sur le bouton 
$(".fois_1000").click(function(){
	courant+=3; //---- Les unités deviennent des milliers 
	glisse(-courant*saut);
});
//---- Ajout de la fonction Diviser sur le bouton 
$(".divise").click(function(){
	courant--;
	glisse(-courant*saut);
});
//---- Ajout de la fonction Diviser par 10 sur le bouton 
$(".divise_10 ").click(function(){
	courant-=1; //---- Les unités deviennent des dixièmes 
	glisse(-courant*saut);
});
//---- Ajout de la fonction Diviser par 100 sur le bouton 
$(".divise_100 ").click(function(){
	courant-=2; //---- Les unités deviennent des centièmes 
	glisse(-courant*saut);
});
//---- Ajout de la fonction Diviser par 1 000 sur le bouton 
$(".divise_1000 ").click(function(){
	courant-=3; //---- Les unités deviennent des millièmes 
	glisse(-courant*saut); 
});

//----------------------------------------------------------------------------
//---- Fonctionnalités des boutons + et - sur les chiffres du glisse_nombre 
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
});
//---- Effacement du Glisse Nombre 
$(".effacer").click(function(){
	$("input").each(function(){$(this).val("");});//---- On vide toutes les cases 
});
//---- Ouverture de la boite de dialogue 
$(".apropos").click(function(){
	$("#aide").dialog("open");
});
//--------------------------------------
//---- Coulissement du Glisse nombre 
//--------------------------------------
//---- Fonction permettant de glisser le nombre vers la gauche ou la droite 
function glisse(decallage){
	//---- Décalle la bande du glisse_nombre 
	$(".glisse_nombre ").animate({left:decallage},1000);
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