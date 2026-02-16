# Steel and Aluminum Duty and Tax Calculator

## Overview

A fully functional application for calculating import duties and taxes on steel and aluminum products based on:
- HS Codes (Harmonized System codes)
- Country of origin
- Destination country (US)
- Declared value

Effective date: **December 24, 2025**

## Tariff Programs Implemented

### Section 232 Tariffs (National Security)
- **Steel imports**: 25% duty
- **Aluminum imports**: 10% duty
- **Exemptions**: Canada and Mexico (USMCA members)

### Section 301 Tariffs (China)
- **Additional 25% tax** on Chinese imports
- **Combined with Section 232** tariffs

## Test Results Summary

| Product | Origin | Destination | Base Duty | Additional Tax | Total | Amount on $100K |
|---------|--------|-------------|-----------|----------------|-------|-----------------|
| Steel (7208.10.00) | Germany | US | 25.0% | 0.0% | 25.0% | $25,000 |
| Steel (7208.10.00) | China | US | 25.0% | 25.0% | 50.0% | $50,000 |
| Steel (7208.10.00) | Canada | US | 0.0% | 0.0% | 0.0% | $0 |
| Aluminum (7601.10.00) | Germany | US | 10.0% | 0.0% | 10.0% | $10,000 |
| Aluminum (7601.10.00) | China | US | 10.0% | 25.0% | 35.0% | $35,000 |

## Database Schema

### Tables Created

1. **Country** - Country information (US, DE, CN, CA, MX, etc.)
   - id, code, name, region

2. **HSCode** - Harmonized System product codes
   - id, code, description, category, notes
   - 12 HS codes for steel and aluminum products

3. **TariffRate** - Tariff rates by HS code, origin, and destination
   - id, hs_code_id, origin_country_id, destination_country_id
   - duty_rate, additional_tax, effective_date, end_date
   - program_name, notes
   - 48 tariff rates loaded

4. **DutyCalculation** - Calculation history and audit trail
   - id, hs_code_id, origin_country_id, destination_country_code
   - value_amount, duty_rate, additional_tax
   - duty_amount, tax_amount, total_amount (auto-calculated)
   - calculation_date, program_applied, notes

## Business Logic Rules

Implemented in `logic/logic_discovery/duty_calculations.py`:

1. **Duty Amount Calculation**: `duty_amount = value_amount × (duty_rate / 100)`
2. **Tax Amount Calculation**: `tax_amount = value_amount × (additional_tax / 100)`
3. **Total Calculation**: `total_amount = duty_amount + tax_amount`
4. **Audit Logging**: Automatic logging of all calculations

## API Endpoint

### CalculateDuty Endpoint

**URL**: `POST /api/DutyCalculatorEndpoint/CalculateDuty`

**Request Format**:
```json
{
  "meta": {
    "args": {
      "data": {
        "hs_code": "7208.10.00",
        "origin_country": "DE",
        "destination_country": "US",
        "value": 100000.00
      }
    }
  }
}
```

**Response Format**:
```json
{
  "meta": {
    "result": {
      "calculation_id": 1,
      "hs_code": {
        "code": "7208.10.00",
        "description": "Flat-rolled products of iron or non-alloy steel, in coils, hot-rolled",
        "category": "Steel"
      },
      "route": {
        "origin": "Germany",
        "origin_code": "DE",
        "destination": "United States",
        "destination_code": "US"
      },
      "tariff_program": {
        "name": "Section 232 Steel Tariff",
        "duty_rate": 25.0,
        "additional_tax": 0.0,
        "effective_date": "2025-12-24"
      },
      "calculation": {
        "declared_value": 100000.0,
        "duty_amount": 25000.0,
        "tax_amount": 0.0,
        "total_amount": 25000.0,
        "currency": "USD"
      },
      "breakdown": {
        "base_duty": "25.0% of $100000.0 = $25000.0",
        "additional_tax": "0.0% of $100000.0 = $0.0",
        "total": "$25000.0"
      },
      "notes": "US tariff on steel imports for national security"
    }
  }
}
```

## Testing Examples

### Example 1: German Steel to US
```bash
curl -X POST "http://localhost:5656/api/DutyCalculatorEndpoint/CalculateDuty" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{
    "meta": {
      "args": {
        "data": {
          "hs_code": "7208.10.00",
          "origin_country": "DE",
          "destination_country": "US",
          "value": 100000.00
        }
      }
    }
  }'
```
**Result**: $25,000 duty (25% Section 232 tariff)

### Example 2: Chinese Steel to US
```bash
curl -X POST "http://localhost:5656/api/DutyCalculatorEndpoint/CalculateDuty" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{
    "meta": {
      "args": {
        "data": {
          "hs_code": "7208.10.00",
          "origin_country": "CN",
          "destination_country": "US",
          "value": 100000.00
        }
      }
    }
  }'
```
**Result**: $50,000 total ($25,000 duty + $25,000 additional tax)

