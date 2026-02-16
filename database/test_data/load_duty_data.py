"""
Load seed data for duty and tax calculations
Includes countries, HS codes for steel and aluminum, and tariff rates
Based on Section 232 (steel/aluminum) and Section 301 (China) tariffs effective Dec 24, 2025
"""
import sys
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from database import models
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine and session
db_path = project_root / 'database' / 'db.sqlite'
engine = create_engine(f'sqlite:///{db_path}')
Session = sessionmaker(bind=engine)
session = Session()

def load_countries():
    """Load country data"""
    countries = [
        {'code': 'US', 'name': 'United States', 'region': 'North America'},
        {'code': 'DE', 'name': 'Germany', 'region': 'European Union'},
        {'code': 'CN', 'name': 'China', 'region': 'Asia'},
        {'code': 'CA', 'name': 'Canada', 'region': 'North America'},
        {'code': 'MX', 'name': 'Mexico', 'region': 'North America'},
        {'code': 'JP', 'name': 'Japan', 'region': 'Asia'},
        {'code': 'KR', 'name': 'South Korea', 'region': 'Asia'},
        {'code': 'BR', 'name': 'Brazil', 'region': 'South America'},
        {'code': 'IN', 'name': 'India', 'region': 'Asia'},
    ]
    
    for country_data in countries:
        country = models.Country(**country_data)
        session.add(country)
    
    session.commit()
    print("✅ Countries loaded")

def load_hs_codes():
    """Load HS codes for steel and aluminum products"""
    hs_codes = [
        # Steel products (Chapter 72)
        {
            'code': '7208.10.00',
            'description': 'Flat-rolled products of iron or non-alloy steel, in coils, hot-rolled',
            'category': 'Steel',
            'notes': 'Hot-rolled steel coils'
        },
        {
            'code': '7208.25.00',
            'description': 'Flat-rolled products of iron or non-alloy steel, pickled, not clad',
            'category': 'Steel',
            'notes': 'Pickled steel sheets'
        },
        {
            'code': '7208.51.00',
            'description': 'Flat-rolled products of iron or non-alloy steel, not in coils, width >= 600mm',
            'category': 'Steel',
            'notes': 'Steel plates and sheets'
        },
        {
            'code': '7210.49.00',
            'description': 'Flat-rolled products of iron or non-alloy steel, plated or coated with zinc',
            'category': 'Steel',
            'notes': 'Galvanized steel'
        },
        {
            'code': '7213.10.00',
            'description': 'Bars and rods, hot-rolled, in irregularly wound coils, of iron or non-alloy steel',
            'category': 'Steel',
            'notes': 'Steel wire rod'
        },
        {
            'code': '7214.20.00',
            'description': 'Bars and rods of iron or non-alloy steel, forged',
            'category': 'Steel',
            'notes': 'Forged steel bars'
        },
        # Aluminum products (Chapter 76)
        {
            'code': '7601.10.00',
            'description': 'Aluminum, not alloyed, unwrought',
            'category': 'Aluminum',
            'notes': 'Primary aluminum ingots'
        },
        {
            'code': '7601.20.00',
            'description': 'Aluminum alloys, unwrought',
            'category': 'Aluminum',
            'notes': 'Aluminum alloy ingots'
        },
        {
            'code': '7606.11.00',
            'description': 'Aluminum plates, sheets and strip, rectangular, not alloyed, thickness > 0.2mm',
            'category': 'Aluminum',
            'notes': 'Aluminum sheet'
        },
        {
            'code': '7606.12.00',
            'description': 'Aluminum plates, sheets and strip, rectangular, alloys, thickness > 0.2mm',
            'category': 'Aluminum',
            'notes': 'Aluminum alloy sheet'
        },
        {
            'code': '7607.11.00',
            'description': 'Aluminum foil, not backed, rolled but not further worked, thickness <= 0.2mm',
            'category': 'Aluminum',
            'notes': 'Aluminum foil'
        },
        {
            'code': '7608.10.00',
            'description': 'Aluminum tubes and pipes, not alloyed',
            'category': 'Aluminum',
            'notes': 'Aluminum pipes'
        },
    ]
    
    for hs_data in hs_codes:
        hs_code = models.HSCode(**hs_data)
        session.add(hs_code)
    
    session.commit()
    print("✅ HS Codes loaded")

