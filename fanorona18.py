Claude

Voici l’IA minimax avec les 3 niveaux (Mora = facile, Antonony = normal, Sarotra = difficile). Chaque ligne est commentée. Le principe : l’ordinateur calcule tous ses tours possibles (chaînes de captures comprises), simule la réponse du joueur sur quelques coups, et choisit le tour qui lui donne le meilleur score. Les mouvements restent joués un par un avec la pause delai_ia, donc tu peux les suivre.
Étape 1 : nouvelles variables globales

Ajoute-les avec tes autres variables (près de delai_ia) :
python

niveau_ia = "normal"  # niveau choisi par le joueur : "facile", "normal" ou "difficile"
niveaux_profondeur = {"facile": 0, "normal": 2, "difficile": 3}  # nombre de tours que l'IA regarde à l'avance
file_ia = []  # pas du tour choisi par l'IA qu'il reste à jouer (un pas à la fois)

Étape 2 : copier et restaurer l’état du jeu

L’IA doit “essayer” des coups puis revenir en arrière. Ces deux fonctions servent de sauvegarde et de retour :
python

def copier_etat():  # photographie de la partie, utilisée pour les simulations
    return (  # renvoie un tuple avec tout ce qui change pendant un coup
        [ligne[:] for ligne in plateau],  # copie du plateau (ligne par ligne)
        tour,  # à qui est le tour
        pion_selectionne,  # pion en cours de mouvement
        positions_visitees[:],  # copie des cases déjà visitées pendant la chaîne
        derniere_direction,  # dernière direction utilisée
        choix_capture,  # choix de capture en attente
    )
def restaurer_etat(etat):  # remet la partie exactement comme sur la photographie
    global plateau, tour, pion_selectionne  # variables que l'on remet en place
    global positions_visitees, derniere_direction, choix_capture  # idem
    plateau = [ligne[:] for ligne in etat[0]]  # recopie le plateau (copie, pour que la photo reste intacte)
    tour = etat[1]  # remet le tour
    pion_selectionne = etat[2]  # remet le pion sélectionné
    positions_visitees = etat[3][:]  # recopie les cases visitées
    derniere_direction = etat[4]  # remet la dernière direction
    choix_capture = etat[5]  # remet le choix de capture

Étape 3 : simuler un tour complet
python

def appliquer_pas(depart, arriver, capture):  # joue UN pas sans toucher à l'historique (pour les simulations)
    global pion_selectionne, positions_visitees, derniere_direction  # variables modifiées
    direction = (arriver[0] - depart[0], arriver[1] - depart[1])  # direction du pas
    if capture:  # si ce pas capture des pions
        eliminer_pions(depart, arriver, direction, capture)  # déplace le pion et retire les pions adverses
        positions_visitees.append(arriver)  # retient la case d'arrivée (interdit d'y revenir)
        derniere_direction = direction  # retient la direction (interdit de la répéter)
        pion_selectionne = arriver  # le pion qui vient de capturer continue
        return "continuer" if lalana_fidina() else "fin"  # "continuer" s'il peut encore capturer
    deplacement_pions(depart, arriver)  # sinon simple déplacement sans capture
    return "fin"  # un déplacement simple termine toujours le tour


def explorer(sequence, resultats):  # cherche toutes les suites de pas possibles pour le pion en cours
    coups = lalana_fidina()  # cases d'arrivée autorisées pour le pion en cours
    for arriver, captures in list(coups.items()):  # pour chaque case d'arrivée
        options = captures if captures else [None]  # types de capture à essayer (None = pas de capture)
        for capture in options:  # pour chaque type de capture possible
            etat = copier_etat()  # sauvegarde avant d'essayer ce pas
            depart = pion_selectionne  # case de départ de ce pas
            statut = appliquer_pas(depart, arriver, capture)  # joue le pas pour de faux
            pas = (depart, arriver, capture)  # mémorise ce pas
            if statut == "continuer":  # si le pion peut encore capturer
                explorer(sequence + [pas], resultats)  # on explore la suite de la chaîne
            else:  # sinon le tour est fini
                resultats.append(sequence + [pas])  # on enregistre ce tour complet
            restaurer_etat(etat)  # on annule le pas pour essayer le suivant


def tous_les_tours():  # liste tous les tours complets possibles pour le joueur dont c'est le tour
    global pion_selectionne  # on modifie le pion sélectionné
    resultats = []  # liste des tours trouvés (chaque tour = liste de pas)
    etat = copier_etat()  # sauvegarde de la partie
    for depart in list(pions_selectionnables()):  # pour chaque pion jouable
        pion_selectionne = depart  # on prend ce pion
        explorer([], resultats)  # on explore tous ses tours possibles
        restaurer_etat(etat)  # on remet la partie en place
    resultats.sort(key=len, reverse=True)  # les chaînes les plus longues d'abord (rend l'IA plus rapide)
    return resultats  # renvoie tous les tours


def jouer_sequence(sequence):  # joue un tour complet pour de faux (simulation)
    global pion_selectionne  # on modifie le pion sélectionné
    for depart, arriver, capture in sequence:  # pour chaque pas du tour
        pion_selectionne = depart  # on prend le pion concerné
        appliquer_pas(depart, arriver, capture)  # on joue le pas
    return fin_tour()  # termine le tour : change de joueur et renvoie un éventuel gagnant

