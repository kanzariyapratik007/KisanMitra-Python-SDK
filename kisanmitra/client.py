"""
KisanMitra API ક્લાયન્ટ - મુખ્ય SDK ફાઇલ
"""

import requests
import json
from typing import Optional, Dict, List, Any
from datetime import datetime

from .models import Lot, Bid, MarketPrice, User, Transaction
from .exceptions import (
    KisanMitraError, 
    AuthenticationError, 
    NotFoundError, 
    ValidationError,
    PermissionError
)


class KisanMitraClient:
    """
    KisanMitra API ક્લાયન્ટ
    
    આ ક્લાયન્ટનો ઉપયોગ કરીને તમે કિસાનમિત્ર પ્લેટફોર્મ સાથે 
    ઇન્ટિગ્રેટ થઈ શકો છો અને વિવિધ API કૉલ્સ કરી શકો છો.
    
    ઉદાહરણ:
        >>> client = KisanMitraClient()
        >>> client.login("username", "password")
        >>> lots = client.get_lots()
        >>> print(lots[0].commodity_name)
    """
    
    def __init__(self, base_url: str = None, api_key: str = None, timeout: int = 30):
        """
        ક્લાયન્ટ ઇનિશિયલાઇઝ કરો
        
        Args:
            base_url: API નો બેઝ URL (ડિફોલ્ટ: https://kisanmitra.pythonanywhere.com)
            api_key: API કી (જો જરૂરી હોય તો)
            timeout: રિક્વેસ્ટ ટાઇમઆઉટ (સેકંડમાં)
        """
        self.base_url = base_url or "https://kisanmitra.pythonanywhere.com"
        self.api_key = api_key
        self.timeout = timeout
        self.token = None
        self.user = None
        self._session = requests.Session()
    
    def _headers(self) -> Dict[str, str]:
        """API હેડર્સ બનાવો"""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': f'KisanMitra-SDK/{__version__}'
        }
        if self.token:
            headers['Authorization'] = f'Token {self.token}'
        elif self.api_key:
            headers['X-API-Key'] = self.api_key
        return headers
    
    def _request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Any:
        """
        API રિક્વેસ્ટ કરો
        
        Args:
            method: HTTP મેથડ ('GET', 'POST', 'PUT', 'PATCH', 'DELETE')
            endpoint: API એન્ડપોઇન્ટ (દા.ત. 'lots/')
            data: POST/PUT ડેટા
            params: URL પેરામીટર્સ
        
        Returns:
            API રિસ્પોન્સ JSON
        
        Raises:
            AuthenticationError: ઓથેન્ટિકેશન ફેઇલ થાય તો
            NotFoundError: રિસોર્સ ન મળે તો
            ValidationError: ડેટા વેલિડેશન ફેઇલ થાય તો
            KisanMitraError: અન્ય ભૂલો માટે
        """
        url = f"{self.base_url}/enam/api/{endpoint.lstrip('/')}"
        
        try:
            response = self._session.request(
                method=method,
                url=url,
                headers=self._headers(),
                json=data,
                params=params,
                timeout=self.timeout
            )
            
            # એરર હેન્ડલિંગ
            if response.status_code == 401:
                raise AuthenticationError("ઓથેન્ટિકેશન ફેઇલ થયું. કૃપા કરીને ફરી લોગિન કરો.")
            elif response.status_code == 403:
                raise PermissionError("આ ઓપરેશન માટે પરવાનગી નથી.")
            elif response.status_code == 404:
                raise NotFoundError("રિક્વેસ્ટ કરેલ રિસોર્સ મળ્યો નથી.")
            elif response.status_code == 400:
                error_data = response.json()
                raise ValidationError(error_data.get('error', 'વેલિડેશન ભૂલ'))
            elif response.status_code >= 500:
                raise KisanMitraError(f"સર્વર ભૂલ: {response.status_code}")
            
            # સફળ રિસ્પોન્સ
            if response.status_code == 204:  # No content
                return None
            elif response.content:
                return response.json()
            else:
                return None
                
        except requests.exceptions.ConnectionError:
            raise KisanMitraError("સર્વર સાથે કનેક્શન થઈ શક્યું નથી. ઇન્ટરનેટ ચેક કરો.")
        except requests.exceptions.Timeout:
            raise KisanMitraError(f"રિક્વેસ્ટ ટાઇમઆઉટ ({self.timeout} સેકંડ).")
        except requests.exceptions.RequestException as e:
            raise KisanMitraError(f"રિક્વેસ્ટ ભૂલ: {str(e)}")
        except ValueError as e:
            raise KisanMitraError(f"અમાન્ય JSON રિસ્પોન્સ: {str(e)}")
    
    # ------------------- Authentication -------------------
    
    def register(self, username: str, email: str, password: str, phone_number: str, 
                 user_type: str = 'farmer', **kwargs) -> Dict:
        """
        નવો યુઝર રજિસ્ટર કરો
        
        Args:
            username: યુઝરનેમ
            email: ઈમેલ
            password: પાસવર્ડ
            phone_number: ફોન નંબર
            user_type: 'farmer' અથવા 'buyer'
            **kwargs: વધારાની માહિતી
        
        Returns:
            રજિસ્ટ્રેશન રિસ્પોન્સ (token, user_id, user_type)
        
        ઉદાહરણ:
            >>> client.register("ramesh123", "ramesh@email.com", "pass123", "9876543210", 
            ...               user_type="farmer", land_size=5.5, primary_crops="ઘઉં, ડાંગર")
        """
        data = {
            'username': username,
            'email': email,
            'password': password,
            'phone_number': phone_number,
            'user_type': user_type,
            **kwargs
        }
        
        result = self._request('POST', 'register/', data)
        
        if result and 'token' in result:
            self.token = result['token']
            self.user = result
        
        return result
    
    def login(self, username: str, password: str) -> Dict:
        """
        લોગિન કરો અને ટોકન મેળવો
        
        Args:
            username: યુઝરનેમ
            password: પાસવર્ડ
        
        Returns:
            લોગિન રિસ્પોન્સ (token, user_id, username, user_type)
        
        ઉદાહરણ:
            >>> client.login("ramesh123", "pass123")
        """
        data = {'username': username, 'password': password}
        result = self._request('POST', 'login/', data)
        
        if result and 'token' in result:
            self.token = result['token']
            self.user = result
        
        return result
    
    def logout(self):
        """લોગઆઉટ - ટોકન ક્લિયર કરો"""
        self.token = None
        self.user = None
        self._session.cookies.clear()
    
    # ------------------- Lots -------------------
    
    def get_lots(self, commodity: int = None, apmc: int = None, 
                 search: str = None, page: int = 1) -> List[Lot]:
        """
        ઉપલબ્ધ લોટની યાદી મેળવો
        
        Args:
            commodity: કોમોડિટી ID થી ફિલ્ટર કરો
            apmc: APMC ID થી ફિલ્ટર કરો
            search: શોધ ટર્મ (નામ, લોટ ID)
            page: પેજ નંબર
        
        Returns:
            Lot ઑબ્જેક્ટની યાદી
        """
        params = {'page': page}
        if commodity:
            params['commodity'] = commodity
        if apmc:
            params['apmc'] = apmc
        if search:
            params['search'] = search
        
        data = self._request('GET', 'lots/', params=params)
        
        if isinstance(data, list):
            return [Lot.from_dict(item) for item in data]
        elif isinstance(data, dict) and 'results' in data:
            return [Lot.from_dict(item) for item in data['results']]
        else:
            return []
    
    def get_lot(self, lot_id: str) -> Lot:
        """
        ચોક્કસ લોટની વિગતો મેળવો
        
        Args:
            lot_id: લોટ ID (દા.ત. LOT26034D0CAE)
        
        Returns:
            Lot ઑબ્જેક્ટ
        
        ઉદાહરણ:
            >>> lot = client.get_lot("LOT26034D0CAE")
            >>> print(lot.commodity_name, lot.base_price)
        """
        data = self._request('GET', f'lots/{lot_id}/')
        return Lot.from_dict(data)
    
    def create_bid(self, lot_id: str, bid_amount: float, quantity: float, 
                   buyer_company: str = '') -> Dict:
        """
        લોટ પર બિડ કરો (ઓથેન્ટિકેશન જરૂરી)
        
        Args:
            lot_id: લોટ ID
            bid_amount: બિડ રકમ (પ્રતિ ક્વિન્ટલ)
            quantity: જથ્થો (ક્વિન્ટલમાં)
            buyer_company: કંપનીનું નામ (વૈકલ્પિક)
        
        Returns:
            બિડની વિગતો
        
        ઉદાહરણ:
            >>> client.login("buyer123", "pass123")
            >>> bid = client.create_bid("LOT26034D0CAE", 2500, 5)
        """
        if not self.token:
            raise AuthenticationError("બિડ કરવા માટે લોગિન જરૂરી છે")
        
        data = {
            'bid_amount': bid_amount,
            'quantity': quantity,
            'buyer_company': buyer_company
        }
        return self._request('POST', f'lots/{lot_id}/bid/', data)
    
    # ------------------- Market Prices -------------------
    
    def get_market_prices(self, commodity: int = None, apmc: int = None) -> List[MarketPrice]:
        """
        બજાર ભાવ મેળવો
        
        Args:
            commodity: કોમોડિટી ID થી ફિલ્ટર કરો
            apmc: APMC ID થી ફિલ્ટર કરો
        
        Returns:
            MarketPrice ઑબ્જેક્ટની યાદી
        
        ઉદાહરણ:
            >>> prices = client.get_market_prices(commodity=1)
            >>> for price in prices[:5]:
            ...     print(f"{price.commodity_name}: ₹{price.modal_price}")
        """
        params = {}
        if commodity:
            params['commodity'] = commodity
        if apmc:
            params['apmc'] = apmc
        
        data = self._request('GET', 'market-prices/', params=params)
        
        if isinstance(data, list):
            return [MarketPrice.from_dict(item) for item in data]
        else:
            return []
    
    # ------------------- User Profile -------------------
    
    def get_profile(self) -> User:
        """
        યુઝર પ્રોફાઇલ મેળવો (ઓથેન્ટિકેશન જરૂરી)
        
        Returns:
            User ઑબ્જેક્ટ
        """
        if not self.token:
            raise AuthenticationError("પ્રોફાઇલ જોવા માટે લોગિન જરૂરી છે")
        
        data = self._request('GET', 'profile/')
        return User.from_dict(data)
    
    def update_profile(self, **kwargs) -> User:
        """
        યુઝર પ્રોફાઇલ અપડેટ કરો (ઓથેન્ટિકેશન જરૂરી)
        
        Args:
            **kwargs: અપડેટ કરવાના ફીલ્ડ્સ
        
        Returns:
            અપડેટ થયેલ User ઑબ્જેક્ટ
        
        ઉદાહરણ:
            >>> client.update_profile(first_name="રમેશ", last_name="પટેલ", village="અમદાવાદ")
        """
        if not self.token:
            raise AuthenticationError("પ્રોફાઇલ અપડેટ કરવા લોગિન જરૂરી છે")
        
        data = self._request('PATCH', 'profile/', kwargs)
        return User.from_dict(data)
    
    # ------------------- Utility -------------------
    
    def get_commodities(self) -> List[Dict]:
        """ઉપલબ્ધ કોમોડિટીની યાદી મેળવો"""
        data = self._request('GET', 'commodities/')
        return data if data else []
    
    def get_apmcs(self) -> List[Dict]:
        """ઉપલબ્ધ APMC ની યાદી મેળવો"""
        data = self._request('GET', 'apmcs/')
        return data if data else []
    
    def get_transactions(self) -> List[Transaction]:
        """
        યુઝરના ટ્રાન્ઝેક્શન મેળવો (ઓથેન્ટિકેશન જરૂરી)
        
        Returns:
            Transaction ઑબ્જેક્ટની યાદી
        """
        if not self.token:
            raise AuthenticationError("ટ્રાન્ઝેક્શન જોવા લોગિન જરૂરી છે")
        
        data = self._request('GET', 'transactions/')
        
        if isinstance(data, list):
            return [Transaction.from_dict(item) for item in data]
        else:
            return []