"""
CRUD API views. All requests must send XML; all responses are XML.
"""
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST, require_http_methods

import xml.etree.ElementTree as ET

from .models import Item
from .xml_utils import (
    parse_request_xml,
    text_or_empty,
    success_response,
    error_response,
    add_element,
    build_response_root,
    element_to_string,
    item_to_xml,
    xml_response,
)


def require_xml_content_type(view_func):
    """Decorator: require Content-Type application/xml for requests with body."""
    def wrapper(request, *args, **kwargs):
        if request.method in ('POST', 'PUT', 'PATCH') and request.body:
            content_type = request.content_type or ''
            if 'xml' not in content_type.lower():
                return error_response(
                    'Content-Type must be application/xml for this request',
                    status=415,
                )
        return view_func(request, *args, **kwargs)
    return wrapper


@csrf_exempt
@require_POST
@require_xml_content_type
def item_create(request):
    """
    Create item. Request body must be XML, e.g.:
    <item><name>...</name><description>...</description><quantity>...</quantity></item>
    """
    root, err = parse_request_xml(request.body)
    if err:
        return error_response(err, status=400)

    item_el = root if root.tag == 'item' else root.find('item')
    if item_el is None:
        item_el = root

    name = text_or_empty(item_el.find('name'))
    if not name:
        return error_response('Missing or empty required field: name', status=400)

    desc_el = item_el.find('description')
    description = text_or_empty(desc_el) if desc_el is not None else ''

    qty_el = item_el.find('quantity')
    if qty_el is not None and (qty_el.text or '').strip():
        try:
            quantity = int((qty_el.text or '').strip())
            if quantity < 0:
                quantity = 0
        except ValueError:
            quantity = 0
    else:
        quantity = 0

    item = Item.objects.create(name=name, description=description, quantity=quantity)
    data = ET.Element('data')
    item_el_out = ET.SubElement(data, 'item')
    item_to_xml(item_el_out, item)
    return success_response(data, status=201)


@require_GET
def item_list(request):
    """List all items. Response is XML."""
    items = Item.objects.all()
    data = ET.Element('data')
    items_el = ET.SubElement(data, 'items')
    for obj in items:
        item_el = ET.SubElement(items_el, 'item')
        item_to_xml(item_el, obj)
    return success_response(data)


@require_GET
def item_detail(request, pk):
    """Retrieve one item by id. Returns 404 in XML if not found."""
    try:
        item = Item.objects.get(pk=pk)
    except Item.DoesNotExist:
        return error_response('Item not found', status=404)
    data = ET.Element('data')
    item_el = ET.SubElement(data, 'item')
    item_to_xml(item_el, item)
    return success_response(data)


@csrf_exempt
@require_http_methods(['PUT'])
@require_xml_content_type
def item_update(request, pk):
    """
    Update item by id. Request body must be XML with <item> containing
    <name>, <description>, <quantity> (all optional except name if provided).
    """
    try:
        item = Item.objects.get(pk=pk)
    except Item.DoesNotExist:
        return error_response('Item not found', status=404)
    root, err = parse_request_xml(request.body)
    if err:
        return error_response(err, status=400)

    item_el = root if root.tag == 'item' else root.find('item')
    if item_el is None:
        item_el = root

    name_el = item_el.find('name')
    if name_el is not None:
        name = text_or_empty(name_el)
        if name:
            item.name = name

    desc_el = item_el.find('description')
    if desc_el is not None:
        item.description = text_or_empty(desc_el)

    qty_el = item_el.find('quantity')
    if qty_el is not None and (qty_el.text or '').strip():
        try:
            quantity = int((qty_el.text or '').strip())
            if quantity >= 0:
                item.quantity = quantity
        except ValueError:
            pass

    item.save()
    data = ET.Element('data')
    item_el_out = ET.SubElement(data, 'item')
    item_to_xml(item_el_out, item)
    return success_response(data)


@csrf_exempt
@require_http_methods(['DELETE'])
def item_delete(request, pk):
    """Delete item by id. Returns XML success or 404."""
    try:
        item = Item.objects.get(pk=pk)
    except Item.DoesNotExist:
        return error_response('Item not found', status=404)
    item.delete()
    root = build_response_root()
    add_element(root, 'status', 'success')
    add_element(root, 'message', 'Item deleted')
    return xml_response(element_to_string(root), status=200)
