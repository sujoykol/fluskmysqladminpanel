import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from config import get_db, UPLOAD_FOLDER
from flask import jsonify

products_bp = Blueprint("products", __name__, url_prefix="/products")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@products_bp.route("/")
def products():
    page = request.args.get("page", 1, type=int)
    per_page = 5
    offset = (page - 1) * per_page

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT COUNT(*) FROM products")
    total = cur.fetchone()[0]

    cur.execute("SELECT * FROM products LIMIT %s OFFSET %s", (per_page, offset))
    data = cur.fetchall()
    db.close()

    total_pages = (total + per_page - 1) // per_page
    return render_template("products.html", products=data, page=page, total_pages=total_pages)


@products_bp.route("/add", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        image_file = request.files["image"]
        if name == "" or description == "":
            flash("Name and Description are required!", "danger")
            return redirect(url_for("products.add_product"))

        filename = None
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(UPLOAD_FOLDER, filename))

        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO products (name, description, image) VALUES (%s, %s, %s)", 
                    (name, description, filename))
        db.commit()
        db.close()
        flash("Product added successfully!", "success")
        return redirect(url_for("products.products"))

    return render_template("add_product.html")


@products_bp.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_product(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM products WHERE id=%s", (id,))
    product = cur.fetchone()

    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        image_file = request.files["image"]

        filename = product[3]
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(UPLOAD_FOLDER, filename))

        cur.execute("UPDATE products SET name=%s, description=%s, image=%s WHERE id=%s", 
                    (name, description, filename, id))
        db.commit()
        db.close()
        flash("Product updated successfully!", "success")
        return redirect(url_for("products.products"))

    db.close()
    return render_template("edit_product.html", product=product)


@products_bp.route("/delete/<int:id>")
def delete_product(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT image FROM products WHERE id=%s", (id,))
    product = cur.fetchone()

    if product and product[0]:
        img_path = os.path.join(UPLOAD_FOLDER, product[0])
        if os.path.exists(img_path):
            os.remove(img_path)

    cur.execute("DELETE FROM products WHERE id=%s", (id,))
    db.commit()
    db.close()
    flash("Product deleted successfully!", "danger")
    return redirect(url_for("products.products"))


@products_bp.route("/toggle_status/<int:id>", methods=["POST"])
def toggle_status(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT status FROM products WHERE id=%s", (id,))
    product = cur.fetchone()

    if product is None:
        return jsonify({"success": False, "message": "Product not found"}), 404

    new_status = 0 if product[0] == 1 else 1
    cur.execute("UPDATE products SET status=%s WHERE id=%s", (new_status, id))
    db.commit()
    db.close()

    return jsonify({"success": True, "new_status": new_status})