Étape 4 : minimax avec élagage alpha-bêta
python

def evaluer():  # note la position du point de vue de l'IA
    mes_pions = 0  # nombre de pions de l'IA
    pions_adverses = 0  # nombre de pions du joueur
    for ligne in plateau:  # parcourt les lignes
        for piece in ligne:  # parcourt les cases
            if piece == couleur_ia:  # pion de l'IA
                mes_pions += 1  # on le compte
            elif piece is not None:  # pion adverse
                pions_adverses += 1  # on le compte
    return mes_pions - pions_adverses  # plus c'est grand, mieux c'est pour l'IA


def minimax(profondeur, alpha, beta):  # note une position en regardant "profondeur" tours à l'avance
    gagnant = mandresy()  # regarde si quelqu'un a déjà gagné
    if gagnant == couleur_ia:  # l'IA a gagné
        return 1000 + profondeur  # très bon score (plus il est rapide, mieux c'est)
    if gagnant is not None:  # le joueur a gagné
        return -1000 - profondeur  # très mauvais score
    if profondeur == 0:  # on ne regarde pas plus loin
        return evaluer()  # on note la position
    sequences = tous_les_tours()  # tous les tours possibles pour celui dont c'est le tour
    if not sequences:  # personne ne peut jouer
        return evaluer()  # on note la position
    etat = copier_etat()  # sauvegarde avant les essais
    if tour == couleur_ia:  # tour de l'IA : elle cherche le MEILLEUR score
        meilleur = float("-inf")  # on part du pire score possible
        for sequence in sequences:  # essaie chaque tour
            jouer_sequence(sequence)  # joue le tour pour de faux
            valeur = minimax(profondeur - 1, alpha, beta)  # note ce que ça donne ensuite
            restaurer_etat(etat)  # annule le tour
            meilleur = max(meilleur, valeur)  # garde le meilleur score
            alpha = max(alpha, meilleur)  # met à jour la borne basse
            if beta <= alpha:  # le joueur n'autorisera jamais cette branche
                break  # on arrête d'explorer (élagage)
        return meilleur  # renvoie le meilleur score trouvé
    pire = float("inf")  # tour du joueur : il cherche le PIRE score pour l'IA
    for sequence in sequences:  # essaie chaque tour
        jouer_sequence(sequence)  # joue le tour pour de faux
        valeur = minimax(profondeur - 1, alpha, beta)  # note ce que ça donne ensuite
        restaurer_etat(etat)  # annule le tour
        pire = min(pire, valeur)  # garde le score le plus bas
        beta = min(beta, pire)  # met à jour la borne haute
        if beta <= alpha:  # l'IA ne choisira jamais cette branche
            break  # on arrête d'explorer (élagage)
    return pire  # renvoie le score le plus bas


def choisir_sequence_ia():  # choisit le tour de l'IA selon le niveau
    sequences = tous_les_tours()  # tous les tours possibles
    if not sequences:  # aucun coup possible
        return None  # rien à jouer
    if niveau_ia == "facile":  # niveau facile
        return random.choice(sequences)  # tour au hasard
    etat = copier_etat()  # sauvegarde de la partie
    meilleure_valeur = float("-inf")  # meilleur score trouvé jusqu'ici
    meilleures = []  # tours qui ont ce meilleur score
    for sequence in sequences:  # essaie chaque tour
        jouer_sequence(sequence)  # joue le tour pour de faux
        valeur = minimax(proofondeur_ia - 1, meilleure_valeur - 1, float("inf"))  # note la suite (bornes qui gardent les égalités exactes)
        restaurer_etat(etat)  # annule le tour
        if valeur > meilleure_valeur:  # nouveau meilleur score
            meilleure_valeur = valeur  # on le retient
            meilleures = [sequence]  # on repart avec ce seul tour
        elif valeur == meilleure_valeur:  # score égal au meilleur
            meilleures.append(sequence)  # on garde aussi ce tour
    return random.choice(meilleures)  # parmi les meilleurs, un au hasard (l'IA est moins prévisible)

Étape 5 : remplacer jouer_ia_aleatoire et les fonctions de planning

Supprime jouer_ia_aleatoire et remplace-la par jouer_ia :
python

def jouer_ia():  # joue UN pas du tour de l'ordinateur puis rend la main
    global pion_selectionne, ia_job, file_ia  # variables modifiées ici
    ia_job = None  # ce passage programmé est en train de s'exécuter
    if mode_jeu != "1player" or tour != couleur_ia:  # si ce n'est pas à l'ordinateur de jouer
        return  # on s'arrête
    if not file_ia:  # si l'ordinateur n'a pas encore choisi son tour
        if niveau_ia != "facile":  # les niveaux réfléchis prennent du temps
            canvas.create_text(canvas.winfo_width() / 2, 110, text="Mieritreritra...",
                               fill="#ffd400", font=("Georgia", 22, "bold"))  # petit message pendant le calcul
            root.update_idletasks()  # force l'affichage du message avant le calcul
        sequence = choisir_sequence_ia()  # choisit le tour complet (minimax ou hasard)
        if not sequence:  # aucun coup possible
            return  # on s'arrête
        file_ia = sequence[:]  # copie les pas à jouer dans la file
    depart, arriver, capture = file_ia.pop(0)  # prend le prochain pas à jouer
    pion_selectionne = depart  # sélectionne le pion qui va bouger
    resultat = mpilalao(arriver, capture)  # joue le pas pour de vrai
    dessin_plateau()  # redessine pour que tu voies ce mouvement
    if resultat == "continuer":  # si le pion enchaîne une autre capture
        planifier_ia(delai_ia)  # il rejoue après une pause
    elif resultat in ("blanc", "noir"):  # si quelqu'un a gagné
        file_ia = []  # plus rien à jouer
        afficher_fin(resultat)  # affiche la fenêtre de fin
    elif resultat == "igniore":  # sécurité : pas refusé par le jeu
        file_ia = []  # on abandonne ce tour pour ne pas bloquer

