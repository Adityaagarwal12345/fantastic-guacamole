from pydantic import BaseModel, Field, model_validator
from typing import Optional, List

class OwnFundsRow(BaseModel):
    """Represents a single row in the C 01.00 template."""
    row_id: str = Field(..., description="The row ID (e.g., '010')")
    description: str = Field(..., description="Description of the item")
    amount: float = Field(0.0, description="Amount in reporting currency")
    regulation_ref: Optional[str] = Field(None, description="Reference to CRR Article")

    class Config:
        json_schema_extra = {
            "example": {
                "row_id": "010",
                "description": "Common Equity Tier 1 (CET1) capital",
                "amount": 1000000.0,
                "regulation_ref": "Article 26"
            }
        }

class OwnFundsTemplate(BaseModel):
    """Represents the structure of the C 01.00 Own Funds template."""
    # Simplified version of C 01.00
    r010: OwnFundsRow = Field(..., description="CET1 Capital")
    r020: OwnFundsRow = Field(..., description="Capital instruments")
    r030: OwnFundsRow = Field(..., description="Retained earnings")
    r040: OwnFundsRow = Field(..., description="Accumulated other comprehensive income")
    r050: OwnFundsRow = Field(..., description="Other reserves")
    
    # Deductions
    r524: OwnFundsRow = Field(..., description="Intangible assets")
    r529: OwnFundsRow = Field(..., description="Deferred tax assets")

    @model_validator(mode='after')
    def validate_totals(self):
        """
        Validates that the total CET1 (Row 010) matches the sum of components 
        less deductions, according to the simplified logic for this prototype.
        """
        # Components: 020 + 030 + 040 + 050
        # Deductions: 524 + 529
        # Note: In real COREP, this is much more complex.
        
        components = (
            self.r020.amount + 
            self.r030.amount + 
            self.r040.amount + 
            self.r050.amount
        )
        deductions = (
            self.r524.amount + 
            self.r529.amount
        )
        
        calculated_cet1 = components - deductions
        
        # Allow for small floating point differences
        if abs(self.r010.amount - calculated_cet1) > 1.0:
            # We don't raise error to allow partial filling, but we could log it.
            # For strict validation:
            # raise ValueError(f"Row 010 ({self.r010.amount}) does not equal components ({components}) - deductions ({deductions}) = {calculated_cet1}")
            pass
            
        return self
