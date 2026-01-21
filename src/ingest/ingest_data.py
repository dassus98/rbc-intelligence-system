import os
from sec_edgar_downloader import Downloader

def download_sec_data(ticker, amount=1):
    """
    Downloads the latest 10-K filings for a specific company ticker.
    """
    # Get the project root directory
    # We go up 3 levels: src/ingest/ingest_data.py -> src/ingest -> src -> root
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data_dir = os.path.join(base_dir, "data")
    
    print(f"--- Starting download for {ticker} to {data_dir} ---")
    
    # Initialize the downloader
    # COMPLIANCE NOTE: The SEC requires a valid email in the User-Agent.
    # We use a placeholder here, but for production, this should be in .env
    dl = Downloader("RBC_Project", "student@example.com", data_dir)
    
    try:
        # Download 10-K filings
        dl.get("10-K", ticker, limit=amount)
        print(f"Successfully downloaded {ticker} 10-K filings.")
    except Exception as e:
        print(f"Error downloading {ticker}: {e}")

if __name__ == "__main__":
    # We will grab Apple and Microsoft to start
    tickers = ["AAPL", "MSFT"]
    
    for t in tickers:
        download_sec_data(t, amount=2) # Get last 2 years
        
    print("--- Ingestion Complete ---")
