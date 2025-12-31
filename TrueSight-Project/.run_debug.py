import sys
import os

# طباعة المسار الحالي للتأكد
print(f"Current Directory: {os.getcwd()}")

try:
    # محاولة استدعاء الباك إند يدويًا
    from web_app.backend.main import app
    print("✅ Backend imported successfully!")
except ImportError as e:
    print(f"❌ Import Error: {e}")
except Exception as e:
    print(f"❌ General Error: {e}")

input("Press Enter to exit...")