from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import DASHBOARD_TITLE, DEFAULT_DATASET_PATH, FEATURE_COLUMNS
from src.pipeline import run_comparison

st.set_page_config(page_title=DASHBOARD_TITLE, layout='wide')
st.title(DASHBOARD_TITLE)
st.caption('Prototype for comparing a transparent rule-based IDS with an AI-driven IDS model in a cloud-security style workflow.')

st.sidebar.header('Run Settings')
uploaded_file = st.sidebar.file_uploader('Optional: upload a CSV dataset with the required columns', type=['csv'])
st.sidebar.markdown('**Required columns**')
st.sidebar.code('\n'.join(FEATURE_COLUMNS + ['label']))
run_button = st.sidebar.button('Run comparative analysis', type='primary')

if 'results' not in st.session_state:
    st.session_state['results'] = None

if run_button:
    try:
        dataset_path = DEFAULT_DATASET_PATH
        if uploaded_file is not None:
            upload_dir = Path('data')
            upload_dir.mkdir(exist_ok=True)
            dataset_path = upload_dir / 'uploaded_dataset.csv'
            dataset_path.write_bytes(uploaded_file.getvalue())
        st.session_state['results'] = run_comparison(dataset_path)
        st.success('Analysis completed successfully.')
    except Exception as exc:  # pragma: no cover - user-facing safety
        st.exception(exc)

results = st.session_state.get('results')

if results is None:
    st.info('Click **Run comparative analysis** to train/load the AI detector, execute both detection paths, and generate evaluation metrics.')
    st.write(f'Default sample dataset path: `{DEFAULT_DATASET_PATH}`')
else:
    col1, col2, col3 = st.columns(3)
    col1.metric('Total Records', results['row_count'])
    col2.metric('Benign Records', results['benign_count'])
    col3.metric('Attack Records', results['attack_count'])

    st.subheader('Comparative Metrics')
    st.dataframe(results['metrics_table'], use_container_width=True)

    st.subheader('Feature Importance from AI Model')
    if not results['feature_importance'].empty:
        st.bar_chart(results['feature_importance'].set_index('Feature'))
    else:
        st.warning('Feature importance is unavailable for the current model.')

    st.subheader('Prediction Samples')
    st.dataframe(results['predictions_df'].head(50), use_container_width=True)

    csv_bytes = results['predictions_df'].to_csv(index=False).encode('utf-8')
    st.download_button(
        'Download predictions as CSV',
        data=csv_bytes,
        file_name='comparative_ids_predictions.csv',
        mime='text/csv',
    )

    st.success(f"A timestamped report was also saved locally at: {results['report_path']}")
