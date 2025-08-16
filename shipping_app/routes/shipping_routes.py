from flask import Blueprint
from controllers.shipping_controller import ShippingController

# Create Blueprint for shipping routes
shipping_bp = Blueprint('shipping', __name__, url_prefix='/api/shipping')

def init_shipping_routes(shipping_controller: ShippingController):
    """Initialize shipping routes with controller"""
    
    @shipping_bp.route('/orders', methods=['GET'])
    def get_all_orders():
        """Get all orders"""
        return shipping_controller.get_all_orders()

    @shipping_bp.route('/orders', methods=['POST'])
    def create_order():
        """Create a new order"""
        return shipping_controller.create_order()

    @shipping_bp.route('/orders/<int:order_no>', methods=['GET'])
    def get_order_by_number(order_no):
        """Get specific order by order number"""
        return shipping_controller.get_order_by_number(order_no)

    @shipping_bp.route('/orders/<int:order_no>', methods=['PUT'])
    def update_order(order_no):
        """Update an existing order"""
        return shipping_controller.update_order(order_no)

    @shipping_bp.route('/orders/<int:order_no>', methods=['DELETE'])
    def delete_order(order_no):
        """Delete an order"""
        return shipping_controller.delete_order(order_no)

    @shipping_bp.route('/comparison', methods=['GET'])
    def get_shipping_comparison():
        """Get shipping comparison for all orders"""
        return shipping_controller.get_shipping_comparison()

    @shipping_bp.route('/comparison/<int:order_no>', methods=['GET'])
    def get_shipping_comparison_for_order(order_no):
        """Get shipping comparison for specific order"""
        return shipping_controller.get_shipping_comparison(order_no)

    @shipping_bp.route('/calculate/<int:order_no>', methods=['GET'])
    def calculate_shipping_for_order(order_no):
        """Calculate shipping for a specific order"""
        return shipping_controller.calculate_shipping_for_order(order_no)

    @shipping_bp.route('/calculate-rates', methods=['POST'])
    def calculate_rates_by_dimensions():
        """Calculate shipping rates based on dimensions and weight"""
        return shipping_controller.calculate_rates_by_dimensions()

    @shipping_bp.route('/update-rates-excel', methods=['POST'])
    def update_rates_from_excel():
        """Update rates from uploaded Excel file"""
        return shipping_controller.update_rates_from_excel()

    return shipping_bp 