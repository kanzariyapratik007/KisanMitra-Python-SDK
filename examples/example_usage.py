#!/usr/bin/env python
"""
KisanMitra SDK ના ઉપયોગના ઉદાહરણો
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from kisanmitra import KisanMitraClient
from kisanmitra.exceptions import KisanMitraError, AuthenticationError

def main():
    print("=" * 60)
    print("કિસાનમિત્ર SDK ઉદાહરણ")
    print("=" * 60)
    
    client = KisanMitraClient()
    
    print("\n📋 ઉદાહરણ 1: લોટની યાદી મેળવો")
    print("-" * 40)
    
    try:
        lots = client.get_lots()
        print(f"કુલ લોટ: {len(lots)}")
        
        for i, lot in enumerate(lots[:5]):
            print(f"{i+1}. {lot.lot_id} - {lot.commodity_name}")
            print(f"   ખેડૂત: {lot.farmer_name}, જથ્થો: {lot.quantity} {lot.unit}")
            print(f"   બેઝ પ્રાઇસ: ₹{lot.base_price}, સ્ટેટસ: {lot.display_status}")
            print()
    except KisanMitraError as e:
        print(f"❌ ભૂલ: {e}")
    
    print("\n📊 ઉદાહરણ 2: બજાર ભાવ મેળવો")
    print("-" * 40)
    
    try:
        prices = client.get_market_prices()
        print(f"કુલ ભાવ: {len(prices)}")
        
        for i, price in enumerate(prices[:5]):
            print(f"{i+1}. {price.commodity_name} - {price.apmc_name}")
            print(f"   લઘુત્તમ: ₹{price.min_price}, મહત્તમ: ₹{price.max_price}, મોડલ: ₹{price.modal_price}")
            print()
    except KisanMitraError as e:
        print(f"❌ ભૂલ: {e}")
    
    login_choice = input("\nલોગિન કરવા માંગો છો? (હા/ના): ").strip().lower()
    if login_choice in ('હા', 'ha', 'yes', 'y'):
        username = input("યુઝરનેમ: ").strip()
        password = input("પાસવર્ડ: ").strip()
        
        try:
            result = client.login(username, password)
            print(f"✅ લોગિન સફળ! યુઝર ટાઇપ: {result['user_type']}")
            
            if lots:
                lot_id = lots[0].lot_id
                try:
                    bid_amount = float(input(f"બિડ રકમ (ન્યૂનતમ ₹{lots[0].base_price}): "))
                    quantity = float(input(f"જથ્થો (મહત્તમ {lots[0].quantity}): "))
                    
                    bid = client.create_bid(lot_id, bid_amount, quantity)
                    print(f"✅ બિડ સફળ! બિડ ID: {bid.get('id')}")
                except KisanMitraError as e:
                    print(f"❌ બિડ ભૂલ: {e}")
            
            profile = client.get_profile()
            print(f"\n👤 પ્રોફાઇલ: {profile.full_name}")
            print(f"📧 ઈમેલ: {profile.email}")
            print(f"📱 ફોન: {profile.phone_number}")
            
        except AuthenticationError:
            print("❌ લોગિન ભૂલ: ખોટું યુઝરનેમ અથવા પાસવર્ડ")
        except KisanMitraError as e:
            print(f"❌ ભૂલ: {e}")
    
    print("\n" + "=" * 60)
    print("ઉદાહરણ પૂર્ણ!")
    print("=" * 60)

if __name__ == "__main__":
    main()