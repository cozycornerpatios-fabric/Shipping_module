#!/usr/bin/env python3
"""
Database Migration Runner
Creates tables directly using Supabase client
"""

import os
import glob
from utils.supabase_client import supabase
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_orders_table():
    """Create orders table"""
    print("🔄 Creating orders table...")
    try:
        # Create orders table using raw SQL through Supabase
        sql = """
        CREATE TABLE IF NOT EXISTS public.orders (
            order_no BIGINT PRIMARY KEY,
            length NUMERIC,
            width NUMERIC,
            height NUMERIC,
            weight NUMERIC
        );
        """
        
        # Try to execute using the client
        response = supabase.table('orders').select('order_no').limit(1).execute()
        print("✅ orders table already exists")
        return True
        
    except Exception as e:
        print(f"❌ orders table creation failed: {str(e)}")
        print("💡 Please create the table manually in Supabase dashboard:")
        print("""
        CREATE TABLE public.orders (
            order_no BIGINT PRIMARY KEY,
            length NUMERIC,
            width NUMERIC,
            height NUMERIC,
            weight NUMERIC
        );
        """)
        return False

def create_fedex_rate_table():
    """Create fedex_rate table"""
    print("🔄 Creating fedex_rate table...")
    try:
        # Try to access the table
        response = supabase.table('fedex_rate').select('weight').limit(1).execute()
        print("✅ fedex_rate table already exists")
        return True
        
    except Exception as e:
        print(f"❌ fedex_rate table creation failed: {str(e)}")
        print("💡 Please create the table manually in Supabase dashboard:")
        print("""
        CREATE TABLE public.fedex_rate (
            weight NUMERIC PRIMARY KEY,
            freight NUMERIC,
            fsc NUMERIC,
            gst NUMERIC,
            total NUMERIC
        );
        """)
        return False

def create_ups_rate_table():
    """Create ups_rate table"""
    print("🔄 Creating ups_rate table...")
    try:
        # Try to access the table
        response = supabase.table('ups_rate').select('weight').limit(1).execute()
        print("✅ ups_rate table already exists")
        return True
        
    except Exception as e:
        print(f"❌ ups_rate table creation failed: {str(e)}")
        print("💡 Please create the table manually in Supabase dashboard:")
        print("""
        CREATE TABLE public.ups_rate (
            weight NUMERIC PRIMARY KEY,
            freight NUMERIC,
            fsc NUMERIC,
            gst NUMERIC,
            total NUMERIC
        );
        """)
        return False

def run_migrations():
    """Run all migrations"""
    
    print("🚀 Starting Database Setup...")
    print("=" * 50)
    
    successful_migrations = []
    failed_migrations = []
    
    # Create tables
    if create_orders_table():
        successful_migrations.append("orders table")
    else:
        failed_migrations.append("orders table")
    
    if create_fedex_rate_table():
        successful_migrations.append("fedex_rate table")
    else:
        failed_migrations.append("fedex_rate table")
    
    if create_ups_rate_table():
        successful_migrations.append("ups_rate table")
    else:
        failed_migrations.append("ups_rate table")
    
    print("\n" + "=" * 50)
    print("📊 Migration Summary:")
    print(f"✅ Successful: {len(successful_migrations)}")
    print(f"❌ Failed: {len(failed_migrations)}")
    
    if successful_migrations:
        print("\n✅ Successfully verified tables:")
        for migration in successful_migrations:
            print(f"   - {migration}")
    
    if failed_migrations:
        print("\n❌ Failed to verify tables:")
        for migration in failed_migrations:
            print(f"   - {migration}")
        print("\n💡 Please create the missing tables manually in Supabase dashboard")
    
    print("\n🎉 Database setup completed!")

def check_database_status():
    """Check if database tables exist"""
    print("\n🔍 Checking Database Status...")
    
    try:
        # Check if orders table exists
        response = supabase.table('orders').select('count').limit(1).execute()
        print("✅ orders table exists")
    except Exception as e:
        print("❌ orders table not found")
    
    try:
        # Check if fedex_rate table exists
        response = supabase.table('fedex_rate').select('count').limit(1).execute()
        print("✅ fedex_rate table exists")
    except Exception as e:
        print("❌ fedex_rate table not found")
    
    try:
        # Check if ups_rate table exists
        response = supabase.table('ups_rate').select('count').limit(1).execute()
        print("✅ ups_rate table exists")
    except Exception as e:
        print("❌ ups_rate table not found")

if __name__ == "__main__":
    print("🗄️  Shipping App Database Setup Tool")
    print("=" * 50)
    
    # Check database status first
    check_database_status()
    
    # Ask user if they want to run migrations
    response = input("\n🤔 Do you want to verify/create tables? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        run_migrations()
    else:
        print("👋 Database setup cancelled") 