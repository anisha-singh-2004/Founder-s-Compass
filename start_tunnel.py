import sys
import time
from pyngrok import ngrok, conf

def start_tunnel():
    print("="*60)
    print("🌐 Founders' Compass Demo Tunnel Setup")
    print("="*60)
    
    # Check for auth token
    try:
        # Try to connect without token first (might fail for HTML)
        # Or check if token is already saved in default config
        pass
    except:
        pass

    print("\n⚠️  IMPORTANT: ngrok requires a free account for HTML apps.")
    print("1. Go to: https://dashboard.ngrok.com/get-started/your-authtoken")
    print("2. Login/Signup (it's free)")
    print("3. Copy your Authtoken")
    print("-" * 60)
    
    token = input("🔑 Paste your ngrok Authtoken here (or press Enter if already configured): ").strip()
    
    if token:
        print("\n⚙️  Configuring ngrok...")
        conf.get_default().auth_token = token
        # Kill any existing processes to be safe
        ngrok.kill()
    
    print("\n🚀 Starting tunnel for Streamlit (Port 8501)...")
    
    try:
        # Open a HTTP tunnel on the default port 8501
        public_url = ngrok.connect(8501).public_url
        
        print("\n" + "="*60)
        print(f"🎉 YOUR PUBLIC DEMO URL IS LIVE!")
        print("="*60)
        print(f"\n👉 {public_url}\n")
        print("="*60)
        print("\nℹ️  Share this URL with anyone. They can access your app while this script runs.")
        print("   (Press Ctrl+C to stop the tunnel)")
        
        # Keep the script running
        while True:
            time.sleep(1)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Tip: Make sure you entered a valid Authtoken.")

if __name__ == "__main__":
    try:
        start_tunnel()
    except KeyboardInterrupt:
        print("\n\n🛑 Tunnel stopped.")
        ngrok.kill()
