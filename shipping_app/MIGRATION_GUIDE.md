# Database Migration Guide

This guide explains how to set up your Supabase database tables for the shipping application.

## 🗄️ **Database Tables**

Your application needs these tables:
1. **carrier_rates** - Stores shipping rates for different carriers
2. **shipment_overrides** - Stores manual carrier overrides
3. **shipping_history** - Tracks calculation history

## 🚀 **Option 1: Automated Migration (Recommended)**

Run the migration script:
```bash
python run_migrations.py
```

This will:
- Check your database status
- Run all migration files automatically
- Provide detailed feedback

## 🛠️ **Option 2: Manual Migration via Supabase Dashboard**

If the automated migration doesn't work, you can run the SQL manually:

### **Step 1: Go to Supabase Dashboard**
1. Visit [supabase.com](https://supabase.com)
2. Sign in and select your project
3. Go to **SQL Editor**

### **Step 2: Run Migration Files**

**Migration 1: Create carrier_rates table**
```sql
-- Copy and paste the contents of migrations/001_create_carrier_rates_table.sql
```

**Migration 2: Create shipment_overrides table**
```sql
-- Copy and paste the contents of migrations/002_create_shipment_overrides_table.sql
```

**Migration 3: Create shipping_history table**
```sql
-- Copy and paste the contents of migrations/003_create_shipping_history_table.sql
```

## 📊 **Verify Tables**

After running migrations, you can verify tables exist:

### **Check via Supabase Dashboard:**
1. Go to **Table Editor**
2. You should see:
   - `carrier_rates`
   - `shipment_overrides`
   - `shipping_history`

### **Check via API:**
```bash
curl http://127.0.0.1:5000/health
```

Look for database connection status in the response.

## 🔧 **Troubleshooting**

### **If Migration Fails:**
1. Check your Supabase connection
2. Verify your API key has write permissions
3. Try running SQL manually in the dashboard

### **If Tables Don't Appear:**
1. Refresh the Supabase dashboard
2. Check the SQL editor for error messages
3. Verify your database URL and key are correct

## 📝 **Migration Files**

- `001_create_carrier_rates_table.sql` - Creates carrier rates table with sample data
- `002_create_shipment_overrides_table.sql` - Creates overrides table
- `003_create_shipping_history_table.sql` - Creates history tracking table

## 🎯 **Next Steps**

After successful migration:
1. Test your API endpoints
2. Verify data is being stored correctly
3. Check that calculations work with real data

## 📞 **Need Help?**

If you encounter issues:
1. Check the migration script output
2. Review Supabase dashboard logs
3. Verify your environment variables are set correctly 