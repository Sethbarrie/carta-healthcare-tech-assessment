import unittest
from src.cli.csv_processor import CSVProcessor


class TestCSVProcessor(unittest.TestCase):
    
    def test_csv_processor_basic(self):
        csv_data = [
            "patient_id,event_time,event_type,value\n",
            "P001,2025-08-26T00:00:00Z,bp_sys,120\n",
            "P001,2025-08-26T00:00:07Z,bp_dia,80\n",
            "P002,2025-08-26T00:00:14Z,heart_rate,75\n",
            "P002,2025-08-26T00:00:21Z,spo2,98\n",
            "P003,2025-08-26T00:00:28Z,bp_dia,85\n",
            "P003,2025-08-26T00:00:35Z,bp_dia,82\n",
            "P003,2025-08-26T00:00:42Z,bp_sys,130\n",
            "P004,2025-08-26T00:00:49Z,heart_rate,72\n",
        ]
        
        processor = CSVProcessor()
        
        patient_counts, total_counts = processor.process_csv_stream(csv_data)
        processor.merge_results(patient_counts, total_counts)
        
        results = processor.get_final_results()
        
        # Expected counts:
        # P001: bp_sys=1, bp_dia=1, heart_rate=0, spo2=0
        # P002: bp_sys=0, bp_dia=0, heart_rate=1, spo2=1
        # P003: bp_sys=1, bp_dia=2, heart_rate=0, spo2=0
        # P004: bp_sys=0, bp_dia=0, heart_rate=1, spo2=0
        # Totals: bp_sys=2, bp_dia=3, heart_rate=2, spo2=1
        
        expected_results = {
            "patients": {
                "P001": {"bp_sys": 1, "bp_dia": 1, "heart_rate": 0, "spo2": 0},
                "P002": {"bp_sys": 0, "bp_dia": 0, "heart_rate": 1, "spo2": 1},
                "P003": {"bp_sys": 1, "bp_dia": 2, "heart_rate": 0, "spo2": 0},
                "P004": {"bp_sys": 0, "bp_dia": 0, "heart_rate": 1, "spo2": 0},
            },
            "totals": {"bp_sys": 2, "bp_dia": 3, "heart_rate": 2, "spo2": 1}
        }
        
        self.assertEqual(results, expected_results)

    def test_csv_processor_malformed_lines(self):
        csv_data = [
            "patient_id,event_time,event_type,value\n",
            "P001,2025-08-26T00:00:00Z,bp_sys,120\n",  
            "P002,2025-08-26T00:00:07Z,bp_dia\n",      
            "P003,2025-08-26T00:00:14Z,bp_sys,125\n",  
            "invalid_line\n",                          
            "P004,2025-08-26T00:00:21Z,bp_dia,80\n",   
        ]
        
        processor = CSVProcessor()
        
        patient_counts, total_counts = processor.process_csv_stream(csv_data)
        processor.merge_results(patient_counts, total_counts)
        
        results = processor.get_final_results()
        
        expected_results = {
            "patients": {
                "P001": {"bp_sys": 1, "bp_dia": 0},
                "P003": {"bp_sys": 1, "bp_dia": 0},
                "P004": {"bp_sys": 0, "bp_dia": 1},
            },
            "totals": {"bp_sys": 2, "bp_dia": 1}
        }
        
        self.assertEqual(results, expected_results)

    def test_csv_processor_invalid_event_types(self):
        csv_data = [
            "patient_id,event_time,event_type,value\n",
            "P001,2025-08-26T00:00:00Z,bp_sys,120\n",     
            "P002,2025-08-26T00:00:07Z,invalid_event,80\n",
            "P003,2025-08-26T00:00:14Z,heart_rate,75\n",   
            "P004,2025-08-26T00:00:21Z,bp_dia,85\n",       
        ]
        
        processor = CSVProcessor()
        
        patient_counts, total_counts = processor.process_csv_stream(csv_data)
        processor.merge_results(patient_counts, total_counts)
        
        results = processor.get_final_results()
        
        expected_results = {
            "patients": {
                "P001": {"bp_sys": 1, "bp_dia": 0, "heart_rate": 0},
                "P003": {"bp_sys": 0, "bp_dia": 0, "heart_rate": 1},
                "P004": {"bp_sys": 0, "bp_dia": 1, "heart_rate": 0},
            },
            "totals": {"bp_sys": 1, "bp_dia": 1, "heart_rate": 1}
        }
        
        self.assertEqual(results, expected_results)


if __name__ == "__main__":
    unittest.main()
