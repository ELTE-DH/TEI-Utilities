from teiutils.tei.common.tei2html_utils import copy_tei_body


def html_body_poem(soup, filename, no_data):
    """
    Convert TEI XML tags from <body> tag into valid HTML tags for ELTE-DH Poetry corpus (POEM) TEI XML documents.
    """
    _ = filename, no_data
    soup_copy, html_body = copy_tei_body(soup)

    # Remove title from poem body
    html_body.find('head').decompose()

    # Iterate through all tags within the body tag and alter/remove to transform into HTML body
    for c, tag in enumerate(html_body.find_all()):
        tag_name = tag.name
        # Change <div type="poem"> to <div class="poem">
        if tag_name == 'div' and tag.attrs == {'type': 'poem'}:
            tag.attrs = {'class': 'poem'}
        # If <l> tag, insert a <br> after for visual space
        elif tag_name == 'l':
            tag.insert_after(soup_copy.new_tag('br'))
            tag.unwrap()
        # Change <lg> to <p class="verse">
        elif tag_name == 'lg':
            tag.name = 'p'
            tag.attrs = {'class': 'verse'}

    return html_body.prettify()
