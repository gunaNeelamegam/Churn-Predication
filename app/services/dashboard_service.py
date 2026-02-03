import os
import pandas as pd
import plotly.express as px
from typing import Dict, Any
from app.core.config import settings

class DashboardService:
    def __init__(self):
        self.config = settings

    def _load_base_data(self) -> pd.DataFrame:
        """Load data for dashboard visualizations."""
        candidates = [
            os.path.join(self.config.DATA_DIR, 'telco_churn_sample.csv'),
            os.path.join(self.config.UPLOAD_FOLDER, 'last_bulk.csv'),
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return pd.read_csv(path)
                except Exception as e:
                    print(f"Warning: Could not load {path}: {e}")
                    continue
        return pd.DataFrame()

    def build_dashboard_figures(self) -> Dict[str, Any]:
        """Build dashboard visualizations."""
        df = self._load_base_data()
        figs: Dict[str, Any] = {}
        
        if df.empty:
            return figs

        # Overall churn rate
        if 'Churn' in df.columns:
            churn_rate = df['Churn'].map(
                lambda x: 1 if str(x).lower() in {'yes', '1', 'true'} else 0
            ).mean()
            figs['overall_churn_rate'] = {'value': float(churn_rate)}
        else:
            figs['overall_churn_rate'] = {'value': None}

        # Churn by Contract Type
        if 'Contract' in df.columns and 'Churn' in df.columns:
            tmp = df.copy()
            tmp['ChurnBin'] = tmp['Churn'].map(
                lambda x: 1 if str(x).lower() in {'yes', '1', 'true'} else 0
            )
            fig_contract = px.bar(
                tmp.groupby('Contract', as_index=False)['ChurnBin'].mean(),
                x='Contract', 
                y='ChurnBin', 
                title='Churn Rate by Contract Type'
            )
            figs['churn_by_contract'] = fig_contract.to_dict()

        # Churn by Tenure
        if 'tenure' in df.columns and 'Churn' in df.columns:
            tmp = df.copy()
            tmp['ChurnBin'] = tmp['Churn'].map(
                lambda x: 1 if str(x).lower() in {'yes', '1', 'true'} else 0
            )
            fig_tenure = px.histogram(
                tmp, 
                x='tenure', 
                color='Churn', 
                barmode='group', 
                nbins=30, 
                title='Churn by Tenure'
            )
            figs['churn_by_tenure'] = fig_tenure.to_dict()

        return figs