Remplace aussi planifier_ia et annuler_ia (la file doit être vidée seulement à l’annulation, pas à la planification) :
python

def planifier_ia(delai):  # programme le prochain pas de l'ordinateur
    global ia_job  # on modifie la variable globale
    if ia_job is not None:  # s'il y a déjà un pas programmé
        root.after_cancel(ia_job)  # on l'annule pour éviter les doublons
    ia_job = root.after(delai, jouer_ia)  # rappelle l'IA après "delai" ms


def annuler_ia():  # annule tout ce que l'ordinateur avait prévu
    global ia_job, file_ia  # on modifie ces variables globales
    if ia_job is not None:  # s'il y a un pas programmé
        root.after_cancel(ia_job)  # on l'annule
        ia_job = None  # plus rien n'est programmé
    file_ia = []  # on oublie les pas restants du tour

Étape 6 : l’écran de choix du niveau

Ajoute cette fonction (par exemple avant menu()) :
python

def choisir_niveau():  # écran de choix de la difficulté (mode 1 joueur)
    global canvas  # on remplace le canvas actuel
    for widget in root.winfo_children():  # parcourt les widgets actuels
        widget.destroy()  # les supprime
    canvas = tk.Canvas(root, highlightthickness=0, bg="#2b1a0e")  # nouveau canvas
    canvas.pack(fill="both", expand=True)  # il remplit la fenêtre

    def demarrer_solo(niveau):  # lance la partie avec le niveau choisi
        global mode_jeu, niveau_ia, proofondeur_ia  # variables modifiées
        mode_jeu = "1player"  # on joue contre l'ordinateur
        niveau_ia = niveau  # mémorise le niveau
        proofondeur_ia = niveaux_profondeur[niveau]  # profondeur de réflexion de l'IA
        lancer()  # démarre la partie

    def dessiner_niveaux(event=None):  # dessine l'écran (appelée à chaque redimensionnement)
        global image_fond  # l'image doit rester en global sinon Tkinter l'efface
        largeur = max(canvas.winfo_width(), 1)  # largeur du canvas
        hauteur = max(canvas.winfo_height(), 1)  # hauteur du canvas
        canvas.delete("all")  # efface l'ancien dessin
        ratio = max(largeur / image_fond_originale.width, hauteur / image_fond_originale.height)  # pour couvrir tout l'écran
        image = image_fond_originale.resize(
            (int(image_fond_originale.width * ratio), int(image_fond_originale.height * ratio)),
            Image.Resampling.LANCZOS,
        )  # redimensionne l'image du menu
        image_fond = ImageTk.PhotoImage(image)  # convertit pour Tkinter
        canvas.create_image(largeur / 2, hauteur / 2, image=image_fond)  # affiche le fond
        id_titre = canvas.create_text(largeur / 2, hauteur * 0.20, text="SAFIDIO NY FAHASAROTANA",
                                      font=("Georgia", 30, "bold"), fill="#f3e2b8")  # titre
        x1, y1, x2, y2 = canvas.bbox(id_titre)  # rectangle autour du titre
        id_plaque = rectangle_arrondi(x1 - 40, y1 - 10, x2 + 40, y2 + 10, 18,
                                      fill="#3b2415", outline="#c9a24a", width=3)  # plaque derrière le titre
        canvas.tag_lower(id_plaque, id_titre)  # la plaque passe derrière le texte
        dessiner_bouton("niv_facile", "MORA", largeur / 2, hauteur * 0.40,
                        lambda: demarrer_solo("facile"), 22)  # bouton facile
        dessiner_bouton("niv_normal", "ANTONONY", largeur / 2, hauteur * 0.52,
                        lambda: demarrer_solo("normal"), 22)  # bouton normal
        dessiner_bouton("niv_difficile", "SAROTRA", largeur / 2, hauteur * 0.64,
                        lambda: demarrer_solo("difficile"), 22)  # bouton difficile
        dessiner_bouton("niv_retour", "HIVOKA", largeur / 2, hauteur * 0.80, menu, 18)  # retour au menu

    canvas.bind("<Configure>", lambda event: canvas.after_idle(dessiner_niveaux))  # redessine si la fenêtre change
    canvas.after_idle(dessiner_niveaux)  # premier dessin

Étape 7 : brancher le bouton “PILALAO IRAY” du menu

Dans menu(), change cette ligne :
python

    canvas.tag_bind("boutton1", "<Button-1>", lambda event: demarrer_mode("1player"))  # AVANT : lançait directement la partie