def load_tariff_rates():
    """
    Load tariff rates based on Section 232 and 301 tariffs
    
    Section 232: Steel and Aluminum tariffs (25% and 10% respectively)
    Section 301: Additional China tariffs (25% on many products)
    Effective date: December 24, 2025
    """
    
    # Get countries
    us = session.query(models.Country).filter_by(code='US').first()
    de = session.query(models.Country).filter_by(code='DE').first()
    cn = session.query(models.Country).filter_by(code='CN').first()
    ca = session.query(models.Country).filter_by(code='CA').first()
    mx = session.query(models.Country).filter_by(code='MX').first()
    
    # Get HS codes
    steel_codes = session.query(models.HSCode).filter_by(category='Steel').all()
    aluminum_codes = session.query(models.HSCode).filter_by(category='Aluminum').all()
    
    effective_date = date(2025, 12, 24)
    
    tariff_rates = []
    
    # Section 232 Steel Tariffs (25%) - Applied to imports into US
    for hs_code in steel_codes:
        # Germany to US - 25% steel tariff
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': de.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('25.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'Section 232 Steel Tariff',
            'notes': 'US tariff on steel imports for national security'
        })
        
        # China to US - 25% steel tariff + 25% Section 301
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': cn.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('25.0'),
            'additional_tax': Decimal('25.0'),
            'effective_date': effective_date,
            'program_name': 'Section 232 Steel + Section 301 China',
            'notes': 'Combined US tariffs on Chinese steel'
        })
        
        # Canada to US - Exempt from Section 232 (0%)
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': ca.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('0.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'USMCA Exemption',
            'notes': 'Canada exempt from Section 232 under USMCA'
        })
        
        # Mexico to US - Exempt from Section 232 (0%)
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': mx.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('0.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'USMCA Exemption',
            'notes': 'Mexico exempt from Section 232 under USMCA'
        })
    
    # Section 232 Aluminum Tariffs (10%) - Applied to imports into US
    for hs_code in aluminum_codes:
        # Germany to US - 10% aluminum tariff
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': de.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('10.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'Section 232 Aluminum Tariff',
            'notes': 'US tariff on aluminum imports for national security'
        })
        
        # China to US - 10% aluminum tariff + 25% Section 301
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': cn.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('10.0'),
            'additional_tax': Decimal('25.0'),
            'effective_date': effective_date,
            'program_name': 'Section 232 Aluminum + Section 301 China',
            'notes': 'Combined US tariffs on Chinese aluminum'
        })
        
        # Canada to US - Exempt from Section 232 (0%)
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': ca.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('0.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'USMCA Exemption',
            'notes': 'Canada exempt from Section 232 under USMCA'
        })
        
        # Mexico to US - Exempt from Section 232 (0%)
        tariff_rates.append({
            'hs_code_id': hs_code.id,
            'origin_country_id': mx.id,
            'destination_country_id': us.id,
            'duty_rate': Decimal('0.0'),
            'additional_tax': Decimal('0.0'),
            'effective_date': effective_date,
            'program_name': 'USMCA Exemption',
            'notes': 'Mexico exempt from Section 232 under USMCA'
        })
    
    # Load all tariff rates
    for tariff_data in tariff_rates:
        tariff = models.TariffRate(**tariff_data)
        session.add(tariff)
    
    session.commit()
    print(f"✅ {len(tariff_rates)} Tariff rates loaded")

def main():
    """Load all seed data"""
    print("\n🚀 Loading Duty Calculation Seed Data...")
    print("=" * 60)
    
    try:
        load_countries()
        load_hs_codes()
        load_tariff_rates()
        
        print("=" * 60)
        print("✅ All seed data loaded successfully!\n")
        
        # Print summary
        country_count = session.query(models.Country).count()
        hs_code_count = session.query(models.HSCode).count()
        tariff_count = session.query(models.TariffRate).count()
        
        print(f"📊 Summary:")
        print(f"   - Countries: {country_count}")
        print(f"   - HS Codes: {hs_code_count}")
        print(f"   - Tariff Rates: {tariff_count}")
        print()
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == '__main__':
    main()
