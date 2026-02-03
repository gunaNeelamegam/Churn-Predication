import os
import json
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional
from app.core.config import settings

class ReportService:
    def __init__(self, inference_service):
        self.inference_service = inference_service
        self.report_dir = settings.REPORT_OUTPUT_DIR
        os.makedirs(self.report_dir, exist_ok=True)

    def generate_customer_report(self, customer_id: str, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a detailed report for a single customer."""
        try:
            # Convert data to DataFrame for prediction
            df = pd.DataFrame([customer_data])
            
            # Get prediction
            label, proba, shap_values = self.inference_service.predict_single(df)
            
            # Create report structure
            report = {
                "customer_id": customer_id,
                "timestamp": datetime.now().isoformat(),
                "prediction": {
                    "churn_label": int(label),
                    "churn_probability": float(proba),
                    "prediction_text": "likely to churn" if label == 1 else "not likely to churn",
                    "confidence": f"{proba * 100:.1f}%"
                },
                "customer_data": customer_data,
                "shap_analysis": shap_values,
                "recommendations": self._generate_recommendations(label, proba, customer_data)
            }
            
            # Save report to file
            report_filename = f"report_{customer_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            report_path = os.path.join(self.report_dir, report_filename)
            
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            report['report_file'] = report_filename
            return report
            
        except Exception as e:
            raise Exception(f"Failed to generate report: {str(e)}")

    def _generate_recommendations(self, label: int, proba: float, data: Dict[str, Any]) -> list:
        """Generate business recommendations based on prediction."""
        recommendations = []
        
        if label == 1 or proba > 0.7:
            recommendations.append("High churn risk detected - Immediate intervention recommended")
            
            # Contract-specific recommendations
            contract = data.get('Contract', '').lower()
            if 'month' in contract:
                recommendations.append("Consider offering annual contract discount")
            
            # Payment method recommendations
            payment = data.get('PaymentMethod', '').lower()
            if 'electronic' in payment or 'check' in payment:
                recommendations.append("Suggest switching to automatic payment for discount")
            
            # Tenure-based recommendations
            tenure = float(data.get('tenure', 0))
            if tenure < 12:
                recommendations.append("New customer - Consider welcome bonus or loyalty program")
            elif tenure > 24:
                recommendations.append("Long-term customer - Consider loyalty rewards")
        
        else:
            if proba > 0.4:
                recommendations.append("Moderate churn risk - Monitor customer engagement")
            else:
                recommendations.append("Low churn risk - Maintain current service level")
        
        return recommendations

    def get_report(self, report_filename: str) -> Optional[Dict[str, Any]]:
        """Retrieve a saved report."""
        report_path = os.path.join(self.report_dir, report_filename)
        
        if not os.path.exists(report_path):
            return None
        
        with open(report_path, 'r') as f:
            return json.load(f)

    def list_reports(self) -> list:
        """List all generated reports."""
        reports = []
        if os.path.exists(self.report_dir):
            for filename in os.listdir(self.report_dir):
                if filename.endswith('.json'):
                    reports.append({
                        'filename': filename,
                        'path': os.path.join(self.report_dir, filename),
                        'created': os.path.getctime(os.path.join(self.report_dir, filename))
                    })
        
        # Sort by creation time (newest first)
        reports.sort(key=lambda x: x['created'], reverse=True)
        return reports