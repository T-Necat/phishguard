"""
Dataset evaluation script for PhishGuard
"""
import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from datetime import datetime

from src.core.analyzer import PhishingAnalyzer
from src.models.schemas import AnalysisResult


def load_ground_truth(dataset_dir: str) -> pd.DataFrame:
    """Load ground truth CSV"""
    gt_path = Path(dataset_dir) / 'ground_truth.csv'
    return pd.read_csv(gt_path)


def load_text_sample(sample_path: Path) -> Dict:
    """Load text sample from JSON file"""
    with open(sample_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def evaluate_sample(analyzer: PhishingAnalyzer, sample_row: pd.Series, 
                   dataset_dir: Path) -> Dict:
    """Evaluate a single sample"""
    sample_id = sample_row['sample_id']
    format_type = sample_row['format']
    true_label = sample_row['label']
    
    print(f"Evaluating {sample_id}...")
    
    start_time = time.time()
    
    try:
        if format_type == 'text':
            # Load text sample
            if true_label == 1:
                sample_path = dataset_dir / 'text' / 'phishing' / f'{sample_id}.json'
            else:
                sample_path = dataset_dir / 'text' / 'legitimate' / f'{sample_id}.json'
            
            sample_data = load_text_sample(sample_path)
            
            # Parse email content
            content = sample_data['content']
            lines = content.split('\n')
            sender = ""
            subject = ""
            body = ""
            
            for i, line in enumerate(lines):
                if line.startswith('From:'):
                    sender = line.replace('From:', '').strip()
                elif line.startswith('Subject:'):
                    subject = line.replace('Subject:', '').strip()
                elif i > 2:  # Body starts after headers
                    body += line + '\n'
            
            # Fallback
            if not sender:
                sender = "unknown@example.com"
            if not subject:
                subject = "No Subject"
            if not body:
                body = content
            
            result = analyzer.analyze_text(
                sender=sender,
                subject=subject,
                body=body.strip()
            )
        else:
            # Load image sample
            if true_label == 1:
                image_path = dataset_dir / 'images' / 'phishing' / f'{sample_id}.png'
            else:
                image_path = dataset_dir / 'images' / 'legitimate' / f'{sample_id}.png'
            
            result = analyzer.analyze_image(str(image_path))
        
        elapsed_time = time.time() - start_time
        
        predicted_label = 1 if result.is_phishing else 0
        
        return {
            'sample_id': sample_id,
            'format': format_type,
            'true_label': true_label,
            'predicted_label': predicted_label,
            'confidence': result.confidence,
            'risk_level': result.risk_level.value,
            'response_time': elapsed_time,
            'success': True,
            'error': None
        }
        
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"Error evaluating {sample_id}: {e}")
        
        return {
            'sample_id': sample_id,
            'format': format_type,
            'true_label': true_label,
            'predicted_label': -1,
            'confidence': 0,
            'risk_level': 'unknown',
            'response_time': elapsed_time,
            'success': False,
            'error': str(e)
        }


def calculate_metrics(results: List[Dict]) -> Dict:
    """Calculate evaluation metrics"""
    # Filter successful results
    successful = [r for r in results if r['success']]
    
    if not successful:
        return {'error': 'No successful evaluations'}
    
    y_true = [r['true_label'] for r in successful]
    y_pred = [r['predicted_label'] for r in successful]
    
    # Calculate confusion matrix
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    
    # Calculate metrics
    accuracy = (tp + tn) / len(successful) if successful else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    # Response times
    response_times = [r['response_time'] for r in successful]
    avg_time = np.mean(response_times)
    p95_time = np.percentile(response_times, 95)
    
    return {
        'total_samples': len(results),
        'successful_samples': len(successful),
        'failed_samples': len(results) - len(successful),
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1_score,
        'confusion_matrix': {
            'true_positives': tp,
            'true_negatives': tn,
            'false_positives': fp,
            'false_negatives': fn
        },
        'avg_response_time': avg_time,
        'p95_response_time': p95_time,
        'throughput_per_minute': 60 / avg_time if avg_time > 0 else 0
    }


