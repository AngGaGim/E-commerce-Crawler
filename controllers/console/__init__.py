from flask import Blueprint

from libs.external_api import ExternalApi

bp = Blueprint('console', __name__, url_prefix='/v1')
api = ExternalApi(bp)

from .goods import goods
from .cookies import cookies
from .excel import excel
