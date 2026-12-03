# encoding: utf-8

import pytest
from sqlalchemy import select

import ckan.model as model
from ckan.model.types import JsonDictType, JsonType
from ckan.tests import factories


@pytest.mark.parametrize("type_", [JsonType, JsonDictType])
def test_json_types_are_cacheable(type_):
    column = model.Resource.__table__.c.extras
    statement = select(column).where(column.cast(type_) == {"a": 1})
    assert statement._generate_cache_key() is not None


def test_cached_statement_uses_current_json_value():
    resource = factories.Resource()
    query = model.Session.query(model.Resource).filter_by(id=resource["id"])

    for value in ({"a": "1"}, {"b": "2"}):
        query.update({"extras": value}, synchronize_session=False)
        model.Session.expire_all()
        assert query.one().extras == value