### Example 3: German Aluminum to US
```bash
curl -X POST "http://localhost:5656/api/DutyCalculatorEndpoint/CalculateDuty" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{
    "meta": {
      "args": {
        "data": {
          "hs_code": "7601.10.00",
          "origin_country": "DE",
          "destination_country": "US",
          "value": 100000.00
        }
      }
    }
  }'
```
**Result**: $10,000 duty (10% Section 232 aluminum tariff)

### Example 4: Chinese Aluminum to US
```bash
curl -X POST "http://localhost:5656/api/DutyCalculatorEndpoint/CalculateDuty" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{
    "meta": {
      "args": {
        "data": {
          "hs_code": "7601.10.00",
          "origin_country": "CN",
          "destination_country": "US",
          "value": 100000.00
        }
      }
    }
  }'
```
**Result**: $35,000 total ($10,000 duty + $25,000 additional tax)

### Example 5: Canadian Steel to US (USMCA Exemption)
```bash
curl -X POST "http://localhost:5656/api/DutyCalculatorEndpoint/CalculateDuty" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{
    "meta": {
      "args": {
        "data": {
          "hs_code": "7208.10.00",
          "origin_country": "CA",
          "destination_country": "US",
          "value": 100000.00
        }
      }
    }
  }'
```
**Result**: $0 (Canada exempt under USMCA)

## Available HS Codes

### Steel Products (Chapter 72)
- **7208.10.00** - Hot-rolled steel coils
- **7208.25.00** - Pickled steel sheets
- **7208.51.00** - Steel plates and sheets (width >= 600mm)
- **7210.49.00** - Galvanized steel
- **7213.10.00** - Steel wire rod
- **7214.20.00** - Forged steel bars

### Aluminum Products (Chapter 76)
- **7601.10.00** - Primary aluminum ingots (not alloyed)
- **7601.20.00** - Aluminum alloy ingots
- **7606.11.00** - Aluminum sheet (not alloyed)
- **7606.12.00** - Aluminum alloy sheet
- **7607.11.00** - Aluminum foil
- **7608.10.00** - Aluminum pipes (not alloyed)

## Countries Supported

- **US** - United States (destination)
- **DE** - Germany (EU member)
- **CN** - China
- **CA** - Canada (USMCA member)
- **MX** - Mexico (USMCA member)
- **JP** - Japan
- **KR** - South Korea
- **BR** - Brazil
- **IN** - India

## Admin UI

Access the Admin UI at: **http://localhost:5656/admin-app**

You can:
- View and edit Countries
- View and edit HS Codes
- View and edit Tariff Rates
- View calculation history in DutyCalculation

## Swagger API Documentation

Interactive API documentation available at: **http://localhost:5656/api**

## Features

✅ **Automatic Calculations** - Business logic automatically calculates duty, tax, and total amounts  
✅ **Audit Trail** - All calculations stored in DutyCalculation table with timestamps  
✅ **Multi-country Support** - Support for multiple origin countries and tariff programs  
✅ **Program Attribution** - Tracks which tariff program (Section 232, Section 301, USMCA) applies  
✅ **RESTful API** - Standard JSON:API format with detailed responses  
✅ **Admin Interface** - Web UI for managing reference data  
✅ **Validation** - Comprehensive error handling for invalid inputs  

## Technical Stack

- **Backend**: Python, Flask, SQLAlchemy
- **Database**: SQLite (production could use PostgreSQL, MySQL, etc.)
- **API Framework**: SAFRS (JSON:API compliant)
- **Business Logic**: LogicBank (declarative rules engine)
- **Admin UI**: React-based auto-generated interface

## Files Created

1. **Database Models**: `database/models.py` (Country, HSCode, TariffRate, DutyCalculation)
2. **Migration**: `database/alembic/versions/875b3714053d_add_duty_and_tax_calculation_tables.py`
3. **Seed Data**: `database/test_data/load_duty_data.py`
4. **Business Logic**: `logic/logic_discovery/duty_calculations.py`
5. **API Service**: `api/api_discovery/duty_calculator_service.py`
6. **Documentation**: `DUTY_CALCULATOR_README.md` (this file)

## Next Steps

Potential enhancements:
- Add more countries and bilateral trade agreements
- Implement anti-dumping duties
- Add quota management
- Include product-specific exceptions
- Add batch calculation endpoint
- Create reporting dashboard
- Export calculation history to Excel/PDF
- Add email notifications for calculations

## Support

For questions or issues, refer to the API Logic Server documentation at:
https://apilogicserver.github.io/Docs/
