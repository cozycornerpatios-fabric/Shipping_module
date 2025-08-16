# Shipping Rate Calculator API

A Flask application for calculating shipping rates between FedEx and UPS carriers with Excel rate management capabilities.

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
```bash
export SUPABASE_URL="your-supabase-url"
export SUPABASE_KEY="your-supabase-key"
```

### 3. Run the Application
```bash
python app.py
```

## 📡 API Endpoints

### 1. Calculate Shipping Rates
**POST** `/api/shipping/calculate-rates`

Calculate shipping rates for FedEx and UPS based on package dimensions and weight.

#### Request Body:
```json
{
    "length": 30.5,
    "width": 20.3,
    "height": 15.7,
    "weight": 2.3
}
```

#### Response:
```json
{
    "status": "success",
    "data": {
        "input_weight_kg": 2.3,
        "fedex": {
            "original_dimensions_cm": {
                "length": 30.5,
                "width": 20.3,
                "height": 15.7
            },
            "volumetric_weight_kg": 1.62,
            "billable_weight_kg": 2.3,
            "final_weight_kg": 2.5,
            "rate": 45.50,
            "available": true
        },
        "ups": {
            "original_dimensions_cm": {
                "length": 30.5,
                "width": 20.3,
                "height": 15.7
            },
            "rounded_dimensions_cm": {
                "length": 30,
                "width": 20,
                "height": 15
            },
            "volumetric_weight_kg": 1.8,
            "billable_weight_kg": 2.3,
            "final_weight_kg": 2.5,
            "rate": 42.25,
            "available": true
        }
    }
}
```

#### Usage Example:
```bash
curl -X POST http://localhost:5000/api/shipping/calculate-rates \
  -H "Content-Type: application/json" \
  -d '{
    "length": 30.5,
    "width": 20.3,
    "height": 15.7,
    "weight": 2.3
  }'
```

### 2. Update Rates from Excel
**POST** `/api/shipping/update-rates-excel`

Update carrier rates from an Excel file upload.

#### Request:
- **Content-Type:** `multipart/form-data`
- **Parameters:**
  - `file`: Excel file (.xlsx format)
  - `carrier_type`: "fedex", "ups", or "both" (optional, defaults to "both")

#### Response:
```json
{
    "status": "success",
    "message": "Successfully updated both carriers: 150 FedEx rates, 200 UPS rates",
    "data": {
        "fedex": {
            "carrier": "FedEx",
            "imported_count": 150,
            "skipped_count": 5
        },
        "ups": {
            "carrier": "UPS",
            "imported_count": 200,
            "skipped_count": 3
        }
    }
}
```

#### Usage Examples:

**Update Both Carriers:**
```bash
curl -X POST http://localhost:5000/api/shipping/update-rates-excel \
  -F "file=@Shipment Compare Sheet.xlsx" \
  -F "carrier_type=both"
```

**Update Only FedEx:**
```bash
curl -X POST http://localhost:5000/api/shipping/update-rates-excel \
  -F "file=@Shipment Compare Sheet.xlsx" \
  -F "carrier_type=fedex"
```

**Update Only UPS:**
```bash
curl -X POST http://localhost:5000/api/shipping/update-rates-excel \
  -F "file=@Shipment Compare Sheet.xlsx" \
  -F "carrier_type=ups"
```

## 📊 Rate Calculation Logic

### FedEx Calculation:
1. **Calculate volumetric weight** = `(length × width × height) / 6000`
2. **Take maximum** of input weight and volumetric weight
3. **Round up** to nearest multiple of 0.5
4. **Lookup rate** using the final weight

### UPS Calculation:
1. **Round down dimensions** to nearest integer (e.g., 66.7 → 66)
2. **Calculate volumetric weight** = `(rounded_length × rounded_width × rounded_height) / 5000`
3. **Take maximum** of input weight and volumetric weight
4. **Round up** to nearest multiple of 0.5
5. **Lookup rate** using the final weight

## 📁 Excel File Format

The application expects an Excel file with the following structure:

### FedEx Rates (3rd Sheet):
- **Column A:** Weight (kg)
- **Column B:** Freight
- **Column C:** FSC
- **Column D:** GST
- **Column E:** Total

### UPS Rates (2nd Sheet):
- **Column F:** Zone/Weight
- **Column G:** Freight
- **Column H:** FSC
- **Column I:** GST
- **Column J:** Total

## 💾 Database Schema

### FedEx Rates Table
```sql
CREATE TABLE fedex_rate (
    weight DECIMAL(10,2) PRIMARY KEY,
    freight DECIMAL(10,2) NOT NULL,
    fsc DECIMAL(10,2) NOT NULL,
    gst DECIMAL(10,2) NOT NULL,
    total DECIMAL(10,2) NOT NULL
);
```

### UPS Rates Table
```sql
CREATE TABLE ups_rate (
    weight DECIMAL(10,2) PRIMARY KEY,
    freight DECIMAL(10,2) NOT NULL,
    fsc DECIMAL(10,2) NOT NULL,
    gst DECIMAL(10,2) NOT NULL,
    total DECIMAL(10,2) NOT NULL
);
```

## 🔧 Features

### ✅ **Rate Calculation**
- Carrier-specific volumetric weight formulas
- Automatic billable weight determination
- Weight rounding to nearest 0.5 kg
- Detailed calculation breakdown

### ✅ **Excel Rate Management**
- Upload and update rates from Excel files
- Support for both carriers or individual updates
- Automatic data validation and error handling
- Detailed import statistics

### ✅ **Supabase Integration**
- Real-time database updates
- Secure rate storage
- Connection health monitoring

### ✅ **Input Validation**
- Comprehensive request validation
- Proper error handling with HTTP status codes
- Detailed error messages

## 🛠️ Development

### Project Structure
```
shipping_app/
├── app.py                 # Main Flask application
├── config/               # Database configuration
├── controllers/          # Request handling
├── routes/              # API endpoint definitions
├── services/            # Business logic
├── models/              # Data models
├── utils/               # Helper functions
└── requirements.txt     # Dependencies
```

### Adding New Features
1. Add business logic in `services/`
2. Create controllers in `controllers/`
3. Define routes in `routes/`
4. Update documentation

## 📄 License

This project is open source and available under the MIT License. 