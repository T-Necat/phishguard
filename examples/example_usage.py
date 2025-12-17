"""
PhishGuard Example Usage
Demonstrates how to use PhishGuard programmatically
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.analyzer import PhishingAnalyzer
from src.models.schemas import AnalysisResult


def example_text_analysis():
    """Example: Analyze a text-based phishing email"""
    print("=" * 60)
    print("Example 1: Text-Based Phishing Analysis")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = PhishingAnalyzer()
    
    # Check connection
    if not analyzer.check_connection():
        print("❌ Cannot connect to LM Studio. Please ensure it's running.")
        return
    
    print("✅ Connected to LM Studio\n")
    
    # Example phishing email
    phishing_email = {
        "sender": "security@paypa1-verify.com",  # Note: paypa1 (typosquatting)
        "subject": "Urgent: Your Account Has Been Limited",
        "body": """
        Dear Valued Customer,
        
        We have detected suspicious activity on your PayPal account.
        Your account has been temporarily limited for your protection.
        
        To restore full access, please verify your identity immediately:
        
        Click here: http://paypal-secure-verify.com/restore
        
        You must complete this within 24 hours or your account will be permanently closed.
        
        Thank you,
        PayPal Security Team
        """
    }
    
    print("Analyzing suspicious email...")
    print(f"From: {phishing_email['sender']}")
    print(f"Subject: {phishing_email['subject']}\n")
    
    # Perform analysis
    result = analyzer.analyze_text(
        sender=phishing_email['sender'],
        subject=phishing_email['subject'],
        body=phishing_email['body']
    )
    
    # Display results
    print_results(result)


def example_legitimate_email():
    """Example: Analyze a legitimate email"""
    print("\n" + "=" * 60)
    print("Example 2: Legitimate Email Analysis")
    print("=" * 60)
    
    analyzer = PhishingAnalyzer()
    
    # Example legitimate email
    legitimate_email = {
        "sender": "newsletter@example.com",
        "subject": "Your Weekly Tech Newsletter - December 2024",
        "body": """
        Hello,
        
        Here's your weekly roundup of tech news and articles:
        
        1. New AI Developments in 2024
        2. Best Programming Languages to Learn
        3. Cloud Computing Trends
        
        Read more on our blog: https://example.com/blog
        
        To unsubscribe, click here: https://example.com/unsubscribe
        
        Best regards,
        The Example Team
        """
    }
    
    print("Analyzing legitimate email...")
    print(f"From: {legitimate_email['sender']}")
    print(f"Subject: {legitimate_email['subject']}\n")
    
    result = analyzer.analyze_text(
        sender=legitimate_email['sender'],
        subject=legitimate_email['subject'],
        body=legitimate_email['body']
    )
    
    print_results(result)


def example_custom_parameters():
    """Example: Using custom model parameters"""
    print("\n" + "=" * 60)
    print("Example 3: Custom Model Parameters")
    print("=" * 60)
    
    analyzer = PhishingAnalyzer()
    
    email = {
        "sender": "support@amazon-security.net",
        "subject": "Action Required: Verify Your Payment Method",
        "body": "Your payment method needs verification. Click here immediately."
    }
    
    print("Analyzing with custom parameters...")
    print("Temperature: 0.1 (very deterministic)")
    print("Max Tokens: 256 (shorter response)\n")
    
    # Use custom parameters
    result = analyzer.analyze_text(
        sender=email['sender'],
        subject=email['subject'],
        body=email['body'],
        temperature=0.1  # Very deterministic
    )
    
    print_results(result)


def example_image_analysis():
    """Example: Analyze an email screenshot"""
    print("\n" + "=" * 60)
    print("Example 4: Image-Based Analysis")
    print("=" * 60)
    
    analyzer = PhishingAnalyzer()
    
    # Check if sample image exists
    image_path = "datasets/phishguard_test_100/images/phishing/img_p_001.png"
    
    if not Path(image_path).exists():
        print(f"⚠️  Sample image not found: {image_path}")
        print("Run: python datasets/download_dataset.py first")
        return
    
    print(f"Analyzing email screenshot: {image_path}\n")
    
    try:
        result = analyzer.analyze_image(image_path)
        print_results(result)
    except Exception as e:
        print(f"❌ Error: {e}")


def print_results(result: AnalysisResult):
    """Pretty print analysis results"""
    print("-" * 60)
    print(f"🎯 Result: {'PHISHING' if result.is_phishing else 'LEGITIMATE'}")
    print(f"📊 Confidence: {result.confidence}%")
    print(f"⚠️  Risk Level: {result.risk_level.value.upper()}")
    print(f"\n📝 Explanation:")
    print(f"   {result.explanation}")
    
    if result.indicators:
        print(f"\n🔍 Indicators ({len(result.indicators)}):")
        for i, indicator in enumerate(result.indicators, 1):
            print(f"   {i}. [{indicator.severity.value.upper()}] {indicator.type}")
            print(f"      → {indicator.description}")
    
    if result.recommendations:
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(result.recommendations, 1):
            print(f"   {i}. {rec}")
    
    if result.attack_type:
        print(f"\n🎭 Attack Type: {result.attack_type}")
    
    if result.targeted_brand:
        print(f"🏢 Targeted Brand: {result.targeted_brand}")
    
    print("-" * 60)


def example_batch_analysis():
    """Example: Analyze multiple emails in batch"""
    print("\n" + "=" * 60)
    print("Example 5: Batch Analysis")
    print("=" * 60)
    
    analyzer = PhishingAnalyzer()
    
    emails = [
        {
            "id": "email_1",
            "sender": "admin@company.com",
            "subject": "Meeting Tomorrow",
            "body": "Hi, just a reminder about our meeting at 2pm tomorrow."
        },
        {
            "id": "email_2",
            "sender": "security@g00gle.com",  # Typosquatting
            "subject": "Security Alert",
            "body": "Your account was accessed from unknown location. Verify now!"
        },
        {
            "id": "email_3",
            "sender": "no-reply@netflix.com",
            "subject": "Your subscription expires tomorrow",
            "body": "Your subscription is expiring. Update payment: http://netflx-billing.com"
        }
    ]
    
    results = []
    
    print(f"Analyzing {len(emails)} emails...\n")
    
    for email in emails:
        print(f"Processing {email['id']}...", end=" ")
        
        try:
            result = analyzer.analyze_text(
                sender=email['sender'],
                subject=email['subject'],
                body=email['body']
            )
            results.append({
                'id': email['id'],
                'is_phishing': result.is_phishing,
                'confidence': result.confidence,
                'risk_level': result.risk_level.value
            })
            print(f"✓ Done")
        except Exception as e:
            print(f"✗ Error: {e}")
            results.append({
                'id': email['id'],
                'error': str(e)
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("Batch Analysis Summary")
    print("=" * 60)
    
    phishing_count = sum(1 for r in results if r.get('is_phishing'))
    
    print(f"Total Analyzed: {len(results)}")
    print(f"Phishing Detected: {phishing_count}")
    print(f"Legitimate: {len(results) - phishing_count}")
    print()
    
    for result in results:
        if 'error' in result:
            print(f"❌ {result['id']}: ERROR - {result['error']}")
        else:
            status = "🚨 PHISHING" if result['is_phishing'] else "✅ SAFE"
            print(f"{status} - {result['id']} (Confidence: {result['confidence']}%, Risk: {result['risk_level']})")


def main():
    """Run all examples"""
    print("\n🛡️  PhishGuard - Example Usage Demonstrations\n")
    
    # Check if LM Studio is available
    print("Checking LM Studio connection...")
    analyzer = PhishingAnalyzer()
    
    if not analyzer.check_connection():
        print("""
❌ Cannot connect to LM Studio

Please ensure:
1. LM Studio is installed and running
2. API server is started (http://localhost:12345)
3. Qwen3-VL-30B model is loaded
4. .env file is configured correctly

Configuration:
- LM_STUDIO_URL in .env
- LM_STUDIO_MODEL in .env

Current settings will be loaded from .env or defaults.
        """)
        return
    
    print("✅ Connection successful!\n")
    
    # Run examples
    try:
        example_text_analysis()
        example_legitimate_email()
        example_custom_parameters()
        example_image_analysis()
        example_batch_analysis()
        
        print("\n✨ All examples completed!")
        print("\nFor more information:")
        print("- README: README.md")
        print("- Web UI: streamlit run src/app.py")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Examples interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

