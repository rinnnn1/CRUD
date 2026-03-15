"""
Utilities for XML request parsing and XML response building.
All client requests and server responses use XML only.
"""
import xml.etree.ElementTree as ET
from defusedxml import ElementTree as DefusedET
from django.http import HttpResponse


CONTENT_TYPE_XML = 'application/xml; charset=utf-8'


def parse_request_xml(body):
    """
    Parse request body as XML. Returns (root_element, None) on success,
    or (None, error_message) on failure. Accepts bytes or str.
    """
    if body is None:
        return None, 'Request body is empty'
    if isinstance(body, bytes):
        body = body.decode('utf-8', errors='replace')
    if not body.strip():
        return None, 'Request body is empty'
    try:
        root = DefusedET.fromstring(body)
        return root, None
    except DefusedET.EntitiesForbidden:
        return None, 'Invalid XML: entity references not allowed'
    except DefusedET.ExternalReferenceForbidden:
        return None, 'Invalid XML: external references not allowed'
    except ET.ParseError as e:
        return None, f'Invalid XML: {str(e)}'


def text_or_empty(el):
    """Get element text or empty string if None."""
    return (el.text or '').strip() if el is not None else ''


def xml_response(content, status=200):
    """Return HttpResponse with XML content and application/xml content type."""
    return HttpResponse(
        content,
        content_type=CONTENT_TYPE_XML,
        status=status,
    )


def build_response_root():
    """Create root element for response."""
    return ET.Element('response')


def add_element(parent, tag, text=None):
    """Add child element; optionally set text. Returns the new element."""
    child = ET.SubElement(parent, tag)
    if text is not None:
        child.text = str(text)
    return child


def element_to_string(el):
    """Serialize element to XML string with declaration."""
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(
        el, encoding='unicode', method='xml'
    )


def item_to_xml(item_el, obj):
    """Append item fields as child elements to item_el from model obj."""
    add_element(item_el, 'id', obj.pk)
    add_element(item_el, 'name', obj.name)
    add_element(item_el, 'description', obj.description or '')
    add_element(item_el, 'quantity', obj.quantity)
    add_element(item_el, 'created_at', obj.created_at.isoformat() if obj.created_at else '')
    add_element(item_el, 'updated_at', obj.updated_at.isoformat() if obj.updated_at else '')


def success_response(data_el, status=200):
    """Build success response with <status>success</status> and <data> subtree."""
    root = build_response_root()
    add_element(root, 'status', 'success')
    root.append(data_el)
    return xml_response(element_to_string(root), status=status)


def error_response(message, status=400):
    """Build error response with <status>error</status> and <message>."""
    root = build_response_root()
    add_element(root, 'status', 'error')
    add_element(root, 'message', message)
    return xml_response(element_to_string(root), status=status)
