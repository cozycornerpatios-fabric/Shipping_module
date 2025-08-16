from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Order:
    """Data model for orders table"""
    order_no: int
    length: Optional[float] = None  # in inches
    width: Optional[float] = None   # in inches
    height: Optional[float] = None  # in inches
    weight: Optional[float] = None  # actual weight in pounds
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database operations"""
        return {
            'order_no': self.order_no,
            'length': self.length,
            'width': self.width,
            'height': self.height,
            'weight': self.weight
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Order':
        """Create instance from dictionary"""
        return cls(
            order_no=data.get('order_no'),
            length=data.get('length'),
            width=data.get('width'),
            height=data.get('height'),
            weight=data.get('weight')
        )

@dataclass
class FedexRate:
    """Data model for fedex_rate table"""
    weight: float
    freight: Optional[float] = None
    fsc: Optional[float] = None
    gst: Optional[float] = None
    total: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database operations"""
        return {
            'weight': self.weight,
            'freight': self.freight,
            'fsc': self.fsc,
            'gst': self.gst,
            'total': self.total
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'FedexRate':
        """Create instance from dictionary"""
        return cls(
            weight=data.get('weight'),
            freight=data.get('freight'),
            fsc=data.get('fsc'),
            gst=data.get('gst'),
            total=data.get('total')
        )

@dataclass
class UpsRate:
    """Data model for ups_rate table"""
    weight: float
    freight: Optional[float] = None
    fsc: Optional[float] = None
    gst: Optional[float] = None
    total: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database operations"""
        return {
            'weight': self.weight,
            'freight': self.freight,
            'fsc': self.fsc,
            'gst': self.gst,
            'total': self.total
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'UpsRate':
        """Create instance from dictionary"""
        return cls(
            weight=data.get('weight'),
            freight=data.get('freight'),
            fsc=data.get('fsc'),
            gst=data.get('gst'),
            total=data.get('total')
        )

@dataclass
class ShippingComparison:
    """Data model for shipping comparison results"""
    order_no: int
    actual_weight: float
    dim_weight_rounded: float
    billable_weight: float
    fedex_total: Optional[float] = None
    ups_total: Optional[float] = None
    comparison: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for API response"""
        return {
            'order_no': self.order_no,
            'actual_weight': self.actual_weight,
            'dim_weight_rounded': self.dim_weight_rounded,
            'billable_weight': self.billable_weight,
            'fedex_total': round(self.fedex_total, 2) if self.fedex_total is not None else None,
            'ups_total': round(self.ups_total, 2) if self.ups_total is not None else None,
            'comparison': self.comparison
        } 