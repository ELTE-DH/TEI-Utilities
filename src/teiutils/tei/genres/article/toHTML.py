from teiutils.tei.common.tei2html_utils import copy_tei_body, FREE, FREE_ATTRS


HI_DICT = {
    'bold': 'b',
    'italic': 'i',
    'underline': 'u',
    'strikeout': 'strike',
    'superscript': 'sup',
    'subscript': 'sub'
}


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
