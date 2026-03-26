import os

from dotenv import load_dotenv

load_dotenv()

USPTO_API_KEY = os.getenv("USPTO_API_KEY")
EPO_CONSUMER_KEY = os.getenv("EPO_CONSUMER_KEY")
EPO_CONSUMER_SECRET = os.getenv("EPO_CONSUMER_SECRET")
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY")

PPUBS_BASE_URL = "https://ppubs.uspto.gov/dirsearch-public/searches"
USPTO_ODP_BASE_URL = "https://api.uspto.gov"
SEMANTIC_SCHOLAR_BASE_URL = "https://api.semanticscholar.org/graph/v1"
EPO_OPS_BASE_URL = "https://ops.epo.org/3.2"
EPO_AUTH_URL = "https://ops.epo.org/3.2/auth/accesstoken"
