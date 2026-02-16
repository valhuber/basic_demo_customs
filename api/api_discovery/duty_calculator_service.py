"""
Duty and Tax Calculation API Service

Provides endpoint to calculate import duties and taxes based on:
- HS Code (Harmonized System code)
- Country of origin
- Destination country (typically US)
- Declared value

Returns detailed breakdown of duty and tax calculations.
"""
from flask import request
from safrs import jsonapi_rpc
import safrs
from database import models
from sqlalchemy import and_
from datetime import datetime
import logging

app_logger = logging.getLogger("api_logic_server_app")

def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators = []):
    """Register the DutyCalculator service"""
    api.expose_object(DutyCalculatorEndpoint)

class DutyCalculatorEndpoint(safrs.JABase):
    """
    Duty and Tax Calculator API
    
    Calculate import duties and taxes for steel and aluminum products
    based on current US tariff programs (Section 232 and Section 301).
    """
    
    @classmethod
    @jsonapi_rpc(http_methods=["POST"])
    def CalculateDuty(self, *args, **kwargs):
        """ # yaml creates Swagger description
            args :
                data:
                    hs_code: "7208.10.00"
                    origin_country: "DE"
                    destination_country: "US"
                    value: 100000.00
            ---
        
        Calculate import duties and taxes for a shipment.
        
        Supports steel and aluminum products under Section 232 tariffs
        and Section 301 China tariffs effective December 24, 2025.
        
        Returns detailed breakdown including duty rate, additional taxes,
        and total amount owed.
        """
        db = safrs.DB
        session = db.session
        
        try:
            # Extract request parameters
            request_data = request.json["meta"]["args"]["data"]
            hs_code_str = request_data.get('hs_code')
            origin_country_code = request_data.get('origin_country')
            destination_country_code = request_data.get('destination_country', 'US')
            value_amount = float(request_data.get('value', 0))
            
            app_logger.info(f"CalculateDuty: HS {hs_code_str} from {origin_country_code} to {destination_country_code}, Value: ${value_amount}")
            
            # Validate inputs
            if not all([hs_code_str, origin_country_code, value_amount]):
                return {
                    "error": "Missing required parameters",
                    "details": "hs_code, origin_country, and value are required"
                }, 400
            
            # Look up HS Code
            hs_code = session.query(models.HSCode).filter_by(code=hs_code_str).first()
            if not hs_code:
                return {
                    "error": "Invalid HS Code",
                    "details": f"HS Code {hs_code_str} not found in database"
                }, 404
            
            # Look up origin country
            origin_country = session.query(models.Country).filter_by(code=origin_country_code).first()
            if not origin_country:
                return {
                    "error": "Invalid origin country",
                    "details": f"Country code {origin_country_code} not found"
                }, 404
            
            # Look up destination country
            destination_country = session.query(models.Country).filter_by(code=destination_country_code).first()
            if not destination_country:
                return {
                    "error": "Invalid destination country",
                    "details": f"Country code {destination_country_code} not found"
                }, 404
            
            # Find applicable tariff rate (most recent effective rate)
            tariff_rate = session.query(models.TariffRate).filter(
                and_(
                    models.TariffRate.hs_code_id == hs_code.id,
                    models.TariffRate.origin_country_id == origin_country.id,
                    models.TariffRate.destination_country_id == destination_country.id,
                    models.TariffRate.effective_date <= datetime.now().date(),
                    (models.TariffRate.end_date.is_(None) | (models.TariffRate.end_date >= datetime.now().date()))
                )
            ).order_by(models.TariffRate.effective_date.desc()).first()
            
            if not tariff_rate:
                return {
                    "error": "No tariff rate found",
                    "details": f"No active tariff for HS {hs_code_str} from {origin_country_code} to {destination_country_code}"
                }, 404
            
            # Create duty calculation record (business logic will auto-calculate amounts)
            duty_calc = models.DutyCalculation(
                hs_code_id=hs_code.id,
                origin_country_id=origin_country.id,
                destination_country_code=destination_country_code,
                value_amount=value_amount,
                duty_rate=tariff_rate.duty_rate,
                additional_tax=tariff_rate.additional_tax or 0.0,
                calculation_date=datetime.now(),
                program_applied=tariff_rate.program_name,
                notes=f"Calculated via API on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            
            session.add(duty_calc)
            session.flush()  # Trigger business logic calculations
            
            # Prepare detailed response
            response = {
                "calculation_id": duty_calc.id,
                "hs_code": {
                    "code": hs_code.code,
                    "description": hs_code.description,
                    "category": hs_code.category
                },
                "route": {
                    "origin": origin_country.name,
                    "origin_code": origin_country.code,
                    "destination": destination_country.name,
                    "destination_code": destination_country.code
                },
                "tariff_program": {
                    "name": tariff_rate.program_name,
                    "duty_rate": float(tariff_rate.duty_rate),
                    "additional_tax": float(tariff_rate.additional_tax or 0),
                    "effective_date": tariff_rate.effective_date.isoformat()
                },
                "calculation": {
                    "declared_value": float(duty_calc.value_amount),
                    "duty_amount": float(duty_calc.duty_amount),
                    "tax_amount": float(duty_calc.tax_amount),
                    "total_amount": float(duty_calc.total_amount),
                    "currency": "USD"
                },
                "breakdown": {
                    "base_duty": f"{float(tariff_rate.duty_rate)}% of ${float(duty_calc.value_amount)} = ${float(duty_calc.duty_amount)}",
                    "additional_tax": f"{float(tariff_rate.additional_tax or 0)}% of ${float(duty_calc.value_amount)} = ${float(duty_calc.tax_amount)}",
                    "total": f"${float(duty_calc.total_amount)}"
                },
                "notes": tariff_rate.notes
            }
            
            session.commit()
            
            app_logger.info(f"✅ Duty calculated: Total ${duty_calc.total_amount} for shipment from {origin_country.name}")
            
            return response
            
        except Exception as e:
            app_logger.error(f"CalculateDuty error: {str(e)}")
            session.rollback()
            return {
                "error": "Calculation failed",
                "details": str(e)
            }, 500
