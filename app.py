import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

# Configuration de l'application
app = Flask(__name__)

# Configurer la base de données
db = SQL("sqlite:///ensias.db")

# Configurer la session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

@app.after_request
def after_request(response):
    """Pas de cache pour éviter les bugs d'affichage"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response

def login_required(f):
    """Décorateur de sécurité"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

# --- ROUTES ---

@app.route("/")
def index():

    # 1. On récupère tout le menu
    menu_items = db.execute("SELECT * FROM menu")

    # 2. On prépare le dictionnaire
    menu_by_category = {}

    # 3. L'ordre PROPRE des catégories
   # 3. L'ordre PROPRE des catégories
    desired_order = [
        'Fast Food',
        'Plats & Tradition',
        'Petit-Déj & Snacks',
        'Boissons & Cafétéria'
    ]

    # Initialiser les clés
    for category in desired_order:
        menu_by_category[category] = []

    # Remplir le dictionnaire en itérant sur la liste brute
    for item in menu_items:
        cat = item["category"]
        if cat in menu_by_category:
            menu_by_category[cat].append(item)
        elif cat not in menu_by_category:
            # Sécurité pour les catégories non prévues dans desired_order
            menu_by_category[cat] = []
            menu_by_category[cat].append(item)

    return render_template("index.html", menu=menu_by_category)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Connexion par Code Apogée et Mot de passe"""
    session.clear()
    if request.method == "POST":
        apogee_identifier = request.form.get("apogee_identifier") # Nouveau nom de champ
        password = request.form.get("password")

        if not apogee_identifier or not password:
            return "Veuillez entrer l'identifiant et le mot de passe", 403

        # Recherche l'utilisateur UNIQUEMENT par Code Apogée (ou l'identifiant STAFF)
        rows = db.execute("SELECT * FROM users WHERE apogee_code = ?", apogee_identifier)

        # Vérification des conditions de connexion
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return "Identifiant ou mot de passe invalide", 403

        session["user_id"] = rows[0]["id"]
        session["role"] = rows[0]["role"]
        return redirect("/")
    else:
        return render_template("login.html")

@app.route("/logout")
def logout():
    """Déconnecter"""
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Inscription avec Nom/Prénom et Code Apogée"""
    if request.method == "POST":
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        role = request.form.get("role")
        secret_code = request.form.get("secret_code")
        apogee = request.form.get("apogee")

        # --- Vérifications de base ---
        if not first_name or not last_name or not password or not confirmation:
            return "Remplir tous les champs (Nom et Prénom)", 400
        if password != confirmation:
            return "Mots de passe différents", 400

        # --- LOGIQUE RÔLE & APOGÉE ---
        if role == "admin":
            if secret_code != "ENSIAS2025":
                return "Code Secret Incorrect !", 403
            apogee_code_final = "STAFF"
        else:
            role = "student"
            if not apogee:
                return "Code Apogée obligatoire pour les étudiants !", 400
            apogee_code_final = apogee

        try:
            hash_password = generate_password_hash(password)
            full_name = f"{first_name} {last_name}"

            # Insertion dans la DB (on enregistre tous les nouveaux champs)
            new_user_id = db.execute("INSERT INTO users (first_name, last_name, username, hash, role, apogee_code) VALUES (?, ?, ?, ?, ?, ?)",
                                     first_name, last_name, full_name, hash_password, role, apogee_code_final)

        except Exception as e:
            # Gère l'erreur d'unicité (Apogée ou Nom Complet déjà pris)
            return "Ce Code Apogée ou Nom Complet est déjà enregistré.", 400

        session["user_id"] = new_user_id
        session["role"] = role

        if role == "admin":
            flash("Bienvenue Chef ! La cuisine est à vous. 👨‍🍳")
            return redirect("/dashboard")
        flash("Compte créé ! Commandez votre premier repas. 🍔")
        return redirect("/")
    else:
        return render_template("register.html")


@app.route("/order", methods=["POST"])
@login_required
def order():
    """Ajoute un élément au panier temporaire (SESSION)"""
    item_id = request.form.get("item_id")

    # Si le panier n'existe pas dans la session, le créer
    if "cart" not in session:
        session["cart"] = []

    # Ajouter l'ID du plat au panier
    session["cart"].append(item_id)

    # Feedback et maintien sur la page du menu
    flash("Article ajouté au panier ! Continuez vos achats. 🛒")
    return redirect("/")