par :
python

    canvas.tag_bind("boutton1", "<Button-1>", lambda event: choisir_niveau())  # NOUVEAU : ouvre d'abord le choix du niveau

Réglages et remarques

    Niveaux : dans niveaux_profondeur, facile joue au hasard, normal regarde 2 tours à l’avance, difficile en regarde 3.
    Si le niveau difficile est trop lent : mets "difficile": 2. Pendant que l’ordinateur réfléchit, la fenêtre peut se figer quelques secondes (le message “Mieritreritra...” s’affiche). Si ton PC est rapide, tu peux essayer 4.
    Traductions : j’ai écrit MORA / ANTONONY / SAROTRA et “SAFIDIO NY FAHASAROTANA” en malagasy. Corrige-les si tu préfères d’autres mots.
    Mode 2 joueurs : il n’est pas touché, il utilise toujours demarrer_mode("2players").

Si tu veux aller plus loin, je peux améliorer l’évaluation pour que l’IA soit plus forte sans être plus lente (par exemple valoriser le contrôle du centre ou les pions bien protégés).

je veux aussi mettre des point pour chaque jouerreur qui ellimine et et l'afficher ,,, le poins depent dont la facons qu'il tue ces adverssaire

Voici le système de points. Il compte les pions mangés, selon la façon de capturer, et affiche le score de chaque joueur pendant la partie et dans la fenêtre de fin.
Les règles de points (modifiables)

    Fanatona (approche) : 10 points par pion mangé.
    Fihemorana (retrait) : 15 points par pion mangé, car c’est plus difficile à placer.
    Bonus combo : +20 points si tu manges 3 pions ou plus en un seul pas.

Étape 1 : nouvelles variables globales

À ajouter avec tes autres variables (près de delai_ia) :
python

scores = {"blanc": 0, "noir": 0}  # points de chaque joueur
points_capture = {"approche": 10, "retrait": 15}  # points par pion mangé selon la façon de capturer
bonus_combo = 20  # bonus quand on mange 3 pions ou plus d'un coup
seuil_combo = 3  # nombre de pions à partir duquel le bonus est donné

Étape 2 : eliminer_pions compte les pions mangés

Seulement deux petits changements : un compteur, et un return.
python

def eliminer_pions(depart, arriver, direction, capture):  # AVANT
    deplacement_pions(depart, arriver)  # AVANT : déplace le pion
    nombre = 0  # NOUVEAU : compteur de pions mangés
    if capture == "approche":  # AVANT
        case = ajouter(arriver, direction)  # AVANT
        pas = direction  # AVANT
    else:  # AVANT
        pas = (-direction[0], -direction[1])  # AVANT
        case = ajouter(depart, pas)  # AVANT
    while dans_plateau(case) and pions(case) == adversaire(tour):  # AVANT
        colonne, ligne = case  # AVANT
        plateau[ligne][colonne] = None  # AVANT : retire le pion adverse
        nombre += 1  # NOUVEAU : un pion de plus mangé
        case = ajouter(case, pas)  # AVANT
    return nombre  # NOUVEAU : renvoie combien de pions ont été mangés

Étape 3 : la fonction qui donne les points

Ajoute-la juste avant mpilalao :
python

def gagner_points(nombre, capture):  # ajoute les points au joueur dont c'est le tour
    total = nombre * points_capture[capture]  # points de base : nombre de pions x valeur de la capture
    if nombre >= seuil_combo:  # si c'est un gros coup
        total += bonus_combo  # on ajoute le bonus combo
    scores[tour] += total  # on ajoute au score du joueur actuel (tour n'a pas encore changé)

Étape 4 : appeler gagner_points dans mpilalao

Dans le bloc if capture_list: :

Avant :
python

    if capture_list:
        eliminer_pions(depart, arriver, direction, capture or capture_list[0])
        positions_visitees.append(arriver)

Après :
python

    if capture_list:  # AVANT : si ce pas capture des pions
        type_capture = capture or capture_list[0]  # NOUVEAU : type de capture choisi (ou la seule option)
        nombre = eliminer_pions(depart, arriver, direction, type_capture)  # NOUVEAU : récupère le nombre de pions mangés
        gagner_points(nombre, type_capture)  # NOUVEAU : donne les points au joueur
        positions_visitees.append(arriver)  # AVANT

Les simulations de l’IA n’appellent pas mpilalao, donc elles ne modifient jamais les scores.
Étape 5 : sauvegarde et annulation (bouton APODY)

Pour que APODY retire aussi les points gagnés, il faut sauvegarder les scores.

Dans sauvegarder_etat, ajoute une ligne dans le dictionnaire :
python

        "choix_capture": choix_capture,  # AVANT
        "scores": dict(scores),  # NOUVEAU : copie des scores à ce moment
    }

Dans annuler_dernier, ajoute scores dans les globals et restaure-les :
python

    global derniere_direction, choix_capture, scores  # NOUVEAU : on ajoute scores

python

    choix_capture = dernier_etat["choix_capture"]  # AVANT
    scores = dernier_etat["scores"]  # NOUVEAU : remet les scores d'avant

Dans nouvelle_partie, ajoute scores dans les globals et remets-le à zéro :
python

    global derniere_direction, choix_capture, historique, scores  # NOUVEAU : on ajoute scores

python

    historique = []  # AVANT
    scores = {"blanc": 0, "noir": 0}  # NOUVEAU : remet les points à zéro

