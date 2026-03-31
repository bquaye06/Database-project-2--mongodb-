from flask import Flask
from flask_restful import Api
from app.api.products import ProductList
from app.api.products import ProductItem
from app.api.products import ProductStats
from app.api.products import ProductTop
from app.api.products import ProductBulk
from app.api.products import ProductBulkUpdate
from app.api.products import ProductBulkDelete

def create_app():
    app = Flask(__name__)
    api = Api(app)

    # Register API resources
    api.add_resource(ProductList, '/products')
    api.add_resource(ProductItem, '/products/<string:product_id>')
    api.add_resource(ProductStats, '/products/stats')
    api.add_resource(ProductTop, '/products/top')
    api.add_resource(ProductBulk, '/products/bulk')
    api.add_resource(ProductBulkUpdate, '/products/bulk-update')
    api.add_resource(ProductBulkDelete, '/products/bulk-delete')

    return app
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=2028)