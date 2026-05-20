from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'
REPORTS_DIR = BASE_DIR / 'reports'

DEFAULT_DATASET_PATH = DATA_DIR / 'sample_network_traffic.csv'
DEFAULT_MODEL_PATH = MODELS_DIR / 'random_forest_ids.joblib'
DEFAULT_METADATA_PATH = MODELS_DIR / 'model_metadata.json'

FEATURE_COLUMNS = [
    'duration',
    'src_bytes',
    'dst_bytes',
    'count',
    'srv_count',
    'serror_rate',
    'same_srv_rate',
    'dst_host_count',
    'dst_host_srv_count',
    'dst_host_same_src_port_rate',
]

LABEL_COLUMN = 'label'
ATTACK_SCORE_COLUMN = 'attack_score'
TRADITIONAL_RULE_COLUMNS = FEATURE_COLUMNS

DASHBOARD_TITLE = 'Comparative IDS Prototype for Cloud Security'
