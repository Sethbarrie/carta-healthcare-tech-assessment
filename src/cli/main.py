import sys
import argparse
import asyncio
import json

from .api_client import APIClient
from .csv_processor import CSVProcessor, process_download_async


async def process_export(export_id: str, max_workers: int = 4):
    print(f"Processing export: {export_id}")
    
    api_client = APIClient()
    csv_processor = CSVProcessor()
    
    try:
        export_detail = await api_client.get_export_detail(export_id)
        download_ids = export_detail["download_ids"]
                
        semaphore = asyncio.Semaphore(max_workers)
        
        async def process_download_with_semaphore(download_id):
            async with semaphore:
                return await process_download_async(api_client, csv_processor, export_id, download_id)
        
        tasks = [process_download_with_semaphore(download_id) for download_id in download_ids]
        await asyncio.gather(*tasks, return_exceptions=True)
        
        results = csv_processor.get_final_results()
        
        print(json.dumps(results, indent=2))
        
    except Exception as e:
        print(f"Error processing export: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="CSV aggregate parser for healthcare data exports")
    parser.add_argument("export_id", help="Export ID to process (demo, small, or large)")
    parser.add_argument(
        "--workers", 
        type=int, 
        default=4, 
        help="Maximum number of concurrent workers (default: 4)"
    )
    
    args = parser.parse_args()
    
    valid_exports = ["demo", "small", "large"]
    if args.export_id not in valid_exports:
        print(f"Error: export_id must be one of {valid_exports}", file=sys.stderr)
        sys.exit(1)
    
    try:
        asyncio.run(process_export(args.export_id, args.workers))
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
