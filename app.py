from flask import Flask, request
from flask_restful import Resource, Api, abort

app = Flask(__name__)
api = Api(app)


products = {}
current_id = 1


def is_valid_price(price):
    try:
        return float(price) > 0
    except (TypeError, ValueError):
        return False


def get_product_or_404(product_id):
    if product_id not in products:
        abort(404, message=f"Product {product_id} not found")
    return products[product_id]


class ProductListResource(Resource):
    def get(self):
        return list(products.values()), 200

    def post(self):
        global current_id
        data = request.get_json()

        
        if not data or "name" not in data or "price" not in data or "in_stock" not in data:
            abort(400, message="Fields 'name', 'price', and 'in_stock' are required.")

        if not is_valid_price(data["price"]):
            abort(400, message="Price must be a number greater than 0.")

        product = {
            "id": current_id,
            "name": data["name"],
            "price": float(data["price"]),
            "in_stock": bool(data["in_stock"])
        }

        products[current_id] = product
        current_id += 1
        return product, 201


class ProductResource(Resource):
    def get(self, id):
        return get_product_or_404(id), 200

    def put(self, id):
        product = get_product_or_404(id)
        data = request.get_json()

        if "name" in data:
            product["name"] = data["name"]

        if "price" in data:
            if not is_valid_price(data["price"]):
                abort(400, message="Price must be a number greater than 0.")
            product["price"] = float(data["price"])

        if "in_stock" in data:
            product["in_stock"] = bool(data["in_stock"])

        return product, 200

    def delete(self, id):
        get_product_or_404(id)
        del products[id]
        return {"message": f"Product {id} deleted"}, 200


api.add_resource(ProductListResource, '/products')
api.add_resource(ProductResource, '/products/<int:id>')

if __name__ == '__main__':
    app.run(debug=True)