Étape 6 : afficher les scores sur le plateau

Ajoute cette fonction (par exemple avant dessin_plateau) :
python

def dessiner_score(couleur, x, y, ancre):  # dessine le score d'un joueur dans une plaque
    nom = "FOTSY" if couleur == "blanc" else "MAINTY"  # nom du joueur selon sa couleur
    id_texte = canvas.create_text(x, y, text=f"{nom} : {scores[couleur]} pts",
                                  anchor=ancre, font=("Georgia", 22, "bold"),
                                  fill="#f3e2b8")  # texte du score
    x1, y1, x2, y2 = canvas.bbox(id_texte)  # rectangle qui entoure le texte
    contour = "#ffd400" if couleur == tour else "#c9a24a"  # contour jaune pour le joueur dont c'est le tour
    id_plaque = rectangle_arrondi(x1 - 14, y1 - 6, x2 + 14, y2 + 6, 12,
                                  fill="#3b2415", outline=contour, width=2)  # plaque derrière le texte
    canvas.tag_lower(id_plaque, id_texte)  # la plaque passe derrière le texte

Dans dessin_plateau, juste après le canvas.create_text(...) qui affiche texte_tour, ajoute :
python

    dessiner_score("blanc", marge_x - 55, 50, "w")  # NOUVEAU : score des blancs en haut à gauche
    dessiner_score("noir", marge_x + plateau_largeur + 55, 50, "e")  # NOUVEAU : score des noirs en haut à droite

Étape 7 : scores dans la fenêtre de fin

Dans afficher_fin, ajoute ces lignes juste après le cv.create_text(...) qui affiche message :
python

    texte_score = f"Fotsy {scores['blanc']} pts   -   Mainty {scores['noir']} pts"  # NOUVEAU : résumé des scores finaux
    cv.create_text(larg / 2, haut * 0.68, text=texte_score, fill="#f3e2b8",
                   font=("Georgia", 14, "bold"), tags="texte")  # NOUVEAU : affiche les scores dans la fenêtre

Remarques

    Équilibrage : change points_capture, bonus_combo et seuil_combo pour ajuster. Par exemple, {"approche": 10, "retrait": 25} pousse à utiliser plus souvent le retrait.
    Qui gagne ? Pour l’instant, le gagnant reste celui qui mange tous les pions adverses. Les points sont un score de prestige. Je peux aussi te faire un mode où le gagnant est celui qui a le plus de points après un nombre de tours fixé.
    IA : l’IA ne regarde pas encore les points, seulement le nombre de pions. Je peux lui faire valoriser le retrait et les combos si tu veux.

ajoute un autre modes nommé ,,, combat avec poins ou il y aurras plusieur manche et les points compte a la fin et non le victoire et ’IA ne regarde pas encore les points, seulement le nombre de pions. Je peux lui faire valoriser le retrait et les combos  seullemnt sur cette partie Qui gagne ? Pour l’instant, le gagnant reste celui qui mange tous les pions adverses. Les points sont un score de prestige. Je peux aussi te faire un mode où le gagnant est celui qui a le plus de points après un nombre de tours fixé. dans cette partie on raattrapera des point et quand le s point son atteint on gagne
Mise en place de la logique de fin de partie

Voici le nouveau mode LALAO ISA (combat avec points). Le mode classique et les niveaux de l’IA ne changent pas.
Les règles du mode

    Les manches s’enchaînent : une manche se termine quand un joueur n’a plus de pions, mais les points sont conservés pour la manche suivante.
    Le gagnant n’est pas celui qui gagne la manche, c’est le premier qui atteint score_cible (300 points). Celui qui est en retard peut donc se rattraper dans les manches suivantes.
    Le premier à jouer alterne à chaque manche (blanc, noir, blanc...).
    L’IA, dans ce mode seulement, joue pour les points : elle valorise le retrait (15 pts) et les combos (+20).

Étape 1 : nouvelles variables globales
python

mode_points = False  # True = mode "combat avec points", False = mode classique
score_cible = 300  # points à atteindre pour gagner la partie (modifiable)
manche = 1  # numéro de la manche en cours

Étape 2 : l’écran de choix du mode (classique ou points)

Ajoute cette fonction avant menu() :
python

