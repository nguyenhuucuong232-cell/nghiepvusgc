#!/usr/bin/env python3
import re
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
views_dir = repo / 'addons' / 'core_sgc' / 'views'
models_dir = repo / 'addons' / 'core_sgc' / 'models'

view_field_re = re.compile(r'name\s*=\s*"([a-zA-Z0-9_]+)"')
model_field_re = re.compile(r"^\s*([a-zA-Z0-9_]+)\s*=\s*fields\.")
# also capture field definitions like "    customer_code = fields.Char(related='...')"

# fallback: detect any line with '=' and 'fields.' then take LHS before '='
def extract_field_lhs_from_line(line):
    if '=' in line and 'fields.' in line:
        lhs = line.split('=', 1)[0].strip()
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', lhs):
            return lhs
    return None

import xml.etree.ElementTree as ET

view_references = {}
for f in views_dir.glob('**/*.xml'):
    try:
        tree = ET.parse(f)
    except ET.ParseError:
        # fallback to regex if XML isn't well-formed
        text = f.read_text(encoding='utf-8')
        names = set(re.findall(r'name\s*=\s*"([a-zA-Z0-9_]+)"', text))
        for n in names:
            view_references.setdefault(n, []).append(str(f.relative_to(repo)))
        continue
    root = tree.getroot()
    # Find all <field name="arch"> elements (these contain the actual view XML)
    arch_field_elements = []
    for fld in root.findall('.//field'):
        if fld.get('name') == 'arch':
            arch_field_elements.append(fld)
    # For each arch field, collect descendant <field name="..."/> nodes (these are model fields)
    names = set()
    for arch in arch_field_elements:
        for descendant in arch.iter():
            if descendant.tag.endswith('field'):
                nm = descendant.get('name')
                if nm:
                    names.add(nm)
    # Additionally, some view fragments may use <field> inside <search> directly under root; collect those too
    for fld in root.findall('.//search//field'):
        nm = fld.get('name')
        if nm:
            names.add(nm)
    if names:
        for n in names:
            view_references.setdefault(n, []).append(str(f.relative_to(repo)))

# Exclude common XML/view attribute names that are not model fields
VIEW_META_NAMES = set([
    'arch','model','inherit_id','name','type','res_model','view_mode','priority',
    'string','context','domain','ref','required','optional','invisible','position',
    'attrs','groups','widget','class','help','placeholder','nolabel','readonly',
    'options','colspan','modifiers','id','view_type','field','model'
])

# Filter out meta names from view_references
for meta in list(view_references.keys()):
    if meta in VIEW_META_NAMES:
        del view_references[meta]

model_fields = set()
for f in models_dir.glob('**/*.py'):
    text = f.read_text(encoding='utf-8')
    for match in model_field_re.findall(text):
        model_fields.add(match)
    # fallback per-line scan
    for line in text.splitlines():
        lhs = extract_field_lhs_from_line(line)
        if lhs:
            model_fields.add(lhs)
    # also find fields declared via "_fields = { 'name': fields.Char(...) }" is uncommon, skip

# Build mapping model_name -> model file and fields declared in that file
model_name_to_file = {}
model_file_fields = {}
model_name_re = re.compile(r"^\s*_name\s*=\s*['\"]([a-zA-Z0-9_.]+)['\"]", re.M)
for f in models_dir.glob('**/*.py'):
    text = f.read_text(encoding='utf-8')
    m = model_name_re.search(text)
    if m:
        mname = m.group(1)
        model_name_to_file[mname] = str(f.relative_to(repo))
        fields_in_file = set()
        for match in model_field_re.findall(text):
            fields_in_file.add(match)
        for line in text.splitlines():
            lhs = extract_field_lhs_from_line(line)
            if lhs:
                fields_in_file.add(lhs)
        # default built-in Odoo fields
        builtin = set(['id', 'create_date', 'write_date', 'create_uid', 'write_uid', 'display_name'])
        fields_in_file |= builtin
        # if model inherits mail thread / activity mixins, include their fields as present
        if 'mail.thread' in text or 'mail.activity.mixin' in text:
            mail_fields = set(['message_ids', 'message_follower_ids', 'activity_ids', 'message_unread'])
            fields_in_file |= mail_fields
        model_file_fields[mname] = fields_in_file

# Also include inherited related fields declared like "customer_code = fields.Char(related='...')"
# Those will be captured by the model_field_re above.

missing = {}
# Now narrow: for each view file, determine its model and only report missing fields for models implemented by this addon
for name, files in view_references.items():
    # check each file where this field is referenced
    for vf in files:
        vf_path = repo / vf
        try:
            tree = ET.parse(vf_path)
            root = tree.getroot()
        except Exception:
            continue
        # try to find model name for this view
        model_nodes = root.findall('.//field')
        model_name = None
        for mn in model_nodes:
            if mn.get('name') == 'model' and mn.text:
                model_name = mn.text.strip()
                break
        # fallback: see if <record model="ir.ui.view" ...> has a child <field name="model"> value; already covered
        if not model_name:
            continue
        # if model belongs to this addon, check its declared fields
        if model_name in model_file_fields:
            if name not in model_file_fields[model_name]:
                missing.setdefault(model_name, set()).add(name)
        # else: the model is from another module; skip

print('Found %d unique field names referenced in views.' % len(view_references))
print('Found %d field names declared in models.' % len(model_fields))
print('\nFields referenced in views but NOT declared in models (grouped by model implemented in this addon):')
for k in sorted(missing):
    vals = sorted(missing[k])
    sample = ', '.join(vals[:5])
    more = '...' if len(vals) > 5 else ''
    print(f"- {k} -> missing: {sample}{more}")

# Also print a short summary of top 30 referenced fields
print('\nTop 30 referenced fields (by number of view files):')
refs_sorted = sorted(view_references.items(), key=lambda kv: -len(kv[1]))
for name, files in refs_sorted[:30]:
    print(f"{name}: {len(files)} files")
