from flask import request, jsonify
from services.carrier_rate_service import CarrierRateService
from models.database_models import FedexRate, UpsRate

class CarrierController:
    """Controller for handling carrier-related operations"""
    
    def __init__(self, carrier_rate_service: CarrierRateService):
        self.carrier_rate_service = carrier_rate_service

    def get_all_rates(self):
        """Get all carrier rates from both FedEx and UPS tables"""
        try:
            rates = self.carrier_rate_service.get_all_rates()
            return jsonify({
                'status': 'success',
                'data': rates
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch rates: {str(e)}'
            }), 500

    def get_fedex_rates(self):
        """Get all FedEx rates"""
        try:
            rates = self.carrier_rate_service.get_fedex_rates()
            return jsonify({
                'status': 'success',
                'data': [rate.to_dict() for rate in rates]
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch FedEx rates: {str(e)}'
            }), 500

    def get_ups_rates(self):
        """Get all UPS rates"""
        try:
            rates = self.carrier_rate_service.get_ups_rates()
            return jsonify({
                'status': 'success',
                'data': [rate.to_dict() for rate in rates]
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch UPS rates: {str(e)}'
            }), 500

    def update_fedex_rate(self):
        """Add or update a FedEx rate"""
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'No data provided'
                }), 400

            required_fields = ['weight']
            for field in required_fields:
                if field not in data:
                    return jsonify({
                        'status': 'error',
                        'message': f'Missing required field: {field}'
                    }), 400

            result = self.carrier_rate_service.update_fedex_rate(data)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to update FedEx rate: {str(e)}'
            }), 500

    def update_ups_rate(self):
        """Add or update a UPS rate"""
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'No data provided'
                }), 400

            required_fields = ['weight']
            for field in required_fields:
                if field not in data:
                    return jsonify({
                        'status': 'error',
                        'message': f'Missing required field: {field}'
                    }), 400

            result = self.carrier_rate_service.update_ups_rate(data)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to update UPS rate: {str(e)}'
            }), 500

    def get_fedex_rate_by_weight(self, weight: float):
        """Get FedEx rate for specific weight"""
        try:
            rate = self.carrier_rate_service.get_fedex_rate_by_weight(float(weight))
            
            if rate:
                return jsonify({
                    'status': 'success',
                    'data': rate.to_dict()
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': f'FedEx rate not found for weight {weight}'
                }), 404

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch FedEx rate: {str(e)}'
            }), 500

    def get_ups_rate_by_weight(self, weight: float):
        """Get UPS rate for specific weight"""
        try:
            rate = self.carrier_rate_service.get_ups_rate_by_weight(float(weight))
            
            if rate:
                return jsonify({
                    'status': 'success',
                    'data': rate.to_dict()
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': f'UPS rate not found for weight {weight}'
                }), 404

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch UPS rate: {str(e)}'
            }), 500

    def delete_fedex_rate(self, weight: float):
        """Delete FedEx rate for specific weight"""
        try:
            result = self.carrier_rate_service.delete_fedex_rate(float(weight))
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to delete FedEx rate: {str(e)}'
            }), 500

    def delete_ups_rate(self, weight: float):
        """Delete UPS rate for specific weight"""
        try:
            result = self.carrier_rate_service.delete_ups_rate(float(weight))
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to delete UPS rate: {str(e)}'
            }), 500 