from flask_restful import fields

goods_info_fields = {
    'goods_id': fields.String,
    'jd': fields.String,
    'tb': fields.String,
    'pdd': fields.String,
    'update': fields.String
}

goods_comparision_fields = {
    'data': fields.List(fields.Nested(goods_info_fields))
}
