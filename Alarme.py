import tkinter as tk
from tkinter import ttk, messagebox  # Importation des widgets et dialogues Tkinter
import time  # Gestion du temps en temps réel
import datetime  # Manipulation des dates et heures
from functools import partial  # Utilisé pour passer des arguments aux callbacks
import threading  # Gestion des threads pour les sons asynchrones
import sys  # Vérification de la plateforme (Windows)
import winsound  # Bibliothèque pour les sons système (Windows uniquement)

# =========================================================================
# Configuration de la fenêtre principale avec Tkinter
# =========================================================================
fenetre = tk.Tk()  # Création de la fenêtre principale
fenetre.title("PROJET ALARME PYTHON")  # Définition du titre
fenetre.geometry("800x600")  # Dimensions initiales
fenetre.configure(bg="#121212")  # Fond sombre

# Configuration des styles globaux avec ttk.Style
style = ttk.Style()
style.theme_use('clam')  # Thème 'clam' pour une apparence moderne

# Personnalisation des couleurs et polices
style.configure("TButton", font=("Arial", 10), padding=6, background="#1e88e5", foreground="white")
style.map("TButton", background=[('active', '#1565c0')])  # Changement de couleur au survol

style.configure("TFrame", background="#121212")
style.configure("TNotebook", background="#121212", borderwidth=0)
style.configure("TNotebook.Tab", background="#1e1e1e", foreground="white", padding=[10, 5])
style.map("TNotebook.Tab", background=[("selected", "#0d47a1")], foreground=[("selected", "white")])

# =========================================================================
# Création des onglets avec ttk.Notebook
# =========================================================================
onglets = ttk.Notebook(fenetre)  # Conteneur pour les onglets

onglet_alarme = ttk.Frame(onglets, style="TFrame")  # Onglet Alarmes
onglet_horloge = ttk.Frame(onglets, style="TFrame")  # Onglet Horloge
onglet_chrono = ttk.Frame(onglets, style="TFrame")  # Onglet Chronomètre
onglet_minuterie = ttk.Frame(onglets, style="TFrame")  # Onglet Minuterie

onglets.add(onglet_alarme, text="Alarmes")
onglets.add(onglet_horloge, text="Horloge")
onglets.add(onglet_chrono, text="Chronomètre")
onglets.add(onglet_minuterie, text="Minuterie")

onglets.pack(expand=1, fill="both", padx=10, pady=10)  # Disposition avec expansion

# =========================================================================
# Onglet Horloge : Affichage de l'heure et de la date
# =========================================================================
def mettre_a_jour_heure():
    """Met à jour l'affichage de l'heure toutes les secondes.
    
    Utilise une boucle implicite via fenetre.after() pour une récurrence continue.
    """
    maintenant = time.strftime("%H:%M:%S")  # Formatage de l'heure
    label_heure.config(text=maintenant)
    fenetre.after(1000, mettre_a_jour_heure)  # Boucle temporelle

label_heure = tk.Label(onglet_horloge, font=("Helvetica", 48), fg="#2196F3", bg="#121212")
label_heure.pack(pady=100)

label_date = tk.Label(onglet_horloge, font=("Arial", 14), fg="#2196F3", bg="#121212")
label_date.pack()

def mettre_a_jour_date():
    """Met à jour l'affichage de la date une fois par jour.
    
    Utilise une boucle implicite via fenetre.after() avec un intervalle de 24h.
    """
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    mois = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", 
            "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
    
    maintenant = datetime.datetime.now()
    jour_semaine = jours_semaine[maintenant.weekday()]
    jour = maintenant.day
    mois_nom = mois[maintenant.month - 1]
    annee = maintenant.year
    
    date_format = f"{jour_semaine} {jour} {mois_nom} {annee}"
    label_date.config(text=date_format)
    fenetre.after(86400000, mettre_a_jour_date)  # Boucle sur 24h

mettre_a_jour_heure()
mettre_a_jour_date()

