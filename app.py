from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'warung_modern_key'

# ==========================================
# KONFIGURASI DATABASE (MYSQL)
# ==========================================
# Format: mysql+pymysql://username:password@host/nama_database
# Default XAMPP: user='root', password='', host='localhost'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/db_sembako'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================================
# BAGIAN 1: MODEL OOP & DATABASE (BAB III & IV)
# ==========================================

# 1. CLASS INDUK (Product) sekaligus Tabel Database
class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(20), nullable=False) # Food / Non-Food

    def __init__(self, barcode, name, price, stock, category):
        self.barcode = barcode
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category

    # Polymorphism Method (Untuk syarat laporan)
    def get_info(self):
        if self.category == 'Food':
            return "🍔 Makanan (Exp Date Checked)"
        else:
            return "🧼 Non-Makanan (Durable)"

# ==========================================
# INISIALISASI DATABASE OTOMATIS
# ==========================================
# Fungsi ini membuat tabel otomatis saat aplikasi pertama kali dijalankan
with app.app_context():
    db.create_all()

# ==========================================
# BAGIAN 2: ROUTES (CONTROLLER)
# ==========================================

# Data Admin (Hardcoded untuk simpel)
users = {'admin': 'admin123'}

@app.route('/')
def index():
    # Ambil semua data dari Database (SELECT * FROM products)
    all_products = Product.query.order_by(Product.barcode.asc()).all()
    return render_template('dashboard_user.html', products=all_products)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'role' in session and session['role'] == 'admin':
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == users['admin']:
            session['username'] = username
            session['role'] = 'admin'
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Username atau Password Admin Salah!', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard/admin')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    all_products = Product.query.order_by(Product.barcode.asc()).all()
    return render_template('dashboard_admin.html', products=all_products)

@app.route('/add_product', methods=['POST'])
def add_product():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    # Ambil data dari form
    barcode = request.form['barcode']
    name = request.form['name']
    category = request.form['category']
    price = int(request.form['price'])
    stock = int(request.form['stock'])

    # Buat Object Baru (OOP Style)
    new_item = Product(barcode, name, price, stock, category)
    
    # Simpan ke Database
    db.session.add(new_item)
    db.session.commit()
    
    flash('Barang berhasil disimpan ke Database!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/delete/<int:id>')
def delete_product(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    # Cari barang berdasarkan ID di DB lalu hapus
    item_to_delete = Product.query.get_or_404(id)
    db.session.delete(item_to_delete)
    db.session.commit()
    
    flash('Barang berhasil dihapus dari Database!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    # Ambil satu barang dari DB
    product = Product.query.get_or_404(id)
    
    if request.method == 'POST':
        product.barcode = request.form['barcode']
        product.name = request.form['name']
        product.category = request.form['category']
        product.price = int(request.form['price'])
        product.stock = int(request.form['stock'])
        
        # Update ke Database
        db.session.commit()
        
        flash('Data barang berhasil diupdate!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('edit_product.html', product=product)

if __name__ == '__main__':
    app.run(debug=True, port=5001)