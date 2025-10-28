"""
Metals.Dev API Integration Module for MCP Server
Handles conversion and pricing for precious metals using metals.dev API
"""

import requests
from typing import Dict, Optional, List
import json
from datetime import datetime, timedelta


class MetalsDevAPI:
    """Handles precious metals data using the metals.dev API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the MetalsDevAPI client
        
        Args:
            api_key: API key for metals.dev service
        """
        self.api_key = api_key
        self.base_url = "https://api.metals.dev/v1"
        self.supported_metals = ["gold", "silver", "platinum", "palladium", "rhodium"]
        
    def _make_request(self, endpoint: str, extra_params: Dict = None) -> Dict:
        """Make authenticated request to metals.dev API"""
        url = f"{self.base_url}/{endpoint}"
        params = {
            "currency": "USD",
            "unit": "toz"
        }
        
        if self.api_key:
            params["api_key"] = self.api_key
            
        if extra_params:
            params.update(extra_params)
            
        try:
            response = requests.get(url, params=params, timeout=10)
            
            # Check for 401 Unauthorized specifically
            if response.status_code == 401:
                return {
                    "status": "failure",
                    "error_code": 1101,
                    "error_message": "Unauthorized. The client doesn't have correct authentication credentials."
                }
            
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"API request failed: {str(e)}"}
        
    def get_current_prices(self) -> Dict[str, any]:
        """
        Fetch current spot prices for all supported metals from metals.dev
        
        Returns:
            Dictionary with metal prices and metadata
        """
        data = self._make_request("latest")
        
        if "error" in data:
            return data
            
        if data.get("status") != "success":
            return {"error": f"API error: {data.get('error_message', 'Unknown error')}"}
            
        metals = data.get("metals", {})
        
        # Extract prices for supported metals
        prices = {}
        for metal in self.supported_metals:
            if metal in metals:
                prices[metal] = metals[metal]
                
        return {
            "success": True,
            "prices": prices,
            "timestamp": data.get("timestamp"),
            "currency": data.get("currency", "USD"),
            "unit": data.get("unit", "per ounce")
        }
    
    
    def convert_metal_value(self, amount: float, from_metal: str, to_metal: str) -> Dict[str, any]:
        """
        Convert value between different precious metals using metals.dev prices
        
        Args:
            amount: The quantity to convert
            from_metal: Source metal (gold, silver, platinum, palladium, rhodium)
            to_metal: Target metal (gold, silver, platinum, palladium, rhodium)
            
        Returns:
            Dictionary with conversion details
        """
        # Validate inputs
        from_metal = from_metal.lower()
        to_metal = to_metal.lower()
        
        if from_metal not in self.supported_metals:
            return {
                "error": f"Unsupported source metal: {from_metal}",
                "supported_metals": self.supported_metals
            }
        
        if to_metal not in self.supported_metals:
            return {
                "error": f"Unsupported target metal: {to_metal}",
                "supported_metals": self.supported_metals
            }
        
        if amount <= 0:
            return {
                "error": "Amount must be greater than zero"
            }
        
        # Get current prices
        price_data = self.get_current_prices()
        
        if "error" in price_data:
            return price_data
            
        if not price_data.get("success"):
            return {
                "error": "Unable to fetch current metal prices"
            }
        
        prices = price_data["prices"]
        
        # Check if both metals have price data
        if from_metal not in prices or to_metal not in prices:
            return {
                "error": f"Price data not available for {from_metal} or {to_metal}"
            }
        
        # Calculate conversion
        from_price = prices[from_metal]
        to_price = prices[to_metal]
        
        if from_price == 0 or to_price == 0:
            return {
                "error": "Invalid price data received"
            }
        
        # Convert: (amount * from_price) / to_price
        converted_amount = (amount * from_price) / to_price
        conversion_rate = from_price / to_price
        
        return {
            "success": True,
            "original_amount": amount,
            "original_metal": from_metal,
            "target_metal": to_metal,
            "converted_amount": round(converted_amount, 4),
            "conversion_rate": round(conversion_rate, 6),
            "prices": {
                f"{from_metal}_price": from_price,
                f"{to_metal}_price": to_price
            },
            "currency": price_data.get("currency", "USD"),
            "unit": price_data.get("unit", "per ounce"),
            "timestamp": price_data.get("timestamp"),
            "formatted_result": f"{amount} {from_metal} = {converted_amount:.4f} {to_metal}"
        }
    
    def get_historical_prices(self, metal: str, days: int = 30) -> Dict[str, any]:
        """
        Get historical price data for a specific metal
        
        Args:
            metal: Metal to get historical data for
            days: Number of days back to fetch (max 365)
            
        Returns:
            Dictionary with historical price data
        """
        metal = metal.lower()
        
        if metal not in self.supported_metals:
            return {
                "error": f"Unsupported metal: {metal}",
                "supported_metals": self.supported_metals
            }
        
        if days > 365:
            days = 365
        elif days < 1:
            days = 1
            
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        extra_params = {
            "metal": metal,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d")
        }
        
        data = self._make_request("timeseries", extra_params)
        
        if "error" in data:
            return data
            
        if data.get("status") != "success":
            return {"error": f"API error: {data.get('error_message', 'Unknown error')}"}
            
        # Parse the rates data into the expected format
        rates = data.get("rates", {})
        historical_data = []
        
        for date, day_data in rates.items():
            metals_data = day_data.get("metals", {})
            if metal in metals_data:
                historical_data.append({
                    "date": date,
                    "price": metals_data[metal]
                })
        
        return {
            "success": True,
            "metal": metal,
            "period_days": days,
            "data": historical_data,
            "currency": data.get("currency", "USD"),
            "unit": data.get("unit", "per ounce")
        }
    
    
    def get_spot_price(self, metal: str) -> Dict[str, any]:
        """
        Get current spot price for a specific metal
        
        Args:
            metal: Metal to get price for
            
        Returns:
            Dictionary with spot price information
        """
        metal = metal.lower()
        
        if metal not in self.supported_metals:
            return {
                "error": f"Unsupported metal: {metal}",
                "supported_metals": self.supported_metals
            }
        
        price_data = self.get_current_prices()
        
        if "error" in price_data:
            return price_data
            
        if not price_data.get("success"):
            return {"error": "Unable to fetch current prices"}
            
        prices = price_data["prices"]
        
        if metal not in prices:
            return {"error": f"No price data available for {metal}"}
            
        return {
            "success": True,
            "metal": metal,
            "price": prices[metal],
            "currency": price_data.get("currency", "USD"),
            "unit": price_data.get("unit", "per ounce"),
            "timestamp": price_data.get("timestamp")
        }
    
    def get_metal_info(self) -> Dict[str, any]:
        """
        Get information about supported metals and API status
        
        Returns:
            Dictionary with metal information
        """
        return {
            "supported_metals": self.supported_metals,
            "description": "Convert between gold, silver, platinum, palladium, and rhodium using metals.dev API",
            "units": "Prices are per troy ounce",
            "api_provider": "metals.dev",
            "features": [
                "Real-time spot prices",
                "Metal value conversion", 
                "Historical price data",
                "Multiple currency support"
            ]
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize metals.dev API client (without API key for testing)
    metals_api = MetalsDevAPI()
    
    # Test conversion
    result = metals_api.convert_metal_value(1.0, "gold", "silver")
    print("Conversion Test:")
    print(json.dumps(result, indent=2))
    
    # Test spot price
    spot_result = metals_api.get_spot_price("gold")
    print("\nSpot Price Test:")
    print(json.dumps(spot_result, indent=2))
    
    # Test historical data
    hist_result = metals_api.get_historical_prices("gold", 7)
    print("\nHistorical Data Test:")
    print(json.dumps(hist_result, indent=2))
    
    # Test error handling
    error_result = metals_api.convert_metal_value(1.0, "copper", "gold")
    print("\nError Handling Test:")
    print(json.dumps(error_result, indent=2))
