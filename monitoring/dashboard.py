import sqlite3
import tkinter as tk

from tkinter import ttk, messagebox
from pathlib import Path


# ==========================================
# 1. CONFIGURATION
# ==========================================

# Dossier principal du projet ExamGuard
BASE_DIR = Path(__file__).resolve().parent.parent

# Chemin absolu vers la base de données
DATABASE_PATH = BASE_DIR / "database" / "examguard.db"

# Actualisation automatique toutes les 2 secondes
REFRESH_INTERVAL = 2000


# ==========================================
# 2. APPLICATION GRAPHIQUE
# ==========================================

class ExamGuardDashboard(tk.Tk):

    def __init__(self):
        super().__init__()

        # Configuration de la fenêtre principale
        self.title(
            "ExamGuard IoT - Surveillance des examens"
        )

        self.geometry("1250x750")
        self.minsize(1050, 650)
        self.configure(bg="#eef2f7")

        # Identifiant de l'actualisation automatique
        self.refresh_job = None

        # Création des composants graphiques
        self.create_styles()
        self.create_header()
        self.create_statistics()
        self.create_last_alert()
        self.create_history()
        self.create_footer()

        # Démarrage de l'actualisation
        self.refresh_data()

        # Gestion de la fermeture
        self.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

    # ======================================
    # 3. STYLES
    # ======================================

    def create_styles(self):

        style = ttk.Style(self)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        # Style du tableau
        style.configure(
            "Treeview",
            background="white",
            foreground="#1f2937",
            rowheight=30,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        # Style des en-têtes
        style.configure(
            "Treeview.Heading",
            background="#1f4e78",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        # Style des lignes sélectionnées
        style.map(
            "Treeview",
            background=[
                ("selected", "#2563eb")
            ],
            foreground=[
                ("selected", "white")
            ]
        )

    # ======================================
    # 4. EN-TÊTE
    # ======================================

    def create_header(self):

        header = tk.Frame(
            self,
            bg="#1f4e78",
            height=95
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        # Titre principal
        title = tk.Label(
            header,
            text="EXAMGUARD IoT",
            bg="#1f4e78",
            fg="white",
            font=("Segoe UI", 24, "bold")
        )

        title.pack(
            side="left",
            padx=25,
            pady=20
        )

        # Sous-titre
        subtitle = tk.Label(
            header,
            text="Surveillance intelligente des objets non autorisés",
            bg="#1f4e78",
            fg="#dbeafe",
            font=("Segoe UI", 11)
        )

        subtitle.pack(
            side="left",
            padx=10
        )

        # Indicateur d'état SQLite
        self.system_status_label = tk.Label(
            header,
            text="● INITIALISATION",
            bg="#1f4e78",
            fg="#facc15",
            font=("Segoe UI", 11, "bold")
        )

        self.system_status_label.pack(
            side="right",
            padx=25
        )

    # ======================================
    # 5. CARTES STATISTIQUES
    # ======================================

    def create_statistics(self):

        stats_frame = tk.Frame(
            self,
            bg="#eef2f7"
        )

        stats_frame.pack(
            fill="x",
            padx=20,
            pady=15
        )

        # Configuration des cinq colonnes
        for column in range(5):
            stats_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # Nombre total d'alertes
        self.total_value = self.create_card(
            stats_frame,
            0,
            "Total alertes",
            "0",
            "#2563eb"
        )

        # Nombre de téléphones
        self.phone_value = self.create_card(
            stats_frame,
            1,
            "Téléphones",
            "0",
            "#7c3aed"
        )

        # Nombre de livres
        self.book_value = self.create_card(
            stats_frame,
            2,
            "Livres",
            "0",
            "#ea580c"
        )

        # Nombre d'ordinateurs
        self.laptop_value = self.create_card(
            stats_frame,
            3,
            "Ordinateurs",
            "0",
            "#059669"
        )

        # Nombre de sacs
        self.backpack_value = self.create_card(
            stats_frame,
            4,
            "Sacs",
            "0",
            "#dc2626"
        )

    # ======================================
    # 6. CRÉATION D'UNE CARTE
    # ======================================

    def create_card(
        self,
        parent,
        column,
        title,
        value,
        color
    ):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#d1d5db",
            highlightthickness=1
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=6
        )

        # Barre colorée
        color_bar = tk.Frame(
            card,
            bg=color,
            width=7
        )

        color_bar.pack(
            side="left",
            fill="y"
        )

        content = tk.Frame(
            card,
            bg="white"
        )

        content.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        # Nom de la statistique
        title_label = tk.Label(
            content,
            text=title,
            bg="white",
            fg="#6b7280",
            font=("Segoe UI", 10)
        )

        title_label.pack(anchor="w")

        # Valeur numérique
        value_label = tk.Label(
            content,
            text=value,
            bg="white",
            fg=color,
            font=("Segoe UI", 21, "bold")
        )

        value_label.pack(
            anchor="w",
            pady=(4, 0)
        )

        return value_label

    # ======================================
    # 7. DERNIÈRE ALERTE
    # ======================================

    def create_last_alert(self):

        alert_frame = tk.LabelFrame(
            self,
            text="  Dernier objet non autorisé détecté  ",
            bg="white",
            fg="#b91c1c",
            font=("Segoe UI", 12, "bold"),
            padx=15,
            pady=10
        )

        alert_frame.pack(
            fill="x",
            padx=27,
            pady=(0, 15)
        )

        alert_frame.grid_columnconfigure(
            1,
            weight=1
        )

        labels = [
            "Objet :",
            "Confiance :",
            "Lieu :",
            "Date :"
        ]

        self.last_alert_values = []

        # Création des champs de la dernière alerte
        for row, label_text in enumerate(labels):

            label = tk.Label(
                alert_frame,
                text=label_text,
                bg="white",
                fg="#374151",
                font=("Segoe UI", 10, "bold")
            )

            label.grid(
                row=row,
                column=0,
                sticky="w",
                padx=(0, 15),
                pady=2
            )

            value = tk.Label(
                alert_frame,
                text="-",
                bg="white",
                fg="#111827",
                font=("Segoe UI", 10)
            )

            value.grid(
                row=row,
                column=1,
                sticky="w",
                pady=2
            )

            self.last_alert_values.append(value)

    # ======================================
    # 8. HISTORIQUE DES DÉTECTIONS
    # ======================================

    def create_history(self):

        history_frame = tk.LabelFrame(
            self,
            text="  Historique des alertes ExamGuard  ",
            bg="white",
            fg="#1f4e78",
            font=("Segoe UI", 12, "bold"),
            padx=10,
            pady=10
        )

        history_frame.pack(
            fill="both",
            expand=True,
            padx=27,
            pady=(0, 15)
        )

        # Colonnes du tableau
        columns = (
            "id",
            "object",
            "confidence",
            "location",
            "date"
        )

        self.history_table = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "object": "Objet détecté",
            "confidence": "Confiance",
            "location": "Lieu",
            "date": "Date et heure"
        }

        # Définition des en-têtes
        for column, heading in headings.items():
            self.history_table.heading(
                column,
                text=heading
            )

        widths = {
            "id": 60,
            "object": 200,
            "confidence": 130,
            "location": 200,
            "date": 280
        }

        # Définition des largeurs
        for column, width in widths.items():
            self.history_table.column(
                column,
                width=width,
                anchor="center"
            )

        # Barre de défilement verticale
        scrollbar = ttk.Scrollbar(
            history_frame,
            orient="vertical",
            command=self.history_table.yview
        )

        self.history_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.history_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

    # ======================================
    # 9. PIED DE PAGE
    # ======================================

    def create_footer(self):

        footer = tk.Frame(
            self,
            bg="#eef2f7"
        )

        footer.pack(
            fill="x",
            padx=27,
            pady=(0, 15)
        )

        # État de la base SQLite
        self.database_status = tk.Label(
            footer,
            text="Base SQLite : vérification...",
            bg="#eef2f7",
            fg="#6b7280",
            font=("Segoe UI", 9)
        )

        self.database_status.pack(
            side="left"
        )

        # Bouton de suppression
        delete_button = tk.Button(
            footer,
            text="Supprimer l'historique",
            command=self.delete_history,
            bg="#dc2626",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2"
        )

        delete_button.pack(
            side="right",
            padx=(10, 0)
        )

        # Bouton d'actualisation
        refresh_button = tk.Button(
            footer,
            text="Actualiser",
            command=self.refresh_data,
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2"
        )

        refresh_button.pack(side="right")

    # ======================================
    # 10. LECTURE DES STATISTIQUES SQLITE
    # ======================================

    def read_statistics(self, connection):
        """
        Calcule le nombre total d'alertes
        et le nombre de détections par catégorie.
        """

        cursor = connection.execute("""
            SELECT
                COUNT(*),

                SUM(
                    CASE
                        WHEN object_name = 'cell phone'
                        THEN 1
                        ELSE 0
                    END
                ),

                SUM(
                    CASE
                        WHEN object_name = 'book'
                        THEN 1
                        ELSE 0
                    END
                ),

                SUM(
                    CASE
                        WHEN object_name = 'laptop'
                        THEN 1
                        ELSE 0
                    END
                ),

                SUM(
                    CASE
                        WHEN object_name = 'backpack'
                        THEN 1
                        ELSE 0
                    END
                )

            FROM detections
        """)

        return cursor.fetchone()

    # ======================================
    # 11. LECTURE DE LA DERNIÈRE ALERTE
    # ======================================

    def read_last_detection(self, connection):
        """
        Récupère la dernière détection enregistrée.
        """

        cursor = connection.execute("""
            SELECT
                object_name,
                confidence,
                location,
                detected_at
            FROM detections
            ORDER BY id DESC
            LIMIT 1
        """)

        return cursor.fetchone()

    # ======================================
    # 12. LECTURE DE L'HISTORIQUE
    # ======================================

    def read_history(self, connection):
        """
        Récupère les 100 dernières alertes.
        """

        cursor = connection.execute("""
            SELECT
                id,
                object_name,
                confidence,
                location,
                detected_at
            FROM detections
            ORDER BY id DESC
            LIMIT 100
        """)

        return cursor.fetchall()

    # ======================================
    # 13. ACTUALISATION DES DONNÉES
    # ======================================

    def refresh_data(self):

        # Éviter plusieurs actualisations simultanées
        if self.refresh_job is not None:
            self.after_cancel(self.refresh_job)
            self.refresh_job = None

        # Vérifier l'existence de la base
        if not DATABASE_PATH.exists():

            self.database_status.config(
                text=f"Base introuvable : {DATABASE_PATH}",
                fg="#dc2626"
            )

            self.system_status_label.config(
                text="● BASE INDISPONIBLE",
                fg="#f87171"
            )

            self.refresh_job = self.after(
                REFRESH_INTERVAL,
                self.refresh_data
            )

            return

        try:

            # Connexion à SQLite
            with sqlite3.connect(
                DATABASE_PATH
            ) as connection:

                statistics = self.read_statistics(
                    connection
                )

                last_detection = self.read_last_detection(
                    connection
                )

                history = self.read_history(
                    connection
                )

            # Extraction des statistiques
            total = statistics[0] or 0
            phones = statistics[1] or 0
            books = statistics[2] or 0
            laptops = statistics[3] or 0
            backpacks = statistics[4] or 0

            # Actualisation des compteurs
            self.total_value.config(
                text=str(total)
            )

            self.phone_value.config(
                text=str(phones)
            )

            self.book_value.config(
                text=str(books)
            )

            self.laptop_value.config(
                text=str(laptops)
            )

            self.backpack_value.config(
                text=str(backpacks)
            )

            # Affichage de la dernière alerte
            if last_detection:

                self.last_alert_values[0].config(
                    text=last_detection[0]
                )

                self.last_alert_values[1].config(
                    text=(
                        f"{last_detection[1]:.2f} "
                        f"({last_detection[1] * 100:.0f} %)"
                    )
                )

                self.last_alert_values[2].config(
                    text=last_detection[2]
                )

                self.last_alert_values[3].config(
                    text=last_detection[3]
                )

            else:

                # Réinitialisation si aucune alerte
                for label in self.last_alert_values:
                    label.config(text="-")

            # Effacer les anciennes lignes
            for item in self.history_table.get_children():
                self.history_table.delete(item)

            # Afficher les nouvelles lignes
            for row in history:

                confidence_percentage = (
                    f"{row[2] * 100:.0f} %"
                )

                self.history_table.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        confidence_percentage,
                        row[3],
                        row[4]
                    )
                )

            # Mise à jour du statut SQLite
            self.database_status.config(
                text=(
                    f"Base ExamGuard connectée | "
                    f"{total} alerte(s) | "
                    f"Actualisation : "
                    f"{REFRESH_INTERVAL // 1000} s"
                ),
                fg="#059669"
            )

            self.system_status_label.config(
                text="● BASE CONNECTÉE",
                fg="#4ade80"
            )

        except sqlite3.Error as error:

            # Afficher l'erreur dans le terminal VS Code
            print("ERREUR SQLITE :", error)

            self.database_status.config(
                text=f"Erreur SQLite : {error}",
                fg="#dc2626"
            )

            self.system_status_label.config(
                text="● ERREUR SQLITE",
                fg="#f87171"
            )

        # Programmer la prochaine actualisation
        self.refresh_job = self.after(
            REFRESH_INTERVAL,
            self.refresh_data
        )

    # ======================================
    # 14. SUPPRESSION DE L'HISTORIQUE
    # ======================================

    def delete_history(self):

        # Vérifier que la base existe
        if not DATABASE_PATH.exists():

            messagebox.showerror(
                "ExamGuard IoT",
                "Base de données introuvable."
            )

            return

        # Demander confirmation
        confirmation = messagebox.askyesno(
            "Confirmation",
            "Voulez-vous supprimer toutes les alertes ExamGuard ?"
        )

        if not confirmation:
            return

        try:

            # Suppression des enregistrements
            with sqlite3.connect(
                DATABASE_PATH
            ) as connection:

                connection.execute(
                    "DELETE FROM detections"
                )

                connection.commit()

            # Actualisation de l'interface
            self.refresh_data()

            messagebox.showinfo(
                "ExamGuard IoT",
                "Historique supprimé avec succès."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Erreur SQLite",
                str(error)
            )

    # ======================================
    # 15. FERMETURE DE L'APPLICATION
    # ======================================

    def on_close(self):

        # Annuler l'actualisation automatique
        if self.refresh_job is not None:
            self.after_cancel(self.refresh_job)
            self.refresh_job = None

        # Fermer l'interface
        self.destroy()


# ==========================================
# 16. DÉMARRAGE DU DASHBOARD
# ==========================================

if __name__ == "__main__":

    print("Démarrage du dashboard ExamGuard...")
    print("Chemin SQLite :", DATABASE_PATH)
    print("Base trouvée :", DATABASE_PATH.exists())

    app = ExamGuardDashboard()

    app.mainloop()