from flask_restful import fields


class DefaultListField(fields.List):
    def output(self, key, obj):
        value = super(DefaultListField, self).output(key, obj)
        return value if value is not None else []
