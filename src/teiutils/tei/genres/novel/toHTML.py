from teiutils.tei.common.tei2html_utils import copy_tei_body, FREE, FREE_ATTRS


def _set_free_attrs(tag):
    """
    Replace keys for tag attributes.
    Do not use dict comprehension for easier debugging!
    """
    tag_attrs = tag.attrs
    if len(tag_attrs) > 0:
        new_attrs = {}
        for k, v in tag_attrs.items():
            k = FREE_ATTRS.get(k, k)
            new_attrs[k] = v
        tag.attrs = new_attrs

    return tag


def html_body_novel(soup, filename, no_data):
    """
    Convert TEI XML tags from <body> tag into valid HTML tags for ELTE-DH Novel corpus (NOVEL) TEI XML documents.
    """
    _ = filename, no_data
    soup_copy, html_body = copy_tei_body(soup)

    # Iterate over each tag in html_body and change them into suitable HTML tags.
    for tag in html_body.find_all():

        free_name = FREE.get(tag.name)
        if free_name is not None:
            tag.name = free_name
        # Change chapter headings -> <head> to <h3>. Elif is required to minimize steps.
        elif tag.name == 'head':
            tag.name = 'h3'

        _set_free_attrs(tag)

    return html_body.prettify()
