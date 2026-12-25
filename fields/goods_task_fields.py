from flask_restful import fields

goods_task_fields = {
    'task_id': fields.String,
    'goods_info': fields.Raw,
    'result': fields.String,
    'status': fields.String
}
