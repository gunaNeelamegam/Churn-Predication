import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import tempfile
import plotly.io as pio
import base64
from io import BytesIO
import json

from app.core.config import settings

class EmailService:
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.FROM_EMAIL
        
    def send_email(
        self,
        to_emails: List[str],
        subject: str,
        body: str,
        attachments: Optional[List[Dict[str, Any]]] = None,
        cc_emails: Optional[List[str]] = None,
        bcc_emails: Optional[List[str]] = None
    ) -> bool:
        """Send email with optional attachments."""
        if not self.smtp_username or not self.smtp_password:
            print("⚠️ Email credentials not configured. Skipping email send.")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = ', '.join(to_emails)
            msg['Subject'] = subject
            
            if cc_emails:
                msg['Cc'] = ', '.join(cc_emails)
            if bcc_emails:
                msg['Bcc'] = ', '.join(bcc_emails)
            
            # Add body
            msg.attach(MIMEText(body, 'html' if '<html>' in body else 'plain'))
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    self._attach_file(msg, attachment)
            
            # Send email
            all_recipients = to_emails.copy()
            if cc_emails:
                all_recipients.extend(cc_emails)
            if bcc_emails:
                all_recipients.extend(bcc_emails)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg, self.from_email, all_recipients)
            
            print(f"✅ Email sent successfully to {len(all_recipients)} recipients")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
    
    def _attach_file(self, msg: MIMEMultipart, attachment: Dict[str, Any]):
        """Attach a file to the email."""
        try:
            part = MIMEBase('application', 'octet-stream')
            
            if 'file_path' in attachment:
                # Read from file
                with open(attachment['file_path'], 'rb') as file:
                    part.set_payload(file.read())
            elif 'content' in attachment:
                # Use provided content
                part.set_payload(attachment['content'])
            
            encoders.encode_base64(part)
            filename = attachment.get('filename', 'attachment.pdf')
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )
            msg.attach(part)
        except Exception as e:
            print(f"⚠️ Failed to attach file: {e}")
    
    def create_churn_report_pdf(
        self,
        customer_data: Dict[str, Any],
        prediction_result: Dict[str, Any],
        include_charts: bool = True
    ) -> bytes:
        """Create a PDF report for churn prediction."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#2E7D32')
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.HexColor('#1565C0')
        )
        
        normal_style = styles['Normal']
        
        # Title
        story.append(Paragraph("Customer Churn Analysis Report", title_style))
        story.append(Spacer(1, 20))
        
        # Report metadata
        story.append(Paragraph(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
        if 'customer_id' in customer_data:
            story.append(Paragraph(f"Customer ID: {customer_data.get('customer_id', 'N/A')}", normal_style))
        story.append(Spacer(1, 20))
        
        # Prediction Summary
        story.append(Paragraph("Prediction Summary", heading_style))
        
        churn_prob = prediction_result.get('churn_probability', 0)
        churn_label = prediction_result.get('churn_label', 0)
        risk_level = "HIGH" if churn_prob > 0.7 else "MEDIUM" if churn_prob > 0.4 else "LOW"
        
        summary_data = [
            ["Prediction", f"{'Likely to Churn' if churn_label == 1 else 'Not Likely to Churn'}"],
            ["Churn Probability", f"{churn_prob:.1%}"],
            ["Risk Level", risk_level],
            ["Confidence", f"{prediction_result.get('probability_percent', '0%')}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E3F2FD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#0D47A1')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FAFAFA')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDBDBD'))
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Customer Information
        story.append(Paragraph("Customer Information", heading_style))
        
        # Create customer info table
        customer_info = []
        for key, value in customer_data.items():
            if key != 'customer_id' and not key.startswith('_'):
                formatted_key = key.replace('_', ' ').title()
                formatted_value = str(value).title() if isinstance(value, str) else str(value)
                customer_info.append([formatted_key, formatted_value])
        
        if customer_info:
            customer_table = Table(customer_info, colWidths=[2*inch, 3*inch])
            customer_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F3E5F5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#4A148C')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            story.append(customer_table)
        
        story.append(Spacer(1, 20))
        
        # Feature Importance (SHAP values)
        shap_values = prediction_result.get('shap_values', {})
        if shap_values:
            story.append(Paragraph("Feature Importance Analysis", heading_style))
            story.append(Paragraph("Top features influencing the prediction:", normal_style))
            
            # Sort by absolute value and get top 10
            sorted_features = sorted(
                shap_values.items(),
                key=lambda x: abs(x[1]),
                reverse=True
            )[:10]
            
            feature_data = [["Feature", "Impact Score"]]
            for feature, value in sorted_features:
                feature_name = feature.replace('_', ' ').title()
                feature_data.append([feature_name, f"{value:+.3f}"])
            
            feature_table = Table(feature_data, colWidths=[3*inch, 2*inch])
            feature_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FFF3E0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#E65100')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            story.append(feature_table)
        
        story.append(Spacer(1, 20))
        
        # Recommendations
        story.append(Paragraph("Recommendations", heading_style))
        
        recommendations = self._generate_recommendations(churn_label, churn_prob, customer_data)
        for i, rec in enumerate(recommendations, 1):
            story.append(Paragraph(f"{i}. {rec}", normal_style))
        
        story.append(Spacer(1, 20))
        
        # Footer
        story.append(Paragraph("Generated by Customer Churn AI System", 
                              ParagraphStyle('Footer', parent=normal_style, fontSize=9, 
                                           textColor=colors.gray)))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _generate_recommendations(self, label: int, proba: float, data: Dict[str, Any]) -> List[str]:
        """Generate business recommendations."""
        recommendations = []
        
        if label == 1 or proba > 0.7:
            recommendations.append("🔴 **High Priority**: Customer shows high churn risk")
            recommendations.append("Immediate intervention required - contact within 24 hours")
            
            # Contract analysis
            contract = str(data.get('Contract', '')).lower()
            if 'month' in contract:
                recommendations.append("Offer annual contract with 15% discount")
            
            # Payment method
            payment = str(data.get('PaymentMethod', '')).lower()
            if any(x in payment for x in ['electronic', 'check', 'bank']):
                recommendations.append("Suggest automatic payment setup with 5% discount")
            
            # Tenure-based
            tenure = float(data.get('tenure', 0))
            if tenure < 6:
                recommendations.append("New customer - consider onboarding support call")
            elif tenure > 24:
                recommendations.append("Loyal customer - offer exclusive loyalty rewards")
        
        elif proba > 0.4:
            recommendations.append("🟡 **Medium Priority**: Monitor customer engagement")
            recommendations.append("Schedule proactive check-in within 1 week")
            
            if data.get('PaperlessBilling', '').lower() == 'yes':
                recommendations.append("Consider paper bill discount to improve retention")
        
        else:
            recommendations.append("🟢 **Low Priority**: Customer appears stable")
            recommendations.append("Maintain current service level")
            recommendations.append("Include in regular satisfaction survey")
        
        # General recommendations
        recommendations.append("Review service usage patterns monthly")
        recommendations.append("Track customer feedback and complaints")
        
        return recommendations
    
    def send_churn_report_email(
        self,
        to_emails: List[str],
        customer_data: Dict[str, Any],
        prediction_result: Dict[str, Any],
        subject: Optional[str] = None,
        additional_notes: Optional[str] = None
    ) -> bool:
        """Send churn prediction report via email."""
        # Create PDF report
        pdf_content = self.create_churn_report_pdf(customer_data, prediction_result)
        
        # Create email subject
        if not subject:
            cust_id = customer_data.get('customer_id', 'Customer')
            churn_prob = prediction_result.get('churn_probability', 0)
            risk = "HIGH" if churn_prob > 0.7 else "MEDIUM" if churn_prob > 0.4 else "LOW"
            subject = f"[{risk} RISK] Churn Analysis Report for {cust_id}"
        
        # Create email body
        churn_prob = prediction_result.get('churn_probability', 0)
        churn_label = prediction_result.get('churn_label', 0)
        
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <h2 style="color: #2E7D32;">Customer Churn Analysis Report</h2>
            
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
                <h3 style="color: {'#dc3545' if churn_label == 1 else '#28a745'}">
                    {'🚨 HIGH CHURN RISK DETECTED' if churn_label == 1 else '✅ LOW CHURN RISK'}
                </h3>
                <p><strong>Churn Probability:</strong> {churn_prob:.1%}</p>
                <p><strong>Prediction:</strong> {'Likely to Churn' if churn_label == 1 else 'Not Likely to Churn'}</p>
                <p><strong>Confidence:</strong> {prediction_result.get('probability_percent', '0%')}</p>
            </div>
            
            <h3>Customer Summary:</h3>
            <ul>
        """
        
        # Add key customer info
        for key in ['customer_id', 'Contract', 'tenure', 'MonthlyCharges', 'TotalCharges']:
            if key in customer_data:
                formatted_key = key.replace('_', ' ').title()
                body += f"<li><strong>{formatted_key}:</strong> {customer_data[key]}</li>"
        
        body += """
            </ul>
            
            <h3>Report Details:</h3>
            <p>A detailed PDF report is attached with:</p>
            <ul>
                <li>Complete prediction analysis</li>
                <li>Feature importance scores</li>
                <li>Business recommendations</li>
                <li>Retention strategies</li>
            </ul>
        """
        
        if additional_notes:
            body += f"""
            <div style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
                <h4 style="color: #856404;">Additional Notes:</h4>
                <p>{additional_notes}</p>
            </div>
            """
        
        body += """
            <hr>
            <p style="color: #6c757d; font-size: 12px;">
                This report was automatically generated by the Customer Churn AI System.<br>
                Generated on: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """
            </p>
        </body>
        </html>
        """
        
        # Prepare attachments
        attachments = [{
            'filename': f"Churn_Report_{customer_data.get('customer_id', 'Customer')}_{datetime.now().strftime('%Y%m%d')}.pdf",
            'content': pdf_content
        }]
        
        # Send email
        return self.send_email(to_emails, subject, body, attachments)
    
    def send_bulk_report_email(
        self,
        to_emails: List[str],
        predictions_df: pd.DataFrame,
        original_filename: str
    ) -> bool:
        """Send bulk prediction results via email."""
        try:
            # Save predictions to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"bulk_predictions_{timestamp}.csv"
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
                predictions_df.to_csv(f, index=False)
                csv_path = f.name
            
            # Create summary
            total_customers = len(predictions_df)
            high_risk = len(predictions_df[predictions_df['churn_probability'] > 0.7])
            medium_risk = len(predictions_df[(predictions_df['churn_probability'] > 0.4) & 
                                            (predictions_df['churn_probability'] <= 0.7)])
            low_risk = len(predictions_df[predictions_df['churn_probability'] <= 0.4])
            
            # Email body
            subject = f"Bulk Churn Analysis Results - {total_customers} Customers"
            
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6;">
                <h2 style="color: #2E7D32;">Bulk Churn Analysis Complete</h2>
                
                <div style="background-color: #e8f4fd; padding: 20px; border-radius: 5px; margin: 20px 0;">
                    <h3>📊 Analysis Summary</h3>
                    <p><strong>File Processed:</strong> {original_filename}</p>
                    <p><strong>Total Customers Analyzed:</strong> {total_customers}</p>
                    <p><strong>High Risk Customers (>{70}%):</strong> {high_risk}</p>
                    <p><strong>Medium Risk Customers ({40}-{70}%):</strong> {medium_risk}</p>
                    <p><strong>Low Risk Customers (<{40}%):</strong> {low_risk}</p>
                </div>
                
                <h3>📋 What's Included:</h3>
                <ul>
                    <li>Complete predictions CSV file (attached)</li>
                    <li>Churn probability for each customer</li>
                    <li>Risk classification (High/Medium/Low)</li>
                    <li>Customer IDs and relevant data</li>
                </ul>
                
                <h3>🚨 Immediate Actions Recommended:</h3>
                <ul>
                    <li>Contact {high_risk} high-risk customers within 48 hours</li>
                    <li>Review {medium_risk} medium-risk customers this week</li>
                    <li>Monitor {low_risk} low-risk customers monthly</li>
                </ul>
                
                <hr>
                <p style="color: #6c757d; font-size: 12px;">
                    Generated by Customer Churn AI System on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </body>
            </html>
            """
            
            # Prepare attachments
            with open(csv_path, 'rb') as f:
                csv_content = f.read()
            
            attachments = [{
                'filename': csv_filename,
                'content': csv_content
            }]
            
            # Send email
            success = self.send_email(to_emails, subject, body, attachments)
            
            # Clean up
            os.unlink(csv_path)
            
            return success
            
        except Exception as e:
            print(f"❌ Failed to send bulk report email: {e}")
            return False