@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    """Valide le panier temporaire et insère les commandes en base"""

    # Assurez-vous qu'il y a quelque chose dans le panier
    if "cart" not in session or not session["cart"]:
        flash("Votre panier est vide.", "warning")
        return redirect("/") # Redirige vers le menu si le panier est vide

    user_id = session["user_id"]

    # Boucle sur les IDs de plats stockés dans la session
    for item_id in session["cart"]:
        try:
            # Insérer la commande en base pour chaque article
            db.execute("INSERT INTO orders (user_id, item_id) VALUES (?, ?)",
                       user_id, item_id)
        except Exception as e:
            # Gérer les erreurs (si l'item_id n'est plus valide, par exemple)
            print(f"Erreur d'insertion de commande : {e}")

    # Vider le panier après la validation réussie
    session["cart"] = []

    # Rediriger vers le tableau de bord pour voir les commandes
    flash("Commande validée et envoyée en cuisine ! 👨‍🍳")
    return redirect("/dashboard")

@app.route("/cart")
@login_required
def cart():
    """Affiche le contenu du panier avant validation."""

    cart_item_ids = session.get("cart", [])

    if not cart_item_ids:
        return render_template("cart.html", cart_items=[], total_price=0.0)

    # Récupérer les détails des plats depuis la DB
    # Note : Utiliser une requête IN pour éviter les boucles multiples
    placeholders = ",".join(["?"] * len(cart_item_ids))

    # Note: On utilise des requêtes simples pour la démo, mais il faudrait grouper les ID pour le prix réel
    # Pour la simplicité, on prend tous les items un par un:

    # On récupère tous les détails des plats du panier
    menu_details = db.execute(f"SELECT id, name, price FROM menu WHERE id IN ({placeholders})", *cart_item_ids)

    # Calculer le prix total
    total_price = sum(item["price"] for item in menu_details)

    return render_template("cart.html", cart_items=menu_details, total_price=total_price)

@app.route("/remove_item", methods=["POST"])
@login_required
def remove_item():
    """Retire un élément du panier temporaire (SESSION)."""

    item_id_to_remove = request.form.get("item_id")

    if "cart" not in session or not session["cart"]:
        flash("Erreur : Le panier est déjà vide.", "danger")
        return redirect("/cart")

    try:
        # On utilise remove() qui retire la PREMIÈRE occurrence de l'élément dans la liste
        # C'est important car si l'utilisateur a 2 Tacos, il ne veut en retirer qu'un seul.
        session["cart"].remove(item_id_to_remove)

        # On doit forcer la session à se mettre à jour
        session.modified = True

        flash("Article retiré du panier. 🗑️", "success")
    except ValueError:
        flash("Erreur: L'article n'a pas été trouvé dans le panier.", "danger")

    return redirect("/cart")

@app.route("/dashboard")
@login_required
def dashboard():
    """Route intelligente : Vue Chef (Groupée) ou Vue Étudiant"""

    if session.get("role") == "admin":
        # Mode CHEF : On voit toutes les commandes en attente
        raw_orders = db.execute("""
            SELECT orders.id, users.username, users.apogee_code, menu.name, orders.status, orders.timestamp
            FROM orders
            JOIN users ON orders.user_id = users.id
            JOIN menu ON orders.item_id = menu.id
            WHERE orders.status != 'Prêt'
            ORDER BY orders.timestamp ASC
        """)

        # ALGORITHME DE REGROUPEMENT PAR CLIENT (Nom Complet et Code Apogée)
        grouped_orders = {}
        for order in raw_orders:
            # Clé pour le regroupement : Nom Complet (Code Apogée)
            client_display = f"{order['username']} ({order['apogee_code']})"

            if client_display not in grouped_orders:
                grouped_orders[client_display] = []
            grouped_orders[client_display].append(order)

        return render_template("admin.html", orders=grouped_orders)

    else:
        # Mode ÉTUDIANT : On voit ses commandes
        orders = db.execute("""
            SELECT orders.id, menu.name, menu.price, orders.status, orders.timestamp
            FROM orders
            JOIN menu ON orders.item_id = menu.id
            WHERE orders.user_id = ?
            ORDER BY orders.timestamp DESC
        """, session["user_id"])

        # Calcul du total dépensé (depuis l'inscription)
        total_spent = sum(item["price"] for item in orders)

        return render_template("dashboard.html", orders=orders, total=total_spent)


@app.route("/complete_order", methods=["POST"])
@login_required
def complete_order():
    """Action Admin : Marquer une commande comme prête"""
    if session.get("role") != "admin":
        return redirect("/")

    order_id = request.form.get("order_id")
    db.execute("UPDATE orders SET status = 'Prêt' WHERE id = ?", order_id)
    flash("Commande marquée comme prête ! ")
    return redirect("/dashboard")

if __name__ == "__main__":
    app.run(debug=True)
