from django.apps import AppConfig
import os

class RoutingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'routing'

    def ready(self):
        # This prevents import loops during startup configuration steps
        from .services import FuelRegistry
        
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, 'fuel-prices.csv')
        
        if not os.path.exists(csv_path):
            print(f"CRITICAL ERROR: 'fuel-prices.csv' was NOT found at {csv_path}")
            return
            
        try:
            FuelRegistry.get_instance(csv_path)
        except Exception as e:
            print(f"CRITICAL SYSTEM BREAK DOWN DURING INIT: {str(e)}")
