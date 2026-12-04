"""Behavioral reconciliation tests against original files and delivered artifacts."""
from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json
import unittest

import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k=json.loads((ROOT/'reports/kpis.json').read_text())
        cls.quality=json.loads((ROOT/'reports/data_quality.json').read_text())
        cls.cats=pd.read_csv(ROOT/'reports/categories.csv')
        cls.monthly=pd.read_csv(ROOT/'reports/monthly.csv')
        cls.model=json.loads((ROOT/'reports/model_metrics.json').read_text())

    def test_original_files_unchanged(self):
        for entry in self.quality['files'].values():
            self.assertEqual(hashlib.sha256((ROOT/'data/raw'/entry['file']).read_bytes()).hexdigest(),entry['sha256'])

    def test_historical_reconciliation_independent_decimal(self):
        with (ROOT/'data/raw/olist_orders_dataset.csv').open() as f:
            delivered={r['order_id'] for r in csv.DictReader(f) if r['order_status']=='delivered'}
        value=Decimal(0);units=0
        with (ROOT/'data/raw/olist_order_items_dataset.csv').open() as f:
            for r in csv.DictReader(f):
                if r['order_id'] in delivered:
                    units+=1;value+=Decimal(r['price'])
        self.assertEqual(units,self.k['historical_units'])
        self.assertEqual(value,Decimal(str(self.k['historical_value_brl'])))

    def test_window_category_and_monthly_reconcile(self):
        for df in [self.cats,self.monthly]:
            self.assertEqual(int(df.units.sum()),self.k['units'])
            self.assertEqual(int(df.value_cents.sum()),round(self.k['value_brl']*100))
        self.assertAlmostEqual(self.cats.share_pct.sum(),100,places=8)

    def test_unknown_category_retained(self):
        historic=pd.read_csv(ROOT/'reports/historical_categories.csv')
        self.assertEqual(int(historic.loc[historic.category.eq('Sin categoria'),'units'].iloc[0]),1537)

    def test_months_contiguous(self):
        expected=pd.period_range('2017-02','2018-07',freq='M').astype(str).tolist()
        self.assertEqual(self.monthly.month.tolist(),expected)

    def test_logistics_denominators(self):
        self.assertTrue(self.cats.eligible_orders.le(self.cats.orders).all())
        self.assertTrue(self.cats.late_orders.le(self.cats.eligible_orders).all())
        self.assertTrue(self.cats.review_count.le(self.cats.orders).all())
        # Category order counts can overlap, but article counts must not.
        self.assertGreaterEqual(int(self.cats.orders.sum()),self.k['orders'])

    def test_temporal_embargo_and_no_overlap(self):
        audit=self.model['split_audit']
        self.assertEqual(audit['overlapping_order_ids'],0)
        self.assertLess(pd.Timestamp(audit['train_latest_label']),pd.Timestamp('2018-01-01'))
        self.assertLess(pd.Timestamp(audit['validation_latest_label']),pd.Timestamp('2018-04-01'))
        self.assertGreaterEqual(pd.Timestamp(audit['test_first_approval']),pd.Timestamp('2018-04-01'))
        forbidden={'late','review_score','order_delivered_customer_date','order_estimated_delivery_date','delivery_days'}
        self.assertFalse(forbidden.intersection(self.model['features']))

    def test_model_policy_and_confusion_counts(self):
        self.assertLessEqual(self.model['validation']['alert_rate'],.20)
        for key in ['test','validation','baseline_test']:
            m=self.model[key]
            self.assertEqual(sum(m['confusion_matrix_tn_fp_fn_tp']),m['n'])
            self.assertTrue(0<=m['average_precision']<=1)
            self.assertTrue(0<=m['brier']<=1)

    def test_notebook_executed_without_errors(self):
        nb=json.loads((ROOT/'notebooks/commerceiq_analysis.ipynb').read_text())
        cells=[c for c in nb['cells'] if c['cell_type']=='code']
        self.assertGreater(len(cells),5)
        self.assertTrue(all(c['execution_count'] is not None for c in cells))
        self.assertFalse(any(o.get('output_type')=='error' for c in cells for o in c['outputs']))

    def test_cohort_censoring(self):
        cohorts=pd.read_csv(ROOT/'reports/cohorts.csv')
        self.assertTrue(cohorts.loc[cohorts.age_month.eq(0),'retention_pct'].eq(100).all())
        self.assertTrue(cohorts.loc[cohorts.cohort.eq('2018-07') & cohorts.age_month.gt(0),'retention_pct'].isna().all())

    def test_dashboard_no_personal_records_or_external_scripts(self):
        page=(ROOT/'dashboards/commerceiq.html').read_text()
        self.assertNotIn('script src=',page)
        self.assertNotIn('review_comment_message',page)
        self.assertNotIn('4244733e06e7ecb4970a6e2683c13e61',page)
        self.assertIn('Santo Domingo: escenario ficticio',page)


if __name__=='__main__':unittest.main(verbosity=2)
