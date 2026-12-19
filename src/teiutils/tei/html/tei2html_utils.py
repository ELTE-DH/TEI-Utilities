import copy

HI_DICT = {
    'bold': 'b',
    'italic': 'i',
    'underline': 'u',
    'strikeout': 'strike',
    'superscript': 'sup',
    'subscript': 'sub'
}

FREE = {
    'cell': 'td',
    'row': 'tr',
    'ref': 'a',
    'facs': 'a',
    'list': 'ul',
    'item': 'li',
    'floatingText': 'div',
    'div': 'div',
    'table': 'table',
    'figure': 'figure',
    'p': 'p',
    'quote': 'blockquote',
    'body': 'to_unwrap',
    # DRAMA
    'castList': 'div',
    'castItem': 'div',
    'role': 'to_unwrap',
    'roleName': 'to_unwrap',
    'castGroup': 'to_unwrap'
}

FREE_ATTRS = {
    'target': 'href',
    'facs': 'src',
    'type': 'type',
    'rend': 'class'}

DRAMA_TAG_CHANGE = {'head': ('h3', {'class': 'act'}),
                    'sp': ('div', {'class': 'who'}),
                    'lg': ('p', {'class': 'verse'}),
                    'speaker': ('p', {'class': 'speaker'}),
                    'front': ('div', {'class': 'front'})}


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


def copy_tei_body(soup, text=False):
    """
    Create copy of TEIFile.soup to ensure original BeautifulSoup4 object is not changed during TEI to HTML
    tag conversion.
    """
    soup_copy = copy.copy(soup)
    if text:
        html_body = soup_copy.find('text')
    else:
        html_body = soup_copy.body
    return soup_copy, html_body


# ################################################## ARTICLE ###########################################################
def html_body_article(soup, filename, no_data):
    """
    Convert TEI XML tags from <body> tag into valid HTML tags for ELTE-DH Webaratás corpus (ARTICLE) TEI XML documents.
    :param: soup: BeautifulSoup4 object, take from TEIFile.soup
    :param: filename: Omitted - required for partial calling.
    :param: no_data: Omitted - required for partial calling.
    """
    _ = filename, no_data
    soup_copy, html_body = copy_tei_body(soup)

    # Remove title tags from body
    title_tags = {'title', 'subtitle'}
    for tag in html_body.find_all('head', {'type': True}):
        if tag['type'] in title_tags:
            tag.decompose()

    # Iterate over each tag in html_body and change them into suitable HTML tags.
    for tag in html_body.find_all():
        # Change <hi> to <em>
        if tag.name == 'hi':
            tag.name = HI_DICT.get(tag.attrs['rend'], 'em')
            tag.attrs = {}  # Clear attrs
        # Change <p rend="head"> to <h3>
        elif tag.name == 'p' and tag.attrs.get('rend') == 'head':
            tag.name = 'h3'
            tag.attrs = {}  # Clear attrs
        else:
            tag_name = tag.name
            tag.name = FREE.get(tag_name, tag_name)

            _set_free_attrs(tag)

            # Extra processing for div tags
            if tag.name == 'div':
                # Change <div type="x"> to <div class="x">
                if 'type' in tag.attrs.keys():
                    tag.attrs['class'] = tag.attrs['type']
                    del tag.attrs['type']

    for tag in html_body.find_all('to_unwrap'):
        tag.unwrap()

    # Convert 'figure' tags that contain references to unarchived media (images, videos) into a 'button' tag that
    #  links to original source URL.
    for fig in html_body.find_all('figure'):
        if 'src' in fig.attrs.keys():
            # Embedded_content - create <button> tag with an <a> tag in it for content link.
            button = soup_copy.new_tag('button', {'style': 'font-size:40px'})
            button['class'] = 'embedded-content-button'
            new_img = soup_copy.new_tag('a', attrs={'href': fig['src']})
            new_img.string = fig['src']
            button.append(new_img)

            # Check if figure tag has child tags and insert accordingly
            figure_tag_child = fig.find()
            if figure_tag_child is not None:
                figure_tag_child.insert_before(button)
            else:
                fig.append(button)
            del fig['src']

    for page in html_body.find_all('div', {'class': 'page'}):
        # Change <div class="page" source="x"> to <div class="page" data-href="x">
        page.attrs['data-href'] = page.attrs['source']
        del page.attrs['source']

    return html_body.prettify()


# ################################################## POEM ##############################################################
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

    for tag in html_body.find_all('to_unwrap'):
        tag.unwrap()

    return html_body.prettify()


# ####################################################### DRAMA ########################################################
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


# ################################################## NOVEL #############################################################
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
