"""
Business logic for Duty and Tax Calculations
Calculates duty amounts, tax amounts, and totals based on declared values and rates
"""
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models
import decimal

def declare_logic():
    """
    Business logic rules for duty and tax calculations
    
    These rules automatically calculate:
    - Duty amount based on value and duty rate
    - Tax amount based on value and additional tax rate
    - Total amount (duty + tax)
    """
    
    # Calculate duty_amount = value_amount * (duty_rate / 100)
    def calculate_duty_amount(row: models.DutyCalculation, old_row, logic_row: LogicRow):
        if row.value_amount and row.duty_rate:
            row.duty_amount = round(row.value_amount * (row.duty_rate / decimal.Decimal('100.0')), 2)
        else:
            row.duty_amount = decimal.Decimal('0.0')
    
    Rule.early_row_event(
        on_class=models.DutyCalculation,
        calling=calculate_duty_amount
    )
    
    # Calculate tax_amount = value_amount * (additional_tax / 100)
    def calculate_tax_amount(row: models.DutyCalculation, old_row, logic_row: LogicRow):
        if row.value_amount and row.additional_tax:
            row.tax_amount = round(row.value_amount * (row.additional_tax / decimal.Decimal('100.0')), 2)
        else:
            row.tax_amount = decimal.Decimal('0.0')
    
    Rule.early_row_event(
        on_class=models.DutyCalculation,
        calling=calculate_tax_amount
    )
    
    # Calculate total_amount = duty_amount + tax_amount
    def calculate_total_amount(row: models.DutyCalculation, old_row, logic_row: LogicRow):
        duty = row.duty_amount or decimal.Decimal('0.0')
        tax = row.tax_amount or decimal.Decimal('0.0')
        row.total_amount = round(duty + tax, 2)
    
    Rule.early_row_event(
        on_class=models.DutyCalculation,
        calling=calculate_total_amount
    )
    
    # Log the calculation for audit purposes
    def log_duty_calculation(row: models.DutyCalculation, old_row: models.DutyCalculation, logic_row: LogicRow):
        """Log duty calculation details"""
        if row.duty_amount is not None and row.total_amount is not None:
            logic_row.log(
                f"💰 Duty Calculation: HS Code {row.hs_code.code} from {row.origin_country.name} "
                f"→ Value: ${row.value_amount:.2f}, "
                f"Duty ({row.duty_rate}%): ${row.duty_amount:.2f}, "
                f"Tax ({row.additional_tax}%): ${row.tax_amount:.2f}, "
                f"Total: ${row.total_amount:.2f}"
            )
    
    Rule.commit_row_event(
        on_class=models.DutyCalculation,
        calling=log_duty_calculation
    )
