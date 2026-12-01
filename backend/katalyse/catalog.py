"""Read the canonical native contracts, not upstream wire schemas."""
from pathlib import Path
import json
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012
ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs' / 'technical-reference'
OPENAPI = json.loads((DOC/'openapi.json').read_text())
CATALOG = json.loads((DOC/'domain-catalog.json').read_text())
ENTITIES = {x['entity']: x for x in CATALOG}
STUDIOS = sorted({x['studio'] for x in CATALOG if x['studio'] != 'core'})
SCHEMAS = OPENAPI['components']['schemas']
# Embed the full components tree so local JSON pointers resolve exactly as authored.
def validate(name, payload):
    schema = {'$ref': '#/components/schemas/'+name, 'components': {'schemas': SCHEMAS}}
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(payload)
