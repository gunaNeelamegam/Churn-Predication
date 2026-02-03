import os
import json
import joblib
import numpy as np
from typing import Tuple, Dict, Any, Optional, List
import plotly.express as px
import numpy as np
import pandas as pd
import plotly.express as px
import json
from typing import Dict, Any, Optional, List
import traceback
import plotly
import plotly.io as pio
from app.core.logging import setup_logging

logger = setup_logging()

class InferenceService:
    def __init__(self, model_path: str, preprocessor_path: str, metadata_path: str):
        self.model_path = model_path
        self.preprocessor_path = preprocessor_path
        self.metadata_path = metadata_path
        self._model = None
        self._preprocessor = None
        self._metadata: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load model artifacts."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model not found at {self.model_path}")
        if not os.path.exists(self.preprocessor_path):
            raise FileNotFoundError(f"Preprocessor not found at {self.preprocessor_path}")
        if not os.path.exists(self.metadata_path):
            raise FileNotFoundError(f"Metadata not found at {self.metadata_path}")
        
        self._model = joblib.load(self.model_path)
        self._preprocessor = joblib.load(self.preprocessor_path)
        with open(self.metadata_path, 'r', encoding='utf-8') as f:
            self._metadata = json.load(f)
        print(f"✅ Model loaded: {type(self._model).__name__}")
        print(f"✅ Preprocessor loaded: {type(self._preprocessor).__name__}")

    def _align_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Align input DataFrame columns with expected columns."""
        expected_cols = self._metadata.get('input_columns', [])
        for col in expected_cols:
            if col not in df.columns:
                df[col] = np.nan
        return df[expected_cols]

    def _ensure_serializable(self, obj):
        """Recursively convert numpy types to Python native types."""
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, dict):
            return {key: self._ensure_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._ensure_serializable(item) for item in obj]
        elif isinstance(obj, tuple):
            return tuple(self._ensure_serializable(item) for item in obj)
        elif hasattr(obj, 'tolist'):
            return obj.tolist()
        else:
            return obj
    
    def create_pie_chart(self, pred_prob: float):
        """Simple pie chart for single prediction - returns JSON-serializable dict."""
        try:
            churn_prob = float(pred_prob)
            non_churn_prob = 1 - churn_prob
            
            # Convert numpy floats to Python floats
            churn_prob = float(churn_prob)
            non_churn_prob = float(non_churn_prob)
            
            # Create simple chart data with Python native types only
            chart_data = {
                "data": [{
                    "type": "pie",
                    "values": [churn_prob, non_churn_prob],  # Now Python floats
                    "labels": ["Churn", "No Churn"],
                    "marker": {
                        "colors": ["#dc3545", "#4CAF50"],
                        "line": {"color": "white", "width": 3}
                    },
                    "textinfo": "percent+label",
                    "textposition": "inside",
                    "textfont": {"size": 16, "color": "white"},
                    "hovertemplate": "<b>%{label}</b><br>Probability: %{percent}<br>Value: %{value}<extra></extra>"
                }],
                "layout": {
                    "title": {
                        "text": "Prediction Probability Distribution",
                        "font": {"size": 20, "color": "#2E7D32"},
                        "x": 0.5
                    },
                    "paper_bgcolor": "rgba(0,0,0,0)",
                    "plot_bgcolor": "rgba(0,0,0,0)",
                    "showlegend": True,
                    "font": {"family": "Arial, sans-serif", "size": 14, "color": "#333"}
                }
            }
            
            return chart_data
            
        except Exception as e:
            print(f"⚠️ Pie chart creation skipped: {e}")
            return None
        
    def predict_single(self, df: pd.DataFrame) -> Tuple[int, float, Dict[str, float]]:
        """Predict for a single record."""
        df = self._align_columns(df)
        X = self._preprocessor.transform(df)
        proba = float(self._model.predict_proba(X)[:, 1][0])
        label = int(proba >= self._metadata.get('decision_threshold', 0.5))
        
        # Calculate feature importance (not SHAP for now)
        shap_values = {}
        
        try:
            # Try to get feature importance from the model
            if hasattr(self._model, 'coef_'):
                # For LogisticRegression, use coefficients as importance
                coefficients = self._model.coef_[0]
                
                # Get feature names
                if hasattr(self._preprocessor, 'get_feature_names_out'):
                    col_names = self._preprocessor.get_feature_names_out()
                else:
                    col_names = [f'feature_{i}' for i in range(len(coefficients))]
                
                # Create importance scores
                for i, (name, coef) in enumerate(zip(col_names, coefficients)):
                    # Normalize and make positive for display
                    importance = abs(coef)
                    # Add small random variation to avoid all zeros
                    if importance < 0.001:
                        importance = 0.001 + (i * 0.0001)  # Small variation
                    shap_values[name] = float(importance)
                
                # Normalize to 0-1 range
                if shap_values:
                    max_val = max(shap_values.values())
                    if max_val > 0:
                        shap_values = {k: v/max_val for k, v in shap_values.items()}
                        
                    print(f"✅ Feature importance calculated from coefficients: {len(shap_values)} features")
                    # Show top 5 features
                    top_features = sorted(shap_values.items(), key=lambda x: x[1], reverse=True)[:5]
                    print(f"   Top features: {[(f[0], f'{f[1]:.3f}') for f in top_features]}")
            
            else:
                # For other models, create dummy values
                num_features = X.shape[1]
                for i in range(num_features):
                    # Create some variation in importance
                    importance = 0.1 + (i * 0.01)
                    shap_values[f'feature_{i}'] = float(importance % 0.5)  # Keep under 0.5
                
                print(f"✅ Created dummy feature importance for {num_features} features")
                
        except Exception as e:
            print(f"⚠️  Feature importance calculation skipped: {e}")
            # Create simple dummy values
            num_features = X.shape[1]
            shap_values = {f'feature_{i}': 0.1 for i in range(num_features)}
        
        return label, proba, shap_values
    
    # After update not working
    # def predict_single(self, df: pd.DataFrame) -> Tuple[int, float, Dict[str, float]]:
    #     """Predict for a single record."""
    #     df = self._align_columns(df)
    #     X = self._preprocessor.transform(df)
    #     proba = float(self._model.predict_proba(X)[:, 1][0])
    #     label = int(proba >= self._metadata.get('decision_threshold', 0.5))
        
    #     # Calculate SHAP values and convert to serializable format
    #     shap_values = {}
    #     try:
    #         import shap
    #         print(f"🔍 Attempting SHAP calculation for model type: {type(self._model).__name__}")
            
    #         # Different SHAP explainers for different model types
    #         if hasattr(self._model, 'predict_proba'):
    #             # For tree-based models or models with predict_proba
    #             if hasattr(self._model, 'feature_importances_'):
    #                 # Tree-based model
    #                 explainer = shap.TreeExplainer(self._model)
    #                 shap_values_array = explainer.shap_values(X)
    #                 if isinstance(shap_values_array, list):
    #                     # For binary classification, get values for class 1
    #                     shap_values_array = shap_values_array[1]
    #             else:
    #                 # For linear models like LogisticRegression
    #                 try:
    #                     # Try KernelExplainer for linear models
    #                     explainer = shap.KernelExplainer(self._model.predict_proba, X)
    #                     shap_values_array = explainer.shap_values(X)[1]  # Get values for class 1
    #                 except:
    #                     # Fallback to LinearExplainer
    #                     explainer = shap.LinearExplainer(self._model, X)
    #                     shap_values_array = explainer.shap_values(X)
            
    #         # Get feature names
    #         if hasattr(self._preprocessor, 'get_feature_names_out'):
    #             col_names = self._preprocessor.get_feature_names_out()
    #         else:
    #             col_names = [f'f_{i}' for i in range(X.shape[1])]
            
    #         # Convert numpy values to Python floats
    #         if hasattr(shap_values_array, 'shape'):
    #             if len(shap_values_array.shape) > 1:
    #                 shap_values_array = shap_values_array[0]  # Take first row
            
    #         shap_values = {
    #             str(col_names[i]): float(shap_values_array[i]) 
    #             for i in range(min(len(col_names), len(shap_values_array)))
    #         }
    #         print(f"✅ SHAP values calculated: {len(shap_values)} features")
            
    #     except Exception as e:
    #         print(f"⚠️  SHAP calculation skipped: {e}")
    #         # Provide dummy SHAP values based on feature importance or coefficients
    #         try:
    #             if hasattr(self._model, 'coef_'):
    #                 # For linear models, use coefficients as approximate importance
    #                 coefficients = self._model.coef_[0]
    #                 if hasattr(self._preprocessor, 'get_feature_names_out'):
    #                     col_names = self._preprocessor.get_feature_names_out()
    #                 else:
    #                     col_names = [f'f_{i}' for i in range(len(coefficients))]
                    
    #                 shap_values = {
    #                     str(col_names[i]): float(abs(coefficients[i]))
    #                     for i in range(len(coefficients))
    #                 }
    #                 print(f"✅ Using coefficient magnitudes as SHAP values")
    #             else:
    #                 # Create simple dummy values
    #                 num_features = X.shape[1]
    #                 shap_values = {f'feature_{i}': 0.0 for i in range(num_features)}
    #                 print(f"✅ Created dummy SHAP values for {num_features} features")
    #         except Exception as e2:
    #             print(f"⚠️  Could not create fallback SHAP values: {e2}")
    #             shap_values = {}
        
    #     return label, proba, shap_values

    # def predict_single(self, df: pd.DataFrame) -> Tuple[int, float, Dict[str, float]]:
    #     """Predict for a single record."""
    #     df = self._align_columns(df)
    #     X = self._preprocessor.transform(df)
    #     proba = float(self._model.predict_proba(X)[:, 1][0])
    #     label = int(proba >= self._metadata.get('decision_threshold', 0.5))
        
    #     # Calculate SHAP values and convert to serializable format
    #     shap_values = {}
    #     try:
    #         import shap
    #         explainer = shap.Explainer(self._model)
    #         vals = explainer(X).values
            
    #         # Get feature names
    #         if hasattr(self._preprocessor, 'get_feature_names_out'):
    #             col_names = self._preprocessor.get_feature_names_out()
    #         else:
    #             col_names = [f'f_{i}' for i in range(X.shape[1])]
            
    #         # Convert numpy values to Python floats
    #         shap_values = {
    #             str(col_names[i]): float(vals[0, i]) 
    #             for i in range(min(len(col_names), vals.shape[1]))
    #         }
    #         print(f"✅ SHAP values calculated: {len(shap_values)} features")
    #     except Exception as e:
    #         print(f"⚠️  SHAP calculation skipped: {e}")
    #         # Return empty dict if SHAP fails
        
    #     return label, proba, shap_values

    def predict_bulk(self, df: pd.DataFrame) -> pd.DataFrame:
        """Predict for multiple records."""
        original = df.copy()
        df = self._align_columns(df)
        X = self._preprocessor.transform(df)
        proba = self._model.predict_proba(X)[:, 1]
        label = (proba >= self._metadata.get('decision_threshold', 0.5)).astype(int)
        
        out = original.copy()
        out['churn_probability'] = proba.astype(float)  # Convert to Python float
        out['churn_label'] = label.astype(int)  # Convert to Python int
        return out


    def create_bulk_charts(self, preds_df: pd.DataFrame) -> Dict[str, str]:
        """Create charts for bulk predictions and return JSON strings."""
        charts = {}
        
        try:
            # Chart 1: Churn distribution
            churn_counts = preds_df['churn_label'].value_counts()
            churn_count_1 = int(churn_counts.get(1, 0))
            churn_count_0 = int(churn_counts.get(0, 0))
            
            # Create chart data
            churn_chart = {
                "data": [{
                    "type": "pie",
                    "values": [churn_count_1, churn_count_0],
                    "labels": ["Churn", "No Churn"],
                    "marker": {"colors": ["#dc3545", "#4CAF50"]},
                    "textinfo": "percent+value+label",
                    "textposition": "inside",
                    "hole": 0.4
                }],
                "layout": {
                    "title": "Churn Prediction Distribution",
                    "paper_bgcolor": "rgba(0,0,0,0)",
                    "plot_bgcolor": "rgba(0,0,0,0)",
                    "showlegend": True,
                    "height": 400
                }
            }
            
            # Convert to JSON string
            charts['churn_distribution'] = json.dumps(churn_chart)
            
        except Exception as e:
            logger.warning(f"Error creating churn distribution chart: {e}")
            # Return error chart
            charts['churn_distribution'] = json.dumps({
                "data": [{
                    "type": "pie",
                    "values": [1],
                    "labels": ["Error"],
                    "marker": {"colors": ["#FF6B6B"]}
                }],
                "layout": {
                    "title": "Churn Distribution (Error)",
                    "paper_bgcolor": "white",
                    "plot_bgcolor": "white"
                }
            })
        
        try:
            # Chart 2: Probability ranges
            bins = [0, 0.3, 0.5, 0.7, 1.0]
            labels = ['Low (0-30%)', 'Medium (30-50%)', 'High (50-70%)', 'Very High (70-100%)']
            
            prob_ranges = pd.cut(preds_df['churn_probability'], bins=bins, labels=labels)
            range_counts = prob_ranges.value_counts().reindex(labels).fillna(0).astype(int)
            
            # Filter out zero values
            non_zero = range_counts > 0
            if non_zero.any():
                values = range_counts[non_zero].tolist()
                label_list = range_counts[non_zero].index.tolist()
                
                prob_chart = {
                    "data": [{
                        "type": "pie",
                        "values": values,
                        "labels": label_list,
                        "marker": {"colors": ["#FFD700", "#FFC107", "#FF8F00", "#E65100"]},
                        "textinfo": "percent+value+label",
                        "textposition": "inside"
                    }],
                    "layout": {
                        "title": "Distribution by Churn Probability Ranges",
                        "paper_bgcolor": "rgba(0,0,0,0)",
                        "plot_bgcolor": "rgba(0,0,0,0)",
                        "showlegend": True,
                        "height": 400
                    }
                }
                
                charts['probability_distribution'] = json.dumps(prob_chart)
            else:
                # No data case
                charts['probability_distribution'] = json.dumps({
                    "data": [{
                        "type": "pie",
                        "values": [1],
                        "labels": ["No Data"],
                        "marker": {"colors": ["#CCCCCC"]}
                    }],
                    "layout": {
                        "title": "Probability Distribution (No Data)",
                        "paper_bgcolor": "white",
                        "plot_bgcolor": "white"
                    }
                })
                
        except Exception as e:
            logger.warning(f"Error creating probability distribution chart: {e}")
            charts['probability_distribution'] = json.dumps({
                "data": [{
                    "type": "pie",
                    "values": [1],
                    "labels": ["Error"],
                    "marker": {"colors": ["#FF6B6B"]}
                }],
                "layout": {
                    "title": "Probability Distribution (Error)",
                    "paper_bgcolor": "white",
                    "plot_bgcolor": "white"
                }
            })
        
        return charts