"""
KisanMitra SDK માટે ડેટા મોડેલ્સ
"""

from typing import Optional, List, Dict, Any
from datetime import datetime

class BaseModel:
    """બેઝ મોડેલ - બધા મોડેલ્સ માટે કોમન ફંક્શન્સ"""
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        if not data:
            return None
        field_names = [f for f in dir(cls) if not f.startswith('_') and not callable(getattr(cls, f))]
        filtered_data = {k: v for k, v in data.items() if k in field_names}
        return cls(**filtered_data)
    
    def to_dict(self) -> Dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

class User(BaseModel):
    def __init__(self, id=None, username=None, email=None, phone_number=None, 
                 user_type=None, first_name=None, last_name=None, village=None,
                 district=None, state=None, profile_picture=None, **kwargs):
        self.id = id
        self.username = username
        self.email = email
        self.phone_number = phone_number
        self.user_type = user_type
        self.first_name = first_name
        self.last_name = last_name
        self.village = village
        self.district = district
        self.state = state
        self.profile_picture = profile_picture
        self._raw_data = kwargs
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        else:
            return self.username
    
    def __str__(self):
        return f"{self.username} ({self.user_type})"

class Lot(BaseModel):
    def __init__(self, id=None, lot_id=None, farmer=None, farmer_name=None, 
                 farmer_village=None, commodity=None, commodity_name=None, 
                 variety=None, quantity=None, unit=None, moisture=None,
                 foreign_matter=None, damaged_grains=None, weevilled_grains=None,
                 grade=None, base_price=None, expected_price=None, reserve_price=None,
                 apmc=None, delivery_apmc=None, status=None, qr_code=None,
                 listing_date=None, expiry_date=None, highest_bid=None, 
                 total_bids=None, **kwargs):
        
        self.id = id
        self.lot_id = lot_id
        self.farmer = farmer
        self.farmer_name = farmer_name
        self.farmer_village = farmer_village
        self.commodity = commodity
        self.commodity_name = commodity_name
        self.variety = variety
        self.quantity = float(quantity) if quantity else None
        self.unit = unit
        self.moisture = float(moisture) if moisture else None
        self.foreign_matter = float(foreign_matter) if foreign_matter else None
        self.damaged_grains = float(damaged_grains) if damaged_grains else None
        self.weevilled_grains = float(weevilled_grains) if weevilled_grains else None
        self.grade = grade
        self.base_price = float(base_price) if base_price else None
        self.expected_price = float(expected_price) if expected_price else None
        self.reserve_price = float(reserve_price) if reserve_price else None
        self.apmc = apmc
        self.delivery_apmc = delivery_apmc
        self.status = status
        self.qr_code = qr_code
        self.listing_date = self._parse_date(listing_date)
        self.expiry_date = self._parse_date(expiry_date)
        self.highest_bid = float(highest_bid) if highest_bid else None
        self.total_bids = total_bids
        self._raw_data = kwargs
    
    def _parse_date(self, date_str):
        if not date_str:
            return None
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, TypeError):
            return date_str
    
    @property
    def is_active(self):
        return self.status == 'verified' and self.expiry_date and self.expiry_date > datetime.now()
    
    @property
    def display_status(self):
        status_map = {
            'pending': '⏳ પેન્ડિંગ',
            'verified': '✅ સક્રિય',
            'sold': '💰 વેચાયેલ',
            'expired': '⌛ એક્સપાયર',
            'rejected': '❌ રિજેક્ટ'
        }
        return status_map.get(self.status, self.status)
    
    def __str__(self):
        return f"{self.lot_id} - {self.commodity_name}"

class Bid(BaseModel):
    def __init__(self, id=None, lot=None, buyer=None, buyer_name=None,
                 buyer_company=None, bid_amount=None, quantity=None,
                 is_highest=None, is_winning=None, created_at=None, **kwargs):
        
        self.id = id
        self.lot = lot
        self.buyer = buyer
        self.buyer_name = buyer_name
        self.buyer_company = buyer_company
        self.bid_amount = float(bid_amount) if bid_amount else None
        self.quantity = float(quantity) if quantity else None
        self.is_highest = is_highest
        self.is_winning = is_winning
        self.created_at = created_at
        self._raw_data = kwargs
    
    @property
    def total_amount(self):
        if self.bid_amount and self.quantity:
            return self.bid_amount * self.quantity
        return None
    
    def __str__(self):
        return f"{self.buyer_name}: ₹{self.bid_amount}"

class MarketPrice(BaseModel):
    def __init__(self, id=None, commodity=None, commodity_name=None,
                 variety=None, apmc=None, apmc_name=None,
                 min_price=None, max_price=None, modal_price=None,
                 arrival=None, date=None, **kwargs):
        
        self.id = id
        self.commodity = commodity
        self.commodity_name = commodity_name
        self.variety = variety
        self.apmc = apmc
        self.apmc_name = apmc_name
        self.min_price = float(min_price) if min_price else None
        self.max_price = float(max_price) if max_price else None
        self.modal_price = float(modal_price) if modal_price else None
        self.arrival = float(arrival) if arrival else None
        self.date = date
        self._raw_data = kwargs
    
    def __str__(self):
        return f"{self.commodity_name} - ₹{self.modal_price}"

class Transaction(BaseModel):
    def __init__(self, id=None, lot_id=None, commodity_name=None,
                 final_price=None, total_amount=None, commission_amount=None,
                 farmer_amount=None, payment_status=None, payment_method=None,
                 delivery_status=None, delivery_address=None, created_at=None, **kwargs):
        
        self.id = id
        self.lot_id = lot_id
        self.commodity_name = commodity_name
        self.final_price = float(final_price) if final_price else None
        self.total_amount = float(total_amount) if total_amount else None
        self.commission_amount = float(commission_amount) if commission_amount else None
        self.farmer_amount = float(farmer_amount) if farmer_amount else None
        self.payment_status = payment_status
        self.payment_method = payment_method
        self.delivery_status = delivery_status
        self.delivery_address = delivery_address
        self.created_at = created_at
        self._raw_data = kwargs
    
    def __str__(self):
        return f"Transaction #{self.id} - {self.lot_id}"