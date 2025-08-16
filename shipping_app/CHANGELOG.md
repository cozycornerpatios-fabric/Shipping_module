# Shipping App Changelog

## Version 2.0.0 - Major Restructure (2025-01-27)

### 🗄️ Database Changes

#### New Table Structure
- **Removed**: `carrier_rates`, `shipment_overrides`, `shipping_history` tables
- **Added**: 
  - `public.orders` - Stores package information with dimensions and weight
  - `public.fedex_rate` - Stores FedEx shipping rates by weight
  - `public.ups_rate` - Stores UPS shipping rates by weight

#### Migration Files
- `001_create_orders_table.sql` - Creates orders table
- `002_create_fedex_rate_table.sql` - Creates FedEx rates table  
- `003_create_ups_rate_table.sql` - Creates UPS rates table

### 🔧 Backend Changes

#### Models (`models/database_models.py`)
- **Removed**: `CarrierRate`, `ShipmentOverride`, `ShippingCalculation`
- **Added**: `Order`, `FedexRate`, `UpsRate`, `ShippingComparison`

#### Services
- **CarrierRateService** (`services/carrier_rate_service.py`):
  - Updated to work with separate FedEx and UPS rate tables
  - Added methods: `get_fedex_rates()`, `get_ups_rates()`, `get_fedex_rate_by_weight()`, `get_ups_rate_by_weight()`
  - Added CRUD operations for both rate tables

- **ShippingService** (`services/shipping_service.py`):
  - Completely restructured for order-based operations
  - Added order management: `get_all_orders()`, `create_order()`, `update_order()`, `delete_order()`
  - Added shipping comparison using complex SQL query
  - Removed old shipment override functionality

#### Controllers
- **CarrierController** (`controllers/carrier_controller.py`):
  - Updated for new rate table structure
  - Added separate endpoints for FedEx and UPS operations

- **ShippingController** (`controllers/shipping_controller.py`):
  - Completely restructured for order management
  - Added order CRUD operations
  - Added shipping comparison endpoints

#### Routes
- **Carrier Routes** (`routes/carrier_routes.py`):
  - `/api/carrier/rates/fedex` - FedEx rate operations
  - `/api/carrier/rates/ups` - UPS rate operations
  - Added weight-based rate endpoints

- **Shipping Routes** (`routes/shipping_routes.py`):
  - `/api/shipping/orders` - Order management
  - `/api/shipping/comparison` - Shipping comparison
  - `/api/shipping/calculate/<order_no>` - Calculate shipping for specific order

### 🚀 New API Endpoints

#### Carrier Management
- `GET /api/carrier/rates` - Get all rates from both carriers
- `GET /api/carrier/rates/fedex` - Get all FedEx rates
- `GET /api/carrier/rates/ups` - Get all UPS rates
- `POST /api/carrier/rates/fedex` - Add/update FedEx rate
- `POST /api/carrier/rates/ups` - Add/update UPS rate
- `GET /api/carrier/rates/fedex/<weight>` - Get FedEx rate by weight
- `GET /api/carrier/rates/ups/<weight>` - Get UPS rate by weight
- `DELETE /api/carrier/rates/fedex/<weight>` - Delete FedEx rate
- `DELETE /api/carrier/rates/ups/<weight>` - Delete UPS rate

#### Order Management
- `GET /api/shipping/orders` - Get all orders
- `POST /api/shipping/orders` - Create new order
- `GET /api/shipping/orders/<order_no>` - Get specific order
- `PUT /api/shipping/orders/<order_no>` - Update order
- `DELETE /api/shipping/orders/<order_no>` - Delete order

#### Shipping Comparison
- `GET /api/shipping/comparison` - Get shipping comparison for all orders
- `GET /api/shipping/comparison/<order_no>` - Get shipping comparison for specific order
- `GET /api/shipping/calculate/<order_no>` - Calculate shipping for specific order

### 📊 Shipping Comparison Query

Added complex SQL query that:
1. Computes dimensional weight: `(length * width * height) / 166.0`
2. Rounds up to next whole pound using `CEIL()`
3. Determines billable weight using `GREATEST(actual_weight, dim_weight)`
4. Joins with rate tables on billable weight
5. Compares FedEx vs UPS costs
6. Returns detailed comparison with cost differences

### 🧪 Testing

- Added `test_new_structure.py` for testing the updated backend
- Tests cover all major endpoints and functionality
- Includes sample data creation and validation

### 📝 Documentation

- Updated API documentation in root endpoint
- Added comprehensive changelog
- Updated query documentation in `queries/README.md`

### 🔄 Migration Notes

To migrate from v1.0 to v2.0:

1. **Run new migrations** to create the updated table structure
2. **Migrate existing data** from old tables to new structure (if needed)
3. **Update frontend** to use new API endpoints
4. **Test thoroughly** using the provided test script

### 🎯 Key Benefits

- **Simplified data model** with direct weight-based rate lookup
- **Better performance** with optimized table structure
- **Cleaner API** with logical endpoint organization
- **Enhanced shipping comparison** with dimensional weight calculations
- **Improved maintainability** with separated concerns 