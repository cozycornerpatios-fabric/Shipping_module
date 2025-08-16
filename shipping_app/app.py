from flask import Flask, jsonify
from flask_cors import CORS

# Import services
from services.carrier_rate_service import CarrierRateService
from services.shipping_service import ShippingService

# Import controllers
from controllers.carrier_controller import CarrierController
from controllers.shipping_controller import ShippingController

# Import routes
from routes.carrier_routes import init_carrier_routes
from routes.shipping_routes import init_shipping_routes

# Import configuration
from config.database import DatabaseConfig

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Enable CORS for cross-origin requests
    CORS(app)
    
    # Initialize services
    carrier_rate_service = CarrierRateService()
    shipping_service = ShippingService(carrier_rate_service)
    
    # Initialize controllers
    carrier_controller = CarrierController(carrier_rate_service)
    shipping_controller = ShippingController(shipping_service)
    
    # Initialize and register routes
    carrier_bp = init_carrier_routes(carrier_controller)
    shipping_bp = init_shipping_routes(shipping_controller)
    
    app.register_blueprint(carrier_bp)
    app.register_blueprint(shipping_bp)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        try:
            # Test database connection
            db_status = DatabaseConfig.get_environment_status()
            connection_success, connection_message = DatabaseConfig.test_connection()
            
            return jsonify({
                'status': 'healthy',
                'database': {
                    'connection': 'connected' if connection_success else 'disconnected',
                    'message': connection_message,
                    'config': db_status
                },
                'services': {
                    'carrier_rate_service': 'initialized',
                    'shipping_service': 'initialized'
                }
            })
        except Exception as e:
            return jsonify({
                'status': 'unhealthy',
                'error': str(e)
            }), 500
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint with API information"""
        return jsonify({
            'message': 'Shipping API',
            'version': '2.0.0',
            'description': 'Updated API for orders, FedEx rates, and UPS rates',
            'endpoints': {
                'health': '/health',
                'carrier_rates': {
                    'all_rates': '/api/carrier/rates',
                    'fedex_rates': '/api/carrier/rates/fedex',
                    'ups_rates': '/api/carrier/rates/ups',
                    'fedex_by_weight': '/api/carrier/rates/fedex/<weight>',
                    'ups_by_weight': '/api/carrier/rates/ups/<weight>'
                },
                'orders': {
                    'all_orders': '/api/shipping/orders',
                    'order_by_number': '/api/shipping/orders/<order_no>',
                    'create_order': '/api/shipping/orders (POST)',
                    'update_order': '/api/shipping/orders/<order_no> (PUT)',
                    'delete_order': '/api/shipping/orders/<order_no> (DELETE)'
                },
                'shipping_comparison': {
                    'all_comparisons': '/api/shipping/comparison',
                    'order_comparison': '/api/shipping/comparison/<order_no>',
                    'calculate_for_order': '/api/shipping/calculate/<order_no>'
                }
            }
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'status': 'error',
            'message': 'Endpoint not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 500
    
    return app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    print("🚀 Starting Shipping API Server v2.0...")
    print("📡 Available endpoints:")
    print("   - GET  /health - Health check")
    print("   - GET  /api/carrier/rates - Get all carrier rates")
    print("   - GET  /api/carrier/rates/fedex - Get all FedEx rates")
    print("   - GET  /api/carrier/rates/ups - Get all UPS rates")
    print("   - POST /api/carrier/rates/fedex - Add/update FedEx rate")
    print("   - POST /api/carrier/rates/ups - Add/update UPS rate")
    print("   - GET  /api/shipping/orders - Get all orders")
    print("   - POST /api/shipping/orders - Create new order")
    print("   - GET  /api/shipping/orders/<order_no> - Get specific order")
    print("   - PUT  /api/shipping/orders/<order_no> - Update order")
    print("   - DELETE /api/shipping/orders/<order_no> - Delete order")
    print("   - GET  /api/shipping/comparison - Get shipping comparison for all orders")
    print("   - GET  /api/shipping/comparison/<order_no> - Get shipping comparison for specific order")
    print("   - GET  /api/shipping/calculate/<order_no> - Calculate shipping for specific order")
    print("")
    app.run(debug=True, host='0.0.0.0', port=5000) 