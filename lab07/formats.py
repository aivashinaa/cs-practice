import csv
import io
import json


def csv_to_records(text: str) -> list[dict]:
    if not text.strip():
        return []
    
    f = io.StringIO(text.strip())
    reader = csv.DictReader(f, skipinitialspace=True)
    
    records = []
    for row in reader:
        records.append(dict(row))
    return records


def parse_settings(lines: list[str]) -> dict:
    result = {}
    current_list_key = None

    def convert_value(val):
        val = val.strip()
        if val.lower() in ('true', 'yes'):
            return True
        if val.lower() in ('false', 'no'):
            return False
        try:
            return int(val)
        except ValueError:
            pass
        try:
            return float(val)
        except ValueError:
            pass
        return val

    for line in lines:
        clean_line = line.split('#')[0].rstrip()
        
        if not clean_line.strip():
            continue
            
        if clean_line.lstrip().startswith('- ') and current_list_key is not None:
            list_val = clean_line.lstrip()[2:].strip().strip('"\'')
            result[current_list_key].append(convert_value(list_val))
        elif ':' in clean_line:
            key, val = clean_line.split(':', 1)
            key = key.strip()
            val = val.strip()
            
            if not val:
                current_list_key = key
                result[key] = []
            else:
                current_list_key = None
                result[key] = convert_value(val)
                
    return result


def merge_by_key(rows: list[dict], extra: dict, key: str = 'id') -> list[dict]:
    result = []
    for row in rows:
        new_row = dict(row)
        row_key_val = str(row.get(key))
        
        if row_key_val in extra:
            extra_data = extra[row_key_val]
            for k, v in extra_data.items():
                if k not in new_row:
                    new_row[k] = v
                    
        result.append(new_row)
    return result


def records_to_json(records: list[dict]) -> str:
    return json.dumps(records, indent=2, sort_keys=True, ensure_ascii=False)