def choisir_type(mode):  # écran de choix entre partie classique et partie à points
    global canvas, mode_jeu  # on remplace le canvas et on retient le mode choisi
    mode_jeu = mode  # "1player" ou "2players" (choisi dans le menu)
    for widget in root.winfo_children():  # parcourt les widgets actuels
        widget.destroy()  # les supprime
    canvas = tk.Canvas(root, highlightthickness=0, bg="#2b1a0e")  # nouveau canvas
    canvas.pack(fill="both", expand=True)  # il remplit la fenêtre

    def demarrer(points):  # lance la partie avec le type choisi
        global mode_points  # variable modifiée
        mode_points = points  # True = mode points, False = classique
        if mode == "1player":  # si on joue contre l'ordinateur
            choisir_niveau()  # on choisit d'abord la difficulté
        else:  # sinon (2 joueurs)
            lancer()  # on démarre directement

    def dessiner_types(event=None):  # dessine l'écran (appelée à chaque redimensionnement)
        global image_fond  # l'image doit rester en global sinon Tkinter l'efface
        largeur = max(canvas.winfo_width(), 1)  # largeur du canvas
        hauteur = max(canvas.winfo_height(), 1)  # hauteur du canvas
        canvas.delete("all")  # efface l'ancien dessin
        ratio = max(largeur / image_fond_originale.width, hauteur / image_fond_originale.height)  # pour couvrir tout l'écran
        image = image_fond_originale.resize(
            (int(image_fond_originale.width * ratio), int(image_fond_originale.height * ratio)),
            Image.Resampling.LANCZOS,
        )  # redimensionne l'image du menu
        image_fond = ImageTk.PhotoImage(image)  # convertit pour Tkinter
        canvas.create_image(largeur / 2, hauteur / 2, image=image_fond)  # affiche le fond
        id_titre = canvas.create_text(largeur / 2, hauteur * 0.20, text="SAFIDIO NY LALAO",
                                      font=("Georgia", 30, "bold"), fill="#f3e2b8")  # titre
        x1, y1, x2, y2 = canvas.bbox(id_titre)  # rectangle autour du titre
        id_plaque = rectangle_arrondi(x1 - 40, y1 - 10, x2 + 40, y2 + 10, 18,
                                      fill="#3b2415", outline="#c9a24a", width=3)  # plaque derrière le titre
        canvas.tag_lower(id_plaque, id_titre)  # la plaque passe derrière le texte
        dessiner_bouton("type_classique", "LALAO KLASIKA", largeur / 2, hauteur * 0.42,
                        lambda: demarrer(False), 22)  # bouton partie classique
        dessiner_bouton("type_points", "LALAO ISA", largeur / 2, hauteur * 0.56,
                        lambda: demarrer(True), 22)  # bouton partie à points
        canvas.create_text(largeur / 2, hauteur * 0.65, text=f"Andiany maromaro - Tanjona : {score_cible} pts",
                           font=("Georgia", 14, "italic"), fill="#f3e2b8")  # petite explication du mode points
        dessiner_bouton("type_retour", "HIVOKA", largeur / 2, hauteur * 0.80, menu, 18)  # retour au menu

    canvas.bind("<Configure>", lambda event: canvas.after_idle(dessiner_types))  # redessine si la fenêtre change
    canvas.after_idle(dessiner_types)  # premier dessin

Étape 3 : brancher les deux boutons du menu

Dans menu(), remplace les deux lignes tag_bind des boutons 1 et 2 :

Avant :
python

    canvas.tag_bind("boutton1", "<Button-1>", lambda event: choisir_niveau())
    canvas.tag_bind("boutton2", "<Button-1>", lambda event: demarrer_mode("2players"))

Après :
python

    canvas.tag_bind("boutton1", "<Button-1>", lambda event: choisir_type("1player"))  # NOUVEAU : choix classique/points, puis niveau
    canvas.tag_bind("boutton2", "<Button-1>", lambda event: choisir_type("2players"))  # NOUVEAU : choix classique/points pour 2 joueurs

Étape 4 : fin de manche et nouvelle manche

Ajoute ces deux fonctions (par exemple avant retour_menu) :
python

def nouvelle_manche():  # recommence le plateau en gardant les points
    global manche, scores, tour  # variables modifiées
    sauvegarde_scores = dict(scores)  # on garde les points actuels
    numero = manche + 1  # numéro de la manche suivante
    nouvelle_partie()  # remet le plateau à zéro (remet aussi les scores et la manche à zéro)
    scores = sauvegarde_scores  # on remet les points gardés
    manche = numero  # on remet le bon numéro de manche
    tour = "blanc" if manche % 2 == 1 else "noir"  # le premier joueur change à chaque manche
    dessin_plateau()  # redessine le nouveau plateau
    if mode_jeu == "1player" and tour == couleur_ia:  # si l'ordinateur commence cette manche
        planifier_ia(delai_ia)  # il joue après une pause


def fin_de_partie(resultat):  # décide quoi faire quand un joueur n'a plus de pions ou atteint la cible
    if resultat == "objectif":  # un joueur a atteint le score cible
        afficher_fin(max(scores, key=scores.get))  # le joueur avec le plus de points gagne la partie
    elif mode_points:  # sinon, en mode points, c'est juste la fin d'une manche
        nom = "fotsy" if resultat == "blanc" else "mainty"  # nom du joueur qui a mangé tous les pions
        messagebox.showinfo(
            f"Tapitra ny andiany {manche}",
            f"Ny {nom} no namarana ny andiany.\n\n"
            f"Fotsy : {scores['blanc']} pts\nMainty : {scores['noir']} pts\n\n"
            f"Tanjona : {score_cible} pts",
        )  # affiche les points de chaque joueur
        nouvelle_manche()  # lance la manche suivante
    else:  # mode classique
        afficher_fin(resultat)  # fenêtre de victoire ou de défaite habituelle

Étape 5 : nouvelle_partie remet la manche à 1

Dans nouvelle_partie, ajoute manche dans les globals et remets-le à 1 :
python

    global derniere_direction, choix_capture, historique, scores, manche  # NOUVEAU : on ajoute manche

python

    scores = {"blanc": 0, "noir": 0}  # AVANT
    manche = 1  # NOUVEAU : on repart à la manche 1

Étape 6 : mpilalao détecte le score cible

Dans le bloc if capture_list:, juste après gagner_points(...) :