# =========================================================================
# Onglet Alarme : Gestion des alarmes personnalisables
# =========================================================================
alarmes = []  # Liste pour stocker les alarmes (utilisée avec dictionnaires)
fenetres_alarmes_actives = {}  # Dictionnaire pour suivre les fenêtres actives

frame_container = tk.Frame(onglet_alarme, padx=20, pady=10, bg="#1e1e1e")
frame_container.pack(fill="both", expand=True)

canvas = tk.Canvas(frame_container, highlightthickness=0, bg="#121212")
scrollbar = tk.Scrollbar(frame_container, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, padx=10, pady=10, bg="#121212")

scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set, bg="#121212")

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

btn_ajouter_alarme = tk.Button(onglet_alarme, text="➕ Ajouter une alarme", 
                              command=lambda: ouvrir_fenetre_alarme(),
                              font=("Arial", 14, "bold"), bg="#2196F3", fg="white",
                              padx=20, pady=10, bd=0, highlightthickness=0, activebackground="#1565c0")
btn_ajouter_alarme.pack(pady=(20, 5))

SONS_WINDOWS = {
    "Aucun": 0,
    "Bip système": winsound.MB_ICONASTERISK,
    "Alerte": winsound.MB_ICONEXCLAMATION,
    "Erreur critique": winsound.MB_ICONHAND,
    "Question": winsound.MB_ICONQUESTION,
    "Notification": winsound.MB_OK
}  # Dictionnaire des sons système Windows

def jouer_son_alarme(son_id):
    """Joue le son système correspondant à l'alarme.
    
    Args:
        son_id (str): Clé du dictionnaire SONS_WINDOWS
    """
    try:
        if sys.platform == "win32" and son_id in SONS_WINDOWS and SONS_WINDOWS[son_id] != 0:
            winsound.MessageBeep(SONS_WINDOWS[son_id])
        else:
            fenetre.bell()
    except Exception as e:
        print(f"Erreur de lecture du son : {e}")
        fenetre.bell()

