from flask import request, jsonify
from services.shipping_service import ShippingService

class ShippingController:
    """Controller for handling shipping-related operations"""
    
    def __init__(self, shipping_service: ShippingService):
        self.shipping_service = shipping_service

    def get_all_orders(self):
        """Get all orders"""
        try:
            orders = self.shipping_service.get_all_orders()
            return jsonify({
                'status': 'success',
                'data': [order.to_dict() for order in orders]
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch orders: {str(e)}'
            }), 500

    def get_order_by_number(self, order_no: int):
        """Get specific order by order number"""
        try:
            order = self.shipping_service.get_order_by_number(order_no)
            
            if order:
                return jsonify({
                    'status': 'success',
                    'data': order.to_dict()
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': f'Order {order_no} not found'
                }), 404

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch order: {str(e)}'
            }), 500

    def create_order(self):
        """Create a new order"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'No data provided'
                }), 400

            # Validate required fields
            required_fields = ['order_no']
            for field in required_fields:
                if field not in data:
                    return jsonify({
                        'status': 'error',
                        'message': f'Missing required field: {field}'
                    }), 400

            # Validate order_no is a positive integer
            try:
                order_no = int(data['order_no'])
                if order_no <= 0:
                    return jsonify({
                        'status': 'error',
                        'message': 'Order number must be a positive integer'
                    }), 400
            except (ValueError, TypeError):
                return jsonify({
                    'status': 'error',
                    'message': 'Order number must be a valid integer'
                }), 400

            # Validate optional numeric fields
            numeric_fields = ['length', 'width', 'height', 'weight']
            for field in numeric_fields:
                if field in data and data[field] is not None:
                    try:
                        float(data[field])
                        if float(data[field]) < 0:
                            return jsonify({
                                'status': 'error',
                                'message': f'{field} must be non-negative'
                            }), 400
                    except (ValueError, TypeError):
                        return jsonify({
                            'status': 'error',
                            'message': f'{field} must be a valid number'
                        }), 400

            result = self.shipping_service.create_order(data)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to create order: {str(e)}'
            }), 500

    def update_order(self, order_no: int):
        """Update an existing order"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'No data provided'
                }), 400

            # Validate optional numeric fields
            numeric_fields = ['length', 'width', 'height', 'weight']
            for field in numeric_fields:
                if field in data and data[field] is not None:
                    try:
                        float(data[field])
                        if float(data[field]) < 0:
                            return jsonify({
                                'status': 'error',
                                'message': f'{field} must be non-negative'
                            }), 400
                    except (ValueError, TypeError):
                        return jsonify({
                            'status': 'error',
                            'message': f'{field} must be a valid number'
                        }), 400

            result = self.shipping_service.update_order(order_no, data)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to update order: {str(e)}'
            }), 500

    def delete_order(self, order_no: int):
        """Delete an order"""
        try:
            result = self.shipping_service.delete_order(order_no)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to delete order: {str(e)}'
            }), 500

    def get_shipping_comparison(self, order_no: int = None):
        """Get shipping comparison for all orders or specific order"""
        try:
            result = self.shipping_service.get_shipping_comparison(order_no)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 500

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to get shipping comparison: {str(e)}'
            }), 500

    def calculate_shipping_for_order(self, order_no: int):
        """Calculate shipping for a specific order"""
        try:
            result = self.shipping_service.calculate_shipping_for_order(order_no)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to calculate shipping: {str(e)}'
            }), 500

    def calculate_rates_by_dimensions(self):
        """Calculate shipping rates based on dimensions and weight"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'No data provided'
                }), 400

            # Validate required fields
            required_fields = ['length', 'width', 'height', 'weight']
            for field in required_fields:
                if field not in data:
                    return jsonify({
                        'status': 'error',
                        'message': f'Missing required field: {field}'
                    }), 400

            # Validate all fields are positive numbers
            try:
                length = float(data['length'])
                width = float(data['width'])
                height = float(data['height'])
                weight = float(data['weight'])
                
                if length <= 0 or width <= 0 or height <= 0 or weight <= 0:
                    return jsonify({
                        'status': 'error',
                        'message': 'All dimensions and weight must be greater than 0'
                    }), 400
                    
            except (ValueError, TypeError):
                return jsonify({
                    'status': 'error',
                    'message': 'All dimensions and weight must be valid numbers'
                }), 400

            result = self.shipping_service.calculate_rates_by_dimensions(length, width, height, weight)
            
            if result.get('status') == 'success':
                return jsonify(result)
            else:
                return jsonify(result), 400

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to calculate rates: {str(e)}'
            }), 500

    def update_rates_from_excel(self):
        """Update rates from uploaded Excel file"""
        try:
            from werkzeug.utils import secure_filename
            import os
            
            # Check if file was uploaded
            if 'file' not in request.files:
                return jsonify({
                    'status': 'error',
                    'message': 'No file uploaded'
                }), 400
            
            file = request.files['file']
            
            # Check if file was selected
            if file.filename == '':
                return jsonify({
                    'status': 'error',
                    'message': 'No file selected'
                }), 400
            
            # Check file extension
            if not file.filename.lower().endswith('.xlsx'):
                return jsonify({
                    'status': 'error',
                    'message': 'Only .xlsx files are supported'
                }), 400
            
            # Get carrier type from form data
            carrier_type = request.form.get('carrier_type', 'both').lower()
            
            # Validate carrier type
            if carrier_type not in ['fedex', 'ups', 'both']:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid carrier type. Must be "fedex", "ups", or "both"'
                }), 400
            
            # Save uploaded file temporarily
            filename = secure_filename(file.filename)
            # Use tempfile module for cross-platform compatibility
            import tempfile
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, filename)
            file.save(temp_path)
            
            try:
                # Process the Excel file
                result = self.shipping_service.update_rates_from_excel(temp_path, carrier_type)
                
                if result.get('status') == 'success':
                    return jsonify(result)
                else:
                    return jsonify(result), 400
                    
            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Failed to update rates from Excel: {str(e)}'
            }), 500 