"""
Customer data - dynamically generated using default values.
In production, this would fetch from a real database or CRM API.
"""
from models.schemas import Customer


def get_customer(name: str = None) -> Customer:
    """
    Get customer - returns default customer data.
    In production, this would query a database or CRM API using the name or session.
    """
    # Default customer data - in production, fetch from database/API
    return Customer(
        name=name or "Customer",
        age=35,
        city="Mumbai",
        credit_score=750,  # Default credit score
        pre_approved_limit=500000.0,  # Default pre-approved limit
        salary=80000.0  # Default monthly salary
    )


def list_customer_names() -> list:
    """List all customer names - returns empty for dynamic system."""
    return []  # No predefined customers