def ouvrir_fenetre_alarme():
    """Ouvre une fenêtre modale pour configurer une alarme."""
    fenetre_alarme = tk.Toplevel(fenetre)
    fenetre_alarme.title("Ajouter une alarme")
    fenetre_alarme.geometry("450x450")
    fenetre_alarme.resizable(False, False)
    fenetre_alarme.grab_set()
    fenetre_alarme.configure(bg="#121212")
    
    heure_var = tk.StringVar(value="08:00")
    message_var = tk.StringVar(value="Message d'alarme")
    active_var = tk.BooleanVar(value=True)
    jours_vars = {"Dim": tk.BooleanVar(value=False), "Lun": tk.BooleanVar(value=False),
                  "Mar": tk.BooleanVar(value=False), "Mer": tk.BooleanVar(value=False),
                  "Jeu": tk.BooleanVar(value=False), "Ven": tk.BooleanVar(value=False),
                  "Sam": tk.BooleanVar(value=False)}  # Dictionnaire pour les jours
    son_var = tk.StringVar(value="Bip système")
    
    main_frame = tk.Frame(fenetre_alarme, padx=20, pady=20, bg="#121212")
    main_frame.pack(fill="both", expand=True)
    
    tk.Label(main_frame, text="Heure (HH:MM)", font=("Arial", 12), bg="#121212", fg="white").grid(row=0, column=0, sticky="w", pady=5)
    entry_heure = tk.Entry(main_frame, textvariable=heure_var, font=("Arial", 14), bg="#1e1e1e", fg="white", insertbackground="white")
    entry_heure.grid(row=0, column=1, sticky="ew", pady=5)
    
    tk.Label(main_frame, text="Message", font=("Arial", 12), bg="#121212", fg="white").grid(row=1, column=0, sticky="w", pady=5)
    entry_message = tk.Entry(main_frame, textvariable=message_var, font=("Arial", 14), bg="#1e1e1e", fg="white", insertbackground="white")
    entry_message.grid(row=1, column=1, sticky="ew", pady=5)
    
    tk.Label(main_frame, text="Jours de répétition", font=("Arial", 12), bg="#121212", fg="white").grid(row=2, column=0, sticky="w", pady=10)
    jours_frame = tk.Frame(main_frame, bg="#121212")
    jours_frame.grid(row=2, column=1, sticky="ew", pady=10)
    
    jours = ["Dim", "Lun", "Mar", "Mer", "Jeu", "Ven", "Sam"]
    for i, jour in enumerate(jours):  # Boucle pour créer les Checkbuttons
        cb = tk.Checkbutton(jours_frame, text=jour, variable=jours_vars[jour], anchor="w", width=5,
                           bg="#121212", fg="white", activebackground="#121212", activeforeground="white",
                           selectcolor="#0d47a1")
        cb.grid(row=i//4, column=i%4, sticky="w", padx=5, pady=2)
    
    tk.Checkbutton(main_frame, text="Activée", variable=active_var, font=("Arial", 12), bg="#121212",
                  fg="white", activebackground="#121212", activeforeground="white", selectcolor="#0d47a1").grid(row=3, column=0, columnspan=2, sticky="w", pady=10)
    
    tk.Label(main_frame, text="Son d'alarme", font=("Arial", 12), bg="#121212", fg="white").grid(row=4, column=0, sticky="w", pady=5)
    combo_son = ttk.Combobox(main_frame, textvariable=son_var, values=list(SONS_WINDOWS.keys()), state="readonly")
    combo_son.grid(row=4, column=1, sticky="ew", pady=5)
    
    btn_tester_son = tk.Button(main_frame, text="Tester le son", command=lambda: jouer_son_alarme(son_var.get()),
                              bg="#2196F3", fg="white")
    btn_tester_son.grid(row=5, column=1, sticky="w", pady=5)
    
    btn_frame = tk.Frame(main_frame, bg="#121212")
    btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
    
    tk.Button(btn_frame, text="Annuler", command=fenetre_alarme.destroy, bg="#424242", fg="white", width=10,
             activebackground="#616161").pack(side="right", padx=10)
    
    tk.Button(btn_frame, text="Enregistrer", command=lambda: sauvegarder_alarme(heure_var.get(), message_var.get(),
                                                                              {j: v.get() for j, v in jours_vars.items()},  # Dictionnaire des jours sélectionnés
                                                                              active_var.get(), son_var.get(), fenetre_alarme),
             bg="#1e88e5", fg="white", width=10, activebackground="#1565c0").pack(side="right", padx=10)

def sauvegarder_alarme(heure, message, jours, active, son, fenetre_alarme):
    """Sauvegarde une nouvelle alarme.
    
    Args:
        jours (dict): Dictionnaire des jours activés (clé: jour, valeur: bool)
    """
    try:
        datetime.datetime.strptime(heure, "%H:%M")
    except ValueError:
        messagebox.showerror("Heure invalide", "Veuillez utiliser le format HH:MM (ex: 14:30)")
        return
    
    alarme = {"heure": heure, "message": message, "jours": jours, "active": active, "son": son, "id": len(alarmes)}
    alarmes.append(alarme)
    creer_carte_alarme(alarme)
    fenetre_alarme.destroy()

def creer_carte_alarme(alarme):
    """Crée une carte visuelle pour une alarme.
    
    Args:
        alarme (dict): Dictionnaire contenant les détails de l'alarme
    """
    frame = tk.Frame(scrollable_frame, bd=2, relief="groove", padx=20, pady=15, bg="#1e1e1e")
    frame.pack(padx=10, pady=10, fill="x", expand=True)
    
    heure_label = tk.Label(frame, text=alarme["heure"], font=("Helvetica", 28, "bold"), bg="#1e1e1e", fg="#2196F3")
    heure_label.grid(row=0, column=0, sticky="w", padx=5)
    
    jours_frame = tk.Frame(frame, bg="#1e1e1e")
    jours_frame.grid(row=0, column=1, rowspan=2, padx=15)
    jours_text = ", ".join([j for j, active in alarme["jours"].items() if active]) or "Jamais"  # Boucle sur dictionnaire
    tk.Label(jours_frame, text=jours_text, font=("Arial", 10), bg="#1e1e1e", fg="#cfd8dc").pack(anchor="w")
    
    message_var = tk.StringVar(value=alarme["message"])
    message_entry = tk.Entry(frame, textvariable=message_var, font=("Arial", 12), width=30, state="readonly",
                           bg="#2702fa", fg="white", bd=0, highlightthickness=0)
    message_entry.grid(row=1, column=0, sticky="w", pady=5)
    
    tk.Label(frame, text=f"Son: {alarme.get('son', 'Bip système')}", font=("Arial", 9), bg="#1e1e1e", fg="#90a4ae").grid(row=1, column=1, sticky="w", padx=15)
    
    active_text = "Activée" if alarme["active"] else "Désactivée"
    active_color = "#4caf50" if alarme["active"] else "#f44336"
    tk.Label(frame, text=active_text, fg=active_color, bg="#1e1e1e", font=("Arial", 10)).grid(row=2, column=0, sticky="w")
    
    boutons_frame = tk.Frame(frame, bg="#1e1e1e")
    boutons_frame.grid(row=0, column=2, rowspan=3, padx=15)
    
    tk.Button(boutons_frame, text="Modifier", command=partial(editer_alarme, alarme["id"]),
             bg="#2196F3", fg="white", activebackground="#1565c0").pack(pady=4, fill="x")
    tk.Button(boutons_frame, text="Supprimer", command=partial(supprimer_alarme, frame, alarme["id"]),
             bg="#2196F3", fg="white", activebackground="#1565c0").pack(pady=4, fill="x")
    tk.Button(boutons_frame, text="Tester", command=lambda: jouer_son_alarme(alarme.get("son", "Bip système")),
             bg="#2196F3", fg="white", activebackground="#1565c0").pack(pady=4, fill="x")

def editer_alarme(alarme_id):
    """Ouvre une fenêtre pour modifier une alarme existante."""
    alarme = next((a for a in alarmes if a["id"] == alarme_id), None)
    if not alarme:
        return
    
    fenetre_alarme = tk.Toplevel(fenetre)
    fenetre_alarme.title("Modifier l'alarme")
    fenetre_alarme.geometry("450x450")
    fenetre_alarme.resizable(False, False)
    fenetre_alarme.grab_set()
    fenetre_alarme.configure(bg="#121212")
    
    heure_var = tk.StringVar(value=alarme["heure"])
    message_var = tk.StringVar(value=alarme["message"])
    active_var = tk.BooleanVar(value=alarme["active"])
    son_var = tk.StringVar(value=alarme.get("son", "Bip système"))
    jours_vars = {"Dim": tk.BooleanVar(value=alarme["jours"]["Dim"]), "Lun": tk.BooleanVar(value=alarme["jours"]["Lun"]),
                  "Mar": tk.BooleanVar(value=alarme["jours"]["Mar"]), "Mer": tk.BooleanVar(value=alarme["jours"]["Mer"]),
                  "Jeu": tk.BooleanVar(value=alarme["jours"]["Jeu"]), "Ven": tk.BooleanVar(value=alarme["jours"]["Ven"]),
                  "Sam": tk.BooleanVar(value=alarme["jours"]["Sam"])}
    
    main_frame = tk.Frame(fenetre_alarme, padx=20, pady=30, bg="#121212")
    main_frame.pack(fill="both", expand=True)
    
    tk.Label(main_frame, text="Heure (HH:MM)", font=("Arial", 12), bg="#121212", fg="white").grid(row=0, column=0, sticky="w", pady=5)
    entry_heure = tk.Entry(main_frame, textvariable=heure_var, font=("Arial", 14), bg="#1e1e1e", fg="white", insertbackground="white")
    entry_heure.grid(row=0, column=1, sticky="ew", pady=5)
    
    tk.Label(main_frame, text="Message", font=("Arial", 12), bg="#121212", fg="white").grid(row=1, column=0, sticky="w", pady=5)
    entry_message = tk.Entry(main_frame, textvariable=message_var, font=("Arial", 14), bg="#1e1e1e", fg="white", insertbackground="white")
    entry_message.grid(row=1, column=1, sticky="ew", pady=5)
    
    tk.Label(main_frame, text="Jours de répétition", font=("Arial", 12), bg="#121212", fg="white").grid(row=2, column=0, sticky="w", pady=5)
    jours_frame = tk.Frame(main_frame, bg="#121212")
    jours_frame.grid(row=2, column=1, sticky="ew", pady=5)
    
    jours = ["Dim", "Lun", "Mar", "Mer", "Jeu", "Ven", "Sam"]
    for i, jour in enumerate(jours):  # Boucle pour générer les Checkbuttons
        cb = tk.Checkbutton(jours_frame, text=jour, variable=jours_vars[jour], anchor="w", width=5,
                           bg="#121212", fg="white", activebackground="#121212", activeforeground="white",
                           selectcolor="#0d47a1")
        cb.grid(row=i//4, column=i%4, sticky="w", padx=5, pady=2)
    
    tk.Checkbutton(main_frame, text="Activée", variable=active_var, font=("Arial", 12), bg="#121212",
                  fg="white", activebackground="#121212", activeforeground="white", selectcolor="#0d47a1").grid(row=3, column=0, columnspan=2, sticky="w", pady=10)
    
    tk.Label(main_frame, text="Son d'alarme", font=("Arial", 12), bg="#121212", fg="white").grid(row=4, column=0, sticky="w", pady=5)
    combo_son = ttk.Combobox(main_frame, textvariable=son_var, values=list(SONS_WINDOWS.keys()), state="readonly")
    combo_son.grid(row=4, column=1, sticky="ew", pady=5)
    
    btn_tester_son = tk.Button(main_frame, text="Tester le son", command=lambda: jouer_son_alarme(son_var.get()),
                              bg="#2196F3", fg="white")
    btn_tester_son.grid(row=5, column=1, sticky="w", pady=5)
    
    btn_frame = tk.Frame(main_frame, bg="#121212")
    btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
    
    tk.Button(btn_frame, text="Annuler", command=fenetre_alarme.destroy, bg="#424242", fg="white", width=10,
             activebackground="#616161").pack(side="right", padx=10)
    
    tk.Button(btn_frame, text="Enregistrer", command=lambda: mettre_a_jour_alarme(alarme_id, heure_var.get(), message_var.get(),
                                                                                {j: v.get() for j, v in jours_vars.items()},  # Dictionnaire mis à jour
                                                                                active_var.get(), son_var.get(), fenetre_alarme),
             bg="#1e88e5", fg="white", width=10, activebackground="#1565c0").pack(side="right", padx=10)

def mettre_a_jour_alarme(alarme_id, heure, message, jours, active, son, fenetre_alarme):
    """Met à jour une alarme existante.
    
    Args:
        jours (dict): Nouveau dictionnaire des jours de répétition
    """
    try:
        datetime.datetime.strptime(heure, "%H:%M")
    except ValueError:
        messagebox.showerror("Heure invalide", "Veuillez utiliser le format HH:MM (ex: 14:30)")
        return
    
    for i, alarme in enumerate(alarmes):  # Boucle pour trouver l'alarme
        if alarme["id"] == alarme_id:
            alarmes[i] = {"heure": heure, "message": message, "jours": jours, "active": active, "son": son, "id": alarme_id}
            break
    
    for widget in scrollable_frame.winfo_children():  # Boucle pour nettoyer l'interface
        widget.destroy()
    for alarme in alarmes:  # Boucle pour reconstruire les cartes
        creer_carte_alarme(alarme)
    fenetre_alarme.destroy()

def supprimer_alarme(frame, alarme_id):
    """Supprime une alarme."""
    frame.destroy()
    alarmes[:] = [a for a in alarmes if a["id"] != alarme_id]  # Filtrage avec compréhension de liste

def afficher_fenetre_alarme(alarme):
    """Affiche une fenêtre d'alarme."""
    if alarme["id"] in fenetres_alarmes_actives:
        return
    
    fenetre_alarme = tk.Toplevel(fenetre)
    fenetres_alarmes_actives[alarme["id"]] = fenetre_alarme
    
    fenetre_alarme.title("Alarme !")
    fenetre_alarme.geometry("400x250")
    fenetre_alarme.resizable(False, False)
    fenetre_alarme.grab_set()
    fenetre_alarme.configure(bg="#121212")
    
    fenetre_alarme.update_idletasks()
    width = fenetre_alarme.winfo_width()
    height = fenetre_alarme.winfo_height()
    x = (fenetre_alarme.winfo_screenwidth() // 2) - (width // 2)
    y = (fenetre_alarme.winfo_screenheight() // 2) - (height // 2)
    fenetre_alarme.geometry(f"+{x}+{y}")
    
    threading.Thread(target=jouer_son_alarme, args=(alarme.get("son", "Bip système"),), daemon=True).start()
    
    message_frame = tk.Frame(fenetre_alarme, bg="#121212")
    message_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    tk.Label(message_frame, text="ALARME !", font=("Helvetica", 24, "bold"), fg="#FF5252", bg="#121212").pack(pady=10)
    tk.Label(message_frame, text=alarme["message"], font=("Arial", 14), fg="#0D31FC", bg="#121212", wraplength=350).pack(pady=10)
    
    btn_frame = tk.Frame(fenetre_alarme, bg="#121212")
    btn_frame.pack(pady=10, padx=20, fill="x")
    
    btn_arreter = tk.Button(btn_frame, text="Arrêter", command=lambda: arreter_alarme(fenetre_alarme, alarme["id"]),
                           bg="#f44336", fg="white", width=12, font=("Arial", 12, "bold"), activebackground="#d32f2f")
    btn_arreter.pack(side="left", padx=10, fill="x", expand=True)
    
    btn_reporter = tk.Button(btn_frame, text="Reporter (5 min)", command=lambda: reporter_alarme(fenetre_alarme, alarme),
                            bg="#2196F3", fg="white", width=15, font=("Arial", 12, "bold"), activebackground="#1565c0")
    btn_reporter.pack(side="right", padx=10, fill="x", expand=True)
    
    fenetre_alarme.focus_force()
    fenetre_alarme.protocol("WM_DELETE_WINDOW", lambda: arreter_alarme(fenetre_alarme, alarme["id"]))

def arreter_alarme(fenetre_alarme, alarme_id):
    """Arrête l'alarme."""
    if alarme_id in fenetres_alarmes_actives:
        del fenetres_alarmes_actives[alarme_id]
    fenetre_alarme.destroy()

def reporter_alarme(fenetre_alarme, alarme):
    """Reporte l'alarme de 5 minutes."""
    arreter_alarme(fenetre_alarme, alarme["id"])
    
    maintenant = datetime.datetime.now()
    nouvelle_heure = (maintenant + datetime.timedelta(minutes=5)).strftime("%H:%M")
    
    nouvelle_alarme = {"heure": nouvelle_heure, "message": alarme["message"], "jours": {},
                      "active": True, "son": alarme.get("son", "Bip système"), "id": len(alarmes)}
    alarmes.append(nouvelle_alarme)
    creer_carte_alarme(nouvelle_alarme)
    messagebox.showinfo("Alarme reportée", f"L'alarme a été reportée à {nouvelle_heure}")

def verifier_alarmes():
    """Vérifie périodiquement les alarmes.
    
    Utilise une boucle sur la liste des alarmes pour vérifier les déclenchements.
    """
    jours_fr = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    jour_actuel = jours_fr[datetime.datetime.now().weekday()]
    heure_actuelle = datetime.datetime.now().strftime("%H:%M")
    
    for alarme in alarmes:  # Boucle sur chaque alarme
        if alarme["id"] in fenetres_alarmes_actives:
            continue
        if alarme["active"] and alarme["heure"] == heure_actuelle:
            if not any(alarme["jours"].values()):  # Vérification du dictionnaire des jours
                afficher_fenetre_alarme(alarme)
            elif alarme["jours"].get(jour_actuel, False):
                afficher_fenetre_alarme(alarme)
    
    fenetre.after(60000, verifier_alarmes)  # Boucle temporelle

verifier_alarmes()

# =========================================================================
# Onglet Chronomètre : Mesure du temps avec tours
# =========================================================================
chrono_en_cours = False
temps_chrono = 0
temps_tours = []

def maj_affichage_chrono():
    """Met à jour l'affichage du chronomètre."""
    minutes = temps_chrono // 60
    secondes = temps_chrono % 60
    label_chrono.config(text=f"{minutes:02d}:{secondes:02d}")

def demarrer_chrono():
    """Démarre le chronomètre."""
    global chrono_en_cours
    chrono_en_cours = True
    mettre_a_jour_chrono()

def pause_chrono():
    """Met le chronomètre en pause."""
    global chrono_en_cours
    chrono_en_cours = False

def reinitialiser_chrono():
    """Réinitialise le chronomètre."""
    global chrono_en_cours, temps_chrono, temps_tours
    chrono_en_cours = False
    temps_chrono = 0
    temps_tours = []
    maj_affichage_chrono()
    for widget in tours_frame.winfo_children():  # Boucle pour nettoyer les widgets
        widget.destroy()

def tour_chrono():
    """Enregistre un temps de tour."""
    if chrono_en_cours:
        temps_tours.append(temps_chrono)
        afficher_tours()

def afficher_tours():
    """Affiche les temps des tours."""
    for widget in tours_frame.winfo_children():  # Boucle pour effacer les anciens tours
        widget.destroy()
    for i, tour in enumerate(temps_tours, 1):  # Boucle pour afficher chaque tour
        minutes = tour // 60
        secondes = tour % 60
        tk.Label(tours_frame, text=f"Tour {i}: {minutes:02d}:{secondes:02d}",
                font=("Arial", 10), bg="#121212", fg="#cfd8dc").pack(anchor="w", pady=2)

def mettre_a_jour_chrono():
    """Incrémente le chronomètre."""
    global temps_chrono
    if chrono_en_cours:
        temps_chrono += 1
        maj_affichage_chrono()
    fenetre.after(1000, mettre_a_jour_chrono)

label_chrono = tk.Label(onglet_chrono, text="00:00", font=("Helvetica", 48), fg="#2196F3", bg="#121212")
label_chrono.pack(pady=30)

btn_frame = tk.Frame(onglet_chrono, bg="#121212")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Démarrer", command=demarrer_chrono, bg="#2196F3", fg="white", width=10,
         activebackground="#1565c0").pack(side="left", padx=5)
tk.Button(btn_frame, text="Pause", command=pause_chrono, bg="#2196F3", fg="white", width=10,
         activebackground="#1565c0").pack(side="left", padx=5)
tk.Button(btn_frame, text="Tour", command=tour_chrono, bg="#2196F3", fg="white", width=10,
         activebackground="#1565c0").pack(side="left", padx=5)
tk.Button(btn_frame, text="Réinitialiser", command=reinitialiser_chrono, bg="#2196F3", fg="white", width=10,
         activebackground="#1565c0").pack(side="left", padx=5)

tours_frame = tk.Frame(onglet_chrono, bg="#121212")
tours_frame.pack(fill="x", padx=20, pady=10)

# =========================================================================
# Onglet Minuterie : Compte à rebours configurable
# =========================================================================
heures_minuterie = tk.IntVar(value=0)
minutes_minuterie = tk.IntVar(value=0)
secondes_minuterie = tk.IntVar(value=0)
minuterie_en_cours = False
temps_restant = 0

def maj_affichage_minuterie():
    """Affiche le temps restant."""
    heures = temps_restant // 3600
    reste = temps_restant % 3600
    minutes = reste // 60
    secondes = reste % 60
    label_minuterie.config(text=f"{heures:02d}:{minutes:02d}:{secondes:02d}")

def demarrer_minuterie():
    """Démarre la minuterie."""
    global temps_restant, minuterie_en_cours
    try:
        total_sec = (heures_minuterie.get() * 3600 + minutes_minuterie.get() * 60 + secondes_minuterie.get())
        if total_sec <= 0:
            messagebox.showwarning("Erreur", "Veuillez entrer un temps supérieur à zéro")
            return
        temps_restant = total_sec
        minuterie_en_cours = True
        mettre_a_jour_minuterie()
    except tk.TclError:
        messagebox.showerror("Erreur", "Veuillez entrer des nombres valides")

def reinitialiser_minuterie():
    """Réinitialise la minuterie."""
    global minuterie_en_cours, temps_restant
    minuterie_en_cours = False
    temps_restant = 0
    maj_affichage_minuterie()

def mettre_a_jour_minuterie():
    """Décrémente le temps restant."""
    global temps_restant, minuterie_en_cours
    if minuterie_en_cours and temps_restant > 0:
        temps_restant -= 1
        maj_affichage_minuterie()
        fenetre.after(1000, mettre_a_jour_minuterie)
    elif temps_restant == 0 and minuterie_en_cours:
        minuterie_en_cours = False
        threading.Thread(target=jouer_son_alarme, args=("Notification",), daemon=True).start()
        messagebox.showinfo("⏳ Minuterie", "Temps écoulé !")

config_frame = tk.Frame(onglet_minuterie, bg="#121212")
config_frame.pack(pady=20)

h_frame = tk.Frame(config_frame, bg="#121212")
h_frame.pack(side="left", padx=10)
tk.Label(h_frame, text="Heures", font=("Arial", 12), bg="#121212", fg="white").pack()
tk.Entry(h_frame, textvariable=heures_minuterie, width=3, font=("Arial", 14), justify="center",
        bg="#1e1e1e", fg="white", insertbackground="white").pack(pady=5)

min_frame = tk.Frame(config_frame, bg="#121212")
min_frame.pack(side="left", padx=10)
tk.Label(min_frame, text="Minutes", font=("Arial", 12), bg="#121212", fg="white").pack()
tk.Entry(min_frame, textvariable=minutes_minuterie, width=3, font=("Arial", 14), justify="center",
        bg="#1e1e1e", fg="white", insertbackground="white").pack(pady=5)

sec_frame = tk.Frame(config_frame, bg="#121212")
sec_frame.pack(side="left", padx=10)
tk.Label(sec_frame, text="Secondes", font=("Arial", 12), bg="#121212", fg="white").pack()
tk.Entry(sec_frame, textvariable=secondes_minuterie, width=3, font=("Arial", 14), justify="center",
        bg="#1e1e1e", fg="white", insertbackground="white").pack(pady=5)

label_minuterie = tk.Label(onglet_minuterie, text="00:00:00", font=("Helvetica", 48), fg="#2196F3", bg="#121212")
label_minuterie.pack(pady=20)

btn_frame = tk.Frame(onglet_minuterie, bg="#121212")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Démarrer", command=demarrer_minuterie, bg="#2196F3", fg="white", width=10,
         activebackground="#1565c0").pack(side="left", padx=10)
tk.Button(btn_frame, text="Réinitialiser", command=reinitialiser_minuterie, bg="#9E9E9E", fg="white", width=10,
         activebackground="#757575").pack(side="left", padx=10)

# =========================================================================
# Lancement de l'application
# =========================================================================
fenetre.mainloop()