"""
Dataset loader utilities for loading test samples
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


def load_available_samples(dataset_dir: str = "datasets/phishguard_test_100") -> Optional[pd.DataFrame]:
    """
    Load ground truth CSV to get available samples
    
    Args:
        dataset_dir: Path to dataset directory
        
    Returns:
        DataFrame with sample information or None if not found
    """
    try:
        dataset_path = Path(dataset_dir)
        ground_truth_path = dataset_path / "ground_truth.csv"
        
        if not ground_truth_path.exists():
            return None
        
        df = pd.read_csv(ground_truth_path)
        return df
    except Exception:
        return None


def load_text_sample(sample_id: str, dataset_dir: str = "datasets/phishguard_test_100") -> Optional[Dict]:
    """
    Load a text sample by ID
    
    Args:
        sample_id: Sample ID (e.g., "text_p_001")
        dataset_dir: Path to dataset directory
        
    Returns:
        Dictionary with email data or None if not found
    """
    try:
        dataset_path = Path(dataset_dir)
        
        # Determine if phishing or legitimate
        if "_p_" in sample_id:
            sample_path = dataset_path / "text" / "phishing" / f"{sample_id}.json"
        else:
            sample_path = dataset_path / "text" / "legitimate" / f"{sample_id}.json"
        
        if not sample_path.exists():
            return None
        
        with open(sample_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Parse content to extract fields
        content = data.get('content', '')
        lines = content.split('\n')
        
        email_data = {
            'sender': '',
            'recipient': '',
            'subject': '',
            'date': '',
            'body': ''
        }
        
        # Parse headers and body
        body_lines = []
        in_body = False
        found_empty_line = False
        
        def extract_email(text: str) -> str:
            """Extract email address from text like 'Name <email@domain.com>' or 'email@domain.com'"""
            import re
            # Try to find email in angle brackets first
            match = re.search(r'<([^>]+)>', text)
            if match:
                return match.group(1).strip()
            # Try to find a bare email address
            match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
            if match:
                return match.group(0).strip()
            return text.strip()
        
        for line in lines:
            stripped = line.strip()
            
            # Check if we've reached the body (after empty line following headers)
            if in_body:
                body_lines.append(line)
                continue
            
            # Parse headers
            if stripped.lower().startswith('from:'):
                email_data['sender'] = extract_email(stripped[5:])
            elif stripped.lower().startswith('to:'):
                email_data['recipient'] = extract_email(stripped[3:])
            elif stripped.lower().startswith('subject:'):
                email_data['subject'] = stripped[8:].strip()
            elif stripped.lower().startswith('date:'):
                email_data['date'] = stripped[5:].strip()
            elif not stripped and not in_body:
                # Empty line marks start of body
                found_empty_line = True
            elif found_empty_line or (not stripped.count(':') and len(stripped) > 0):
                # Start of body content
                in_body = True
                body_lines.append(line)
        
        # Join body lines
        email_data['body'] = '\n'.join(body_lines).strip()
        
        # Fallback: if no body parsed, use entire content after removing header lines
        if not email_data['body']:
            email_data['body'] = content
        
        # Fallback values for headers
        if not email_data['sender']:
            email_data['sender'] = "unknown@example.com"
        if not email_data['subject']:
            email_data['subject'] = "No Subject"
        
        # Add metadata
        email_data['sample_id'] = sample_id
        email_data['label'] = data.get('label', -1)
        email_data['attack_type'] = data.get('attack_type')
        email_data['targeted_brand'] = data.get('targeted_brand')
        
        # Store full content for analysis
        email_data['full_content'] = content
        
        return email_data
        
    except Exception as e:
        print(f"Error loading sample {sample_id}: {e}")
        return None


def get_sample_list(dataset_dir: str = "datasets/phishguard_test_100") -> List[Dict]:
    """
    Get list of all available samples with metadata
    
    Args:
        dataset_dir: Path to dataset directory
        
    Returns:
        List of dictionaries with sample info
    """
    df = load_available_samples(dataset_dir)
    
    if df is None:
        return []
    
    samples = []
    for _, row in df.iterrows():
        label_text = "Phishing" if row['label'] == 1 else "Legitimate"
        
        attack_info = ""
        if row['label'] == 1 and pd.notna(row.get('attack_type')):
            attack_info = row['attack_type']
        
        brand_info = ""
        if pd.notna(row.get('targeted_brand')):
            brand_info = row['targeted_brand']
        
        samples.append({
            'id': row['sample_id'],
            'format': row['format'],
            'label': row['label'],
            'label_text': label_text,
            'attack_type': attack_info if attack_info else None,
            'targeted_brand': brand_info if brand_info else None
        })
    
    return samples


def get_image_sample_path(sample_id: str, dataset_dir: str = "datasets/phishguard_test_100") -> Optional[str]:
    """
    Get path to image sample
    
    Args:
        sample_id: Sample ID (e.g., "img_p_001")
        dataset_dir: Path to dataset directory
        
    Returns:
        Path to image file or None if not found
    """
    try:
        dataset_path = Path(dataset_dir)
        
        # Determine if phishing or legitimate
        if "_p_" in sample_id:
            image_path = dataset_path / "images" / "phishing" / f"{sample_id}.png"
        else:
            image_path = dataset_path / "images" / "legitimate" / f"{sample_id}.png"
        
        if image_path.exists():
            return str(image_path)
        
        return None
        
    except Exception:
        return None


def get_ground_truth(sample_id: str, dataset_dir: str = "datasets/phishguard_test_100") -> Optional[Dict]:
    """
    Get ground truth data for a sample from ground_truth.csv
    
    Args:
        sample_id: Sample ID (e.g., "text_p_001", "img_l_002")
        dataset_dir: Path to dataset directory
        
    Returns:
        Dictionary with ground truth data or None if not found
    """
    try:
        df = load_available_samples(dataset_dir)
        
        if df is None:
            return None
        
        # Find the row for this sample
        sample_row = df[df['sample_id'] == sample_id]
        
        if sample_row.empty:
            return None
        
        row = sample_row.iloc[0]
        
        ground_truth = {
            'sample_id': row['sample_id'],
            'format': row['format'],
            'label': int(row['label']),
            'is_phishing': bool(row['label'] == 1),
            'label_text': "Phishing" if row['label'] == 1 else "Legitimate"
        }
        
        # Add optional fields if available
        if pd.notna(row.get('attack_type')):
            ground_truth['attack_type'] = row['attack_type']
        
        if pd.notna(row.get('targeted_brand')):
            ground_truth['targeted_brand'] = row['targeted_brand']
        
        if pd.notna(row.get('confidence_expected')):
            ground_truth['confidence_expected'] = float(row['confidence_expected'])
        
        if pd.notna(row.get('source_dataset')):
            ground_truth['source_dataset'] = row['source_dataset']
        
        if pd.notna(row.get('notes')):
            ground_truth['notes'] = row['notes']
        
        return ground_truth
        
    except Exception as e:
        print(f"Error loading ground truth for {sample_id}: {e}")
        return None