Avant :
python

        gagner_points(nombre, type_capture)
        positions_visitees.append(arriver)

Après :
python

        gagner_points(nombre, type_capture)  # AVANT : donne les points
        if mode_points and scores[tour] >= score_cible:  # NOUVEAU : si le joueur atteint le score cible
            pion_selectionne = None  # NOUVEAU : plus de pion sélectionné
            positions_visitees = []  # NOUVEAU : on oublie les cases visitées
            derniere_direction = None  # NOUVEAU : on oublie la direction
            return "objectif"  # NOUVEAU : signale que la partie est gagnée
        positions_visitees.append(arriver)  # AVANT

Étape 7 : appeler fin_de_partie à la place de afficher_fin

Dans clic_case :

Avant :
python

        if resultat in ("blanc", "noir"):
            dessin_plateau()
            afficher_fin(resultat)
            return

Après :
python

        if resultat in ("blanc", "noir", "objectif"):  # fin de manche OU score cible atteint
            dessin_plateau()  # dessine le dernier état du plateau
            fin_de_partie(resultat)  # NOUVEAU : décide entre fin de partie et nouvelle manche
            return  # on s'arrête ici

Dans jouer_ia :

Avant :
python

    elif resultat in ("blanc", "noir"):
        file_ia = []
        afficher_fin(resultat)

Après :
python

    elif resultat in ("blanc", "noir", "objectif"):  # fin de manche OU score cible atteint
        file_ia = []  # plus rien à jouer
        fin_de_partie(resultat)  # NOUVEAU : décide entre fin de partie et nouvelle manche

Étape 8 : l’IA joue pour les points (seulement dans ce mode)

Il faut d’abord que les simulations comptent aussi les points. Pour cela, on ajoute les scores à la sauvegarde/restauration.

copier_etat :
python

        choix_capture,  # AVANT
        dict(scores),  # NOUVEAU : copie des points
    )

restaurer_etat : ajoute scores dans les globals, puis :
python

    global positions_visitees, derniere_direction, choix_capture, scores  # NOUVEAU : on ajoute scores

python

    choix_capture = etat[5]  # AVANT
    scores = dict(etat[6])  # NOUVEAU : remet les points d'avant

appliquer_pas :

Avant :
python

        eliminer_pions(depart, arriver, direction, capture)

Après :
python

        nombre = eliminer_pions(depart, arriver, direction, capture)  # NOUVEAU : récupère le nombre de pions mangés
        gagner_points(nombre, capture)  # NOUVEAU : compte les points dans la simulation (restaurés ensuite)

Remplace evaluer :
python

def evaluer():  # note la position du point de vue de l'IA
    mes_pions = 0  # nombre de pions de l'IA
    pions_adverses = 0  # nombre de pions du joueur
    for ligne in plateau:  # parcourt les lignes
        for piece in ligne:  # parcourt les cases
            if piece == couleur_ia:  # pion de l'IA
                mes_pions += 1  # on le compte
            elif piece is not None:  # pion adverse
                pions_adverses += 1  # on le compte
    if mode_points:  # NOUVEAU : en mode points, l'IA joue pour les points
        ecart_points = scores[couleur_ia] - scores[adversaire(couleur_ia)]  # NOUVEAU : avance en points de l'IA
        return ecart_points + 3 * (mes_pions - pions_adverses)  # NOUVEAU : points d'abord, pions restants en petit bonus
    return mes_pions - pions_adverses  # mode classique : seulement les pions (comme avant)

Dans minimax, remplace le début :

Avant :
python

    gagnant = mandresy()
    if gagnant == couleur_ia:
        return 1000 + profondeur
    if gagnant is not None:
        return -1000 - profondeur

Après :
python

    gagnant = mandresy()  # regarde si quelqu'un n'a plus de pions
    if mode_points:  # NOUVEAU : règles du mode points
        if scores[couleur_ia] >= score_cible:  # NOUVEAU : l'IA atteint la cible
            return 1000 + profondeur  # NOUVEAU : excellent score (plus tôt = mieux)
        if scores[adversaire(couleur_ia)] >= score_cible:  # NOUVEAU : le joueur atteint la cible
            return -1000 - profondeur  # NOUVEAU : très mauvais score
        if gagnant is not None:  # NOUVEAU : fin de manche sans fin de partie
            return evaluer()  # NOUVEAU : on note simplement les points
    else:  # mode classique (comme avant)
        if gagnant == couleur_ia:  # l'IA a gagné
            return 1000 + profondeur  # très bon score
        if gagnant is not None:  # le joueur a gagné
            return -1000 - profondeur  # très mauvais score

Étape 9 : afficher la manche et la cible

Dans dessin_plateau, juste après les deux lignes dessiner_score(...) :
python

    if mode_points:  # NOUVEAU : seulement en mode points
        canvas.create_text(largeur / 2, 92, text=f"Andiany {manche}  -  Tanjona : {score_cible} pts",
                           fill="#f3e2b8", font=("Georgia", 15, "bold"))  # NOUVEAU : manche en cours et score à atteindre

