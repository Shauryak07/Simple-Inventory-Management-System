from flask import Flask,render_template,request,redirect,url_for
from flask_sqlalchemy import SQLAlchemy
from flask_bootstrap import Bootstrap5 
from sqlalchemy.sql import func
from sqlalchemy import String,Float,Integer,select, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped , mapped_column
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField,IntegerField,FloatField 
from wtforms.validators import DataRequired


app = Flask(__name__)

bootstrap =Bootstrap5(app)
app.config["SECRET_KEY"] = "shh-its-a-secret"



class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventory.db"

db.init_app(app)

# Designing Model
with app.app_context():
    class Product(db.Model):
        id : Mapped[int] = mapped_column(Integer,primary_key=True)
        name: Mapped[str] = mapped_column(String(100),unique=True,nullable=False)
        quantity: Mapped[int] = mapped_column(Integer,nullable=False)
        price: Mapped[float] = mapped_column(Float,nullable=False)
        description: Mapped[str] = mapped_column(String,nullable=True)
        timestamp: Mapped[datetime] = mapped_column(DateTime,default=func.now(),onupdate=func.now())

        def __repr__(self):
            return (
                f"<Product id={self.id}, name={self.name}, quantity={self.quantity}, " 
                f"price={self.price}, description={self.description}, timestamp={self.timestamp}  >"
            )

# # Creating Table
# with app.app_context():
#     db.create_all()
#     print("| Created Inventory |")



# Initial Records
'''
with app.app_context():

    product1 = Product(
    name="Wireless Mouse",
    quantity=50,
    price=25.99,
    description="Ergonomic wireless mouse with USB receiver."
    )

    product2 = Product(
        name="Mechanical Keyboard",
        quantity=30,
        price=79.99,
        description="RGB backlit mechanical keyboard with blue switches."
    )

    product3 = Product(
        name="27-inch Monitor",
        quantity=15,
        price=199.99,
        description="Full HD LED monitor with HDMI and DisplayPort support."
    )

    product4 = Product(
        name="USB-C Hub",
        quantity=40,
        price=34.50,
        description="7-in-1 USB-C hub with HDMI, USB 3.0, and SD card slots."
    )

    product5 = Product(
        name="Laptop Stand",
        quantity=25,
        price=29.99,
        description="Aluminum adjustable laptop stand for desk setup."
    )

    # Adding all of them at once!
    db.session.add_all([product1,product2,product3,product4,product5])
    db.session.commit()
    print("| Products Added to Inventory! |")
'''

# Product Form
class ProductForm(FlaskForm):
    name = StringField("Product Name", validators=[DataRequired()])
    quantity = IntegerField("Quantity", validators=[DataRequired()])
    price = FloatField("Price", validators=[DataRequired()])
    description = StringField("Description", validators=[DataRequired()])
    submit = SubmitField("Submit")

# class IdForm(FlaskForm):
#     id = IntegerField("Product ID", validators=[DataRequired()])
#     submit = SubmitField("Submit")

class EditProductForm(FlaskForm):
    id = IntegerField("Product ID")
    name = StringField("Product Name")
    quantity = IntegerField("Quantity", validators=[DataRequired()])
    price = FloatField("Price", validators=[DataRequired()])
    description = StringField("Description")
    submit = SubmitField("Submit")


@app.route('/')
def home():
    return render_template("index.html")

@app.route('/inventory',methods=["POST","GET"])
def inventory():
    query = select(Product)
    items = db.session.scalars(query).all()
    return render_template("product_view.html",all_items = items)


# @app.route('/id',methods=["POST","GET"])
# def id():
#     id_form = IdForm()
#     if id_form.validate_on_submit():
#         id = id_form.id.data #getting data from form
#         return redirect(url_for('edit',index=id))
#     return render_template("id_form.html",form=id_form)

# @app.route('/edit',methods=["POST","GET"])
# def edit():
#     edit_form = ProductForm()
#     primary_key=request.args.get("index")

#     edit_form.name.render_kw = {"readonly": True, "class": 'form-control', "placeholder": select(Product.name).where(Product.id == primary_key), "style": "background-color:#3a3f47; color:white;"}

#     edit_form.description.render_kw = {"readonly": True, "class": 'form-control ', "placeholder" :select(Product.description).where(Product.id == primary_key), "style": "background-color:#3a3f47; color:white;"}
    

#     if edit_form.validate_on_submit():
#         id = request.args.get("index")
#         product_to_edit = db.get_or_404(Product,id)
#         product_to_edit.quantity = edit_form.quantity.data
#         product_to_edit.price = edit_form.price.data
#         db.session.commit()
#         return redirect(url_for('home'))

#     else:

#         return render_template("product_form.html",form=edit_form,mode="edit",action=url_for('edit',index=primary_key))
    

@app.route('/edit',methods=["POST","GET"])
def edit():
    edit_form = EditProductForm()
    primary_key=request.args.get("primary_key")
    product_to_edit = db.get_or_404(Product,primary_key)

    # product_name = product_to_edit.name
    # product_quantity = product_to_edit.quantity
    # product_price = product_to_edit.price
    # product_description = product_to_edit.description

    if edit_form.validate_on_submit():
        product_to_edit.quantity = edit_form.quantity.data
        product_to_edit.price = edit_form.price.data
        db.session.commit()
        return redirect(url_for('inventory'))


    return render_template("edit_product_form.html",form=edit_form,product=product_to_edit)

@app.route('/delete')
def delete():
    primary_key = request.args.get("id")
    product_to_delete = db.get_or_404(Product,primary_key)
    db.session.delete(product_to_delete)
    db.session.commit()    
    return redirect(url_for('inventory'))


@app.route('/add',methods=["GET","POST"])
def add():
    product_add_form = ProductForm()
    if product_add_form.validate_on_submit():
        new_product = Product(
            name=product_add_form.name.data,
            quantity=product_add_form.quantity.data,
            price=product_add_form.price.data,
            description=product_add_form.description.data
        )
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('inventory'))
    return render_template('product_form.html',form=product_add_form,mode="add",action=url_for('add'))


if __name__== "__main__":
    app.run(debug=True)