from typing import Dict, List, Optional
from config.database import DatabaseConfig
from models.database_models import Order, ShippingComparison
from .carrier_rate_service import CarrierRateService

class ShippingService:
    """Service for shipping calculations and order management with Supabase integration"""
    
    def __init__(self, carrier_rate_service: CarrierRateService):
        self.carrier_rate_service = carrier_rate_service
        self.supabase = DatabaseConfig.get_supabase_client()

    def get_all_orders(self) -> List[Order]:
        """Get all orders from Supabase"""
        try:
            response = self.supabase.table('orders').select('*').order('order_no').execute()
            if response.data:
                return [Order.from_dict(order) for order in response.data]
            return []
        except Exception as e:
            print(f"Error fetching orders from Supabase: {e}")
            return []

    def get_order_by_number(self, order_no: int) -> Optional[Order]:
        """Get specific order by order number"""
        try:
            response = self.supabase.table('orders').select('*').eq('order_no', order_no).execute()
            if response.data:
                return Order.from_dict(response.data[0])
            return None
        except Exception as e:
            print(f"Error fetching order {order_no}: {e}")
            return None

    def create_order(self, data: Dict) -> Dict:
        """Create a new order in Supabase"""
        try:
            order = Order.from_dict(data)
            
            # Check if order already exists
            existing = self.supabase.table('orders').select('*').eq('order_no', order.order_no).execute()
            
            if existing.data:
                return {
                    'status': 'error',
                    'message': f'Order {order.order_no} already exists'
                }
            
            # Insert new order
            response = self.supabase.table('orders').insert(order.to_dict()).execute()

            return {
                'status': 'success',
                'message': f'Created order {order.order_no}',
                'data': response.data[0] if response.data else order.to_dict()
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to create order: {str(e)}'
            }

    def update_order(self, order_no: int, data: Dict) -> Dict:
        """Update an existing order in Supabase"""
        try:
            order = Order.from_dict(data)
            
            # Check if order exists
            existing = self.supabase.table('orders').select('*').eq('order_no', order_no).execute()
            
            if not existing.data:
                return {
                    'status': 'error',
                    'message': f'Order {order_no} not found'
                }
            
            # Update order
            response = self.supabase.table('orders').update(order.to_dict()).eq('order_no', order_no).execute()

            return {
                'status': 'success',
                'message': f'Updated order {order_no}',
                'data': response.data[0] if response.data else order.to_dict()
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to update order: {str(e)}'
            }

    def delete_order(self, order_no: int) -> Dict:
        """Delete an order from Supabase"""
        try:
            response = self.supabase.table('orders').delete().eq('order_no', order_no).execute()
            return {
                'status': 'success',
                'message': f'Deleted order {order_no}'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to delete order: {str(e)}'
            }

    def get_shipping_comparison(self, order_no: Optional[int] = None) -> Dict:
        """Get shipping comparison for all orders or specific order"""
        try:
            # Get orders data
            if order_no:
                # For specific order
                orders_response = self.supabase.table('orders').select('*').eq('order_no', order_no).execute()
            else:
                # For all orders
                orders_response = self.supabase.table('orders').select('*').execute()
            
            if not orders_response.data:
                return {
                    'status': 'success',
                    'data': []
                }
            
            # Get rate data
            fedex_response = self.supabase.table('fedex_rate').select('*').execute()
            ups_response = self.supabase.table('ups_rate').select('*').execute()
            
            fedex_rates = {rate['weight']: rate for rate in fedex_response.data} if fedex_response.data else {}
            ups_rates = {rate['weight']: rate for rate in ups_response.data} if ups_response.data else {}
            
            comparisons = []
            
            for order in orders_response.data:
                # Skip orders with missing dimensions
                if not all(order.get(field) is not None for field in ['length', 'width', 'height', 'weight']):
                    continue
                
                
                # FedEx: (l*w*h) / 6000 (in kg)
                # UPS: (l*w*h) / 5000 (in kg)
                fedex_dim_weight_kg = (order['length'] * order['width'] * order['height']) / 6000
                ups_dim_weight_kg = (order['length'] * order['width'] * order['height']) / 5000
                
                # Round up to nearest 0.5 or integer
                def round_up_to_nearest_half(weight):
                    return round(weight * 2) / 2
                
                fedex_dim_weight_kg = round_up_to_nearest_half(fedex_dim_weight_kg)
                ups_dim_weight_kg = round_up_to_nearest_half(ups_dim_weight_kg)
                
                # Use the higher dimensional weight as billable weight
                dim_weight_rounded = max(fedex_dim_weight_kg, ups_dim_weight_kg)
                billable_weight =  dim_weight_rounded
                
                # Get rates for billable weight
                fedex_rate = fedex_rates.get(fedex_dim_weight_kg)
                ups_rate = ups_rates.get(ups_dim_weight_kg)
                
                fedex_total = fedex_rate['total'] if fedex_rate else None
                ups_total = ups_rate['total'] if ups_rate else None
                
                # Generate comparison text
                if fedex_total is not None and ups_total is not None:
                    if fedex_total < ups_total:
                        comparison = f'FedEx is cheaper than UPS by {ups_total - fedex_total:.2f}'
                    else:
                        comparison = f'UPS is cheaper than FedEx by {fedex_total - ups_total:.2f}'
                elif fedex_total is not None:
                    comparison = f'FedEx only: ${fedex_total:.2f}'
                elif ups_total is not None:
                    comparison = f'UPS only: ${ups_total:.2f}'
                else:
                    comparison = 'No rates available for this weight'
                
                comparison_obj = ShippingComparison(
                    order_no=order['order_no'],
                    actual_weight=order['weight'],
                    dim_weight_rounded=dim_weight_rounded,
                    billable_weight=billable_weight,
                    fedex_total=fedex_total,
                    ups_total=ups_total,
                    comparison=comparison
                )
                comparisons.append(comparison_obj.to_dict())
            
            return {
                'status': 'success',
                'data': comparisons
            }

        except Exception as e:
            print(f"Error executing shipping comparison query: {e}")
            return {
                'status': 'error',
                'message': f'Failed to get shipping comparison: {str(e)}',
                'data': []
            }

    def calculate_shipping_for_order(self, order_no: int) -> Dict:
        """Calculate shipping for a specific order"""
        order = self.get_order_by_number(order_no)
        if not order:
            return {
                'status': 'error',
                'message': f'Order {order_no} not found'
            }

        if not all([order.length, order.width, order.height, order.weight]):
            return {
                'status': 'error',
                'message': f'Order {order_no} is missing required dimensions or weight'
            }

        # Calculate dimensional weights using carrier-specific formulas
        # Convert inches to cm first (1 inch = 2.54 cm)
        length_cm = order.length 
        width_cm = order.width 
        height_cm = order.height 
        
        # FedEx: (l*w*h) / 6000 (in kg)
        # UPS: (l*w*h) / 5000 (in kg)
        fedex_dim_weight_kg = (length_cm * width_cm * height_cm) / 6000
        ups_dim_weight_kg = (length_cm * width_cm * height_cm) / 5000
        
        # Round up to nearest 0.5 or integer
        def round_up_to_nearest_half(weight):
            return round(weight * 2) / 2
        
        fedex_dim_weight_kg = round_up_to_nearest_half(fedex_dim_weight_kg)
        ups_dim_weight_kg = round_up_to_nearest_half(ups_dim_weight_kg)
        
        # Use the higher dimensional weight as billable weight
        dim_weight_rounded = max(fedex_dim_weight_kg, ups_dim_weight_kg)
        billable_weight = dim_weight_rounded
        
        fedex_rate = self.carrier_rate_service.get_fedex_rate_by_weight(fedex_dim_weight_kg)
        ups_rate = self.carrier_rate_service.get_ups_rate_by_weight(ups_dim_weight_kg)

        comparison = ShippingComparison(
            order_no=order.order_no,
            actual_weight=order.weight,
            dim_weight_rounded=dim_weight_rounded,
            billable_weight=billable_weight,
            fedex_total=fedex_rate.total if fedex_rate else None,
            ups_total=ups_rate.total if ups_rate else None,
            comparison=self._generate_comparison_text(fedex_rate, ups_rate)
        )

        return {
            'status': 'success',
            'data': comparison.to_dict()
        }

    def _generate_comparison_text(self, fedex_rate, ups_rate) -> str:
        """Generate comparison text between FedEx and UPS rates"""
        if not fedex_rate and not ups_rate:
            return "No rates available for either carrier"
        elif not fedex_rate:
            return "Only UPS rates available"
        elif not ups_rate:
            return "Only FedEx rates available"
        else:
            if fedex_rate.total < ups_rate.total:
                return f"FedEx is cheaper than UPS by {ups_rate.total - fedex_rate.total}"
            else:
                return f"UPS is cheaper than FedEx by {fedex_rate.total - ups_rate.total}"

    def calculate_rates_by_dimensions(self, length: float, width: float, height: float, weight: float) -> Dict:
        """Calculate shipping rates based on dimensions and weight"""
        try:
            import math
            
            def round_up_to_nearest_half(weight):
                """Round up to nearest 0.5"""
                return math.ceil(weight * 2) / 2
            
            def round_down_to_integer(value):
                """Round down to nearest integer"""
                return math.floor(value)
            
            # FedEx calculation
            # 1. Calculate volumetric weight = l*w*h/6000
            fedex_vol_weight = (length * width * height) / 6000
            
            # 2. Take max of input weight and vol. weight
            fedex_billable_weight = max(weight, fedex_vol_weight)
            
            # 3. Round up to nearest multiple of 0.5
            fedex_final_weight = round_up_to_nearest_half(fedex_billable_weight)
            
            # 4. Lookup rate
            fedex_rate = self.carrier_rate_service.get_fedex_rate_by_weight(fedex_final_weight)
            
            # UPS calculation
            # 1. Round down dimensions to nearest integer if not already integers
            ups_length = round_down_to_integer(length)
            ups_width = round_down_to_integer(width)
            ups_height = round_down_to_integer(height)
            
            # 2. Calculate volumetric weight = l*w*h/5000
            ups_vol_weight = (ups_length * ups_width * ups_height) / 5000
            
            # 3. Take max of input weight and vol. weight
            ups_billable_weight = max(weight, ups_vol_weight)
            
            # 4. Round up to nearest multiple of 0.5
            ups_final_weight = round_up_to_nearest_half(ups_billable_weight)
            
            # 5. Lookup rate
            ups_rate = self.carrier_rate_service.get_ups_rate_by_weight(ups_final_weight)
            
            return {
                'status': 'success',
                'data': {
                    'input_weight_kg': weight,
                    'fedex': {
                        'original_dimensions_cm': {
                            'length': length,
                            'width': width,
                            'height': height
                        },
                        'volumetric_weight_kg': fedex_vol_weight,
                        'billable_weight_kg': fedex_billable_weight,
                        'final_weight_kg': fedex_final_weight,
                        'rate': fedex_rate.total if fedex_rate else None,
                        'available': fedex_rate is not None
                    },
                    'ups': {
                        'original_dimensions_cm': {
                            'length': length,
                            'width': width,
                            'height': height
                        },
                        'rounded_dimensions_cm': {
                            'length': ups_length,
                            'width': ups_width,
                            'height': ups_height
                        },
                        'volumetric_weight_kg': ups_vol_weight,
                        'billable_weight_kg': ups_billable_weight,
                        'final_weight_kg': ups_final_weight,
                        'rate': ups_rate.total if ups_rate else None,
                        'available': ups_rate is not None
                    }
                }
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to calculate rates: {str(e)}'
            }

    def update_rates_from_excel(self, excel_file_path: str, carrier_type: str) -> Dict:
        """Update rates from Excel file for specified carrier"""
        try:
            import zipfile
            import xml.etree.ElementTree as ET
            import os
            
            def read_excel_sheet_simple(excel_file_path: str, sheet_index: int):
                """Read Excel sheet using basic libraries"""
                if not os.path.exists(excel_file_path):
                    return None
                
                try:
                    with zipfile.ZipFile(excel_file_path, 'r') as zip_file:
                        # Get sheet names
                        sheet_names = []
                        with zip_file.open('xl/workbook.xml') as workbook:
                            tree = ET.parse(workbook)
                            root = tree.getroot()
                            for sheet in root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet'):
                                sheet_names.append(sheet.get('name'))
                        
                        if sheet_index >= len(sheet_names):
                            return None
                        
                        sheet_name = sheet_names[sheet_index]
                        
                        # Read the sheet data
                        sheet_file = f'xl/worksheets/sheet{sheet_index + 1}.xml'
                        with zip_file.open(sheet_file) as sheet:
                            tree = ET.parse(sheet)
                            root = tree.getroot()
                            
                            # Get shared strings
                            shared_strings = []
                            try:
                                with zip_file.open('xl/sharedStrings.xml') as strings_file:
                                    strings_tree = ET.parse(strings_file)
                                    strings_root = strings_tree.getroot()
                                    for si in strings_root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                                        text_elem = si.find('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
                                        if text_elem is not None:
                                            shared_strings.append(text_elem.text or '')
                            except:
                                pass
                            
                            # Extract data from sheet
                            data = []
                            max_col = 0
                            
                            for row in root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
                                row_data = []
                                for cell in row.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
                                    col = cell.get('r', '')
                                    if col:
                                        col_num = 0
                                        for char in col:
                                            if char.isalpha():
                                                col_num = col_num * 26 + (ord(char.upper()) - ord('A') + 1)
                                            else:
                                                break
                                        col_num -= 1
                                        
                                        # Get cell value
                                        value_elem = cell.find('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
                                        if value_elem is not None:
                                            value = value_elem.text or ''
                                            
                                            # Handle shared strings
                                            if cell.get('t') == 's' and value.isdigit():
                                                string_index = int(value)
                                                if string_index < len(shared_strings):
                                                    value = shared_strings[string_index]
                                            
                                            row_data.append((col_num, value))
                                            max_col = max(max_col, col_num)
                                
                                if row_data:
                                    # Sort by column and extract values
                                    row_data.sort(key=lambda x: x[0])
                                    values = [item[1] for item in row_data]
                                    data.append(values)
                            
                            return data
                            
                except Exception as e:
                    return None

            if carrier_type.lower() == 'fedex':
                # Import FedEx rates from 3rd sheet (index 2)
                data = read_excel_sheet_simple(excel_file_path, 2)
                if not data:
                    return {
                        'status': 'error',
                        'message': 'Failed to read Excel file or FedEx sheet not found'
                    }
                
                # Clear existing FedEx rates
                self.supabase.table('fedex_rate').delete().neq('weight', 0).execute()
                
                imported_count = 0
                skipped_count = 0
                
                for i, row in enumerate(data):
                    if i < 10:  # Skip first 10 rows (headings and empty rows)
                        continue
                        
                    try:
                        if len(row) < 5:
                            skipped_count += 1
                            continue
                        
                        # Read weight from Excel (Column A) - this is the lookup weight
                        try:
                            lookup_weight_kg = float(row[0])  # Weight column for lookup
                            if lookup_weight_kg <= 0:
                                skipped_count += 1
                                continue
                        except:
                            skipped_count += 1
                            continue
                        
                        # Parse rate components
                        try:
                            freight = float(row[1]) if len(row) > 1 else 0  # Freight column
                            fsc = float(row[2]) if len(row) > 2 else 0      # FSC column
                            gst = float(row[3]) if len(row) > 3 else 0      # GST column
                            total = float(row[4]) if len(row) > 4 else 0    # Total column
                        except:
                            freight = fsc = gst = total = 0
                        
                        # If total is 0, calculate it
                        if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
                            total = freight + fsc + gst
                        
                        # Insert into database
                        rate_data = {
                            'weight': lookup_weight_kg,
                            'freight': freight,
                            'fsc': fsc,
                            'gst': gst,
                            'total': total
                        }
                        
                        self.supabase.table('fedex_rate').insert(rate_data).execute()
                        imported_count += 1
                        
                    except Exception as e:
                        skipped_count += 1
                        continue
                
                return {
                    'status': 'success',
                    'message': f'Successfully updated {imported_count} FedEx rates',
                    'data': {
                        'carrier': 'FedEx',
                        'imported_count': imported_count,
                        'skipped_count': skipped_count
                    }
                }
                
            elif carrier_type.lower() == 'ups':
                # Import UPS rates from 2nd sheet (index 1)
                data = read_excel_sheet_simple(excel_file_path, 1)
                if not data:
                    return {
                        'status': 'error',
                        'message': 'Failed to read Excel file or UPS sheet not found'
                    }
                
                # Clear existing UPS rates
                self.supabase.table('ups_rate').delete().neq('weight', 0).execute()
                
                imported_count = 0
                skipped_count = 0
                
                for i, row in enumerate(data):
                    if i < 3:  # Skip first 3 rows (headings), data starts from row 4 (index 3)
                        continue
                        
                    # now expect exactly 10 columns: A–E + G–K
                    if len(row) < 10:
                        skipped_count += 1
                        continue
                    
                    try:
                        # Read zone from Excel (now at index 5)
                        zone = float(row[5])
                        if zone <= 0:
                            skipped_count += 1
                            continue
                    except (ValueError, TypeError):
                        skipped_count += 1
                        continue
                    
                    # Parse rate components (H–K now at 6–9)
                    try:
                        freight = float(row[6])
                        fsc     = float(row[7])
                        gst     = float(row[8])
                        total   = float(row[9])
                    except Exception:
                        freight = fsc = gst = total = 0
                    
                    # If total is 0, calculate it
                    if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
                        total = freight + fsc + gst
                    
                    # Insert into database
                    rate_data = {
                        'weight': zone,  
                        'freight': freight,
                        'fsc': fsc,
                        'gst': gst,
                        'total': total
                    }
                    
                    self.supabase.table('ups_rate').insert(rate_data).execute()
                    imported_count += 1
                    
                return {
                    'status': 'success',
                    'message': f'Successfully updated {imported_count} UPS rates',
                    'data': {
                        'carrier': 'UPS',
                        'imported_count': imported_count,
                        'skipped_count': skipped_count
                    }
                }
                
            elif carrier_type.lower() == 'both':
                # Import both carriers
                fedex_result = self.update_rates_from_excel(excel_file_path, 'fedex')
                ups_result = self.update_rates_from_excel(excel_file_path, 'ups')
                
                if fedex_result['status'] == 'success' and ups_result['status'] == 'success':
                    return {
                        'status': 'success',
                        'message': f"Successfully updated both carriers: {fedex_result['data']['imported_count']} FedEx rates, {ups_result['data']['imported_count']} UPS rates",
                        'data': {
                            'fedex': fedex_result['data'],
                            'ups': ups_result['data']
                        }
                    }
                else:
                    return {
                        'status': 'error',
                        'message': f"FedEx: {fedex_result.get('message', 'Unknown error')}, UPS: {ups_result.get('message', 'Unknown error')}"
                    }
            else:
                return {
                    'status': 'error',
                    'message': 'Invalid carrier type. Must be "fedex", "ups", or "both"'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to update rates from Excel: {str(e)}'
            } 