Et dans jouer_ia, descends un peu le message “Mieritreritra...” pour qu’il ne chevauche pas ce texte (110 devient 125) :
python

        canvas.create_text(canvas.winfo_width() / 2, 125, text="Mieritreritra...",  # CHANGÉ : 110 devient 125

Réglages

    Durée du match : score_cible = 300 demande en général 2 manches ou plus (une manche complète vaut environ 180 à 250 points). Mets 150 pour des matchs plus courts, 500 pour plus longs.
    Équilibre : points_capture et bonus_combo règlent aussi le comportement de l’IA en mode points. Avec "retrait": 25, elle cherchera beaucoup plus les retraits.
    Mots malgaches : j’ai écrit “LALAO ISA”, “Andiany” (manche) et “SAFIDIO NY LALAO”. Corrige-les si tu connais de meilleurs termes.
    Bouton APODY : il annule les coups de la manche en cours, mais pas une manche déjà terminée.

mettre aussi un pettit ùmessage " ao tsara " qui s'affichhe " quand on fait plusieur combot et "sura sura "
Placing the combo message on the board

Voici les messages de combo. Comme je n’étais pas sûr de ce que tu voulais pour “sura sura”, j’ai fait deux niveaux :

    “Ao tsara !” apparaît quand tu manges 3 pions ou plus en un seul pas, ou que tu enchaînes 2 captures dans le même tour.
    “Sura sura !” apparaît pour un plus gros combo : 5 pions ou plus en un pas, ou 3 captures enchaînées dans le même tour.

Le message reste 1,3 seconde puis disparaît. Il marche aussi pour les combos de l’ordinateur.
Étape 1 : nouvelles variables globales
python

message_combo = ""  # texte du message de combo à afficher ("" = aucun message)
message_job = None  # mémorise la disparition programmée du message
duree_message = 1300  # durée d'affichage du message en millisecondes

Étape 2 : fonctions du message

Ajoute-les avant dessin_plateau :
python

def afficher_message_combo(texte):  # affiche un message de combo pendant un court instant
    global message_combo, message_job  # variables modifiées
    if message_job is not None:  # si un ancien message est encore programmé
        root.after_cancel(message_job)  # on annule sa disparition
    message_combo = texte  # retient le texte à afficher
    message_job = root.after(duree_message, effacer_message)  # programme la disparition du message


def effacer_message():  # fait disparaître le message de combo
    global message_combo, message_job  # variables modifiées
    message_combo = ""  # plus de texte à afficher
    message_job = None  # plus de disparition programmée
    try:  # le canvas peut avoir été détruit (retour au menu)
        canvas.delete("msg_combo")  # supprime le message de l'écran
    except tk.TclError:  # si le canvas n'existe plus
        pass  # on ignore l'erreur


def dessiner_message_combo(largeur, hauteur):  # dessine le message au centre du plateau
    if not message_combo:  # s'il n'y a pas de message
        return  # on ne dessine rien
    couleur = "#ff5252" if message_combo.startswith("Sura") else "#ffd400"  # rouge pour "Sura sura", jaune pour "Ao tsara"
    id_texte = canvas.create_text(largeur / 2, hauteur / 2, text=message_combo,
                                  font=("Georgia", 48, "bold"), fill=couleur,
                                  tags="msg_combo")  # texte du message
    x1, y1, x2, y2 = canvas.bbox(id_texte)  # rectangle qui entoure le texte
    id_plaque = rectangle_arrondi(x1 - 30, y1 - 10, x2 + 30, y2 + 10, 20,
                                  fill="#3b2415", outline=couleur, width=3,
                                  tags="msg_combo")  # plaque derrière le texte
    canvas.tag_lower(id_plaque, id_texte)  # la plaque passe derrière le texte

Étape 3 : l’afficher dans dessin_plateau

À la toute fin de dessin_plateau (après le dernier dessiner_bouton), ajoute :
python

    dessiner_message_combo(largeur, hauteur)  # NOUVEAU : dessine le message de combo par-dessus le plateau

Étape 4 : déclencher le message dans mpilalao

Dans le bloc if capture_list:, juste après positions_visitees.append(arriver) :

Avant :
python

        positions_visitees.append(arriver)
        derniere_direction = direction

Après :
python

        positions_visitees.append(arriver)  # AVANT : retient la case d'arrivée
        enchainement = len(positions_visitees)  # NOUVEAU : nombre de captures enchaînées dans ce tour
        if nombre >= 5 or enchainement >= 3:  # NOUVEAU : très gros combo
            afficher_message_combo("Sura sura !")  # NOUVEAU : message du gros combo
        elif nombre >= seuil_combo or enchainement >= 2:  # NOUVEAU : combo normal
            afficher_message_combo("Ao tsara !")  # NOUVEAU : message du combo
        derniere_direction = direction  # AVANT

Les simulations de l’IA n’appellent pas mpilalao, donc elles n’affichent jamais de message.
Étape 5 : nettoyer en retournant au menu

Dans menu(), ajoute une ligne avec les autres (annuler_ia() et arreter_musique()) :
python

    effacer_message()  # NOUVEAU : supprime un message de combo encore affiché

Pour changer les seuils, modifie nombre >= 5 et enchainement >= 3 (Sura sura) ou seuil_combo et enchainement >= 2 (Ao tsara). Si tu voulais plutôt que “sura sura” s’écrive autrement ou se déclenche dans un autre cas, dis-le-moi et je l’adapte.


Claude is AI and can make mistakes. Please double-check responses.
Claude finished the response
