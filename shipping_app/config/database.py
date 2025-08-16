import os
from utils.supabase_client import supabase

class DatabaseConfig:
    """Database configuration and connection management"""
    
    @staticmethod
    def get_supabase_client():
        """Get Supabase client instance"""
        return supabase
    
    @staticmethod
    def test_connection():
        """Test database connection"""
        try:
            # Try to access Supabase auth (this will test connection without requiring RPC)
            auth_info = supabase.auth.get_session()
            return True, "Connection successful"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def get_environment_status():
        """Check if environment variables are properly set"""
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        return {
            'supabase_url_set': supabase_url is not None,
            'supabase_key_set': supabase_key is not None,
            'url_length': len(supabase_url) if supabase_url else 0,
            'key_length': len(supabase_key) if supabase_key else 0
        } 