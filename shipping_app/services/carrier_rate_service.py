from typing import Dict, List, Optional
from config.database import DatabaseConfig
from models.database_models import FedexRate, UpsRate
from utils.supabase_client import supabase

class CarrierRateService:
    """Service for managing carrier rates with Supabase integration"""
    
    def __init__(self):
        self.supabase = DatabaseConfig.get_supabase_client()
        print("🚀 Carrier Rate Service initialized with new table structure!")

    def get_fedex_rates(self) -> List[FedexRate]:
        """Get all FedEx rates from Supabase"""
        try:
            response = self.supabase.table('fedex_rate').select('*').order('weight').execute()
            if response.data:
                return [FedexRate.from_dict(rate) for rate in response.data]
            return []
        except Exception as e:
            print(f"Error fetching FedEx rates from Supabase: {e}")
            return []

    def get_ups_rates(self) -> List[UpsRate]:
        """Get all UPS rates from Supabase"""
        try:
            response = self.supabase.table('ups_rate').select('*').order('weight').execute()
            if response.data:
                return [UpsRate.from_dict(rate) for rate in response.data]
            return []
        except Exception as e:
            print(f"Error fetching UPS rates from Supabase: {e}")
            return []

    def get_all_rates(self) -> Dict:
        """Get all carrier rates from both tables"""
        fedex_rates = self.get_fedex_rates()
        ups_rates = self.get_ups_rates()
        
        return {
            'fedex': [rate.to_dict() for rate in fedex_rates],
            'ups': [rate.to_dict() for rate in ups_rates]
        }

    def get_fedex_rate_by_weight(self, weight: float) -> Optional[FedexRate]:
        """Get FedEx rate for specific weight"""
        try:
            response = self.supabase.table('fedex_rate').select('*').eq('weight', weight).execute()
            if response.data:
                return FedexRate.from_dict(response.data[0])
            return None
        except Exception as e:
            print(f"Error fetching FedEx rate for weight {weight}: {e}")
            return None

    def get_ups_rate_by_weight(self, weight: float) -> Optional[UpsRate]:
        """Get UPS rate for specific weight"""
        try:
            response = self.supabase.table('ups_rate').select('*').eq('weight', weight).execute()
            if response.data:
                return UpsRate.from_dict(response.data[0])
            return None
        except Exception as e:
            print(f"Error fetching UPS rate for weight {weight}: {e}")
            return None

    def update_fedex_rate(self, data: Dict) -> Dict:
        """Update or add a new FedEx rate in Supabase"""
        try:
            fedex_rate = FedexRate.from_dict(data)
            
            # Check if rate already exists
            existing = self.supabase.table('fedex_rate').select('*').eq('weight', fedex_rate.weight).execute()
            
            if existing.data:
                # Update existing rate
                response = self.supabase.table('fedex_rate').update(fedex_rate.to_dict()).eq('weight', fedex_rate.weight).execute()
            else:
                # Insert new rate
                response = self.supabase.table('fedex_rate').insert(fedex_rate.to_dict()).execute()

            return {
                'status': 'success',
                'message': f'Updated FedEx rate for weight {fedex_rate.weight}',
                'data': response.data[0] if response.data else fedex_rate.to_dict()
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to update FedEx rate: {str(e)}'
            }

    def update_ups_rate(self, data: Dict) -> Dict:
        """Update or add a new UPS rate in Supabase"""
        try:
            ups_rate = UpsRate.from_dict(data)
            
            # Check if rate already exists
            existing = self.supabase.table('ups_rate').select('*').eq('weight', ups_rate.weight).execute()
            
            if existing.data:
                # Update existing rate
                response = self.supabase.table('ups_rate').update(ups_rate.to_dict()).eq('weight', ups_rate.weight).execute()
            else:
                # Insert new rate
                response = self.supabase.table('ups_rate').insert(ups_rate.to_dict()).execute()

            return {
                'status': 'success',
                'message': f'Updated UPS rate for weight {ups_rate.weight}',
                'data': response.data[0] if response.data else ups_rate.to_dict()
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to update UPS rate: {str(e)}'
            }

    def delete_fedex_rate(self, weight: float) -> Dict:
        """Delete FedEx rate for specific weight"""
        try:
            response = self.supabase.table('fedex_rate').delete().eq('weight', weight).execute()
            return {
                'status': 'success',
                'message': f'Deleted FedEx rate for weight {weight}'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to delete FedEx rate: {str(e)}'
            }

    def delete_ups_rate(self, weight: float) -> Dict:
        """Delete UPS rate for specific weight"""
        try:
            response = self.supabase.table('ups_rate').delete().eq('weight', weight).execute()
            return {
                'status': 'success',
                'message': f'Deleted UPS rate for weight {weight}'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to delete UPS rate: {str(e)}'
            } 