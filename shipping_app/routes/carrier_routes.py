from flask import Blueprint
from controllers.carrier_controller import CarrierController

# Create Blueprint for carrier routes
carrier_bp = Blueprint('carrier', __name__, url_prefix='/api/carrier')

def init_carrier_routes(carrier_controller: CarrierController):
    """Initialize carrier routes with controller"""
    
    @carrier_bp.route('/rates', methods=['GET'])
    def get_all_rates():
        """Get all carrier rates from both FedEx and UPS tables"""
        return carrier_controller.get_all_rates()

    @carrier_bp.route('/rates/fedex', methods=['GET'])
    def get_fedex_rates():
        """Get all FedEx rates"""
        return carrier_controller.get_fedex_rates()

    @carrier_bp.route('/rates/ups', methods=['GET'])
    def get_ups_rates():
        """Get all UPS rates"""
        return carrier_controller.get_ups_rates()

    @carrier_bp.route('/rates/fedex', methods=['POST'])
    def update_fedex_rate():
        """Add or update a FedEx rate"""
        return carrier_controller.update_fedex_rate()

    @carrier_bp.route('/rates/ups', methods=['POST'])
    def update_ups_rate():
        """Add or update a UPS rate"""
        return carrier_controller.update_ups_rate()

    @carrier_bp.route('/rates/fedex/<weight>', methods=['GET'])
    def get_fedex_rate_by_weight(weight):
        """Get FedEx rate for specific weight"""
        return carrier_controller.get_fedex_rate_by_weight(weight)

    @carrier_bp.route('/rates/ups/<weight>', methods=['GET'])
    def get_ups_rate_by_weight(weight):
        """Get UPS rate for specific weight"""
        return carrier_controller.get_ups_rate_by_weight(weight)

    @carrier_bp.route('/rates/fedex/<weight>', methods=['DELETE'])
    def delete_fedex_rate(weight):
        """Delete FedEx rate for specific weight"""
        return carrier_controller.delete_fedex_rate(weight)

    @carrier_bp.route('/rates/ups/<weight>', methods=['DELETE'])
    def delete_ups_rate(weight):
        """Delete UPS rate for specific weight"""
        return carrier_controller.delete_ups_rate(weight)

    return carrier_bp 