def calculate_breakdown_metrics(results: List[Dict]) -> Dict:
    """Calculate metrics broken down by format"""
    text_results = [r for r in results if r['format'] == 'text' and r['success']]
    image_results = [r for r in results if r['format'] == 'image' and r['success']]
    
    def calc_accuracy(results):
        if not results:
            return 0
        correct = sum(1 for r in results if r['true_label'] == r['predicted_label'])
        return correct / len(results)
    
    return {
        'text_accuracy': calc_accuracy(text_results),
        'image_accuracy': calc_accuracy(image_results),
        'text_samples': len(text_results),
        'image_samples': len(image_results)
    }


def print_metrics(metrics: Dict, breakdown: Dict):
    """Print evaluation metrics"""
    print("\n" + "="*60)
    print("PHISHGUARD EVALUATION RESULTS")
    print("="*60)
    
    print(f"\nDataset Statistics:")
    print(f"  Total Samples: {metrics['total_samples']}")
    print(f"  Successful: {metrics['successful_samples']}")
    print(f"  Failed: {metrics['failed_samples']}")
    
    print(f"\nClassification Metrics:")
    print(f"  Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall:    {metrics['recall']:.4f}")
    print(f"  F1-Score:  {metrics['f1_score']:.4f}")
    
    print(f"\nConfusion Matrix:")
    cm = metrics['confusion_matrix']
    print(f"  True Positives:  {cm['true_positives']}")
    print(f"  True Negatives:  {cm['true_negatives']}")
    print(f"  False Positives: {cm['false_positives']}")
    print(f"  False Negatives: {cm['false_negatives']}")
    
    print(f"\nPerformance Metrics:")
    print(f"  Avg Response Time: {metrics['avg_response_time']:.2f}s")
    print(f"  P95 Response Time: {metrics['p95_response_time']:.2f}s")
    print(f"  Throughput: {metrics['throughput_per_minute']:.2f} samples/min")
    
    print(f"\nBreakdown by Format:")
    print(f"  Text Accuracy:  {breakdown['text_accuracy']:.4f} ({breakdown['text_samples']} samples)")
    print(f"  Image Accuracy: {breakdown['image_accuracy']:.4f} ({breakdown['image_samples']} samples)")
    
    print("\n" + "="*60)


def export_results(results: List[Dict], metrics: Dict, output_dir: str):
    """Export results to CSV"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Export detailed results
    results_df = pd.DataFrame(results)
    results_file = output_path / f'evaluation_results_{timestamp}.csv'
    results_df.to_csv(results_file, index=False)
    print(f"\nDetailed results exported to: {results_file}")
    
    # Export metrics summary
    metrics_file = output_path / f'evaluation_metrics_{timestamp}.json'
    with open(metrics_file, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"Metrics summary exported to: {metrics_file}")


def main():
    """Main evaluation function"""
    print("🚀 PhishGuard Dataset Evaluation\n")
    
    # Configuration
    dataset_dir = Path("datasets/phishguard_test_100")
    output_dir = "evaluation_results"
    
    # Check dataset exists
    if not dataset_dir.exists():
        print(f"❌ Dataset not found at {dataset_dir}")
        print("Please run datasets/download_dataset.py first")
        return
    
    # Load ground truth
    print("📂 Loading ground truth...")
    ground_truth = load_ground_truth(dataset_dir)
    print(f"✅ Loaded {len(ground_truth)} samples\n")
    
    # Initialize analyzer
    print("🔧 Initializing PhishGuard analyzer...")
    analyzer = PhishingAnalyzer()
    
    # Check connection
    if not analyzer.check_connection():
        print("⚠️ Warning: Cannot connect to LM Studio")
        print("Make sure LM Studio is running on http://localhost:12345")
        return
    
    print("✅ Connected to LM Studio\n")
    
    # Run evaluation
    print("🔍 Starting evaluation...\n")
    results = []
    
    for idx, row in ground_truth.iterrows():
        result = evaluate_sample(analyzer, row, dataset_dir)
        results.append(result)
        
        if (idx + 1) % 10 == 0:
            print(f"Progress: {idx + 1}/{len(ground_truth)} samples completed")
    
    print(f"\n✅ Evaluation complete: {len(results)} samples processed")
    
    # Calculate metrics
    print("\n📊 Calculating metrics...")
    metrics = calculate_metrics(results)
    breakdown = calculate_breakdown_metrics(results)
    
    # Print results
    print_metrics(metrics, breakdown)
    
    # Export results
    export_results(results, {**metrics, **breakdown}, output_dir)
    
    print("\n✨ Evaluation complete!")


if __name__ == "__main__":
    main()

