from teiutils.tei.common.tei2html_utils import copy_tei_body, FREE


DRAMA_TAG_CHANGE = {'head': ('h3', {'class': 'act'}),
                    'sp': ('div', {'class': 'who'}),
                    'lg': ('p', {'class': 'verse'}),
                    'speaker': ('p', {'class': 'speaker'}),
                    'front': ('div', {'class': 'front'})}


def html_body_drama(soup, filename, no_data):
    """
    Convert TEI XML tags from <body> tag into valid HTML tags for ELTE-DH Drama corpus (DRAMA) TEI XML documents.
    """
    _ = filename, no_data
    soup_copy, html_body = copy_tei_body(soup, text=True)

    # Iterate over each tag in html_body and change them into suitable HTML tags.
    for tag in html_body.find_all():
        tag_name = tag.name
        if tag_name in FREE:
            if tag_name == 'castItem':
                # Remove newlines in XML
                tag.string = tag.text.replace('\n', '\N{SPACE}')
            tag.name = FREE.get(tag_name)
            tag.attrs = {}
        elif tag_name in DRAMA_TAG_CHANGE.keys():
            to_name, to_attrs = DRAMA_TAG_CHANGE[tag_name]
            tag.name = to_name
            tag.attrs = to_attrs
        # Change <div type="act"> to <div class="act">
        elif tag_name == 'div' and tag.attrs == {'type': 'act'}:
            tag.attrs = {'class': 'act'}
        elif tag_name == 'stage':
            # Change <p><stage></stage></p> to <p><span class="stage"></span></p>
            if tag.parent.name == 'p':
                tag.name = 'span'
                tag.attrs = {'class': 'stage'}
            # Change <stage></stage> to <p class="stage"></p>
            else:
                tag.name = 'p'
                tag.attrs = {'class': 'stage'}
        # Insert <br> after <l> tag for visual spacing
        elif tag_name == 'l':
            tag.insert_after(soup_copy.new_tag('br'))
            tag.unwrap()

    for tag in html_body.find_all('to_unwrap'):
        tag.unwrap()

    return html_body.prettify()
