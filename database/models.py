# coding: utf-8
from sqlalchemy import DECIMAL, DateTime  # API Logic Server GenAI assist
from sqlalchemy import Boolean, Column, DECIMAL, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

########################################################################################################################
# Classes describing database for SqlAlchemy ORM, initially created by schema introspection.
#
# Alter this file per your database maintenance policy
#    See https://apilogicserver.github.io/Docs/Project-Rebuild/#rebuilding
#
# Created:  February 16, 2026 13:46:07
# Database: sqlite:////Users/val/dev/ApiLogicServer/ApiLogicServer-dev/build_and_test/ApiLogicServer/basic_demo_customs/database/db.sqlite
# Dialect:  sqlite
#
# mypy: ignore-errors
########################################################################################################################
 
from database.system.SAFRSBaseX import SAFRSBaseX, TestBase
from flask_login import UserMixin
import safrs, flask_sqlalchemy, os
from safrs import jsonapi_attr
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped
from sqlalchemy.sql.sqltypes import NullType
from typing import List

db = SQLAlchemy() 
Base = declarative_base()  # type: flask_sqlalchemy.model.DefaultMeta
metadata = Base.metadata

#NullType = db.String  # datatype fixup
#TIMESTAMP= db.TIMESTAMP

from sqlalchemy.dialects.sqlite import *

if os.getenv('APILOGICPROJECT_NO_FLASK') is None or os.getenv('APILOGICPROJECT_NO_FLASK') == 'None':
    Base = SAFRSBaseX   # enables rules to be used outside of Flask, e.g., test data loading
else:
    Base = TestBase     # ensure proper types, so rules work for data loading
    print('*** Models.py Using TestBase ***')



class Customer(Base):  # type: ignore
    __tablename__ = 'customer'
    _s_collection_name = 'Customer'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    balance : DECIMAL = Column(DECIMAL)
    credit_limit : DECIMAL = Column(DECIMAL)
    email = Column(String)
    email_opt_out = Column(Boolean)

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="customer")



class Product(Base):  # type: ignore
    __tablename__ = 'product'
    _s_collection_name = 'Product'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    count_suppliers = Column(Integer)
    unit_price : DECIMAL = Column(DECIMAL)

    # parent relationships (access parent)

    # child relationships (access children)
    ProductSupplierList : Mapped[List["ProductSupplier"]] = relationship(back_populates="product")
    ItemList : Mapped[List["Item"]] = relationship(back_populates="product")



class Supplier(Base):  # type: ignore
    __tablename__ = 'supplier'
    _s_collection_name = 'Supplier'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    contact_name = Column(String)
    phone = Column(String)
    email = Column(String)
    region = Column(String)

    # parent relationships (access parent)

    # child relationships (access children)
    ProductSupplierList : Mapped[List["ProductSupplier"]] = relationship(back_populates="supplier")



class Order(Base):  # type: ignore
    __tablename__ = 'order'
    _s_collection_name = 'Order'  # type: ignore

    id = Column(Integer, primary_key=True)
    notes = Column(String)
    customer_id = Column(ForeignKey('customer.id'), nullable=False)
    CreatedOn = Column(Date)
    date_shipped = Column(Date)
    amount_total : DECIMAL = Column(DECIMAL)

    # parent relationships (access parent)
    customer : Mapped["Customer"] = relationship(back_populates=("OrderList"))

    # child relationships (access children)
    ItemList : Mapped[List["Item"]] = relationship(back_populates="order")



class ProductSupplier(Base):  # type: ignore
    __tablename__ = 'product_supplier'
    _s_collection_name = 'ProductSupplier'  # type: ignore

    id = Column(Integer, primary_key=True)
    product_id = Column(ForeignKey('product.id'))
    supplier_id = Column(ForeignKey('supplier.id'))
    supplier_part_number = Column(String)
    unit_cost : DECIMAL = Column(DECIMAL)
    lead_time_days = Column(Integer)

    # parent relationships (access parent)
    product : Mapped["Product"] = relationship(back_populates=("ProductSupplierList"))
    supplier : Mapped["Supplier"] = relationship(back_populates=("ProductSupplierList"))

    # child relationships (access children)



