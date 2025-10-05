import threading
from collections import defaultdict
from typing import Dict, List, Tuple, Optional
import asyncio


class CSVProcessor:
    
    def __init__(self):
        self._lock = threading.Lock()
        self._patient_counts = defaultdict(lambda: defaultdict(int))
        self._total_counts = defaultdict(int)
    
    def process_csv_stream(self, csv_stream: List[str]) -> Tuple[Dict, Dict]:
        local_patient_counts = defaultdict(lambda: defaultdict(int))
        local_total_counts = defaultdict(int)
        
        for line in csv_stream:
            try:
                # Skip header line
                if line.startswith("patient_id"):
                    continue
                
                # Parse CSV line: patient_id,event_time,event_type,value
                parts = line.strip().split(',')
                if len(parts) != 4:
                    continue  # Skip malformed lines
                
                patient_id, event_time, event_type, value = parts
                
                # Validate event type
                if event_type not in ['heart_rate', 'spo2', 'bp_sys', 'bp_dia']:
                    continue  # Skip invalid event types
                
                # Increment counts
                local_patient_counts[patient_id][event_type] += 1
                local_total_counts[event_type] += 1
                
            except Exception:
                # Skip any line that causes an error - fail and continue
                continue
        
        return dict(local_patient_counts), dict(local_total_counts)
    
    def merge_results(self, patient_counts: Dict, total_counts: Dict):
        with self._lock:
            for patient_id, events in patient_counts.items():
                for event_type, count in events.items():
                    self._patient_counts[patient_id][event_type] += count
            
            for event_type, count in total_counts.items():
                self._total_counts[event_type] += count
    
    def get_final_results(self) -> Dict:
        with self._lock:
            all_event_types = set(self._total_counts.keys())

            patients = {}
            for patient_id, events in self._patient_counts.items():
                patient_dict = {}
                for event_type in all_event_types:
                    patient_dict[event_type] = events.get(event_type, 0)
                patients[patient_id] = patient_dict
            
            return {
                "patients": patients,
                "totals": dict(self._total_counts)
            }


async def process_download_async(api_client, csv_processor, export_id: str, download_id: str):
    csv_lines = []
    async for line in api_client.stream_download_data(export_id, download_id):
        csv_lines.append(line)
    
    loop = asyncio.get_event_loop()
    patient_counts, total_counts = await loop.run_in_executor(
        None, csv_processor.process_csv_stream, csv_lines
    )
    
    csv_processor.merge_results(patient_counts, total_counts)
