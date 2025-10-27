from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user

app = Flask(__name__);
app.config['SECRET_KEY'] = 'minha_chave_12345'
app.config['SQLALCHEMY_DATABASE_URI']= 'sqlite:///ecommerce.db'
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
db=SQLAlchemy(app)
CORS(app)


class User(db.Model, UserMixin):
    id =  db.Column(db.Integer, primary_key=True)
    user =db.Column(db.String(80), nullable=False, unique=True)
    password =db.Column(db.String(80), nullable=False)
    cart= db.relationship('CartItem', backref='user', lazy=True)

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome =db.Column(db.String(120), nullable=False)
    price =db.Column(db.Float, nullable=False)
    description =db.Column(db.Text, nullable=True)

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False);
    product_id= db.Column(db.Integer, db.ForeignKey('produto.id'), nullable=False);

@login_manager.user_loader
def load_user(user_id): 
    return User.query.get(int(user_id))

@app.route('/login', methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(user=data.get("user")).first()
    
    if user and data.get('password') == user.password:
        login_user(user)
        return jsonify({"message":"logged in sucessfuly"}),200 
    return jsonify({"messege":" Unauthorized acess"}), 401

@app.route('/logout', methods=["POST"] )
@login_required
def logout():
    logout_user()
    return jsonify({"message":"logout sucessfuly"}),200 


@app.route('/api/products/add', methods=["POST"])
@login_required
def add_product():
    data = request.json
    if 'nome' in data and 'price' in data:
        product = Produto(nome=data["nome"], price=data["price"],description=data.get("description",""))
        db.session.add(product)
        db.session.commit()
        return jsonify({"message":"product add sucessfuly"}),200   
    return jsonify({"messege":"invalid product data"}), 400


@app.route('/api/products/delete/<int:product_id>', methods =["DELETE"]) 
@login_required
def delete_product(product_id):
    product = Produto.query.get(product_id)
    if product:
       db.session.delete(product)
       db.session.commit()
       return jsonify({"message":"product delected sucessfuly"})  
    return jsonify({"messege":"product not found"}), 404


@app.route('/api/products/<int:product_id>', methods=["GET"])
def get_product(product_id):
    product = Produto.query.get(product_id)
    if product:
        return jsonify({
            "id":product.id,
            "nome":product.nome, 
            "price":product.price,
            "description":product.description
        })
    return jsonify({"messege":"product not found"}), 404
    
@app.route('/api/products/update/<int:product_id>', methods=["PUT"])
@login_required
def update_product(product_id):
    product = Produto.query.get(product_id)
    if  not product:
       return jsonify({"messege":"product not found"}), 404
   
    data = request.json
    if 'nome' in data:
        product.nome = data['nome'] 
        
    if 'price' in data:
        product.price = data['price'] 
        
    if 'description' in data:
        product.description = data['description'] 
        
    db.session.commit()
    return jsonify({"message":"product updated sucessfuly"}) 
    
@app.route('/api/products/', methods=["GET"])
def get_products():
    products = Produto.query.all() 
    products_list = []
    for product in products:
        product_data = {
            "id":product.id,
            "nome":product.nome, 
            "price":product.price,
        }
        products_list.append(product_data)
    return jsonify(products_list)

# ceckout
@app.route('/api/cart/add/<int:product_id>', methods=["POST"])
@login_required
def add_to_cart(product_id):
    user = User.query.get(int(current_user.id))
    product = Produto.query.get(product_id)
    if user and product:
       current_item = CartItem(user_id=user.id, product_id= product.id)
       db.session.add(current_item)
       db.session.commit()
       return jsonify({"message":"item added to the cart sucessfuly"}) 
    return jsonify({"message":"failed to added item to the cart "}), 400   

@app.route('/api/cart/remove/<int:product_id>', methods=["DELETE"])
@login_required
def remove_from_cart(product_id):
    cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if cart_item:
        db.session.delete(cart_item)
        db.session.commit()
        return jsonify({"message":"item removed from the cart sucessfuly"}) 
    return jsonify({"message":"failed to remove item from the cart "}), 400


@app.route('/api/cart/', methods=["GET"])
@login_required
def view_cart():
    user = User.query.get(int(current_user.id))
    cart_items = user.cart
    cart_content = []
    for cart_item in cart_items:
        product = Produto.query.get( cart_item.product_id)
        cart_content.append(
                            {
                                "id": cart_item.id,
                                "product_id":cart_item.product_id,
                                "product_nome":product.nome
                            }
                            )
    return jsonify(cart_content) 


@app.route('/api/cart/checkout', methods=["POST"])
@login_required
def checkout():
    user = User.query.get(int(current_user.id))
    cart_items = user.cart
    for cart_item in cart_items:
        db.session.delete(cart_item)
    db.session.commit()
    return jsonify({"message":"checkout sucessfuly the cart has been cleared"}) 
# pra saber  se o arquivo tá rodando diretamente internamente
if __name__ == "__main__":
   app.run(debug=True)