class Item(Base):  # type: ignore
    __tablename__ = 'item'
    _s_collection_name = 'Item'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'))
    product_id = Column(ForeignKey('product.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    amount : DECIMAL = Column(DECIMAL)
    unit_price : DECIMAL = Column(DECIMAL)

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("ItemList"))
    product : Mapped["Product"] = relationship(back_populates=("ItemList"))

    # child relationships (access children)



class Country(Base):  # type: ignore
    __tablename__ = 'country'
    _s_collection_name = 'Country'  # type: ignore

    id = Column(Integer, primary_key=True)
    code = Column(String(3), nullable=False, unique=True)  # ISO country code (e.g., US, CN, DE)
    name = Column(String, nullable=False)
    region = Column(String)  # e.g., EU, North America, Asia

    # parent relationships (access parent)

    # child relationships (access children)
    TariffRatesAsOrigin : Mapped[List["TariffRate"]] = relationship(foreign_keys="TariffRate.origin_country_id", back_populates="origin_country")
    TariffRatesAsDestination : Mapped[List["TariffRate"]] = relationship(foreign_keys="TariffRate.destination_country_id", back_populates="destination_country")
    DutyCalculationList : Mapped[List["DutyCalculation"]] = relationship(back_populates="origin_country")



class HSCode(Base):  # type: ignore
    __tablename__ = 'hs_code'
    _s_collection_name = 'HSCode'  # type: ignore

    id = Column(Integer, primary_key=True)
    code = Column(String(10), nullable=False, unique=True)  # HS code (e.g., 7208.10.00)
    description = Column(String, nullable=False)
    category = Column(String)  # e.g., Steel, Aluminum
    notes = Column(String)

    # parent relationships (access parent)

    # child relationships (access children)
    TariffRateList : Mapped[List["TariffRate"]] = relationship(back_populates="hs_code")
    DutyCalculationList : Mapped[List["DutyCalculation"]] = relationship(back_populates="hs_code")



class TariffRate(Base):  # type: ignore
    __tablename__ = 'tariff_rate'
    _s_collection_name = 'TariffRate'  # type: ignore

    id = Column(Integer, primary_key=True)
    hs_code_id = Column(ForeignKey('hs_code.id'), nullable=False)
    origin_country_id = Column(ForeignKey('country.id'), nullable=False)
    destination_country_id = Column(ForeignKey('country.id'), nullable=False)
    duty_rate : DECIMAL = Column(DECIMAL, nullable=False)  # Percentage (e.g., 25.0 for 25%)
    additional_tax : DECIMAL = Column(DECIMAL, default=0.0)  # Additional tax percentage
    effective_date = Column(Date, nullable=False)
    end_date = Column(Date)  # NULL means currently effective
    program_name = Column(String)  # e.g., "Section 232 Steel", "Section 301 China"
    notes = Column(String)

    # parent relationships (access parent)
    hs_code : Mapped["HSCode"] = relationship(back_populates="TariffRateList")
    origin_country : Mapped["Country"] = relationship(foreign_keys=[origin_country_id], back_populates="TariffRatesAsOrigin")
    destination_country : Mapped["Country"] = relationship(foreign_keys=[destination_country_id], back_populates="TariffRatesAsDestination")

    # child relationships (access children)



class DutyCalculation(Base):  # type: ignore
    __tablename__ = 'duty_calculation'
    _s_collection_name = 'DutyCalculation'  # type: ignore

    id = Column(Integer, primary_key=True)
    hs_code_id = Column(ForeignKey('hs_code.id'), nullable=False)
    origin_country_id = Column(ForeignKey('country.id'), nullable=False)
    destination_country_code = Column(String(3), nullable=False)  # Destination (e.g., US)
    value_amount : DECIMAL = Column(DECIMAL, nullable=False)  # Declared value
    duty_rate : DECIMAL = Column(DECIMAL, nullable=False)  # Applied duty rate
    additional_tax : DECIMAL = Column(DECIMAL, default=0.0)  # Applied additional tax
    duty_amount : DECIMAL = Column(DECIMAL)  # Calculated duty
    tax_amount : DECIMAL = Column(DECIMAL)  # Calculated tax
    total_amount : DECIMAL = Column(DECIMAL)  # Total duties and taxes
    calculation_date = Column(DateTime, nullable=False)
    program_applied = Column(String)  # Which tariff program was used
    notes = Column(String)

    # parent relationships (access parent)
    hs_code : Mapped["HSCode"] = relationship(back_populates="DutyCalculationList")
    origin_country : Mapped["Country"] = relationship(back_populates="DutyCalculationList")

    # child relationships (access children)
